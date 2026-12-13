from collections.abc import Sequence
from datetime import tzinfo

from canvasapi.assignment import Assignment

from nonebot_plugin_canvas_lms.core.store import AssignmentRecord
from nonebot_plugin_canvas_lms.core.time import format_datetime, parse_datetime
from nonebot_plugin_canvas_lms.core.utils import get_field
from nonebot_plugin_canvas_lms.renderer.html2md import html_to_markdown, truncate_bytes


def _assignment_grade(
    grade: str | None, points_possible: float | None, grading_type: str | None
) -> str:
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


def _assignment_extra_info(
    assignment: Assignment | AssignmentRecord | dict, tz: tzinfo
) -> str:
    """渲染作业附加信息（截止时间/完成时间/成绩）。

    :param assignment: 作业信息。
    :param tz: 展示时间的时区。
    :returns: 渲染后的作业附加信息。
    """
    submission = get_field(assignment, "submission")
    if submission is not None:
        state = submission.get("workflow_state")
        if state == "graded":
            return _assignment_grade(
                grade=submission.get("grade"),
                points_possible=get_field(assignment, "points_possible"),
                grading_type=get_field(assignment, "grading_type"),
            )
        if state != "unsubmitted":
            return f"submitted {format_datetime(parse_datetime(submission.get('submitted_at')), tz)}"
    return f"due {format_datetime(parse_datetime(get_field(assignment, 'due_at')), tz)}"


def render_assignment(
    a: Assignment | AssignmentRecord | dict,
    tz: tzinfo,
    detailed: bool = False,
) -> str:
    """渲染作业。

    :param a: 作业。
    :param detailed: 是否显示正文内容。
    :param tz: 用于展示时间的时区。
    :returns: 渲染后的公告。
    """
    name = get_field(a, "name")
    html_url = get_field(a, "html_url")
    extra_info = _assignment_extra_info(a, tz)
    text = f"[{name}]({html_url}) — {extra_info}"
    if not detailed:
        return text
    detail = truncate_bytes(html_to_markdown(get_field(a, "description")))
    return f"{text}\n\n{detail}" if detail else text


def render_assignments(
    assignments: Sequence[Assignment | AssignmentRecord | dict], tz: tzinfo
) -> list[str]:
    """渲染作业列表。

    :param assignments: 作业列表。
    :param tz: 用于展示时间的时区。
    :returns: 渲染后的作业列表。
    """
    if not assignments:
        return ["Nothing there."]
    return [render_assignment(a, tz) for a in assignments]
