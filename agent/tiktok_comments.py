"""TikTok comment replies via TikTok API for Business (Accounts API) – Israel 7.12.

TikTok does not allow a private message to a commenter, so the sales desk answers publicly
("הקישור לכרטיסים בביו"). Needs a TikTok for Business developer app with the Accounts API
(scopes: comment.list, comment.list.manage, video.list) and an access token for @circusbravo:
  TIKTOK_BUSINESS_TOKEN – access token   TIKTOK_BUSINESS_ID – the account's business_id (open_id)
Without them the module does nothing.
"""
from __future__ import annotations

import json
import logging
import os

import requests

log = logging.getLogger("agent.tiktok_comments")
BASE = "https://business-api.tiktok.com/open_api/v1.3"


class TikTokCommentsError(RuntimeError):
    pass


class TikTokComments:
    def __init__(self, token: str, business_id: str, dry_run: bool = True):
        self.token, self.business_id, self.dry_run = token, business_id, dry_run

    @classmethod
    def from_env(cls, dry_run: bool) -> "TikTokComments | None":
        tok, bid = os.getenv("TIKTOK_BUSINESS_TOKEN", ""), os.getenv("TIKTOK_BUSINESS_ID", "")
        return cls(tok, bid, dry_run) if tok and bid else None

    def _get(self, path: str, **params) -> dict:
        params = {k: (json.dumps(v) if isinstance(v, (list, dict)) else v) for k, v in params.items()}
        r = requests.get(f"{BASE}{path}", headers={"Access-Token": self.token}, timeout=30,
                         params={"business_id": self.business_id, **params})
        data = r.json()
        if data.get("code") not in (0, None):
            raise TikTokCommentsError(f"{path}: {data.get('code')} {data.get('message')}")
        return data.get("data") or {}

    def recent_videos(self, limit: int = 10) -> list[dict]:
        d = self._get("/business/video/list/", fields=["item_id", "caption", "create_time", "share_url"],
                      max_count=limit)
        return d.get("videos") or []

    def comments(self, video_id: str) -> list[dict]:
        d = self._get("/business/comment/list/", video_id=video_id, include_replies=True,
                      sort_field="create_time", sort_order="desc", max_count=30)
        return d.get("comments") or []

    def reply(self, video_id: str, comment_id: str, text: str) -> dict:
        if self.dry_run:
            log.info("[DRY_RUN] TikTok reply to %s: %s", comment_id, text)
            return {"comment_id": "dry-run"}
        r = requests.post(f"{BASE}/business/comment/reply/create/", timeout=30,
                          headers={"Access-Token": self.token, "Content-Type": "application/json"},
                          json={"business_id": self.business_id, "video_id": video_id,
                                "comment_id": comment_id, "text": text[:150]})
        data = r.json()
        if data.get("code") not in (0, None):
            raise TikTokCommentsError(f"reply: {data.get('code')} {data.get('message')}")
        return data.get("data") or {}


def is_ours(c: dict) -> bool:
    return bool(c.get("owner") or c.get("is_owner") or c.get("comment_type") == "owner")


def already_answered(c: dict, all_comments: list[dict]) -> bool:
    cid = c.get("comment_id")
    return any(x.get("parent_comment_id") == cid and is_ours(x) for x in all_comments)
