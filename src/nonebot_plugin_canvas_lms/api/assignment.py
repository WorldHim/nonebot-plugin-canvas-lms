from datetime import tzinfo
from enum import StrEnum
from typing import Any

from canvasapi.assignment import Assignment

from nonebot_plugin_canvas_lms.api.client import get_canvas, run_canvas_call
from nonebot_plugin_canvas_lms.core.config import Config
from nonebot_plugin_canvas_lms.core.time import format_datetime, parse_datetime


class AssignmentBucket(StrEnum):
    ALL = "all"
    PAST = "past"
    OVERDUE = "overdue"
    UNDATED = "undated"
    UNGRADED = "ungraded"
    UNSUBMITTED = "unsubmitted"
    UPCOMING = "upcoming"
    FUTURE = "future"


async def list_assignments(
    config: Config,
    course_id: int,
    bucket: AssignmentBucket,
) -> list[Assignment]:
    """列出指定课程的作业列表。

    :param config: 配置项。
    :param course_id: 课程 ID。
    :param bucket: 筛选条件。
        可选：``all, past, overdue, undated, ungraded, unsubmitted, upcoming, future``。
        注意：``all`` 不是 Canvas API 所允许接受的参数，解析时会不传。
    :returns: 作业列表。
    """
    canvas = get_canvas(config)
    return await run_canvas_call(
        canvas,
        lambda canvas: list(canvas.get_course(course_id).get_assignments(
            include=["submission"],
            **({"bucket": bucket} if bucket != AssignmentBucket.ALL else {}),
        ))
    )


def get_assignment_field(assignment: Assignment | dict, key: str) -> Any:
    """获取作业信息。

    用于对 Assignment 类型与 dict 类型（Todo.assignment）的一般化处理。

    :param assignment: 作业或待办中的作业信息。
    :param key: 字段名。
    :returns: 字段值；字段不存在时返回 ``None``。
    """
    if isinstance(assignment, Assignment):
        return getattr(assignment, key, None)
    return assignment.get(key)


def _format_assignment_grade(grade: str | None, points_possible: float | None, grading_type: str | None) -> str:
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


def _assignment_extra_info(assignment: Assignment | dict, tz: tzinfo) -> str:
    """格式化作业额外信息（截止时间/完成时间/成绩）。

    :param assignment: 作业信息。
    :param tz: 用于展示时间的时区。
    :returns: 格式化后的作业额外信息。
    """
    submission = get_assignment_field(assignment, "submission")
    if submission is not None:
        state = submission.get("workflow_state")
        if state == "graded":
            return _format_assignment_grade(
                grade=submission.get("grade"),
                points_possible=get_assignment_field(assignment, "points_possible"),
                grading_type=get_assignment_field(assignment, "grading_type"),
            )
        if state != "unsubmitted":
            return f"submitted {format_datetime(parse_datetime(submission['submitted_at']), tz)}"
    return f"due {format_datetime(parse_datetime(get_assignment_field(assignment, 'due_at')), tz)}"


def format_assignments(
    assignments: list[Assignment] | list[dict],
    tz: tzinfo
) -> str:
    """格式化作业列表。

    :param assignments: 作业列表。
    :param tz: 用于展示截止时间的时区。
    :returns: 格式化后的作业列表。
    """
    if not assignments:
        return "Nothing there."
    return "\n".join(
        f"- [{get_assignment_field(a, 'name') or 'Unknown'}]({get_assignment_field(a, 'html_url')})"
        f" — {_assignment_extra_info(a, tz)}"
        for a in assignments
    )
