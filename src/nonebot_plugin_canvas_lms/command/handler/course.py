from argparse import Namespace

from nonebot.adapters import Event
from nonebot.adapters.qq import Message, MessageSegment

from nonebot_plugin_canvas_lms.api.course import list_courses
from nonebot_plugin_canvas_lms.core.config import get_canvas_config
from nonebot_plugin_canvas_lms.renderer.course import render_courses


async def reply_courses(args: Namespace, _event: Event) -> Message:
    """回复当前 Canvas 用户的课程列表。"""
    courses = await list_courses(get_canvas_config())
    return Message(MessageSegment.markdown(
        "# Courses\n" + "\n".join(
            f"- {c}" for c in render_courses(courses)
        )
    ))
