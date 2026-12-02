from canvasapi.assignment import Assignment

from nonebot_plugin_canvas_lms.client import run_canvas_call
from nonebot_plugin_canvas_lms.config import Config


async def list_assignments(
    config: Config, course_id: int, bucket: str = "unsubmitted"
) -> list[Assignment]:
    """列出指定课程的作业列表。

    :param config: 配置项。
    :param course_id: 课程 ID。
    :param bucket: 筛选条件，可选 `past, overdue, undated, ungraded, unsubmitted, upcoming, future`；默认使用 `unsubmitted`。
    :returns: 作业列表。
    """
    return await run_canvas_call(config, lambda canvas: list(canvas.get_course(course_id).get_assignments(bucket=bucket)),)


def format_assignments(assignments: list[Assignment]) -> str:
    """格式化作业列表。

    :param assignment: 作业列表。
    :returns: 格式化后的作业列表。
    """
    if not assignments:
        return "Nothing there."
    return "\n".join(str(a) for a in assignments)