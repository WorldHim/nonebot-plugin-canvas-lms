from canvasapi.current_user import CurrentUser

from ..core.config import Config
from .client import get_canvas, run_canvas_call


async def get_current_user(config: Config) -> CurrentUser:
    """异步获取当前 Canvas 用户。

    :param config: 配置项。
    :returns: 当前用户。
    """
    canvas = get_canvas(config)
    return await run_canvas_call(canvas, lambda canvas: canvas.get_current_user())
