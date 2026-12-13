from canvasapi.course import Course

from nonebot_plugin_canvas_lms.api.client import get_canvas, run_canvas_call
from nonebot_plugin_canvas_lms.core.config import Config


async def get_course(config: Config, id: int) -> Course:
    """异步获取指定课程。

    :param config: 配置项。
    :param id: 课程 ID。
    :returns: 课程列表。
    """
    canvas = get_canvas(config)
    return await run_canvas_call(
        canvas,
        lambda canvas: canvas.get_course(
            id,
            include=["html_url", "term", "teachers"],
        ),
    )


async def list_courses(config: Config) -> list[Course]:
    """异步获取当前用户课程列表。

    :param config: 配置项。
    :returns: 课程列表。
    """
    canvas = get_canvas(config)
    return await run_canvas_call(
        canvas,
        lambda canvas: list(
            canvas.get_courses(include=["html_url"], enrollment_state="active")
        ),
    )
