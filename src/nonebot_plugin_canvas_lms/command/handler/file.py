from argparse import Namespace

from nonebot.adapters import Event
from nonebot.adapters.qq import Message, MessageSegment
from nonebot.rule import ArgumentParser

from nonebot_plugin_canvas_lms.api.file import get_course_files
from nonebot_plugin_canvas_lms.core.config import get_canvas_config
from nonebot_plugin_canvas_lms.core.keyboard import build_keyboard
from nonebot_plugin_canvas_lms.core.keyboard.command import (
    build_command_entry,
    detail_command,
)
from nonebot_plugin_canvas_lms.core.obj_type import ObjectType
from nonebot_plugin_canvas_lms.renderer.file import render_file_tree


def parse_files(parser: ArgumentParser) -> None:
    parser.add_argument("course_id", type=int, help="the id of the course")


async def reply_files(args: Namespace, _event: Event) -> Message:
    """回复指定课程的文件树。"""
    config = get_canvas_config()
    roots = await get_course_files(config, args.course_id)
    url = f"{str(config.canvas_base_url).rstrip('/')}/courses/{args.course_id}/files"
    text = MessageSegment.markdown(f"# [📁 Files]({url})\n" + render_file_tree(roots))
    keyboard = build_keyboard(
        [
            build_command_entry(
                detail_command(ObjectType.COURSE, args.course_id),
                label="↩️ Back to course",
            ),
        ]
    )
    if keyboard is None:
        return Message(text)
    return text + keyboard
