from collections.abc import Sequence
from datetime import tzinfo
from typing import Any

from canvasapi.assignment import Assignment

from nonebot_plugin_canvas_lms.core.store import AssignmentRecord
from nonebot_plugin_canvas_lms.core.time import format_datetime, parse_datetime


def _get_assignment_field(assignment: Assignment | AssignmentRecord | dict, key: str) -> Any:
    """获取作业信息。

    用于对 Assignment 类型与 dict 类型（Todo.assignment）的一般化处理。

    :param assignment: 作业或待办中的作业信息。
    :param key: 字段名。
    :returns: 字段值；字段不存在时返回 ``None``。
    """
    if isinstance(assignment, Assignment):
        return getattr(assignment, key, None)
    return assignment.get(key)


def _assignment_grade(grade: str | None, points_possible: float | None, grading_type: str | None) -> str:
    """格式化作业成绩信息。为 ``grading_type == points`` 显示总分。

    :param grade: Canvas 格式化的成绩。
    :param points_possible: 总分。
    :param grading_type: 打分方式。
    :returns: 格式化后的成绩信息。
    """
    if grade is None:
        return "graded"
    if grading_type == "points":
        return f"graded {grade}/{points_possible:.2f}"
    return f"graded {grade}"


def _assignment_extra_info(assignment: Assignment | AssignmentRecord | dict, tz: tzinfo) -> str:
    """渲染作业额外信息（截止时间/完成时间/成绩）。

    :param assignment: 作业信息。
    :param tz: 展示时间的时区。
    :returns: 渲染后的作业额外信息。
    """
    submission = _get_assignment_field(assignment, "submission")
    if submission is not None:
        state = submission.get("workflow_state")
        if state == "graded":
            return _assignment_grade(
                grade=submission.get("grade"),
                points_possible=_get_assignment_field(assignment, "points_possible"),
                grading_type=_get_assignment_field(assignment, "grading_type"),
            )
        if state != "unsubmitted":
            return f"submitted {format_datetime(parse_datetime(submission.get('submitted_at')), tz)}"
    return f"due {format_datetime(parse_datetime(_get_assignment_field(assignment, 'due_at')), tz)}"


def _render_assignment(a: Assignment | AssignmentRecord | dict, tz: tzinfo) -> str:
    name = _get_assignment_field(a, "name") or "Unknown"
    html_url = _get_assignment_field(a, "html_url")
    extra_info = _assignment_extra_info(a, tz)
    return f"[{name}]({html_url}) — {extra_info}"
            

def render_assignments(
    assignments: Sequence[Assignment | AssignmentRecord | dict],
    tz: tzinfo
) -> list[str]:
    """渲染作业列表。

    :param assignments: 作业列表。
    :param tz: 用于展示截止时间的时区。
    :returns: 渲染后的作业列表。
    """
    if not assignments:
        return ["Nothing there."]
    return [_render_assignment(a, tz) for a in assignments]