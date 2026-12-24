from argparse import Namespace

from nonebot.adapters import Event
from nonebot.adapters.qq import Message, MessageSegment
from nonebot.rule import ArgumentParser

from ...api.announcement import (
    get_announcement,
    list_announcements,
)
from ...api.file import extract_announcement_files
from ...core.config import get_canvas_config
from ...core.keyboard import build_keyboard
from ...core.keyboard.attachment import (
    AttachmentData,
    build_attachment_entry,
)
from ...core.keyboard.command import (
    build_command_entry,
    detail_command,
    list_command,
)
from ...core.obj_type import OBJECT_SPECS, ObjectType
from ...core.utils import get_field
from ...renderer.announcement import render_announcement
from ...renderer.html2pic import render_body_image
from ..registry import CommandReply


def parse_announcement(parser: ArgumentParser) -> None:
    parser.add_argument("course_id", type=int, help="the id of the course")
    parser.add_argument("topic_id", type=int, help="the id of the announcement topic")


async def reply_announcement(args: Namespace, _event: Event) -> CommandReply:
    """回复指定公告的详细信息。"""
    config = get_canvas_config()
    announcement = await get_announcement(config, args.course_id, args.topic_id)
    if announcement is None:
        return CommandReply(message=Message("No such announcement."))
    image = await render_body_image(
        get_field(announcement, "message"),
        config=config,
        base_url=get_field(announcement, "html_url"),
    )
    text = MessageSegment.markdown(
        f"## {render_announcement(announcement, detailed=True)}"
    )

    buttons = [
        build_command_entry(
            list_command(ObjectType.ANNOUNCEMENT, args.course_id),
            label=f"{OBJECT_SPECS[ObjectType.ANNOUNCEMENT].title} list",
        ),
        build_command_entry(
            detail_command(ObjectType.COURSE, args.course_id),
            label="↩️ Back to course",
        ),
    ]
    if extract_announcement_files(announcement):
        buttons.append(
            build_attachment_entry(
                AttachmentData(
                    src=ObjectType.ANNOUNCEMENT,
                    course_id=str(args.course_id),
                    item_id=str(args.topic_id),
                ),
                announcement.title,
            ),
        )
    keyboard = build_keyboard(buttons)

    message = Message(text) if keyboard is None else text + keyboard
    return CommandReply(message=message, images=[image] if image is not None else [])


def parse_announcements(parser: ArgumentParser) -> None:
    parser.add_argument("course_id", type=int, help="the id of the course")


async def reply_announcements(args: Namespace, _event: Event) -> CommandReply:
    """回复指定课程的公告列表。"""
    config = get_canvas_config()
    announcements = await list_announcements(config, args.course_id)
    if not announcements:
        return CommandReply(message=Message("Nothing there."))
    lines = [f"# {OBJECT_SPECS[ObjectType.ANNOUNCEMENT].title}"]
    buttons = []
    for idx, a in enumerate(announcements, 1):
        lines.append(f"{idx}. {render_announcement(a)}")
        buttons.append(
            build_command_entry(
                detail_command(ObjectType.ANNOUNCEMENT, args.course_id, a.id),
                label=str(idx),
            ),
        )
    buttons.append(
        build_command_entry(
            detail_command(ObjectType.COURSE, args.course_id),
            label="↩️ Back to course",
        ),
    )
    text = MessageSegment.markdown("\n".join(lines))
    keyboard = build_keyboard(buttons, columns=5)
    message = Message(text) if keyboard is None else text + keyboard
    return CommandReply(message=message)
