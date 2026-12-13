from argparse import Namespace

from nonebot.adapters import Event
from nonebot.adapters.qq import Message, MessageSegment

from nonebot_plugin_canvas_lms.api.user import get_current_user
from nonebot_plugin_canvas_lms.core.config import get_canvas_config
from nonebot_plugin_canvas_lms.core.keyboard import build_keyboard
from nonebot_plugin_canvas_lms.core.keyboard.command import (
    build_command_entry,
    canvas_command,
    list_command,
)
from nonebot_plugin_canvas_lms.core.obj_type import ObjectType


async def reply_user(_args: Namespace, _event: Event) -> Message:
    """回复当前 Canvas 用户的用户名与 id。"""
    user = await get_current_user(get_canvas_config())
    text = MessageSegment.markdown(f"# Hi {user.name}!")
    keyboard = build_keyboard(
        [
            build_command_entry(
                list_command(ObjectType.COURSE), label="📚 Courses list"
            ),
            build_command_entry(canvas_command("todo"), label="📌 Todo list"),
        ]
    )
    if keyboard is None:
        return Message(text)
    return text + keyboard
