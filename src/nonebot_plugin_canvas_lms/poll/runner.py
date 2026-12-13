import asyncio
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from nonebot import logger

from nonebot_plugin_canvas_lms.core.config import get_canvas_config
from nonebot_plugin_canvas_lms.core.errors import CanvasConfigError, CanvasError
from nonebot_plugin_canvas_lms.core.store import CourseRecord, update_state
from nonebot_plugin_canvas_lms.core.subscribe import load_subscription
from nonebot_plugin_canvas_lms.poll.diff import Event, diff
from nonebot_plugin_canvas_lms.poll.fetch import fetch
from nonebot_plugin_canvas_lms.poll.notify import send_notify, send_reminders
from nonebot_plugin_canvas_lms.poll.reminder import collect_reminders

_poll_lock = asyncio.Lock()


class PollStatus(StrEnum):
    SKIPPED = "skipped"
    BUSY = "busy"
    INITIALIZED = "initialized"
    UNCHANGED = "unchanged"
    NOTIFIED = "notified"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class PollResult:
    status: PollStatus
    events: list[Event] | None = None
    courses: dict[str, CourseRecord] | None = None
    error: str | None = None


async def run_poll(manual: bool = False) -> PollResult:
    if manual and _poll_lock.locked():
        logger.debug("Canvas manual poll refresh skipped: already running")
        return PollResult(status=PollStatus.BUSY)
    async with _poll_lock:
        return await _poll()


async def _poll() -> PollResult:
    subscription = load_subscription()
    if subscription is None:
        logger.debug("Canvas poll skipped: no subscription")
        return PollResult(status=PollStatus.SKIPPED)
    config = get_canvas_config()
    try:
        current = await fetch(config)
    except (CanvasConfigError, CanvasError) as e:
        logger.warning(f"Canvas poll failed: {e}")
        err = str(e)
        await update_state(lambda s: s.update(last_error=err))
        return PollResult(
            status=PollStatus.FAILED,
            error=err,
        )

    def init(s: dict[str, Any]) -> list[Event] | None:
        if not s["initialized"]:
            s.update(current.to_state())
            s["initialized"] = True
            s["last_poll_at"] = datetime.now(UTC).isoformat()
            s["last_error"] = None
            return None

        # 截止时间未变时沿用已发送的提醒记录。
        for course_id, assignments in current.assignments.items():
            for assignment_id, assignment in assignments.items():
                old_assignment = s["assignments"].get(course_id, {}).get(assignment_id)
                if old_assignment is None:
                    continue
                if old_assignment["due_at"] == assignment["due_at"]:
                    assignment["if_reminded"] = old_assignment.get(
                        "if_reminded", assignment["if_reminded"]
                    ).copy()
        return diff(s, current)

    events = await update_state(init)
    reminders = collect_reminders(
        current,
        config.canvas_remind_hours,
        config.canvas_remind_grace_days,
    )
    if events is None and not reminders:
        logger.info(f"Canvas poll initialized: {len(current.courses)} course(s)")
        return PollResult(
            status=PollStatus.INITIALIZED,
            courses=current.courses,
        )
    if not events and not reminders:
        logger.debug("Canvas notify skipped: no changes")
        await update_state(
            lambda s: s.update(
                last_poll_at=datetime.now(UTC).isoformat(),
                last_error=None,
            )
        )
        return PollResult(
            status=PollStatus.UNCHANGED,
            events=events,
            courses=current.courses,
        )

    events = events or []
    logger.info(f"Canvas notify: {len(events)} change(s)")
    try:
        await send_notify(
            subscription["openid"], current.courses, events, config.timezone
        )
        if reminders:
            await send_reminders(
                subscription["openid"], current, reminders, config.timezone
            )
            for course_id, assignment_id, stage in reminders:
                assignment = current.assignments[course_id][assignment_id]
                assignment["if_reminded"][stage] = True
    except (CanvasConfigError, CanvasError) as e:
        logger.warning(f"Canvas notify failed: {e}")
        err = str(e)
        await update_state(lambda s: s.update(last_error=err))
        return PollResult(
            status=PollStatus.FAILED,
            events=events,
            courses=current.courses,
            error=err,
        )

    def update(s: dict[str, Any]) -> None:
        s.update(current.to_state())
        s["last_poll_at"] = datetime.now(UTC).isoformat()
        s["last_error"] = None

    await update_state(update)
    return PollResult(
        status=PollStatus.NOTIFIED,
        events=events,
        courses=current.courses,
    )
