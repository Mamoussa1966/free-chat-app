from __future__ import annotations

import copy
from types import SimpleNamespace

import main


class AttributeSessionState(dict):
    """Minimal mapping that mirrors Streamlit's dict and attribute access."""

    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError as exc:
            raise AttributeError(name) from exc

    def __setattr__(self, name, value):
        self[name] = value


def _quiet_canonical_hydration(monkeypatch):
    monkeypatch.setattr(main, "_ensure_chat_identity_state", lambda _chat: None)
    monkeypatch.setattr(main, "commit_canonical_record", lambda _chat, _state: None)
    monkeypatch.setattr(main, "hydrate_canonical_record", lambda _chat, _state: None)
    monkeypatch.setattr(main, "rebuild_runtime_indexes_from_canonical", lambda _chat, _state: None)
    monkeypatch.setattr(main, "hydrate_chat_identity", lambda _chat, _state: None)
    monkeypatch.setattr(main, "snapshot_chat_identity", lambda _chat, _state: None)


def test_new_streamlit_session_marks_one_time_active_conversation_recovery(monkeypatch):
    state = AttributeSessionState()
    monkeypatch.setattr(main, "st", SimpleNamespace(session_state=state))

    main._init_state()

    assert state["_council_initial_chat_restore_pending"] is True
    assert len(state["chats"]) == 1
    assert state["active_chat_id"] == state["chats"][0]["id"]

    # A normal rerun does not create a new workspace or reset the recovery marker.
    active_id = state["active_chat_id"]
    main._init_state()
    assert state["active_chat_id"] == active_id
    assert state["_council_initial_chat_restore_pending"] is True


def test_explicit_new_chat_cancels_startup_restore(monkeypatch):
    state = {
        "chats": [main._new_chat()],
        "_council_initial_chat_restore_pending": True,
    }
    state["active_chat_id"] = state["chats"][0]["id"]

    created = main._start_new_chat_session_state(state)

    assert state["_council_initial_chat_restore_pending"] is False
    assert state["active_chat_id"] == created["id"]
    assert state["active_chat_id"] != state["chats"][1]["id"]
    assert state["_new_chat_toast_pending_id"] == created["id"]

    # The immediate rerun after the explicit action must not restore the latest
    # saved conversation over the newly selected empty room.
    monkeypatch.setattr(main, "st", SimpleNamespace(session_state=state))

    def unexpected_repository():
        raise AssertionError("explicit New Chat must cancel latest-conversation recovery")

    monkeypatch.setattr(main, "_supabase_identity_and_repository", unexpected_repository)
    assert main._restore_latest_saved_conversation_on_new_session() == "SKIPPED"
    assert state["active_chat_id"] == created["id"]


def test_new_session_restores_only_latest_owner_chat_and_preserves_local_draft(monkeypatch):
    owner = object()
    conversation_id = "saved-conversation-latest"
    state = {
        "_council_initial_chat_restore_pending": True,
        "chats": [{"id": "fresh-draft", "title": "محادثة جديدة", "messages": []}],
        "active_chat_id": "fresh-draft",
        "last_results": ["stale"],
        "last_diagnostics": ["stale"],
        "last_synthesis": {"status": "stale"},
    }
    record = {
        "conversation_id": conversation_id,
        "session_id": "saved-session",
        "created_at": "2026-12-28T01:47:00Z",
        "messages": [{"message_id": "message-1", "role": "user", "request_id": "request-1"}],
        "requests": [{"request_id": "request-1", "state": "COMPLETED"}],
        "rounds": [{"request_id": "request-1", "status": "COMPLETED"}],
        "_streamlit_state": {
            "title": "المحادثة الأخيرة",
            "created_at": "2026-12-28T01:47:00Z",
            "messages": [{"id": "message-1", "role": "user", "content": "استعادة المحادثة"}],
            "request_records": [{"request_id": "request-1"}],
            "request_ids": ["request-1"],
            "history_identity_ledger": [["request-1", 1, "groq_cloud"]],
            "result_keys": ["request-1:1:groq_cloud"],
            "bridge_ledger_v24": [],
        },
    }
    snapshot = SimpleNamespace(
        owner=owner,
        conversation_id=conversation_id,
        canonical_record=copy.deepcopy(record),
    )

    class Repository:
        def __init__(self):
            self.list_calls = []
            self.load_calls = []

        def list_ids(self, requested_owner, *, limit):
            self.list_calls.append((requested_owner, limit))
            return [conversation_id]

        def load_many(self, requested_owner, ids):
            self.load_calls.append((requested_owner, list(ids)))
            return [snapshot]

    repository = Repository()
    monkeypatch.setattr(main, "st", SimpleNamespace(session_state=state))
    monkeypatch.setattr(main, "is_supabase_auth_active", lambda _st: True)
    monkeypatch.setattr(
        main,
        "_supabase_identity_and_repository",
        lambda: (owner, repository),
    )
    _quiet_canonical_hydration(monkeypatch)

    status = main._restore_latest_saved_conversation_on_new_session()

    assert status == "COMPLETED"
    assert repository.list_calls == [(owner, 1)]
    assert repository.load_calls == [(owner, [conversation_id])]
    assert "_council_initial_chat_restore_pending" not in state
    assert state["active_chat_id"] == conversation_id
    restored = next(chat for chat in state["chats"] if chat["id"] == conversation_id)
    assert restored["messages"][0]["content"] == "استعادة المحادثة"
    assert any(chat["id"] == "fresh-draft" for chat in state["chats"])
    assert state["last_results"] == []
    assert state["last_diagnostics"] == []
    assert state["last_synthesis"] == {}
    # Latest-only recovery must not claim that the complete History has loaded.
    assert "_supabase_history_loaded_revision" not in state


def test_startup_restore_skips_when_no_new_session_recovery_is_pending(monkeypatch):
    state = {"chats": [main._new_chat()], "active_chat_id": "existing-chat"}

    def unexpected_repository():
        raise AssertionError("an existing Streamlit session must not trigger recovery")

    monkeypatch.setattr(main, "st", SimpleNamespace(session_state=state))
    monkeypatch.setattr(main, "_supabase_identity_and_repository", unexpected_repository)

    assert main._restore_latest_saved_conversation_on_new_session() == "SKIPPED"


def test_startup_restore_never_activates_a_snapshot_for_another_owner(monkeypatch):
    owner = object()
    foreign_owner = object()
    conversation_id = "foreign-conversation"
    state = {
        "_council_initial_chat_restore_pending": True,
        "chats": [{"id": "fresh-draft", "messages": []}],
        "active_chat_id": "fresh-draft",
    }
    foreign_snapshot = SimpleNamespace(
        owner=foreign_owner,
        conversation_id=conversation_id,
        canonical_record={
            "conversation_id": conversation_id,
            "_streamlit_state": {
                "messages": [{"id": "foreign-message", "role": "user", "content": "private"}]
            },
        },
    )

    class Repository:
        def list_ids(self, requested_owner, *, limit):
            assert requested_owner is owner
            assert limit == 1
            return [conversation_id]

        def load_many(self, requested_owner, ids):
            assert requested_owner is owner
            assert ids == [conversation_id]
            return [foreign_snapshot]

    monkeypatch.setattr(main, "st", SimpleNamespace(session_state=state))
    monkeypatch.setattr(main, "is_supabase_auth_active", lambda _st: True)
    monkeypatch.setattr(
        main,
        "_supabase_identity_and_repository",
        lambda: (owner, Repository()),
    )

    assert main._restore_latest_saved_conversation_on_new_session() == "NO_RESULT"
    assert state["active_chat_id"] == "fresh-draft"
    assert [chat["id"] for chat in state["chats"]] == ["fresh-draft"]


def test_latest_restore_runs_after_first_room_title_but_before_sidebar_and_active_chat():
    from pathlib import Path

    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    run_app = source[source.index("def run_app() -> None:"):]
    assert run_app.index('st.title("غرفة المجلس")') < run_app.index(
        "_restore_latest_saved_conversation_with_diagnostics()"
    )
    assert run_app.index("_restore_latest_saved_conversation_with_diagnostics()") < run_app.index(
        "_render_sidebar("
    )
    assert run_app.index("_render_sidebar(") < run_app.index("_active_chat()")
    assert "_restore_latest_saved_conversation_with_diagnostics()" in run_app
    assert "latest_restore_failure_category" in run_app
    assert "_supabase_load_saved_chats()" not in run_app

ACTIVE_POINTER_USER_ID = "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeee0001"
ACTIVE_POINTER_CONVERSATION_ID = "0123456789abcdef0123456789abcdef"
ACTIVE_POINTER_SESSION_ID = "sess_abcdef0123456789abcdef0123456789"


def _active_pointer():
    return {
        "user_id": ACTIVE_POINTER_USER_ID,
        "conversation_id": ACTIVE_POINTER_CONVERSATION_ID,
        "session_id": ACTIVE_POINTER_SESSION_ID,
    }


def test_new_streamlit_session_reconstructs_the_encrypted_empty_draft_identity(monkeypatch):
    state = AttributeSessionState({
        main.AUTH_SESSION_KEY: {"user_id": ACTIVE_POINTER_USER_ID},
        main.ACTIVE_CONVERSATION_KEY: _active_pointer(),
    })
    monkeypatch.setattr(main, "st", SimpleNamespace(session_state=state))

    main._init_state()

    assert state["active_chat_id"] == ACTIVE_POINTER_CONVERSATION_ID
    assert len(state["chats"]) == 1
    draft = state["chats"][0]
    assert draft["id"] == ACTIVE_POINTER_CONVERSATION_ID
    assert draft["conversation_id"] == ACTIVE_POINTER_CONVERSATION_ID
    assert draft["session_id"] == ACTIVE_POINTER_SESSION_ID
    assert draft["messages"] == []
    assert state["_council_initial_chat_restore_pending"] is True


def test_explicitly_selected_empty_draft_never_falls_back_to_the_latest_saved_chat(monkeypatch):
    owner = SimpleNamespace(subject=ACTIVE_POINTER_USER_ID)
    state = {
        main.ACTIVE_CONVERSATION_KEY: _active_pointer(),
        "_council_initial_chat_restore_pending": True,
        "chats": [main._new_chat(
            conversation_id=ACTIVE_POINTER_CONVERSATION_ID,
            session_id=ACTIVE_POINTER_SESSION_ID,
        )],
        "active_chat_id": ACTIVE_POINTER_CONVERSATION_ID,
    }

    class Repository:
        def __init__(self):
            self.load_calls = []
            self.list_calls = []

        def load(self, requested_owner, conversation_id):
            self.load_calls.append((requested_owner, conversation_id))
            return None

        def list_ids(self, *_args, **_kwargs):
            self.list_calls.append(True)
            raise AssertionError("an explicit empty draft must not be replaced by the latest chat")

    repository = Repository()
    monkeypatch.setattr(main, "st", SimpleNamespace(session_state=state))
    monkeypatch.setattr(main, "is_supabase_auth_active", lambda _st: True)
    monkeypatch.setattr(main, "_supabase_identity_and_repository", lambda: (owner, repository))

    status = main._restore_latest_saved_conversation_on_new_session()

    assert status == "EMPTY_DRAFT_RESTORED"
    assert repository.load_calls == [(owner, ACTIVE_POINTER_CONVERSATION_ID)]
    assert repository.list_calls == []
    assert state["active_chat_id"] == ACTIVE_POINTER_CONVERSATION_ID
    assert len(state["chats"]) == 1
    assert state["chats"][0]["messages"] == []
    assert state["chats"][0]["session_id"] == ACTIVE_POINTER_SESSION_ID


def test_explicitly_selected_saved_conversation_restores_exact_id_not_latest(monkeypatch):
    owner = SimpleNamespace(subject=ACTIVE_POINTER_USER_ID)
    record = {
        "conversation_id": ACTIVE_POINTER_CONVERSATION_ID,
        "session_id": ACTIVE_POINTER_SESSION_ID,
        "created_at": "2026-12-28T05:00:00Z",
        "messages": [{"message_id": "message-1", "role": "user", "request_id": "request-1"}],
        "requests": [{"request_id": "request-1", "state": "COMPLETED"}],
        "rounds": [{"request_id": "request-1", "status": "COMPLETED"}],
        "_streamlit_state": {
            "title": "المحادثة التي اختارها المستخدم",
            "created_at": "2026-12-28T05:00:00Z",
            "messages": [{"id": "message-1", "role": "user", "content": "المحادثة المختارة"}],
            "request_records": [{"request_id": "request-1", "state": "COMPLETED"}],
            "request_ids": ["request-1"],
            "history_identity_ledger": [["request-1", 1, "groq_cloud"]],
            "result_keys": ["request-1:1:groq_cloud"],
            "bridge_ledger_v24": [],
        },
    }
    snapshot = SimpleNamespace(
        owner=owner,
        conversation_id=ACTIVE_POINTER_CONVERSATION_ID,
        canonical_record=copy.deepcopy(record),
    )
    state = {
        main.ACTIVE_CONVERSATION_KEY: _active_pointer(),
        "_council_initial_chat_restore_pending": True,
        "chats": [main._new_chat(
            conversation_id=ACTIVE_POINTER_CONVERSATION_ID,
            session_id=ACTIVE_POINTER_SESSION_ID,
        )],
        "active_chat_id": ACTIVE_POINTER_CONVERSATION_ID,
        "last_results": ["stale"],
    }

    class Repository:
        def __init__(self):
            self.load_calls = []

        def load(self, requested_owner, conversation_id):
            self.load_calls.append((requested_owner, conversation_id))
            return snapshot

        def list_ids(self, *_args, **_kwargs):
            raise AssertionError("explicit selection must not query the latest conversation")

        def load_many(self, *_args, **_kwargs):
            raise AssertionError("explicit selection must use one exact owner-scoped read")

    repository = Repository()
    monkeypatch.setattr(main, "st", SimpleNamespace(session_state=state))
    monkeypatch.setattr(main, "is_supabase_auth_active", lambda _st: True)
    monkeypatch.setattr(main, "_supabase_identity_and_repository", lambda: (owner, repository))
    _quiet_canonical_hydration(monkeypatch)

    status = main._restore_latest_saved_conversation_on_new_session()

    assert status == "COMPLETED"
    assert repository.load_calls == [(owner, ACTIVE_POINTER_CONVERSATION_ID)]
    assert state["active_chat_id"] == ACTIVE_POINTER_CONVERSATION_ID
    restored = state["chats"][0]
    assert restored["conversation_id"] == ACTIVE_POINTER_CONVERSATION_ID
    assert restored["session_id"] == ACTIVE_POINTER_SESSION_ID
    assert restored["title"] == "المحادثة التي اختارها المستخدم"
    assert restored["messages"][0]["content"] == "المحادثة المختارة"
    assert state["last_results"] == []



def test_new_chat_confirmation_uses_one_five_second_toast_only_for_explicit_creation(monkeypatch):
    chat = {"id": "new-empty-chat", "messages": []}
    state = {"_new_chat_toast_pending_id": chat["id"]}
    calls = []
    monkeypatch.setattr(
        main,
        "st",
        SimpleNamespace(toast=lambda *args, **kwargs: calls.append((args, kwargs))),
    )

    assert main._render_new_chat_created_toast(chat, state) is True
    assert calls == [((
        "محادثة جديدة مستقلة وجاهزة. المحادثات السابقة محفوظة في السجل ولم يتم نقل رسائلها إلى هذه الغرفة.",
    ), {"icon": "✅", "duration": 5})]
    assert "_new_chat_toast_pending_id" not in state

    # A normal rerun cannot re-create the toast or restart its five-second timer.
    assert main._render_new_chat_created_toast(chat, state) is False
    # Reopening an encrypted active empty draft does not announce a new click.
    assert main._render_new_chat_created_toast(
        chat, {"_new_chat_notice_id": chat["id"]}
    ) is False
    assert len(calls) == 1



def test_failed_explicit_active_restore_blocks_send_and_exact_retry_restores_the_same_room(monkeypatch):
    owner = SimpleNamespace(subject=ACTIVE_POINTER_USER_ID)
    record = {
        "conversation_id": ACTIVE_POINTER_CONVERSATION_ID,
        "session_id": ACTIVE_POINTER_SESSION_ID,
        "created_at": "2026-12-28T05:00:00Z",
        "messages": [{"message_id": "message-1", "role": "user", "request_id": "request-1"}],
        "requests": [{"request_id": "request-1", "message_id": "message-1", "state": "COMPLETED"}],
        "rounds": [{"round_id": "round-1", "request_id": "request-1", "message_id": "message-1", "status": "COMPLETED"}],
        "_streamlit_state": {
            "title": "المحادثة النشطة المستعادة",
            "created_at": "2026-12-28T05:00:00Z",
            "messages": [
                {"id": "message-1", "role": "user", "request_id": "request-1", "content": "السؤال المحفوظ"},
                {"id": "answer-1", "role": "assistant", "request_id": "request-1", "seat": "Gemini", "seat_key": "gemini", "content": "الإجابة المحفوظة"},
            ],
            "request_records": [{"request_id": "request-1", "message_id": "message-1", "state": "COMPLETED", "selected_seat_keys": ["gemini"], "results": [{"request_id": "request-1", "seat": "gemini", "status": "SUCCESS", "content": "الإجابة المحفوظة"}]}],
            "request_ids": ["request-1"],
            "history_identity_ledger": [["request-1", 1, "gemini"]],
            "result_keys": ["request-1:1:gemini"],
            "bridge_ledger_v24": [],
        },
    }
    snapshot = SimpleNamespace(
        owner=owner,
        conversation_id=ACTIVE_POINTER_CONVERSATION_ID,
        canonical_record=copy.deepcopy(record),
    )
    state = {
        main.ACTIVE_CONVERSATION_KEY: _active_pointer(),
        "_council_initial_chat_restore_pending": True,
        "chats": [main._new_chat(
            conversation_id=ACTIVE_POINTER_CONVERSATION_ID,
            session_id=ACTIVE_POINTER_SESSION_ID,
        )],
        "active_chat_id": ACTIVE_POINTER_CONVERSATION_ID,
    }

    class Repository:
        def __init__(self):
            self.load_calls = []

        def load(self, requested_owner, conversation_id):
            self.load_calls.append((requested_owner, conversation_id))
            if len(self.load_calls) == 1:
                cause = TimeoutError("PRIVATE_TRANSPORT_DETAIL")
                error = main.ConversationRepositoryError("PRIVATE_REPOSITORY_DETAIL")
                error.__cause__ = cause
                raise error
            return snapshot

    repository = Repository()
    monkeypatch.setattr(main, "st", SimpleNamespace(session_state=state))
    monkeypatch.setattr(main, "is_supabase_auth_active", lambda _st: True)
    monkeypatch.setattr(main, "_supabase_identity_and_repository", lambda: (owner, repository))
    _quiet_canonical_hydration(monkeypatch)

    failure_diagnostics = {}
    assert main._restore_latest_saved_conversation_on_new_session(
        failure_diagnostics=failure_diagnostics,
    ) == "FAILED"
    assert failure_diagnostics == {"category": "TRANSPORT_TIMEOUT"}
    assert "_council_latest_restore_failure_category" not in state
    assert state["_council_active_restore_blocked_conversation_id"] == ACTIVE_POINTER_CONVERSATION_ID
    assert state["active_chat_id"] == ACTIVE_POINTER_CONVERSATION_ID
    assert state["chats"][0]["messages"] == []

    # The retry is one exact owner-scoped read of the same conversation pointer.
    assert main._retry_active_conversation_restore() == "COMPLETED"
    assert "_council_latest_restore_failure_category" not in state
    assert repository.load_calls == [
        (owner, ACTIVE_POINTER_CONVERSATION_ID),
        (owner, ACTIVE_POINTER_CONVERSATION_ID),
    ]
    assert state["active_chat_id"] == ACTIVE_POINTER_CONVERSATION_ID
    assert "_council_active_restore_blocked_conversation_id" not in state
    restored = state["chats"][0]
    assert restored["conversation_id"] == ACTIVE_POINTER_CONVERSATION_ID
    assert restored["session_id"] == ACTIVE_POINTER_SESSION_ID
    assert restored["messages"][1]["content"] == "الإجابة المحفوظة"


def test_selected_active_restore_rejects_partial_presentation_when_canonical_history_exists(monkeypatch):
    owner = SimpleNamespace(subject=ACTIVE_POINTER_USER_ID)
    state = {
        main.ACTIVE_CONVERSATION_KEY: _active_pointer(),
        "_council_initial_chat_restore_pending": True,
        "chats": [main._new_chat(
            conversation_id=ACTIVE_POINTER_CONVERSATION_ID,
            session_id=ACTIVE_POINTER_SESSION_ID,
        )],
        "active_chat_id": ACTIVE_POINTER_CONVERSATION_ID,
    }
    snapshot = SimpleNamespace(
        owner=owner,
        conversation_id=ACTIVE_POINTER_CONVERSATION_ID,
        canonical_record={
            "conversation_id": ACTIVE_POINTER_CONVERSATION_ID,
            "session_id": ACTIVE_POINTER_SESSION_ID,
            "messages": [{"message_id": "message-1", "role": "user", "request_id": "request-1"}],
            "requests": [{"request_id": "request-1", "message_id": "message-1"}],
            "rounds": [],
            "_streamlit_state": {"title": "Incomplete", "messages": []},
        },
    )

    class Repository:
        def load(self, requested_owner, conversation_id):
            assert requested_owner is owner
            assert conversation_id == ACTIVE_POINTER_CONVERSATION_ID
            return snapshot

    monkeypatch.setattr(main, "st", SimpleNamespace(session_state=state))
    monkeypatch.setattr(main, "is_supabase_auth_active", lambda _st: True)
    monkeypatch.setattr(main, "_supabase_identity_and_repository", lambda: (owner, Repository()))

    assert main._restore_latest_saved_conversation_on_new_session() == "FAILED"
    assert state["_council_active_restore_blocked_conversation_id"] == ACTIVE_POINTER_CONVERSATION_ID




def test_repository_setup_failure_blocks_verified_active_pointer_until_retry(monkeypatch):
    state = {
        main.AUTH_SESSION_KEY: {"user_id": ACTIVE_POINTER_USER_ID},
        main.ACTIVE_CONVERSATION_KEY: _active_pointer(),
        "_council_initial_chat_restore_pending": True,
        "chats": [main._new_chat(
            conversation_id=ACTIVE_POINTER_CONVERSATION_ID,
            session_id=ACTIVE_POINTER_SESSION_ID,
        )],
        "active_chat_id": ACTIVE_POINTER_CONVERSATION_ID,
    }
    monkeypatch.setattr(main, "st", SimpleNamespace(session_state=state))
    monkeypatch.setattr(main, "is_supabase_auth_active", lambda _st: True)

    def unavailable_repository():
        raise main.ConversationRepositoryError("repository temporarily unavailable")

    monkeypatch.setattr(main, "_supabase_identity_and_repository", unavailable_repository)

    failure_diagnostics = {}
    assert main._restore_latest_saved_conversation_on_new_session(
        failure_diagnostics=failure_diagnostics,
    ) == "FAILED"
    assert failure_diagnostics == {"category": "REPOSITORY_FAILURE"}
    assert "_council_latest_restore_failure_category" not in state
    assert state["_council_active_restore_blocked_conversation_id"] == ACTIVE_POINTER_CONVERSATION_ID
    assert state["active_chat_id"] == ACTIVE_POINTER_CONVERSATION_ID
    assert state["chats"][0]["messages"] == []

