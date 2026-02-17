import time
import uasyncio as asyncio

import secrets
from core.http_client import get_json_with_timeout


def _clip_message(text, n=14):
    if text is None:
        return ""
    txt = str(text).strip()
    if len(txt) <= n:
        return txt
    return txt[: max(0, n - 3)] + "..."


def _parse_iso_epoch(raw):
    if not raw:
        return None
    # Accept "YYYY-MM-DDTHH:MM:SS[.sss][+tz]"
    t = str(raw).replace(" ", "T")
    core = t[:19]
    try:
        y = int(core[0:4])
        m = int(core[5:7])
        d = int(core[8:10])
        hh = int(core[11:13])
        mm = int(core[14:16])
        ss = int(core[17:19])
        return int(time.mktime((y, m, d, hh, mm, ss, 0, 0)))
    except Exception:
        return None


def _humanize(raw_ts):
    if not raw_ts:
        return "Updated unknown"
    epoch = _parse_iso_epoch(raw_ts)
    if epoch is None:
        return "Updated {}".format(raw_ts)

    delta = int(time.time() - epoch)
    if delta < 0:
        delta = 0

    if delta < 60:
        human = "just now"
    elif delta < 3600:
        human = "{}m ago".format(delta // 60)
    elif delta < 86400:
        human = "{}h ago".format(delta // 3600)
    elif delta < 604800:
        human = "{}d ago".format(delta // 86400)
    else:
        human = "{}".format(raw_ts[:16].replace("T", " "))
    return "Updated {}".format(human)


def _build_url(path):
    base = (getattr(secrets, "MESSAGE_API_BASE_URL", "") or "").rstrip("/")
    prefix = getattr(secrets, "MESSAGE_API_PREFIX", "/api/v1") or "/api/v1"
    if not prefix.startswith("/"):
        prefix = "/" + prefix
    return "{}{}{}".format(base, prefix, path)


async def sync_messages(ui_context):
    now = time.time()
    if ui_context.get("message_sync_busy", False):
        await asyncio.sleep_ms(0)
        return

    next_try = ui_context.get("message_sync_next_try", 0)
    if next_try and now < next_try:
        await asyncio.sleep_ms(0)
        return

    token = getattr(secrets, "MESSAGE_API_TOKEN", "")
    base = getattr(secrets, "MESSAGE_API_BASE_URL", "")
    if not base or not token:
        ui_context.set("message_status", "Msg API cfg missing")
        await asyncio.sleep_ms(0)
        return

    headers = {"X-API-Token": token}
    ui_context.set("message_sync_busy", True)
    try:
        curr = get_json_with_timeout(
            _build_url("/message"),
            headers=headers,
            timeout_ms=1800,
        )
        await asyncio.sleep_ms(0)

        msg = curr.get("message", "")
        ts = curr.get("updated_at", "")
        live_text = str(msg) if msg is not None else ""
        live_ts = "{} ({})".format(_humanize(ts), ts)

        ui_context.set("message_live_text", live_text)
        ui_context.set("message_live_timestamp_text", live_ts)
        ui_context.set("message_text_short", _clip_message(msg, 14))
        if not ui_context.get("message_history_override", False):
            ui_context.set("message_text", live_text)
            ui_context.set("message_timestamp_text", live_ts)
            ui_context.set("message_status", "OK")

        # Keep history fetch lighter to reduce IO and perceived UI stalls.
        cycles = ui_context.get("message_sync_cycles", 0) + 1
        ui_context.set("message_sync_cycles", cycles)
        should_refresh_history = (cycles % 3 == 0) or not ui_context.get("history_items")

        if should_refresh_history:
            hist = get_json_with_timeout(
                _build_url("/history?limit=20"),
                headers=headers,
                timeout_ms=1800,
            )
            await asyncio.sleep_ms(0)

            items = []
            for row in hist.get("items", []):
                rmsg = row.get("message", "")
                rts = row.get("updated_at", "")
                items.append(
                    {
                        "id": row.get("id", 0),
                        "message": rmsg,
                        "timestamp": rts,
                        "human": _humanize(rts).replace("Updated ", ""),
                    }
                )

            ui_context.set("history_items", items)
            idx = ui_context.get("history_index", 0)
            if idx >= len(items):
                ui_context.set("history_index", 0)

        ui_context.set("message_sync_failures", 0)
        ui_context.set("message_sync_next_try", 0)

    except Exception as e:
        fails = int(ui_context.get("message_sync_failures", 0)) + 1
        # Exponential backoff: 2s, 4s, 8s ... up to 90s.
        backoff = min(90, 2 ** min(fails, 6))
        ui_context.set("message_sync_failures", fails)
        ui_context.set("message_sync_next_try", now + backoff)
        ui_context.set("message_status", "Retry in {}s".format(backoff))
        print("[MSG] Sync failed:", e)
    finally:
        ui_context.set("message_sync_busy", False)

    await asyncio.sleep_ms(0)
