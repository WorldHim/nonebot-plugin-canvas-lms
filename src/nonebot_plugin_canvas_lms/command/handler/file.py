from argparse import Namespace

from nonebot.adapters import Event
from nonebot.adapters.qq import Message, MessageSegment
from nonebot.rule import ArgumentParser

from ...api.file import get_course_files
from ...core.config import get_canvas_config
from ...core.keyboard import build_keyboard
from ...core.keyboard.command import (
    build_command_entry,
    detail_command,
)
from ...core.obj_type import ObjectType
from ...renderer.file import render_file_tree
from ..registry import CommandReply


def parse_files(parser: ArgumentParser) -> None:
    parser.add_argument("course_id", type=int, help="the id of the course")


async def reply_files(args: Namespace, _event: Event) -> CommandReply:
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
    message = Message(text) if keyboard is None else text + keyboard
    return CommandReply(message=message)
