from argparse import ArgumentParser, Namespace

from nonebot.adapters import Event
from nonebot.adapters.qq import Message, MessageSegment

from nonebot_plugin_canvas_lms.api.course import get_course, list_courses
from nonebot_plugin_canvas_lms.core.config import get_canvas_config
from nonebot_plugin_canvas_lms.core.keyboard import build_keyboard
from nonebot_plugin_canvas_lms.core.keyboard.command import (
    build_command_entry,
    canvas_command,
    detail_command,
    list_command,
)
from nonebot_plugin_canvas_lms.core.obj_type import OBJECT_SPECS, ObjectType
from nonebot_plugin_canvas_lms.renderer.course import render_course


def parse_course(parser: ArgumentParser) -> None:
    parser.add_argument("course_id", type=int, help="the id of the course")


async def reply_course(args: Namespace, _event: Event):
    """回复指定课程的详细信息。"""
    config = get_canvas_config()
    course = await get_course(config, args.course_id)
    text = MessageSegment.markdown(f"## {render_course(course, detailed=True)}")

    buttons = [
        build_command_entry(
            list_command(ObjectType.COURSE),
            label="📚 Courses list",
        ),
        build_command_entry(
            list_command(ObjectType.ASSIGNMENT, args.course_id),
            label="📝 Assignments list",
        ),
        build_command_entry(
            list_command(ObjectType.ANNOUNCEMENT, args.course_id),
            label="📢 Announcements list",
        ),
        build_command_entry(
            canvas_command("files"),
            label="📁 Files",
        ),
    ]
    keyboard = build_keyboard(buttons)

    if keyboard is None:
        return Message(text)
    return text + keyboard


async def reply_courses(_args: Namespace, _event: Event) -> Message:
    """回复当前 Canvas 用户的课程列表。"""
    config = get_canvas_config()
    courses = await list_courses(config)
    lines = [f"# {OBJECT_SPECS[ObjectType.COURSE].title}"]
    buttons = []
    for idx, c in enumerate(courses, 1):
        lines.append(f"{idx}. {render_course(c)}")
        buttons.append(
            build_command_entry(
                detail_command(
                    ObjectType.COURSE,
                    course_id=c.id,
                ),
                label=str(idx),
            )
        )
    buttons.append(
        build_command_entry(
            canvas_command("user"),
            label="🏠 Home",
        ),
    )
    text = MessageSegment.markdown("\n".join(lines))
    keyboard = build_keyboard(buttons, columns=5)
    if keyboard is None:
        return Message(text)
    return text + keyboard
