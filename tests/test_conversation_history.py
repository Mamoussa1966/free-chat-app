from conversation_history import (
    SAVED_HISTORY_LOAD_REVISION,
    saved_conversation_items,
    saved_history_is_current_for_owner,
)


def test_history_projection_keeps_all_saved_conversations_beyond_30_and_60():
    chats = [
        {
            "id": f"conversation-{index}",
            "title": f"Conversation {index}",
            "messages": [{"role": "user", "content": f"message {index}"}],
        }
        for index in range(73)
    ]
    chats.extend(
        [
            {"id": "blank-draft", "messages": []},
            {"id": "", "messages": [{"role": "user", "content": "orphan"}]},
            None,
            "invalid-row",
        ]
    )

    saved = saved_conversation_items(chats)

    assert len(saved) == 73
    assert saved[0]["id"] == "conversation-0"
    assert saved[-1]["id"] == "conversation-72"


def test_history_projection_handles_missing_or_malformed_session_state():
    assert saved_conversation_items(None) == []
    assert saved_conversation_items({}) == []
    assert saved_conversation_items(
        [
            {"id": "missing-messages"},
            {"id": "wrong-messages-type", "messages": "not-a-list"},
            {"id": "valid", "messages": [{"role": "user"}]},
        ]
    ) == [{"id": "valid", "messages": [{"role": "user"}]}]


def test_existing_sessions_rehydrate_once_for_new_unbounded_history_revision():
    # Old version only cached the subject and therefore skipped a complete
    # re-read after the new code was deployed into a surviving Streamlit session.
    assert saved_history_is_current_for_owner(
        "owner-123",
        SAVED_HISTORY_LOAD_REVISION,
        "owner-123",
    )
    assert not saved_history_is_current_for_owner(
        "owner-123",
        None,
        "owner-123",
    )
    assert not saved_history_is_current_for_owner(
        "owner-123",
        "older-history-loader",
        "owner-123",
    )
    assert not saved_history_is_current_for_owner(
        "other-owner",
        SAVED_HISTORY_LOAD_REVISION,
        "owner-123",
    )
    assert not saved_history_is_current_for_owner(
        "owner-123",
        SAVED_HISTORY_LOAD_REVISION,
        "",
    )
