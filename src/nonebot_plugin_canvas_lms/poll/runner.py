from datetime import UTC, datetime
from typing import Any

from nonebot import logger

from nonebot_plugin_canvas_lms.core.config import get_canvas_config
from nonebot_plugin_canvas_lms.core.errors import CanvasConfigError, CanvasError
from nonebot_plugin_canvas_lms.core.store import update_state
from nonebot_plugin_canvas_lms.core.subscribe import load_subscription
from nonebot_plugin_canvas_lms.poll.diff import Event, diff
from nonebot_plugin_canvas_lms.poll.fetch import fetch
from nonebot_plugin_canvas_lms.poll.notify import send_notify


async def run_poll() -> None:
    subscription = load_subscription()
    if subscription is None:
        logger.debug("Canvas poll skipped: no subscription")
        return
    config = get_canvas_config()
    try:
        current = await fetch(config)
    except (CanvasConfigError, CanvasError) as e:
        logger.warning(f"Canvas poll failed: {e}")
        err = str(e)
        await update_state(lambda s: s.update(last_error=err))
        return

    def init(s: dict[str, Any]) -> list[Event] | None:
        if not s["initialized"]:
            s.update(current.to_state())
            s["initialized"] = True
            s["last_poll_at"] = datetime.now(UTC).isoformat()
            s["last_error"] = None
            return None
        return diff(s, current)

    events = await update_state(init)
    if events is None:
        logger.info(f"Canvas poll initialized: {len(current.courses)} course(s)")
        return
    if not events:
        logger.debug("Canvas notify skipped: no changes")
        await update_state(lambda s: s.update(
            last_poll_at=datetime.now(UTC).isoformat(),
            last_error=None,
        ))
        return

    logger.info(f"Canvas notify: {len(events)} change(s)")
    logger.info(f"courses={current.courses}")
    try:
        await send_notify(subscription["openid"], events, config.timezone,current.courses)
    except Exception as e:
        logger.warning(f"Canvas notify failed: {e}")
        err = str(e)
        await update_state(lambda s: s.update(last_error=err))
        return

    def update(s: dict[str, Any]) -> None:
        s.update(current.to_state())
        s["last_poll_at"] = datetime.now(UTC).isoformat()
        s["last_error"] = None

    await update_state(update)