"""Supabase/PostgREST adapter for owner-scoped canonical conversation snapshots.

This adapter is used by main.py's authenticated Supabase conversation-storage
integration. It requires a verified Supabase Auth identity and that user's
access JWT. The publishable key identifies the project; PostgreSQL RLS and the
signed JWT authorize every row. Never pass a Supabase secret/service-role key
to this adapter.
"""
from __future__ import annotations

import base64
import binascii
import hashlib
import hmac
import json
import uuid
from typing import Any
from urllib.parse import urlsplit

import requests

from conversation_repository import (
    AccountIdentity,
    ConversationIdentityConflict,
    ConversationOwnershipError,
    ConversationRepositoryError,
    OwnedConversationSnapshot,
)

SUPABASE_CONVERSATION_SCHEMA = "ai-council-supabase-conversation/v1"
_TABLE = "council_conversations"
# A page size, not a total-history ceiling. PostgREST rows are fetched until
# the final short page so account history can grow without an application cap.
SUPABASE_CONVERSATION_LIST_PAGE_SIZE = 250
# Keep canonical GET batches bounded while avoiding serial per-conversation requests.
# Process one moderate batch at a time; never retain the full account history as temporary snapshots.
# A cap of 32 removes an avoidable serial fetch for a 51-conversation history.
SUPABASE_CONVERSATION_LOAD_BATCH_SIZE = 32
_IMMUTABLE_FIELDS = {
    "messages": (
        "message_id",
        ("conversation_id", "session_id", "role", "request_id", "created_at"),
    ),
    "requests": (
        "request_id",
        ("conversation_id", "session_id", "message_id", "created_at"),
    ),
    "rounds": (
        "round_id",
        (
            "conversation_id", "session_id", "message_id", "request_id",
            "round", "round_number", "round_no", "ordinal", "round_ordinal",
            "canonical_round_base", "canonical_round_record_id",
            "canonical_identity_key", "created_at",
        ),
    ),
}


def _decode_unverified_jwt_claims(token: str) -> dict[str, Any]:
    """Decode claims for a local preflight only; Supabase still verifies the signature."""
    parts = str(token or "").split(".")
    if len(parts) != 3 or not parts[1]:
        raise ValueError("expected a JWT-formatted Supabase token")
    try:
        encoded = parts[1]
        payload = base64.urlsafe_b64decode(encoded + ("=" * (-len(encoded) % 4)))
        claims = json.loads(payload.decode("utf-8"))
    except (binascii.Error, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ValueError("Supabase token claims are malformed") from exc
    if not isinstance(claims, dict):
        raise ValueError("Supabase token claims are malformed")
    return claims


def _validate_publishable_key(value: str) -> str:
    key = value.strip()
    if key.startswith("sb_publishable_") and len(key) > len("sb_publishable_"):
        return key
    if key.startswith("sb_secret_"):
        raise ValueError("Supabase secret keys are forbidden; use a publishable key")
    # Backwards compatibility for legacy Supabase anon JWT API keys, while
    # explicitly rejecting a legacy service_role JWT in this parameter.
    claims = _decode_unverified_jwt_claims(key)
    if claims.get("role") == "anon":
        return key
    if claims.get("role") in {"service_role", "supabase_admin"}:
        raise ValueError("Supabase service-role/admin keys are forbidden")
    raise ValueError("publishable_key must be a Supabase publishable key or legacy anon key")


def _validate_user_access_token(token: str, identity: AccountIdentity) -> None:
    # These unverified claims are only a mismatch/privilege preflight. A forged
    # JWT still fails at Supabase; PostgreSQL RLS remains the authorization gate.
    claims = _decode_unverified_jwt_claims(token)
    if claims.get("role") in {"service_role", "supabase_admin"}:
        raise ValueError("service-role/admin tokens cannot be used as a user session")
    if claims.get("role") != "authenticated":
        raise ValueError("access_token must be a signed-in user's authenticated JWT")
    if claims.get("iss") != identity.issuer or claims.get("sub") != identity.subject:
        raise ValueError("access token issuer/subject do not match authenticated_identity")


def _canonical_json(value: object) -> str:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )


def _checksum(record: dict[str, Any]) -> str:
    return hashlib.sha256(_canonical_json(record).encode("utf-8")).hexdigest()


def _assert_history_preserved(previous: dict[str, Any], candidate: dict[str, Any]) -> None:
    """Mirror the database trigger's append-only identity fields as an early check."""
    for collection, (id_field, immutable_fields) in _IMMUTABLE_FIELDS.items():
        def rows_by_id(record: dict[str, Any]) -> dict[str, dict[str, Any]]:
            rows = record.get(collection)
            if not isinstance(rows, list):
                raise ConversationRepositoryError("canonical identity collection is malformed")
            indexed: dict[str, dict[str, Any]] = {}
            for row in rows:
                if not isinstance(row, dict):
                    raise ConversationRepositoryError("canonical identity row is malformed")
                identity = str(row.get(id_field) or "").strip()
                if not identity:
                    raise ConversationRepositoryError("canonical identity ID is missing")
                if identity in indexed:
                    raise ConversationRepositoryError("duplicate canonical identity ID")
                indexed[identity] = row
            return indexed

        old_rows = rows_by_id(previous)
        new_rows = rows_by_id(candidate)
        if not set(old_rows).issubset(new_rows):
            raise ConversationIdentityConflict(
                f"canonical {collection} history cannot be silently removed"
            )
        for identity, old_row in old_rows.items():
            new_row = new_rows[identity]
            for field in immutable_fields:
                old_value = old_row.get(field)
                if old_value not in (None, "") and new_row.get(field) != old_value:
                    raise ConversationIdentityConflict(
                        f"canonical {collection} identity binding cannot be rewritten"
                    )
            lifecycle_field = {"requests": "state", "rounds": "status"}.get(collection)
            if lifecycle_field:
                terminal_states = {
                    "COMPLETED", "SUCCEEDED", "FAILED", "REJECTED",
                    "CANCELLED", "CANCELED", "ABORTED", "EXPIRED",
                }
                old_state = str(old_row.get(lifecycle_field) or "").strip().upper()
                new_state = str(new_row.get(lifecycle_field) or "").strip().upper()
                if old_state in terminal_states and new_state != old_state:
                    raise ConversationIdentityConflict(
                        f"canonical {collection} terminal lifecycle state cannot be rewritten"
                    )


class SupabaseConversationRepository:
    """RLS-enforced Supabase adapter scoped to one authenticated session.

    Construct one adapter per verified signed-in Streamlit session. The
    access_token must be the short-lived user JWT from Supabase Auth, never a
    project secret/service-role key. Supabase verifies the JWT and auth.uid();
    this class binds its operations to one issuer + subject and refuses requests
    for any other AccountIdentity.

    Required migration:
      supabase/migrations/20261024134655_20261023000000_council_conversations.sql

    main.py constructs this adapter only after the Streamlit Auth session is
    active and binds it to that session's verified issuer + subject. Unit tests
    cover owner isolation and insert-only restore; a live two-account acceptance
    test on an isolated Supabase project is still required before claiming that
    cross-account restore behavior is proven in a live environment.
    """

    def __init__(
        self,
        *,
        supabase_url: str,
        publishable_key: str,
        access_token: str,
        authenticated_identity: AccountIdentity,
        timeout_seconds: float = 10.0,
        session: Any | None = None,
    ) -> None:
        parsed = urlsplit(str(supabase_url or "").strip())
        if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password:
            raise ValueError("supabase_url must be an HTTPS project URL")
        if parsed.query or parsed.fragment or parsed.path not in ("", "/"):
            raise ValueError("supabase_url must be the project origin only")
        normalized_url = f"https://{parsed.netloc}".rstrip("/")
        if not isinstance(publishable_key, str) or not publishable_key.strip():
            raise ValueError("Supabase publishable key is required")
        if not isinstance(access_token, str) or not access_token.strip():
            raise ValueError("authenticated user's access token is required")
        if not isinstance(authenticated_identity, AccountIdentity):
            raise ValueError("authenticated_identity must be a verified AccountIdentity")
        if authenticated_identity.issuer != f"{normalized_url}/auth/v1":
            raise ValueError("identity issuer does not match the configured Supabase project")
        try:
            normalized_subject = str(uuid.UUID(authenticated_identity.subject))
        except (ValueError, AttributeError, TypeError) as exc:
            raise ValueError("Supabase subject must be a UUID") from exc
        if normalized_subject != authenticated_identity.subject:
            raise ValueError("Supabase subject UUID must use normalized lowercase form")

        safe_publishable_key = _validate_publishable_key(publishable_key)
        _validate_user_access_token(access_token, authenticated_identity)

        try:
            timeout = float(timeout_seconds)
        except (TypeError, ValueError) as exc:
            raise ValueError("timeout_seconds must be positive") from exc
        if timeout <= 0 or timeout > 60:
            raise ValueError("timeout_seconds must be between 0 and 60")

        self._base_url = normalized_url
        self._publishable_key = safe_publishable_key
        self._access_token = access_token.strip()
        self._identity = authenticated_identity
        self._owner_id = normalized_subject
        self._timeout = timeout
        self._session = session if session is not None else requests.Session()

    def _assert_owner(self, owner: AccountIdentity) -> None:
        if not isinstance(owner, AccountIdentity) or owner != self._identity:
            raise ConversationOwnershipError(
                "repository session is not authorized for the requested account"
            )

    def _request(
        self,
        method: str,
        resource: str,
        *,
        params: dict[str, Any] | None = None,
        payload: dict[str, Any] | None = None,
        prefer: str | None = None,
    ) -> Any:
        headers = {
            "apikey": self._publishable_key,
            "Authorization": f"Bearer {self._access_token}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }
        if prefer:
            headers["Prefer"] = prefer
        try:
            response = self._session.request(
                method,
                f"{self._base_url}/rest/v1/{resource}",
                params=params,
                json=payload,
                headers=headers,
                timeout=self._timeout,
            )
        except requests.RequestException as exc:
            raise ConversationRepositoryError(
                "Supabase storage is temporarily unavailable"
            ) from exc
        except Exception as exc:
            # Keep transport implementation details and credentials out of the UI/logs.
            raise ConversationRepositoryError(
                "Supabase storage request could not be completed"
            ) from exc

        status = int(getattr(response, "status_code", 0) or 0)
        if status < 200 or status >= 300:
            if status in (401, 403):
                raise ConversationRepositoryError(
                    "Supabase denied this request; the sign-in session may have expired"
                )
            if status in (409, 412):
                raise ConversationRepositoryError(
                    "Supabase rejected the conversation update"
                )
            raise ConversationRepositoryError(
                f"Supabase storage request failed (HTTP {status or 'unknown'})"
            )
        response_text = getattr(response, "text", None)
        if status == 204 or response_text == "":
            return []
        try:
            data = response.json()
        except (ValueError, json.JSONDecodeError) as exc:
            raise ConversationRepositoryError(
                "Supabase returned an invalid storage response"
            ) from exc
        return data

    def _snapshot_from_row(
        self, row: Any, *, expected_conversation_id: str | None = None
    ) -> OwnedConversationSnapshot:
        if not isinstance(row, dict):
            raise ConversationRepositoryError("Supabase returned an invalid conversation row")
        conversation_id = row.get("conversation_id")
        owner_id = row.get("owner_id")
        record = row.get("canonical_record")
        checksum = row.get("checksum")
        if (
            row.get("schema") != SUPABASE_CONVERSATION_SCHEMA
            or not isinstance(conversation_id, str)
            or not conversation_id.strip()
            or not isinstance(owner_id, str)
            or owner_id.lower() != self._owner_id
            or not isinstance(record, dict)
            or not isinstance(checksum, str)
            or (expected_conversation_id is not None and conversation_id != expected_conversation_id)
        ):
            raise ConversationRepositoryError("Supabase conversation row failed validation")
        computed = _checksum(record)
        if not hmac.compare_digest(computed, checksum):
            raise ConversationRepositoryError("Supabase conversation checksum validation failed")
        try:
            return OwnedConversationSnapshot(self._identity, record)
        except (TypeError, ValueError) as exc:
            raise ConversationRepositoryError(
                "Supabase canonical conversation snapshot failed validation"
            ) from exc

    def save(self, snapshot: OwnedConversationSnapshot) -> None:
        if not isinstance(snapshot, OwnedConversationSnapshot):
            raise ValueError("snapshot must be an OwnedConversationSnapshot")
        self._assert_owner(snapshot.owner)
        record = snapshot.canonical_record
        conversation_id = snapshot.conversation_id

        # This read is an early user-friendly check only. The database trigger is
        # authoritative and repeats owner and immutable-history checks atomically.
        existing = self.load(snapshot.owner, conversation_id)
        if existing is not None:
            previous_record = existing.canonical_record
            if previous_record == record:
                return
            _assert_history_preserved(previous_record, record)

        payload = {
            "conversation_id": conversation_id,
            "owner_id": self._owner_id,
            "schema": SUPABASE_CONVERSATION_SCHEMA,
            "canonical_record": record,
            "checksum": _checksum(record),
        }
        try:
            response_rows = self._request(
                "POST",
                _TABLE,
                params={"on_conflict": "conversation_id"},
                payload=payload,
                prefer="resolution=merge-duplicates,return=representation",
            )
        except ConversationRepositoryError as exc:
            # A malformed 2xx representation is not proof that the database
            # rejected the write. _request raises this exact sanitized error
            # only after receiving a successful HTTP status but failing to
            # decode its JSON body; all HTTP/auth/RLS failures still propagate.
            if str(exc) != "Supabase returned an invalid storage response":
                raise
            response_rows = None

        # Prefer the immediate PostgREST representation when it is complete and
        # exact. Some successful upserts can return an empty or unusable
        # representation even though the database committed the row. In that
        # case, confirm the exact snapshot with one owner-scoped, checksum-
        # validated read-back instead of reporting a false persistence failure.
        if isinstance(response_rows, list) and len(response_rows) == 1:
            try:
                saved = self._snapshot_from_row(
                    response_rows[0], expected_conversation_id=conversation_id
                )
            except ConversationRepositoryError:
                saved = None
            if (
                saved is not None
                and saved.owner == snapshot.owner
                and saved.canonical_record == record
            ):
                return

        confirmed = self.load(snapshot.owner, conversation_id)
        if (
            confirmed is not None
            and confirmed.owner == snapshot.owner
            and confirmed.canonical_record == record
        ):
            return

        # An owner-scoped read-back that cannot prove exact equality remains
        # fail-closed; never infer success from an HTTP status alone.
        raise ConversationRepositoryError(
            "Supabase did not confirm the write by owner-scoped canonical read-back"
        )

    def load(
        self, owner: AccountIdentity, conversation_id: str
    ) -> OwnedConversationSnapshot | None:
        self._assert_owner(owner)
        if not isinstance(conversation_id, str) or not conversation_id.strip():
            raise ValueError("conversation_id must be a non-empty string")
        wanted = conversation_id.strip()
        rows = self._request(
            "GET",
            _TABLE,
            params={
                "select": "conversation_id,owner_id,schema,canonical_record,checksum",
                "conversation_id": f"eq.{wanted}",
                "owner_id": f"eq.{self._owner_id}",
                "limit": "1",
            },
        )
        if not isinstance(rows, list):
            raise ConversationRepositoryError("Supabase returned an invalid conversation list")
        if not rows:
            return None
        if len(rows) != 1:
            raise ConversationRepositoryError("Supabase returned duplicate conversation rows")
        return self._snapshot_from_row(rows[0], expected_conversation_id=wanted)

    def list_ids(self, owner: AccountIdentity, *, limit: int | None = 50) -> list[str]:
        """List this owner's conversations; limit=None reads every page.

        Unbounded history uses stable creation-time ordering and offset
        pagination. New conversations are appended after existing rows, so
        inserts during the scan do not shift rows already read. The returned
        list is reversed for newest-first navigation. Bounded callers retain
        the existing updated-time ordering and 1..500 validation.
        """
        self._assert_owner(owner)
        if limit is None:
            result: list[str] = []
            seen: set[str] = set()
            offset = 0
            page_size = SUPABASE_CONVERSATION_LIST_PAGE_SIZE
            while True:
                rows = self._request(
                    "GET",
                    _TABLE,
                    params={
                        "select": "conversation_id,created_at",
                        "owner_id": f"eq.{self._owner_id}",
                        "order": "created_at.asc,conversation_id.asc",
                        "limit": str(page_size),
                        "offset": str(offset),
                    },
                )
                if not isinstance(rows, list) or len(rows) > page_size:
                    raise ConversationRepositoryError(
                        "Supabase returned an invalid paginated conversation list"
                    )
                page_ids: list[str] = []
                for row in rows:
                    conversation_id = row.get("conversation_id") if isinstance(row, dict) else None
                    if not isinstance(conversation_id, str) or not conversation_id.strip():
                        raise ConversationRepositoryError(
                            "Supabase returned an invalid conversation ID"
                        )
                    if conversation_id in seen:
                        # Also prevents an infinite loop if a proxy/server ignores offset.
                        raise ConversationRepositoryError(
                            "Supabase conversation pagination did not advance"
                        )
                    seen.add(conversation_id)
                    page_ids.append(conversation_id)
                result.extend(page_ids)
                if not rows:
                    # A server-level max-rows setting may clamp a page below
                    # page_size. Only an empty page proves the end of history.
                    break
                offset += len(rows)
            return list(reversed(result))

        if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 500:
            raise ValueError("limit must be an integer between 1 and 500")
        rows = self._request(
            "GET",
            _TABLE,
            params={
                "select": "conversation_id",
                "owner_id": f"eq.{self._owner_id}",
                "order": "updated_at.desc,conversation_id.asc",
                "limit": str(limit),
            },
        )
        if not isinstance(rows, list):
            raise ConversationRepositoryError("Supabase returned an invalid conversation list")
        result: list[str] = []
        for row in rows:
            if not isinstance(row, dict) or not isinstance(row.get("conversation_id"), str):
                raise ConversationRepositoryError("Supabase returned an invalid conversation ID")
            result.append(row["conversation_id"])
        if len(result) != len(set(result)):
            raise ConversationRepositoryError("Supabase returned duplicate conversation IDs")
        return result

    def load_many(
        self,
        owner: AccountIdentity,
        conversation_ids: list[str],
    ) -> list[OwnedConversationSnapshot]:
        """Load a bounded batch of owner-scoped snapshots with checksum validation.

        Current application IDs are simple UUID hex strings. Unusual legacy IDs
        use the existing exact-ID GET path rather than entering a PostgREST filter.
        Missing IDs are confirmed through exact-ID reads so server row caps or
        concurrent deletion cannot silently hide a still-visible conversation.
        """
        self._assert_owner(owner)
        if not isinstance(conversation_ids, list):
            raise ValueError("conversation_ids must be a list")
        if len(conversation_ids) > SUPABASE_CONVERSATION_LOAD_BATCH_SIZE:
            raise ValueError("conversation_ids exceeds the bounded snapshot batch size")
        normalized: list[str] = []
        for conversation_id in conversation_ids:
            if (
                not isinstance(conversation_id, str)
                or not conversation_id
                or conversation_id != conversation_id.strip()
                or len(conversation_id) > 1024
                or any(ord(char) < 32 or ord(char) == 127 for char in conversation_id)
            ):
                raise ValueError("conversation_ids contains an invalid identifier")
            normalized.append(conversation_id)
        if len(normalized) != len(set(normalized)):
            raise ConversationRepositoryError("Supabase snapshot batch contains duplicate conversation IDs")
        if not normalized:
            return []

        safe_ids = [
            value for value in normalized
            if len(value) <= 128
            and value.isascii()
            and all(char.isalnum() or char in "-_" for char in value)
        ]
        safe_id_set = set(safe_ids)
        snapshots_by_id: dict[str, OwnedConversationSnapshot] = {}

        if safe_ids:
            rows = self._request(
                "GET",
                _TABLE,
                params={
                    "select": "conversation_id,owner_id,schema,canonical_record,checksum",
                    "owner_id": f"eq.{self._owner_id}",
                    "conversation_id": f"in.({','.join(safe_ids)})",
                    "limit": str(len(safe_ids)),
                },
            )
            if not isinstance(rows, list) or len(rows) > len(safe_ids):
                raise ConversationRepositoryError(
                    "Supabase returned an invalid batched conversation snapshot list"
                )
            for row in rows:
                if not isinstance(row, dict):
                    raise ConversationRepositoryError(
                        "Supabase returned an invalid batched conversation snapshot row"
                    )
                conversation_id = row.get("conversation_id")
                if not isinstance(conversation_id, str) or conversation_id not in safe_id_set:
                    raise ConversationRepositoryError(
                        "Supabase returned a conversation outside the requested owner-scoped batch"
                    )
                if conversation_id in snapshots_by_id:
                    raise ConversationRepositoryError(
                        "Supabase returned duplicate conversation snapshots"
                    )
                snapshot = self._snapshot_from_row(
                    row,
                    expected_conversation_id=conversation_id,
                )
                if snapshot.owner != owner:
                    raise ConversationRepositoryError(
                        "Supabase returned a conversation outside the authenticated owner"
                    )
                snapshots_by_id[conversation_id] = snapshot

        # Confirm any item omitted by the compound query through the existing
        # exact-ID path. This preserves missing-row and server-row-cap semantics.
        for conversation_id in normalized:
            if conversation_id not in snapshots_by_id:
                snapshot = self.load(owner, conversation_id)
                if snapshot is not None:
                    if snapshot.owner != owner:
                        raise ConversationRepositoryError(
                            "Supabase returned a conversation outside the authenticated owner"
                        )
                    snapshots_by_id[conversation_id] = snapshot

        return [
            snapshots_by_id[conversation_id]
            for conversation_id in normalized
            if conversation_id in snapshots_by_id
        ]


    def restore_if_absent(self, snapshot: OwnedConversationSnapshot) -> bool:
        """Atomically insert a restored snapshot only when its ID is still absent.

        Unlike save(), this method never sends PostgREST upsert semantics. The
        database primary key decides races: a conflicting INSERT is rejected,
        and the method returns False only when the same owner can subsequently
        read the already-existing conversation. An RLS-hidden foreign owner is
        never overwritten or disclosed.
        """
        if not isinstance(snapshot, OwnedConversationSnapshot):
            raise ValueError("snapshot must be an OwnedConversationSnapshot")
        self._assert_owner(snapshot.owner)
        existing = self.load(snapshot.owner, snapshot.conversation_id)
        if existing is not None:
            return False

        record = snapshot.canonical_record
        payload = {
            "conversation_id": snapshot.conversation_id,
            "owner_id": self._owner_id,
            "schema": SUPABASE_CONVERSATION_SCHEMA,
            "canonical_record": record,
            "checksum": _checksum(record),
        }
        try:
            # Deliberately omit on_conflict and resolution=merge-duplicates.
            # A concurrent insert must fail rather than update an existing row.
            response_rows = self._request(
                "POST",
                _TABLE,
                payload=payload,
                prefer="return=representation",
            )
        except ConversationRepositoryError:
            # Resolve a same-owner race without exposing foreign-owner existence.
            existing = self.load(snapshot.owner, snapshot.conversation_id)
            if existing is not None:
                return False
            raise

        if not isinstance(response_rows, list) or len(response_rows) != 1:
            # RLS may hide a conflicting foreign row. Treat that as a failure,
            # not as an ordinary duplicate, because ownership cannot be proven.
            existing = self.load(snapshot.owner, snapshot.conversation_id)
            if existing is not None:
                return False
            raise ConversationRepositoryError(
                "Supabase did not confirm that the restored conversation was inserted"
            )
        restored = self._snapshot_from_row(
            response_rows[0],
            expected_conversation_id=snapshot.conversation_id,
        )
        if restored.owner != snapshot.owner or restored.canonical_record != record:
            raise ConversationRepositoryError(
                "Supabase inserted a snapshot different from the requested restore record"
            )
        return True

    def delete(self, owner: AccountIdentity, conversation_id: str) -> bool:
        self._assert_owner(owner)
        if not isinstance(conversation_id, str) or not conversation_id.strip():
            raise ValueError("conversation_id must be a non-empty string")
        wanted = conversation_id.strip()
        deleted_rows = self._request(
            "DELETE",
            _TABLE,
            params={
                "conversation_id": f"eq.{wanted}",
                "owner_id": f"eq.{self._owner_id}",
                "select": "conversation_id,owner_id",
            },
            prefer="return=representation",
        )
        if not isinstance(deleted_rows, list):
            raise ConversationRepositoryError("Supabase returned an invalid delete response")
        if not deleted_rows:
            return False
        if len(deleted_rows) != 1:
            raise ConversationRepositoryError("Supabase returned duplicate deleted rows")
        row = deleted_rows[0]
        if not isinstance(row, dict) or row.get("owner_id", "").lower() != self._owner_id:
            raise ConversationRepositoryError("Supabase delete response failed owner validation")
        return True
