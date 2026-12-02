from canvasapi.course import Course

from nonebot_plugin_canvas_lms.client import run_canvas_call
from nonebot_plugin_canvas_lms.config import Config


async def list_courses(config: Config) -> list[Course]:
    """异步获取当前用户课程列表。

    :param config: 配置项。
    :returns: 课程列表。
    """
    return await run_canvas_call(config, lambda canvas: list(canvas.get_courses()))


def format_courses(courses: list[Course]) -> str:
    if not courses:
        return "Nothing there."
    return "\n".join(str(c) for c in courses)