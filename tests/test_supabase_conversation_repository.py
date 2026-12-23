"""Unit/security tests for the Supabase conversation adapter.

The HTTP test double models JWT-bound RLS behavior so CI needs no live project,
credentials, or network access. Real PostgreSQL policy checks live in
supabase/tests/council_conversations_rls.test.sql and require a local Supabase
test database before the adapter is enabled in the deployed app.
"""
from __future__ import annotations

import base64
import copy
import hashlib
import json
import uuid

import pytest

from conversation_repository import (
    CANONICAL_STORE_CONTRACT,
    AccountIdentity,
    ConversationIdentityConflict,
    ConversationOwnershipError,
    ConversationRepository,
    ConversationRepositoryError,
    OwnedConversationSnapshot,
)
from supabase_conversation_repository import (
    SUPABASE_CONVERSATION_SCHEMA,
    SUPABASE_CONVERSATION_LIST_PAGE_SIZE,
    SUPABASE_CONVERSATION_LOAD_BATCH_SIZE,
    SupabaseConversationRepository,
)


PROJECT_URL = "https://council-test.supabase.co"
ISSUER = PROJECT_URL + "/auth/v1"
PUBLISHABLE_KEY = "sb_publishable_test_key"
OWNER_A = AccountIdentity(ISSUER, "00000000-0000-0000-0000-00000000000a")
OWNER_B = AccountIdentity(ISSUER, "00000000-0000-0000-0000-00000000000b")


def _b64url(value):
    encoded = base64.urlsafe_b64encode(json.dumps(value, separators=(",", ":")).encode("utf-8"))
    return encoded.decode("ascii").rstrip("=")


def make_jwt(owner=None, *, role="authenticated", nonce=None):
    claims = {"role": role, "iss": ISSUER, "sub": owner.subject if owner else None, "exp": 4102444800}
    if nonce:
        claims["nonce"] = nonce
    return f"{_b64url({'alg': 'none', 'typ': 'JWT'})}.{_b64url(claims)}.test-signature"


TOKEN_A = make_jwt(OWNER_A)
TOKEN_B = make_jwt(OWNER_B)
TOKEN_OWNERS = {
    TOKEN_A: OWNER_A.subject,
    TOKEN_B: OWNER_B.subject,
}


def canonical_record(conversation_id="conversation-1", message_id="message-1", body="hello"):
    request_id = "request-" + message_id
    round_id = f"{conversation_id}:{request_id}:r1"
    return {
        "conversation_id": conversation_id,
        "session_id": "session-1",
        "canonical_store_contract": CANONICAL_STORE_CONTRACT,
        "messages": [{
            "message_id": message_id,
            "conversation_id": conversation_id,
            "session_id": "session-1",
            "role": "user",
            "request_id": request_id,
            "created_at": "2026-10-23T00:00:00Z",
            "content": body,
        }],
        "requests": [{
            "request_id": request_id,
            "conversation_id": conversation_id,
            "session_id": "session-1",
            "message_id": message_id,
            "created_at": "2026-10-23T00:00:01Z",
            "state": "COMPLETED",
        }],
        "rounds": [{
            "round_id": round_id,
            "conversation_id": conversation_id,
            "session_id": "session-1",
            "message_id": message_id,
            "request_id": request_id,
            "round": 1,
            "round_number": 1,
            "canonical_round_base": 1,
            "canonical_round_record_id": round_id,
            "canonical_identity_key": round_id,
            "created_at": "2026-10-23T00:00:02Z",
            "status": "COMPLETED",
        }],
    }


class FakeResponse:
    def __init__(self, status_code, data=None, *, invalid_json=False):
        self.status_code = status_code
        self._data = copy.deepcopy(data)
        self.invalid_json = invalid_json
        self.text = "" if data is None else json.dumps(data)

    def json(self):
        if self.invalid_json:
            raise ValueError("simulated malformed response JSON")
        return copy.deepcopy(self._data)


class RlsFakeSession:
    """In-memory PostgREST stand-in: visible rows are always scoped by JWT subject."""

    def __init__(self):
        self.rows = {}
        self.calls = []
        self.empty_post_representation_once = False
        self.invalid_post_json_once = False

    @staticmethod
    def _assert_append_only(previous, candidate):
        for collection, id_field, fields in (
            ("messages", "message_id", ("conversation_id", "session_id", "role", "request_id", "created_at")),
            ("requests", "request_id", ("conversation_id", "session_id", "message_id", "created_at")),
            ("rounds", "round_id", (
                "conversation_id", "session_id", "message_id", "request_id", "round",
                "round_number", "canonical_round_base", "canonical_round_record_id",
                "canonical_identity_key", "created_at",
            )),
        ):
            old_by_id = {row[id_field]: row for row in previous[collection]}
            new_by_id = {row[id_field]: row for row in candidate[collection]}
            if not set(old_by_id).issubset(new_by_id):
                raise ConversationIdentityConflict("canonical history cannot be removed")
            for identity, old in old_by_id.items():
                for field in fields:
                    if old.get(field) not in (None, "") and new_by_id[identity].get(field) != old[field]:
                        raise ConversationIdentityConflict("canonical identity binding cannot be rewritten")
                lifecycle_field = {"requests": "state", "rounds": "status"}.get(collection)
                if lifecycle_field:
                    terminal_states = {
                        "COMPLETED", "SUCCEEDED", "FAILED", "REJECTED",
                        "CANCELLED", "CANCELED", "ABORTED", "EXPIRED",
                    }
                    old_state = str(old.get(lifecycle_field) or "").strip().upper()
                    new_state = str(new_by_id[identity].get(lifecycle_field) or "").strip().upper()
                    if old_state in terminal_states and new_state != old_state:
                        raise ConversationIdentityConflict("terminal lifecycle state cannot be rewritten")

    def request(self, method, url, *, params=None, json=None, headers=None, timeout=None):
        params = dict(params or {})
        headers = dict(headers or {})
        self.calls.append({
            "method": method, "url": url, "params": params,
            "json": copy.deepcopy(json), "headers": headers, "timeout": timeout,
        })
        if headers.get("apikey") != PUBLISHABLE_KEY:
            return FakeResponse(401, {"message": "invalid publishable key"})
        if not url.endswith("/rest/v1/council_conversations"):
            return FakeResponse(404, {"message": "not found"})
        bearer = headers.get("Authorization", "")
        token = bearer.removeprefix("Bearer ")
        owner_id = TOKEN_OWNERS.get(token)
        if not owner_id:
            return FakeResponse(401, {"message": "invalid JWT"})
        if method == "GET":
            visible_rows = []
            requested_id = params.get("conversation_id")
            requested_owner = params.get("owner_id")
            for row in self.rows.values():
                # This is the essential server-side RLS simulation, not just a query filter.
                if row["owner_id"] != owner_id:
                    continue
                if requested_owner and requested_owner != f"eq.{owner_id}":
                    continue
                if requested_id:
                    if requested_id.startswith("in.(") and requested_id.endswith(")"):
                        requested_ids = set(requested_id[4:-1].split(","))
                        if row["conversation_id"] not in requested_ids:
                            continue
                    elif requested_id != f"eq.{row['conversation_id']}":
                        continue
                visible_rows.append(row)

            if params.get("order") == "created_at.asc,conversation_id.asc":
                visible_rows.sort(
                    key=lambda row: (
                        str(row.get("created_at") or ""),
                        str(row.get("conversation_id") or ""),
                    )
                )
            else:
                visible_rows.sort(key=lambda row: str(row.get("conversation_id") or ""))
                visible_rows.sort(
                    key=lambda row: str(row.get("updated_at") or ""),
                    reverse=True,
                )

            try:
                offset = int(params.get("offset", "0"))
                limit = int(params.get("limit", str(len(visible_rows) or 1)))
            except (TypeError, ValueError):
                return FakeResponse(400, {"message": "invalid range"})
            server_max_rows = getattr(self, "max_page_size", None)
            if isinstance(server_max_rows, int) and server_max_rows > 0:
                limit = min(limit, server_max_rows)
            visible_rows = visible_rows[offset:offset + limit]
            select = params.get("select", "conversation_id,owner_id,schema,canonical_record,checksum")
            rows = [
                {
                    key: copy.deepcopy(row[key])
                    for key in select.split(",")
                    if key in row
                }
                for row in visible_rows
            ]
            return FakeResponse(200, rows)
        if method == "POST":
            candidate = copy.deepcopy(json or {})
            if candidate.get("owner_id") != owner_id:
                return FakeResponse(403, {"message": "row-level security violation"})
            cid = candidate.get("conversation_id")
            existing = self.rows.get(cid)
            if existing is not None and "on_conflict" not in params:
                if existing["owner_id"] != owner_id:
                    # Model an RLS-hidden conflict without revealing the existing owner.
                    return FakeResponse(201, [])
                # Plain INSERT has no update path, even for the same owner.
                return FakeResponse(409, {"message": "duplicate key"})
            if existing is not None and existing["owner_id"] != owner_id:
                # Upsert under RLS must not reveal or replace another owner's row.
                return FakeResponse(201, [])
            if existing is not None:
                try:
                    self._assert_append_only(existing["canonical_record"], candidate["canonical_record"])
                except ConversationIdentityConflict:
                    return FakeResponse(409, {"message": "immutable identity conflict"})
            candidate.setdefault("created_at", "2026-10-23T00:00:00Z")
            candidate["updated_at"] = "2026-10-23T00:00:01Z"
            self.rows[cid] = candidate
            if self.empty_post_representation_once:
                self.empty_post_representation_once = False
                return FakeResponse(200, None)
            if self.invalid_post_json_once:
                self.invalid_post_json_once = False
                return FakeResponse(200, [candidate], invalid_json=True)
            return FakeResponse(201, [candidate])
        if method == "DELETE":
            cid_filter = params.get("conversation_id", "")
            cid = cid_filter.removeprefix("eq.")
            row = self.rows.get(cid)
            if row is None or row["owner_id"] != owner_id:
                return FakeResponse(200, [])
            del self.rows[cid]
            return FakeResponse(200, [{"conversation_id": cid, "owner_id": owner_id}])
        return FakeResponse(405, {"message": "method not allowed"})


@pytest.fixture
def fake_session():
    return RlsFakeSession()


def make_repository(owner, token, session):
    return SupabaseConversationRepository(
        supabase_url=PROJECT_URL,
        publishable_key=PUBLISHABLE_KEY,
        access_token=token,
        authenticated_identity=owner,
        session=session,
    )


def test_adapter_satisfies_protocol_and_uses_user_jwt_plus_publishable_key(fake_session):
    repo = make_repository(OWNER_A, TOKEN_A, fake_session)
    assert isinstance(repo, ConversationRepository)
    repo.save(OwnedConversationSnapshot(OWNER_A, canonical_record()))
    call = next(call for call in fake_session.calls if call["method"] == "POST")
    assert call["headers"]["apikey"] == PUBLISHABLE_KEY
    assert call["headers"]["Authorization"] == f"Bearer {TOKEN_A}"
    assert "service_role" not in repr(call["headers"])
    assert "sb_secret_" not in repr(call["headers"])


def test_two_users_are_isolated_for_load_list_save_and_delete(fake_session):
    repo_a = make_repository(OWNER_A, TOKEN_A, fake_session)
    repo_b = make_repository(OWNER_B, TOKEN_B, fake_session)
    snapshot_a = OwnedConversationSnapshot(OWNER_A, canonical_record())
    repo_a.save(snapshot_a)

    assert repo_a.load(OWNER_A, snapshot_a.conversation_id).canonical_record == snapshot_a.canonical_record
    assert repo_a.list_ids(OWNER_A) == [snapshot_a.conversation_id]
    assert repo_b.load(OWNER_B, snapshot_a.conversation_id) is None
    assert repo_b.list_ids(OWNER_B) == []
    assert repo_b.delete(OWNER_B, snapshot_a.conversation_id) is False

    # A conflicting ID must not let account B overwrite account A, and the error
    # deliberately does not disclose that the identifier exists for another user.
    with pytest.raises(ConversationRepositoryError, match="did not confirm"):
        repo_b.save(OwnedConversationSnapshot(OWNER_B, canonical_record()))
    assert repo_a.load(OWNER_A, snapshot_a.conversation_id).canonical_record == snapshot_a.canonical_record
    assert repo_a.delete(OWNER_A, snapshot_a.conversation_id) is True
    assert repo_a.load(OWNER_A, snapshot_a.conversation_id) is None


def test_repository_refuses_an_identity_other_than_its_bound_session(fake_session):
    repo_a = make_repository(OWNER_A, TOKEN_A, fake_session)
    with pytest.raises(ConversationOwnershipError):
        repo_a.load(OWNER_B, "conversation-1")
    with pytest.raises(ConversationOwnershipError):
        repo_a.list_ids(OWNER_B)
    with pytest.raises(ConversationOwnershipError):
        repo_a.delete(OWNER_B, "conversation-1")
    with pytest.raises(ConversationOwnershipError):
        repo_a.save(OwnedConversationSnapshot(OWNER_B, canonical_record()))


def test_repository_refuses_service_role_and_unbound_session_tokens():
    with pytest.raises(ValueError, match="secret keys are forbidden"):
        SupabaseConversationRepository(
            supabase_url=PROJECT_URL,
            publishable_key="sb_secret_test_key",
            access_token=TOKEN_A,
            authenticated_identity=OWNER_A,
        )

    legacy_service_role_key = make_jwt(OWNER_A, role="service_role")
    with pytest.raises(ValueError, match="service-role/admin keys are forbidden"):
        SupabaseConversationRepository(
            supabase_url=PROJECT_URL,
            publishable_key=legacy_service_role_key,
            access_token=TOKEN_A,
            authenticated_identity=OWNER_A,
        )

    service_role_access_token = make_jwt(OWNER_A, role="service_role")
    with pytest.raises(ValueError, match="service-role/admin tokens"):
        SupabaseConversationRepository(
            supabase_url=PROJECT_URL,
            publishable_key=PUBLISHABLE_KEY,
            access_token=service_role_access_token,
            authenticated_identity=OWNER_A,
        )

    with pytest.raises(ValueError, match="issuer/subject"):
        SupabaseConversationRepository(
            supabase_url=PROJECT_URL,
            publishable_key=PUBLISHABLE_KEY,
            access_token=TOKEN_B,
            authenticated_identity=OWNER_A,
        )

    legacy_anon_key = make_jwt(role="anon")
    legacy_compatible = SupabaseConversationRepository(
        supabase_url=PROJECT_URL,
        publishable_key=legacy_anon_key,
        access_token=TOKEN_A,
        authenticated_identity=OWNER_A,
    )
    assert legacy_compatible._publishable_key == legacy_anon_key


def test_adapter_requires_https_project_and_matching_issuer():
    with pytest.raises(ValueError, match="HTTPS"):
        SupabaseConversationRepository(
            supabase_url="http://council-test.supabase.co",
            publishable_key=PUBLISHABLE_KEY,
            access_token=TOKEN_A,
            authenticated_identity=OWNER_A,
        )
    wrong_issuer = AccountIdentity("https://other.supabase.co/auth/v1", OWNER_A.subject)
    with pytest.raises(ValueError, match="issuer"):
        SupabaseConversationRepository(
            supabase_url=PROJECT_URL,
            publishable_key=PUBLISHABLE_KEY,
            access_token=TOKEN_A,
            authenticated_identity=wrong_issuer,
        )
    non_uuid = AccountIdentity(ISSUER, "subject-A")
    with pytest.raises(ValueError, match="UUID"):
        SupabaseConversationRepository(
            supabase_url=PROJECT_URL,
            publishable_key=PUBLISHABLE_KEY,
            access_token=TOKEN_A,
            authenticated_identity=non_uuid,
        )


def test_save_is_idempotent_and_append_only_for_established_identity(fake_session):
    repo = make_repository(OWNER_A, TOKEN_A, fake_session)
    record = canonical_record()
    snapshot = OwnedConversationSnapshot(OWNER_A, record)
    repo.save(snapshot)
    post_count = sum(call["method"] == "POST" for call in fake_session.calls)
    repo.save(snapshot)
    assert sum(call["method"] == "POST" for call in fake_session.calls) == post_count

    changed = copy.deepcopy(record)
    changed["messages"][0]["request_id"] = "tampered-request"
    with pytest.raises(ValueError):
        OwnedConversationSnapshot(OWNER_A, changed)

    # A valid candidate that changes an already established immutable field is rejected.
    changed = copy.deepcopy(record)
    changed["messages"][0]["role"] = "assistant"
    with pytest.raises(ConversationIdentityConflict):
        repo.save(OwnedConversationSnapshot(OWNER_A, changed))
    assert repo.load(OWNER_A, snapshot.conversation_id).canonical_record == record


def test_save_confirms_empty_successful_upsert_representation_by_owner_scoped_readback(fake_session):
    repo = make_repository(OWNER_A, TOKEN_A, fake_session)
    snapshot = OwnedConversationSnapshot(OWNER_A, canonical_record())
    fake_session.empty_post_representation_once = True

    repo.save(snapshot)

    assert repo.load(OWNER_A, snapshot.conversation_id).canonical_record == snapshot.canonical_record
    assert [call["method"] for call in fake_session.calls] == ["GET", "POST", "GET", "GET"]


def test_save_confirms_malformed_successful_upsert_representation_by_owner_scoped_readback(fake_session):
    repo = make_repository(OWNER_A, TOKEN_A, fake_session)
    snapshot = OwnedConversationSnapshot(OWNER_A, canonical_record())
    fake_session.invalid_post_json_once = True

    repo.save(snapshot)

    assert repo.load(OWNER_A, snapshot.conversation_id).canonical_record == snapshot.canonical_record
    assert [call["method"] for call in fake_session.calls] == ["GET", "POST", "GET", "GET"]


def test_checksum_corruption_fails_closed(fake_session):
    repo = make_repository(OWNER_A, TOKEN_A, fake_session)
    snapshot = OwnedConversationSnapshot(OWNER_A, canonical_record())
    repo.save(snapshot)
    fake_session.rows[snapshot.conversation_id]["canonical_record"]["messages"][0]["content"] = "tampered"
    with pytest.raises(ConversationRepositoryError, match="checksum"):
        repo.load(OWNER_A, snapshot.conversation_id)


def test_unknown_or_expired_access_token_fails_closed(fake_session):
    repo = make_repository(OWNER_A, make_jwt(OWNER_A, nonce="unknown-token"), fake_session)
    with pytest.raises(ConversationRepositoryError, match="session may have expired"):
        repo.load(OWNER_A, "conversation-1")


def test_list_limit_is_bounded_and_rejects_bool(fake_session):
    repo = make_repository(OWNER_A, TOKEN_A, fake_session)
    for limit in (0, -1, True, "10", 501):
        with pytest.raises(ValueError, match="between 1 and 500"):
            repo.list_ids(OWNER_A, limit=limit)


def test_list_ids_requests_most_recent_conversations_first(fake_session):
    repo = make_repository(OWNER_A, TOKEN_A, fake_session)

    repo.list_ids(OWNER_A, limit=30)

    list_call = next(
        call for call in reversed(fake_session.calls)
        if call["method"] == "GET" and call["params"].get("select") == "conversation_id"
    )
    assert list_call["params"]["owner_id"] == f"eq.{OWNER_A.subject}"
    assert list_call["params"]["order"] == "updated_at.desc,conversation_id.asc"
    assert list_call["params"]["limit"] == "30"


def test_list_ids_continues_when_postgrest_clamps_page_below_requested_limit(fake_session):
    from datetime import datetime, timedelta, timezone

    repo = make_repository(OWNER_A, TOKEN_A, fake_session)
    fake_session.max_page_size = 30
    base_time = datetime(2026, 12, 2, tzinfo=timezone.utc)
    total = 67

    for index in range(total):
        conversation_id = f"clamped-conversation-{index:03d}"
        record = canonical_record(
            conversation_id=conversation_id,
            message_id=f"clamped-message-{index:03d}",
            body=f"clamped history item {index}",
        )
        encoded = json.dumps(
            record,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
        fake_session.rows[conversation_id] = {
            "conversation_id": conversation_id,
            "owner_id": OWNER_A.subject,
            "schema": SUPABASE_CONVERSATION_SCHEMA,
            "canonical_record": record,
            "checksum": hashlib.sha256(encoded.encode("utf-8")).hexdigest(),
            "created_at": (base_time + timedelta(seconds=index)).isoformat(),
            "updated_at": (base_time + timedelta(seconds=index)).isoformat(),
        }

    conversation_ids = repo.list_ids(OWNER_A, limit=None)

    assert len(conversation_ids) == total
    assert conversation_ids[0] == f"clamped-conversation-{total - 1:03d}"
    assert conversation_ids[-1] == "clamped-conversation-000"

    pages = [
        call for call in fake_session.calls
        if (
            call["method"] == "GET"
            and call["params"].get("select") == "conversation_id,created_at"
        )
    ]
    assert [page["params"]["offset"] for page in pages] == ["0", "30", "60", "67"]
    assert all(page["params"]["limit"] == str(SUPABASE_CONVERSATION_LIST_PAGE_SIZE) for page in pages)


def test_list_ids_without_limit_reads_more_than_500_owner_conversations(fake_session):
    from datetime import datetime, timedelta, timezone

    repo = make_repository(OWNER_A, TOKEN_A, fake_session)
    base_time = datetime(2026, 12, 1, tzinfo=timezone.utc)
    total = SUPABASE_CONVERSATION_LIST_PAGE_SIZE * 2 + 17

    for index in range(total):
        conversation_id = f"conversation-{index:04d}"
        record = canonical_record(
            conversation_id=conversation_id,
            message_id=f"message-{index:04d}",
            body=f"history item {index}",
        )
        encoded = json.dumps(
            record,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
        fake_session.rows[conversation_id] = {
            "conversation_id": conversation_id,
            "owner_id": OWNER_A.subject,
            "schema": SUPABASE_CONVERSATION_SCHEMA,
            "canonical_record": record,
            "checksum": hashlib.sha256(encoded.encode("utf-8")).hexdigest(),
            "created_at": (base_time + timedelta(seconds=index)).isoformat(),
            "updated_at": (base_time + timedelta(seconds=index)).isoformat(),
        }

    conversation_ids = repo.list_ids(OWNER_A, limit=None)

    assert len(conversation_ids) == total
    assert conversation_ids[0] == f"conversation-{total - 1:04d}"
    assert conversation_ids[-1] == "conversation-0000"
    assert len(conversation_ids) == len(set(conversation_ids))

    pages = [
        call for call in fake_session.calls
        if (
            call["method"] == "GET"
            and call["params"].get("select") == "conversation_id,created_at"
        )
    ]
    assert [page["params"]["offset"] for page in pages] == [
        "0",
        str(SUPABASE_CONVERSATION_LIST_PAGE_SIZE),
        str(SUPABASE_CONVERSATION_LIST_PAGE_SIZE * 2),
        str(total),
    ]
    assert all(
        page["params"]["owner_id"] == f"eq.{OWNER_A.subject}"
        and page["params"]["limit"] == str(SUPABASE_CONVERSATION_LIST_PAGE_SIZE)
        for page in pages
    )


def test_save_rejects_downgrade_or_rewrite_of_terminal_request_and_round_states(fake_session):
    repo = make_repository(OWNER_A, TOKEN_A, fake_session)

    started = canonical_record()
    started["requests"][0]["state"] = "RUNNING"
    started["rounds"][0]["status"] = "STARTED"
    started_snapshot = OwnedConversationSnapshot(OWNER_A, started)
    repo.save(started_snapshot)

    completed = copy.deepcopy(started)
    completed["requests"][0]["state"] = "COMPLETED"
    completed["rounds"][0]["status"] = "COMPLETED"
    completed_snapshot = OwnedConversationSnapshot(OWNER_A, completed)
    repo.save(completed_snapshot)

    stale = copy.deepcopy(started)
    with pytest.raises(ConversationIdentityConflict, match="terminal lifecycle state"):
        repo.save(OwnedConversationSnapshot(OWNER_A, stale))

    stored = repo.load(OWNER_A, started_snapshot.conversation_id)
    assert stored is not None
    assert stored.canonical_record["requests"][0]["state"] == "COMPLETED"
    assert stored.canonical_record["rounds"][0]["status"] == "COMPLETED"


def test_save_allows_started_lifecycle_to_advance_to_a_terminal_state(fake_session):
    repo = make_repository(OWNER_A, TOKEN_A, fake_session)
    started = canonical_record()
    started["requests"][0]["state"] = "RUNNING"
    started["rounds"][0]["status"] = "STARTED"
    repo.save(OwnedConversationSnapshot(OWNER_A, started))

    completed = copy.deepcopy(started)
    completed["requests"][0]["state"] = "COMPLETED"
    completed["rounds"][0]["status"] = "COMPLETED"
    repo.save(OwnedConversationSnapshot(OWNER_A, completed))

    stored = repo.load(OWNER_A, "conversation-1")
    assert stored is not None
    assert stored.canonical_record["requests"][0]["state"] == "COMPLETED"
    assert stored.canonical_record["rounds"][0]["status"] == "COMPLETED"


def test_migration_defines_rls_grants_and_no_service_role_shortcut():
    from pathlib import Path

    migration = Path("supabase/migrations/20261024180631_20261023000000_council_conversations.sql").read_text(encoding="utf-8").lower()
    assert "enable row level security" in migration
    assert "force row level security" in migration
    for name in (
        "council_conversations_select_own",
        "council_conversations_insert_own",
        "council_conversations_update_own",
        "council_conversations_delete_own",
    ):
        assert name in migration
    assert "owner_id = (select auth.uid())" in migration
    assert "security definer" not in migration
    assert "grant select, insert, update, delete on table public.council_conversations to authenticated" in migration
    assert "from public, anon, authenticated, service_role" in migration
    assert "grant select, insert, update, delete on table public.council_conversations to service_role" not in migration


def test_rows_use_a_canonical_record_checksum_not_a_client_supplied_owner_id(fake_session):
    record = canonical_record()
    repo = make_repository(OWNER_A, TOKEN_A, fake_session)
    snapshot = OwnedConversationSnapshot(OWNER_A, record)
    repo.save(snapshot)
    stored = fake_session.rows[snapshot.conversation_id]
    encoded = json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    expected_checksum = hashlib.sha256(encoded.encode("utf-8")).hexdigest()
    assert stored["checksum"] == expected_checksum
    assert len(stored["checksum"]) == 64
    assert stored["owner_id"] == OWNER_A.subject
    assert str(uuid.UUID(OWNER_A.subject)) == OWNER_A.subject
    assert SUPABASE_CONVERSATION_SCHEMA == "ai-council-supabase-conversation/v1"

def test_project_level_rls_helper_acl_migration_is_conditional_and_restrictive():
    from pathlib import Path

    migration = Path(
        "supabase/migrations/20261024180641_20261024134656_restrict_rls_auto_enable_execute.sql"
    ).read_text(encoding="utf-8").lower()
    assert "to_regprocedure('public.rls_auto_enable()')" in migration
    assert "revoke all privileges on function public.rls_auto_enable()" in migration
    for role in ("public", "anon", "authenticated", "service_role"):
        assert role in migration




def test_restore_if_absent_uses_plain_insert_and_never_overwrites_existing_owner_row(fake_session):
    repo = make_repository(OWNER_A, TOKEN_A, fake_session)
    original = OwnedConversationSnapshot(OWNER_A, canonical_record(body="original"))
    assert repo.restore_if_absent(original) is True

    insert_call = next(call for call in fake_session.calls if call["method"] == "POST")
    assert "on_conflict" not in insert_call["params"]
    assert "merge-duplicates" not in insert_call["headers"].get("Prefer", "")

    changed = OwnedConversationSnapshot(OWNER_A, canonical_record(body="replacement"))
    before_calls = len([call for call in fake_session.calls if call["method"] == "POST"])
    assert repo.restore_if_absent(changed) is False
    after_calls = len([call for call in fake_session.calls if call["method"] == "POST"])
    assert after_calls == before_calls
    assert repo.load(OWNER_A, original.conversation_id).canonical_record == original.canonical_record


def test_restore_if_absent_does_not_overwrite_or_disclose_another_owners_row(fake_session):
    repo_a = make_repository(OWNER_A, TOKEN_A, fake_session)
    repo_b = make_repository(OWNER_B, TOKEN_B, fake_session)
    original = OwnedConversationSnapshot(OWNER_A, canonical_record(body="owner-a"))
    repo_a.save(original)

    attempted = OwnedConversationSnapshot(OWNER_B, canonical_record(body="owner-b"))
    with pytest.raises(ConversationRepositoryError):
        repo_b.restore_if_absent(attempted)

    assert repo_a.load(OWNER_A, original.conversation_id).canonical_record == original.canonical_record


def test_restore_if_absent_is_idempotent_for_same_owner_existing_snapshot(fake_session):
    repo = make_repository(OWNER_A, TOKEN_A, fake_session)
    original = OwnedConversationSnapshot(OWNER_A, canonical_record())
    assert repo.restore_if_absent(original) is True
    assert repo.restore_if_absent(original) is False
    assert repo.list_ids(OWNER_A) == [original.conversation_id]




def test_load_many_uses_one_owner_scoped_get_for_a_bounded_safe_batch(fake_session):
    repo = make_repository(OWNER_A, TOKEN_A, fake_session)
    expected = []
    for index in range(SUPABASE_CONVERSATION_LOAD_BATCH_SIZE):
        snapshot = OwnedConversationSnapshot(
            OWNER_A,
            canonical_record(
                conversation_id=f"batch-conversation-{index:02d}",
                message_id=f"batch-message-{index:02d}",
                body=f"batch body {index}",
            ),
        )
        repo.save(snapshot)
        expected.append(snapshot)
    fake_session.calls.clear()

    requested_ids = [item.conversation_id for item in reversed(expected)]
    loaded = repo.load_many(OWNER_A, requested_ids)

    assert [item.conversation_id for item in loaded] == requested_ids
    assert all(item.owner == OWNER_A for item in loaded)
    assert len(requested_ids) == SUPABASE_CONVERSATION_LOAD_BATCH_SIZE
    get_calls = [call for call in fake_session.calls if call["method"] == "GET"]
    assert len(get_calls) == 1
    assert get_calls[0]["params"]["conversation_id"] == f"in.({','.join(requested_ids)})"
    assert get_calls[0]["params"]["owner_id"] == f"eq.{OWNER_A.subject}"
    assert get_calls[0]["params"]["limit"] == str(len(requested_ids))


def test_load_many_preserves_unusual_legacy_ids_via_exact_owner_scoped_get(fake_session):
    repo = make_repository(OWNER_A, TOKEN_A, fake_session)
    safe = OwnedConversationSnapshot(
        OWNER_A,
        canonical_record(conversation_id="safe-conversation-01", message_id="safe-message-01"),
    )
    legacy = OwnedConversationSnapshot(
        OWNER_A,
        canonical_record(conversation_id="legacy,conversation(with-specials)", message_id="legacy-message"),
    )
    repo.save(safe)
    repo.save(legacy)
    fake_session.calls.clear()

    loaded = repo.load_many(OWNER_A, [legacy.conversation_id, safe.conversation_id])

    assert [item.conversation_id for item in loaded] == [
        legacy.conversation_id,
        safe.conversation_id,
    ]
    get_calls = [call for call in fake_session.calls if call["method"] == "GET"]
    assert len(get_calls) == 2
    assert any(call["params"].get("conversation_id") == f"in.({safe.conversation_id})" for call in get_calls)
    assert any(call["params"].get("conversation_id") == f"eq.{legacy.conversation_id}" for call in get_calls)


def test_load_many_confirms_rows_omitted_by_a_server_page_cap(fake_session):
    repo = make_repository(OWNER_A, TOKEN_A, fake_session)
    snapshots = []
    for index in range(3):
        snapshot = OwnedConversationSnapshot(
            OWNER_A,
            canonical_record(
                conversation_id=f"cap-conversation-{index}",
                message_id=f"cap-message-{index}",
            ),
        )
        repo.save(snapshot)
        snapshots.append(snapshot)
    fake_session.calls.clear()
    fake_session.max_page_size = 1

    loaded = repo.load_many(OWNER_A, [item.conversation_id for item in snapshots])

    assert [item.conversation_id for item in loaded] == [item.conversation_id for item in snapshots]
    get_calls = [call for call in fake_session.calls if call["method"] == "GET"]
    assert len(get_calls) == 3
    assert get_calls[0]["params"]["conversation_id"].startswith("in.(")
    assert all(call["params"]["owner_id"] == f"eq.{OWNER_A.subject}" for call in get_calls)


def test_load_many_rejects_duplicate_or_oversized_batches(fake_session):
    repo = make_repository(OWNER_A, TOKEN_A, fake_session)
    with pytest.raises(ConversationRepositoryError, match="duplicate"):
        repo.load_many(OWNER_A, ["conversation-1", "conversation-1"])
    with pytest.raises(ValueError, match="bounded"):
        repo.load_many(
            OWNER_A,
            [f"conversation-{index}" for index in range(SUPABASE_CONVERSATION_LOAD_BATCH_SIZE + 1)],
        )
    assert fake_session.calls == []
