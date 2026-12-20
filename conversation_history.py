"""Pure helpers for selecting saved conversations for the History UI."""

from __future__ import annotations

from typing import Any


SAVED_HISTORY_LOAD_REVISION = "unbounded-owner-history-v1"


def saved_history_is_current_for_owner(
    loaded_subject: Any,
    loaded_revision: Any,
    owner_subject: Any,
) -> bool:
    """Return True only after this owner has the complete-history loader revision.

    Existing Streamlit sessions can retain the old owner-loaded marker across a
    script rerun. The explicit revision forces those sessions to hydrate all
    pages once after deployment without requiring logout or manual reload.
    """
    owner = str(owner_subject or "").strip()
    return bool(owner) and (
        str(loaded_subject or "").strip() == owner
        and str(loaded_revision or "").strip() == SAVED_HISTORY_LOAD_REVISION
    )


def saved_conversation_items(chats: Any) -> list[dict]:
    """Return every valid saved conversation; drafts are not part of History.

    Deliberately no page or count limit belongs in this presentation helper.
    The authenticated repository is responsible for retrieving all pages.
    """
    if not isinstance(chats, list):
        return []
    return [
        item
        for item in chats
        if (
            isinstance(item, dict)
            and bool(str(item.get("id") or "").strip())
            and isinstance(item.get("messages"), list)
            and bool(item.get("messages"))
        )
    ]
