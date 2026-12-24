from canvasapi.todo import Todo

from ..core.config import Config
from .client import get_canvas, run_canvas_call


async def list_todo(config: Config) -> list[Todo]:
    """异步获取仪表板待办事项。

    :param config: 配置项。
    :returns: 待办列表。
    """
    canvas = get_canvas(config)
    return await run_canvas_call(canvas, lambda canvas: list(canvas.get_todo_items()))
