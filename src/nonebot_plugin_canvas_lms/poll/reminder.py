from datetime import UTC, datetime, timedelta

from nonebot_plugin_canvas_lms.core.store import AssignmentRecord, FullRecord
from nonebot_plugin_canvas_lms.core.time import parse_datetime

REMIND_HOURS = [24, 12, 3, 0]
# 最后一个边界限定截止后仍可补发提醒的时间。
STAGE_BOUNDS = [timedelta(hours=hour) for hour in REMIND_HOURS] + [timedelta(days=-90)]


def get_reminder_stage(assignment: AssignmentRecord) -> int | None:
    """判断作业当前是否需要提醒。

    :param assignment: 作业信息。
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
    for stage in range(len(REMIND_HOURS)):
        if if_reminded[stage]:
            continue
        if STAGE_BOUNDS[stage + 1] < remaining <= STAGE_BOUNDS[stage]:
            return stage
    return None


def collect_reminders(current: FullRecord) -> list[tuple[str, str, int]]:
    """收集需要提醒的作业，返回课程 ID、作业 ID 和提醒阶段下标。"""
    reminders: list[tuple[str, str, int]] = []
    for course_id, assignments in current.assignments.items():
        for assignment_id, assignment in assignments.items():
            stage = get_reminder_stage(assignment)
            if stage is not None:
                reminders.append((course_id, assignment_id, stage))
    return reminders
