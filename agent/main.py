"""CLI entry point.

  python -m agent.main check      # verify tokens & account
  python -m agent.main plan       # Claude writes the next week of daily posts into content/queue.yaml
  python -m agent.main publish    # publish today's due post(s)
  python -m agent.main reply      # answer comments (and DMs if ENABLE_DMS=true)
  python -m agent.main tour       # queue "מחר אנחנו מגיעים ל..." posts (poster + Kupat link) from content/tour.yaml
  python -m agent.main sync       # update content/tour.yaml from the Kupat Tel Aviv site
  python -m agent.main refresh    # extend the Instagram token by 60 days
"""
from __future__ import annotations

import argparse
import datetime as dt
import logging
import os
import sys
from zoneinfo import ZoneInfo

import re
import requests

from .config import MEDIA_DIR, Config
from .instagram import Instagram, InstagramError
from .store import load_queue, load_state, save_queue, save_state

log = logging.getLogger("agent")
MEDIA_EXT = {".jpg", ".jpeg", ".mp4", ".mov"}


def now(cfg: Config) -> dt.datetime:
    return dt.datetime.now(ZoneInfo(cfg.timezone))


def ig_client(cfg: Config) -> Instagram:
    cfg.require("ig_user_id", "ig_access_token")
    return Instagram(cfg.ig_user_id, cfg.ig_access_token, cfg.graph_version, cfg.dry_run,
                     host=cfg.graph_host, page_id=cfg.fb_page_id)


def brain(cfg: Config):
    from .brain import Brain
    cfg.require("anthropic_api_key")
    return Brain(cfg.anthropic_api_key, cfg.model)


# ---------------------------------------------------------------- check
def cmd_check(cfg: Config, _args) -> None:
    print(ig_client(cfg).me())
    print("DRY_RUN =", cfg.dry_run, "| ENABLE_DMS =", cfg.enable_dms)


# ---------------------------------------------------------------- plan
def cmd_plan(cfg: Config, args) -> None:
    queue = load_queue()
    today = now(cfg).date()
    # Every day gets its own general post (evening) – in addition to the morning
    # "מחר אנחנו מגיעים" tour post. Only days that already have a general post are skipped.
    planned_dates = {str(p["date"]) for p in queue if not p.get("tour_key") and not p.get("reel_key")}
    from .tour import load_tour, summary
    tour = load_tour()

    from . import imagegen
    ai = imagegen.enabled()
    media = sorted(f for f in MEDIA_DIR.glob("*") if f.suffix.lower() in MEDIA_EXT | {".png", ".webp"})
    if not media and not ai:
        raise SystemExit("אין קבצים בתיקיית media/ ואין OPENAI_API_KEY – העלו תמונות או הוסיפו מפתח ליצירת תמונות ב-AI.")
    used = {m for p in queue for m in p.get("media", [])}
    # Prefer media that hasn't been posted yet; reuse old media only if needed.
    fresh = [f for f in media if f.name not in used]
    pool = ([] if ai else (fresh + [f for f in media if f.name in used]))[:12]

    recent = [p["caption"] for p in reversed(queue) if p.get("status") == "published" and p.get("caption")]
    upcoming = sorted(d for d in planned_dates if d >= today.isoformat())
    posts = brain(cfg).plan_posts(pool, today.isoformat(), args.days, recent,
                                  os.getenv("WEEKLY_BRIEF", ""), ai_images=ai, skip_dates=upcoming,
                                  tour=summary(tour, today))
    auto = os.getenv("AUTO_APPROVE", "true").lower() == "true"
    added = 0
    for p in posts:
        date = str(p.get("date", ""))
        if not date or date in planned_dates or date < today.isoformat():
            continue
        files = list(p.get("media") or [])
        is_ai = False
        if not files and p.get("image_prompt") and ai:
            out = MEDIA_DIR / "ai" / f"{date}-{abs(hash(p['image_prompt'])) % 10**8:08d}.jpg"
            try:
                imagegen.generate(p["image_prompt"], out)
            except Exception as e:
                log.warning("AI image failed for %s: %s", date, e)
                continue
            try:
                from .overlay import brand
                brand(out)
            except Exception as e:
                log.warning("branding overlay failed: %s", e)
            files, is_ai = [str(out.relative_to(MEDIA_DIR))], True
        if not files or not all((MEDIA_DIR / m).exists() for m in files):
            log.warning("skip post with missing media: %s", files)
            continue
        item = {
            "date": date, "time": os.getenv("GENERAL_POST_TIME", "19:00"),
            "media": files, "caption": p["caption"], "idea": p.get("idea", ""),
            "approved": auto, "status": "scheduled",
        }
        if is_ai:
            item.update(ai_generated=True, image_prompt=p["image_prompt"])
        queue.append(item)
        planned_dates.add(date)
        added += 1
        print(f"נוסף פוסט: {date} {'(תמונת AI) ' if is_ai else ''}{files[0]}")
    queue.sort(key=lambda p: (str(p["date"]), str(p.get("time", ""))))
    save_queue(queue)
    print(f"נוספו {added} פוסטים לתור (approved={auto}).")


# ---------------------------------------------------------------- publish
def cmd_publish(cfg: Config, _args) -> None:
    ig = ig_client(cfg)
    queue = load_queue()
    t = now(cfg)
    stamp = t.strftime("%Y-%m-%d %H:%M")
    done = 0
    published: list[str] = []
    for p in queue:
        if p.get("status") == "published" or p.get("ig_id") or not p.get("approved"):
            continue
        if f"{p['date']} {p.get('time', '00:00')}" > stamp:
            continue
        for m in p["media"]:
            if not m.lower().endswith(tuple(MEDIA_EXT)):
                raise SystemExit(f"{m}: אינסטגרם מקבל רק JPG לתמונות ו-MP4 לסרטונים")
        urls = [f"{cfg.media_base_url}/{m}" for m in p["media"]]
        if p.get("story_only"):
            # Story only (no feed post, no stickers – all info is burned into the media)
            if cfg.dry_run:
                print(f"[DRY_RUN] סטורי בלבד: {p['date']} {p['media']}")
                continue
            try:
                p["story_id"] = ig.publish_story(urls[0], ai_generated=bool(p.get("ai_generated")))
            except InstagramError as e:
                log.error("story-only failed for %s: %s", p["date"], e)
                p["last_error"] = str(e)[:300]
                continue
            p.update(status="published", published_at=t.isoformat(timespec="minutes"))
            p.pop("last_error", None)
            save_queue(queue)
            done += 1
            published.append(f"📱 **פורסם סטורי** – {p.get('idea') or p['media'][0]}")
            print(f"סטורי פורסם: {p['date']} -> {p['story_id']}")
            continue
        try:
            cover = f"{cfg.media_base_url}/{p['cover']}" if p.get("cover") else None
            ig_id = ig.publish(urls, p["caption"], ai_generated=bool(p.get("ai_generated")), cover_url=cover,
                               user_tags=p.get("user_tags"))
        except InstagramError as e:
            log.error("publish failed for %s: %s", p["date"], e)
            p["last_error"] = str(e)[:300]
            continue
        if cfg.dry_run:
            print(f"[DRY_RUN] היה מתפרסם: {p['date']} {p['media']}")
            continue
        p.update(status="published", ig_id=ig_id, published_at=t.isoformat(timespec="minutes"))
        save_queue(queue)  # persist immediately so a later failure can never cause a re-publish
        p.pop("last_error", None)
        # Same image as an Instagram Story
        if os.getenv("ALSO_STORY", "true").lower() == "true" and p.get("story", True):
            try:
                p["story_id"] = ig.publish_story(urls[0])
            except InstagramError as e:
                log.warning("story failed for %s: %s", p["date"], e)
        # Same post on the Facebook Page
        if os.getenv("CROSSPOST_FACEBOOK", "true").lower() == "true" and cfg.fb_page_id:
            try:
                p["fb_id"] = ig.publish_facebook(urls, p["caption"])
            except InstagramError as e:
                log.warning("facebook cross-post failed for %s: %s", p["date"], e)
        done += 1
        where = ["פיד אינסטגרם"] + (["סטורי"] if p.get("story_id") else []) + (["פייסבוק"] if p.get("fb_id") else [])
        published.append(f"📸 **פורסם** ({' + '.join(where)}) – {p.get('idea') or p['media'][0]}\n\n> " +
                         p["caption"][:600].replace("\n", "\n> "))
        print(f"פורסם: {p['date']} -> {ig_id}")
    save_queue(queue)
    notify(cfg, published)
    if done == 0:
        print("אין פוסט שמגיע לפרסום כרגע.")


# ---------------------------------------------------------------- reply
def open_issue(cfg: Config, title: str, body: str) -> None:
    if not cfg.github_token:
        log.warning("ESCALATION (no GITHUB_TOKEN): %s\n%s", title, body)
        return
    r = requests.post(
        f"https://api.github.com/repos/{cfg.github_repo}/issues",
        headers={"Authorization": f"Bearer {cfg.github_token}", "Accept": "application/vnd.github+json"},
        json={"title": defang(title), "body": defang(body)}, timeout=30)
    if r.status_code >= 300:
        log.warning("could not open issue: %s %s", r.status_code, r.text[:200])


ACTIVITY_TITLE = "📣 יומן פעילות הסוכן"


_MENTION = re.compile(r"(?<!`)@([A-Za-z0-9_.\-]+)")


def defang(text: str) -> str:
    """Instagram/Facebook usernames must never ping GitHub users: wrap every @handle in backticks."""
    return _MENTION.sub(lambda m: f"`@{m.group(1)}`", text or "")


def notify(cfg: Config, lines: list[str]) -> None:
    """Post one comment per run on the activity-log issue (GitHub emails/pushes it to the owner)."""
    if not lines or cfg.dry_run:
        return
    if not cfg.github_token:
        log.info("ACTIVITY:\n%s", "\n".join(lines))
        return
    h = {"Authorization": f"Bearer {cfg.github_token}", "Accept": "application/vnd.github+json"}
    api = f"https://api.github.com/repos/{cfg.github_repo}"
    try:
        issues = requests.get(f"{api}/issues", headers=h, timeout=30,
                              params={"state": "open", "per_page": 100}).json()
        num = next((i["number"] for i in issues if i.get("title") == ACTIVITY_TITLE), None)
        if num is None:
            num = requests.post(f"{api}/issues", headers=h, timeout=30, json={
                "title": ACTIVITY_TITLE,
                "body": "כאן הסוכן מדווח על כל פרסום ועל כל תשובה ללקוחות. כל עדכון מגיע אליך במייל ובאפליקציית GitHub."
            }).json()["number"]
        owner = cfg.github_repo.split("/")[0]
        body = f"@{owner}\n\n" + defang("\n".join(lines))
        requests.post(f"{api}/issues/{num}/comments", headers=h, timeout=30, json={"body": body[:65000]})
    except Exception as e:  # notifications must never break the agent
        log.warning("notify failed: %s", e)


def cmd_reply(cfg: Config, _args) -> None:
    ig = ig_client(cfg)
    me = ig.me()
    my_name = me.get("username", "")
    handled: list[str] = load_state("handled", [])
    seen = set(handled)
    b = brain(cfg)
    stats = {"reply": 0, "escalate": 0, "hide": 0, "ignore": 0}
    activity: list[str] = []
    icons = {"reply": "💬", "escalate": "⚠️", "hide": "🙈"}

    # ---- sales desk (Israel 7.12): every commenter gets ONE private message with the ticket link ----
    sales_on = os.getenv("SALES_DM", "true").lower() == "true"
    sales_sent: dict = load_state("sales_dm", {})  # user-key -> ISO time of last sales DM
    sales_count = {"sent": 0, "failed": 0}

    def sales_text() -> str:
        lines = []
        try:
            from .tour import load_tour, stops_for
            tour, today = load_tour(), now(cfg).date()
            for i in range(0, 4):
                for st in stops_for(today + dt.timedelta(days=i), tour):
                    when = "היום" if i == 0 else "מחר" if i == 1 else f"{(today + dt.timedelta(days=i)).strftime('%-d.%-m')}"
                    lines.append(f"• {when} – {st['city']}" + (f" ({' | '.join(st['times'])})" if st['times'] else ""))
        except Exception as e:  # tour file problems must never block the message
            log.warning("sales_text tour: %s", e)
        shows = ("\n\nהמופעים הקרובים:\n" + "\n".join(lines[:5])) if lines else ""
        tlv = ""
        if now(cfg).date() <= dt.date(2026, 12, 12):  # Israel 11.12: last show TLV 12.12 10:00 + benefits page
            tlv = ("\n\n🎟️ כרטיסים אחרונים לשבת 12.12 ב-10:00, תל אביב:\n"
                   "https://tickets.kupat.co.il/booking/features/3013?display=list&prsntId=56593\n"
                   "💡 לפני שמזמינים – בדקו אם יש לכם הטבה דרך האשראי או מועדון העובדים:\n"
                   "https://www.circusbravo.co.il/hatavot")
        return ("היי! תודה שהגבתם לקרקס החלומות 🎪✨\n"
                "רצינו לשלוח לכם ישר את הקישור לכל המועדים והכרטיסים:\n"
                "https://www.kupat.co.il/bravo_circus" + tlv + shows +
                "\n\nיש שאלה? פשוט עונים כאן ונשמח לעזור 💛\n(הודעה אוטומטית מצוות הקרקס)")

    def sales_dm(user_key: str, user: str, platform: str, send) -> None:
        if not sales_on or not user_key:
            return
        last = sales_sent.get(user_key)
        if last and dt.datetime.fromisoformat(last) > dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=5):
            return  # max one sales message per person every 5 days
        try:
            send(sales_text())
            sales_count["sent"] += 1
            activity.append(f"💌 **מכירות** – נשלחה הודעה פרטית עם קישור לכרטיסים ל-{user} ({platform})")
            log.info("sales DM -> %s (%s)", user, platform)
        except InstagramError as e:
            sales_count["failed"] += 1
            log.warning("sales DM failed for %s: %s", user, e)
        if not cfg.dry_run:
            sales_sent[user_key] = dt.datetime.now(dt.timezone.utc).isoformat()

    def act(key: str, kind: str, text: str, user: str, do_reply, do_hide=None, sales=None, **ctx):
        d = b.decide_reply(kind, text, user, **ctx)
        action = d.get("action", "escalate")
        if sales and action in {"reply", "ignore"}:  # interested people – not complaints/spam
            sales()
        stats[action] = stats.get(action, 0) + 1
        reply = (d.get("reply") or "").strip()
        log.info("%s @%s: %r -> %s %r", kind, user, text[:80], action, reply[:80])
        if action in {"reply", "escalate"} and reply:
            do_reply(reply)
        if action == "hide" and do_hide:
            do_hide()
        if action in icons:
            what = {"reply": "ענה", "escalate": "הועבר לטיפולך (ונענה בנימוס)", "hide": "הוסתר (ספאם)"}[action]
            activity.append(f"{icons[action]} **{kind}** מ-@{user}: \"{text[:200]}\"\n   ↳ {what}" +
                            (f": {reply}" if reply and action != "hide" else "") +
                            (f" ([לפוסט]({ctx['link']}))" if ctx.get("link") else ""))
        if action == "escalate":
            open_issue(cfg, f"[אינסטגרם] פנייה שדורשת טיפול – @{user}",
                       f"**סוג:** {kind}\n**משתמש:** @{user}\n**הודעה:**\n> {text}\n\n"
                       f"**סיבה:** {d.get('reason', '')}\n**נענה אוטומטית:** {reply or '—'}\n"
                       f"{ctx.get('link', '')}")
        if not cfg.dry_run:
            seen.add(key)
            handled.append(key)

    # comments on recent posts
    for media in ig.recent_media(limit=10):
        for c in ig.comments(media["id"]):
            key = f"c:{c['id']}"
            if key in seen or c.get("username") == my_name:
                continue
            if any(r.get("username") == my_name for r in c.get("replies", {}).get("data", [])):
                continue  # already answered manually
            act(key, "תגובה לפוסט", c.get("text", ""), c.get("username", "?"),
                lambda txt, cid=c["id"], u=c.get("username", ""): ig.reply_comment(cid, f"@{u} {txt}"),
                lambda cid=c["id"]: ig.hide_comment(cid),
                sales=lambda cid=c["id"], u=c.get("username", ""): sales_dm(
                    f"ig:{u}", f"@{u}", "אינסטגרם", lambda t: ig.private_reply(cid, t)),
                post_caption=media.get("caption", ""), link=media.get("permalink", ""))

    # comments on the Facebook Page
    if cfg.fb_page_id and os.getenv("REPLY_FACEBOOK", "true").lower() == "true":
        try:
            fb_posts = ig.fb_recent_posts()
        except InstagramError as e:
            log.warning("facebook comments skipped: %s", e)
            fb_posts = []
        for post in fb_posts:
            for c in post.get("comments", {}).get("data", []):
                key = f"fb:{c['id']}"
                author = c.get("from", {}) or {}
                if key in seen or author.get("id") == cfg.fb_page_id:
                    continue
                if any((r.get("from") or {}).get("id") == cfg.fb_page_id
                       for r in c.get("comments", {}).get("data", [])):
                    continue  # already answered by the page
                act(key, "תגובה לפוסט בפייסבוק", c.get("message", ""), author.get("name", "?"),
                    lambda txt, cid=c["id"]: ig.fb_reply_comment(cid, txt),
                    lambda cid=c["id"]: ig.fb_hide_comment(cid),
                    sales=lambda cid=c["id"], a=author: sales_dm(
                        f"fb:{a.get('id', '')}", a.get("name", "?"), "פייסבוק", lambda t: ig.private_reply(cid, t)),
                    post_caption=post.get("message", ""), link=post.get("permalink_url", ""))

    # TikTok comments – public reply only (TikTok has no private message to commenters)
    from .tiktok_comments import TikTokComments, TikTokCommentsError, already_answered, is_ours
    tt = TikTokComments.from_env(cfg.dry_run)
    if tt:
        try:
            for v in tt.recent_videos():
                vid = v.get("item_id")
                cs = tt.comments(vid)
                for c in cs:
                    cid = c.get("comment_id")
                    key = f"tt:{cid}"
                    if not cid or key in seen or is_ours(c) or c.get("parent_comment_id") or already_answered(c, cs):
                        continue
                    act(key, "תגובה בטיקטוק", c.get("text", ""), c.get("username") or c.get("display_name") or "?",
                        lambda txt, vid=vid, cid=cid: tt.reply(vid, cid, txt),
                        post_caption=(v.get("caption") or "") +
                        "\n[טיקטוק: אין הודעה פרטית – אם מתעניינים בכרטיסים כתבו שהקישור בביו]",
                        link=v.get("share_url", ""))
        except TikTokCommentsError as e:
            log.warning("tiktok comments skipped: %s", e)
            activity.append(f"⚠️ תגובות טיקטוק לא נבדקו: {e}")

    # direct messages (only inside Instagram's 24h reply window)
    if cfg.enable_dms:
        cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=23)
        try:
            convs = ig.conversations()
        except InstagramError as e:
            log.warning("DMs skipped: %s", e)
            convs = []
        for conv in convs:
            msgs = conv.get("messages", {}).get("data", [])
            if not msgs:
                continue
            last = msgs[0]  # newest first
            sender = last.get("from", {})
            if sender.get("username") == my_name or f"m:{last['id']}" in seen:
                continue
            created = dt.datetime.fromisoformat(last["created_time"].replace("+0000", "+00:00"))
            if created < cutoff:
                continue
            thread = [f"{m.get('from', {}).get('username')}: {m.get('message', '')}" for m in reversed(msgs)]
            try:
                act(f"m:{last['id']}", "הודעה פרטית", last.get("message", ""), sender.get("username", "?"),
                    lambda txt, rid=sender.get("id"): ig.send_dm(rid, txt), thread=thread)
            except InstagramError as e:
                log.warning("DM reply failed: %s", e)
                # don't retry the same message every run; surface it to Israel instead
                if not cfg.dry_run:
                    seen.add(f"m:{last['id']}")
                    handled.append(f"m:{last['id']}")
                activity.append(f"⚠️ **הודעה פרטית** מ-@{sender.get('username', '?')} – לא נשלחה תשובה אוטומטית "
                                f"(מחוץ לחלון 24 השעות של אינסטגרם או הודעה בלי טקסט). כדאי לענות ידנית באפליקציה.")

    save_state("handled", handled[-5000:])
    save_state("sales_dm", sales_sent)
    print("מכירות:", sales_count)
    if activity:
        notify(cfg, ["### תגובות שטופלו", *activity])
    print("סיכום:", stats, "(DRY_RUN)" if cfg.dry_run else "")


# ---------------------------------------------------------------- tour
def cmd_tour(cfg: Config, args) -> None:
    from . import imagegen
    from . import tour as T
    schedule = T.load_tour()
    queue = load_queue()
    have = {p.get("tour_key") for p in queue if p.get("tour_key")}
    have_dates = {str(k).split("|")[0] for k in have}  # one "tomorrow" post per show date, even if the city spelling changes
    today = now(cfg).date()
    post_time = os.getenv("TOUR_POST_TIME") or schedule.get("post_time") or "10:00"
    base_name = schedule.get("poster_base") or ""
    base = MEDIA_DIR / base_name if base_name else None
    b = None
    added = 0
    # A post goes up the day BEFORE each show day ("מחר ...").
    for offset in range(1, args.days + 1):
        show_day = today + dt.timedelta(days=offset)
        for stop in T.stops_for(show_day, schedule):
            key = f"{stop['date']}|{stop['city']}"
            if key in have or key.split("|")[0] in have_dates:
                continue
            if stop.get("poster"):
                media = [stop["poster"]]
                if not (MEDIA_DIR / stop["poster"]).exists():
                    log.warning("poster %s not found in media/ – generating one", stop["poster"])
                    media = []
            else:
                media = []
            ai_bg = False
            own = [m for m in schedule.get("default_posters") or [] if (MEDIA_DIR / m).exists()]
            if not media and own:  # rotate through the brand's own posters – no new images
                media = [own[dt.date.fromisoformat(stop["date"]).toordinal() % len(own)]]
            if not media:
                out = T.POSTER_DIR / f"{T.slug(stop)}.jpg"
                bg = base
                if not (base and base.exists()) and imagegen.enabled():
                    try:
                        bg = imagegen.generate(T.ai_background_prompt(stop),
                                               T.POSTER_DIR / f"{T.slug(stop)}-bg.jpg")
                        ai_bg = True
                    except Exception as e:
                        log.warning("AI background failed (%s) – using drawn background", e)
                        bg = base
                T.make_poster(stop, out, bg)
                media = [str(out.relative_to(MEDIA_DIR))]
            caption = ""
            if cfg.anthropic_api_key:
                try:
                    b = b or brain(cfg)
                    caption = b.tour_caption(stop)
                except Exception as e:  # never skip the post because of the model
                    log.warning("tour caption via Claude failed (%s) – using template", e)
            caption = caption or T.fallback_caption(stop)
            queue.append({
                "date": (show_day - dt.timedelta(days=1)).isoformat(), "time": post_time,
                "media": media, "caption": caption, "idea": f"מחר מגיעים ל{stop['city']}",
                "approved": os.getenv("AUTO_APPROVE", "true").lower() == "true",
                "status": "scheduled", "tour_key": key,
                **({"ai_generated": True} if ai_bg else {}),
            })
            have.add(key)
            added += 1
            print(f"נוסף פוסט סיבוב: {key} -> {media[0]}")
    queue.sort(key=lambda p: (str(p["date"]), str(p.get("time", ""))))
    save_queue(queue)
    print(f"נוספו {added} פוסטים של 'מחר אנחנו מגיעים'.")


# ---------------------------------------------------------------- sync (Kupat)
def cmd_sync(cfg: Config, _args) -> None:
    from . import kupat
    n = kupat.sync(brain(cfg))
    print(f"לוח ההופעות עודכן מקופת תל אביב: {n} מועדים.")


# ---------------------------------------------------------------- refresh
def cmd_refresh(cfg: Config, _args) -> None:
    data = ig_client(cfg).refresh_token()
    if data.get("never_expires"):
        print("הטוקן הוא טוקן מערכת (System User) – הוא לא פג, אין צורך לחדש.")
        return
    days = int(data.get("expires_in", 0)) // 86400
    out = os.getenv("GITHUB_OUTPUT")
    if out:
        print(f"::add-mask::{data['access_token']}")
        with open(out, "a") as f:
            f.write(f"token={data['access_token']}\n")
    print(f"הטוקן חודש, בתוקף לעוד {days} ימים.")


from . import tiktok  # noqa: E402


def main(argv=None) -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    ap = argparse.ArgumentParser(prog="agent")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    p = sub.add_parser("plan")
    p.add_argument("--days", type=int, default=7)
    sub.add_parser("publish")
    sub.add_parser("reply")
    t = sub.add_parser("tour")
    t.add_argument("--days", type=int, default=2, help="כמה ימים קדימה לבדוק בלוח")
    sub.add_parser("sync")
    sub.add_parser("refresh")
    sub.add_parser("tiktok")
    sub.add_parser("tiktok-check")
    sub.add_parser("tiktok-cleanup")
    args = ap.parse_args(argv)
    cfg = Config.load()
    {"check": cmd_check, "plan": cmd_plan, "publish": cmd_publish,
     "reply": cmd_reply, "tour": cmd_tour, "sync": cmd_sync, "refresh": cmd_refresh,
     "tiktok": lambda c, a: tiktok.sync(c, notify), "tiktok-check": lambda c, a: tiktok.check(c),
     "tiktok-cleanup": lambda c, a: tiktok.cleanup(c, notify)}[args.cmd](cfg, args)


if __name__ == "__main__":
    sys.exit(main())
