from enum import StrEnum

from canvasapi.assignment import Assignment

from nonebot_plugin_canvas_lms.api.client import get_canvas, run_canvas_call
from nonebot_plugin_canvas_lms.core.config import Config


class AssignmentBucket(StrEnum):
    ALL = "all"
    PAST = "past"
    OVERDUE = "overdue"
    UNDATED = "undated"
    UNGRADED = "ungraded"
    UNSUBMITTED = "unsubmitted"
    UPCOMING = "upcoming"
    FUTURE = "future"


async def get_assignment(
    config: Config,
    course_id: int,
    assignment_id: int,
) -> Assignment:
    canvas = get_canvas(config)
    course = await run_canvas_call(canvas, lambda canvas: canvas.get_course(course_id))
    return await run_canvas_call(
        canvas,
        lambda _canvas: course.get_assignment(
            assignment_id,
            include=["submission"],
            all_dates=True,
        ),
    )


async def list_assignments(
    config: Config,
    course_id: int,
    bucket: AssignmentBucket = AssignmentBucket.ALL,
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
    course = await run_canvas_call(canvas, lambda canvas: canvas.get_course(course_id))
    return await run_canvas_call(
        canvas,
        lambda _canvas: list(
            course.get_assignments(
                include=["submission"],
                **({"bucket": bucket} if bucket is not AssignmentBucket.ALL else {}),
            )
        ),
    )
