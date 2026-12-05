from canvasapi.current_user import CurrentUser

from nonebot_plugin_canvas_lms.api.client import get_canvas, run_canvas_call
from nonebot_plugin_canvas_lms.core.config import Config


async def get_current_user(config: Config) -> CurrentUser:
    """异步获取当前 Canvas 用户。

    :param config: 配置项。
    :returns: 当前用户。
    """
    canvas = get_canvas(config)
    return await run_canvas_call(canvas, lambda canvas: canvas.get_current_user())
