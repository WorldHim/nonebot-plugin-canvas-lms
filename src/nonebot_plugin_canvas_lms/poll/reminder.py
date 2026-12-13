from collections.abc import Sequence
from datetime import UTC, datetime, timedelta

from nonebot_plugin_canvas_lms.core.config import (
    DEFAULT_REMIND_GRACE_DAYS,
    DEFAULT_REMIND_HOURS,
)
from nonebot_plugin_canvas_lms.core.store import AssignmentRecord, FullRecord
from nonebot_plugin_canvas_lms.core.time import parse_datetime


def _stage_bounds(
    hours: Sequence[int],
    grace_days: int,
) -> list[timedelta]:
    return [timedelta(hours=h) for h in hours] + [timedelta(days=-grace_days)]


def _get_reminder_stage(
    assignment: AssignmentRecord,
    hours: Sequence[int],
    grace_days: int,
) -> int | None:
    """判断作业当前是否需要提醒。

    :param assignment: 作业信息。
    :param hours: 提醒阶段，需按剩余小时数严格递减。
    :param grace_days: 截止后仍可补发提醒的天数。
    :returns: 提醒阶段的下标；无需提醒时返回 ``None``。
    """
    due = parse_datetime(assignment["due_at"])
    if_reminded = assignment["if_reminded"]
    submission = assignment["submission"]

    if due is None:
        return None
    if submission and submission.get("workflow_state") in {
        "submitted",
        "graded",
        "pending_review",
    }:
        return None
    if all(if_reminded):
        return None

    remaining = due - datetime.now(UTC)
    bounds = _stage_bounds(hours, grace_days)
    for stage in range(len(hours)):
        if if_reminded[stage]:
            continue
        if bounds[stage + 1] < remaining <= bounds[stage]:
            return stage
    return None


def collect_reminders(
    current: FullRecord,
    hours: list[int] = DEFAULT_REMIND_HOURS,
    grace_days: int = DEFAULT_REMIND_GRACE_DAYS,
) -> list[tuple[str, str, int]]:
    """收集需要提醒的作业，返回课程 ID、作业 ID 和提醒阶段下标。"""
    reminders: list[tuple[str, str, int]] = []
    for course_id, assignments in current.assignments.items():
        for assignment_id, assignment in assignments.items():
            stage = _get_reminder_stage(assignment, hours, grace_days)
            if stage is not None:
                reminders.append((course_id, assignment_id, stage))
    return reminders
