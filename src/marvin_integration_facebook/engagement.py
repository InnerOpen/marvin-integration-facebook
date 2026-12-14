"""Pure helpers for Marvin's shared social-engagement shape: normalised comment items and the poll cursor.

No HTTP here. The provider does the Graph calls and hands rows in. The cursor and paging are the SDK's (re-exported
here), so the shared auto-reply engine treats every network that pages by time the same.
"""

from __future__ import annotations

from datetime import UTC, datetime

from marvin_integration_sdk.social import decode_cursor, encode_cursor, page_after

__all__ = [
    "DEFAULT_LIMIT",
    "KINDS",
    "KIND_COMMENT",
    "KIND_MENTION",
    "KIND_REPLY",
    "NETWORK",
    "decode_cursor",
    "encode_cursor",
    "page_after",
    "to_item",
]

NETWORK = "facebook"
KIND_COMMENT, KIND_REPLY, KIND_MENTION = "comment", "reply", "mention"
KINDS = (KIND_COMMENT, KIND_REPLY, KIND_MENTION)
DEFAULT_LIMIT = 50


def _iso(ts: datetime) -> str:
    return ts.astimezone(UTC).isoformat()


def to_item(row: dict) -> dict | None:
    """One comment row (see ``FacebookProvider._comment_row``) as a ``social.comments`` item; None when it has no usable
    timestamp, since the cursor and the oldest→newest order both hang on it."""
    ts = row.get("timestamp")
    if ts is None:
        return None
    name = row.get("name") or ""
    return {
        "id": row["comment_id"],
        "kind": KIND_REPLY if row.get("parent_id") else KIND_COMMENT,
        "post_id": row["post_id"],
        "post_url": row.get("post_url"),
        # The Pages API gives no username, so the commenter's name stands in for the handle. `id` and `name` may be empty
        # when Facebook withholds them (no pages_read_user_content, or a commenter who restricts it).
        "author": {"id": row.get("author_id") or "", "handle": name, "name": name},
        "text": row.get("text") or "",
        "created_at": _iso(ts),
        "url": row.get("url"),
        "network": NETWORK,
    }
