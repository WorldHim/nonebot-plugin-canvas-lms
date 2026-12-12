from argparse import Namespace

from nonebot.adapters import Event

from nonebot_plugin_canvas_lms.api.user import get_current_user
from nonebot_plugin_canvas_lms.core.config import get_canvas_config


async def reply_user(_args: Namespace, _event: Event) -> str:
    """回复当前 Canvas 用户的用户名与 id。"""
    user = await get_current_user(get_canvas_config())
    return f"👤 Canvas user: {user.name} (id={user.id})"
