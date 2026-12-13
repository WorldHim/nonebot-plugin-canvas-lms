from argparse import Namespace

from nonebot.adapters import Event
from nonebot.adapters.qq import Message, MessageSegment
from nonebot.rule import ArgumentParser

from nonebot_plugin_canvas_lms.api.assignment import (
    AssignmentBucket,
    get_assignment,
    list_assignments,
)
from nonebot_plugin_canvas_lms.api.file import extract_assignment_files
from nonebot_plugin_canvas_lms.api.todo import list_todo
from nonebot_plugin_canvas_lms.core.config import get_canvas_config
from nonebot_plugin_canvas_lms.core.keyboard import ButtonEntry, build_keyboard
from nonebot_plugin_canvas_lms.core.keyboard.attachment import (
    AttachmentData,
    build_attachment_entry,
)
from nonebot_plugin_canvas_lms.core.keyboard.command import (
    build_command_entry,
    canvas_command,
    detail_command,
    list_command,
)
from nonebot_plugin_canvas_lms.core.obj_type import OBJECT_SPECS, ObjectType
from nonebot_plugin_canvas_lms.renderer.assignment import render_assignment


def parse_assignment(parser: ArgumentParser) -> None:
    parser.add_argument("course_id", type=int, help="the id of the course")
    parser.add_argument("assignment_id", type=int, help="the id of the assignment")


async def reply_assignment(args: Namespace, _event: Event) -> Message:
    """回复指定作业的详细信息。"""
    config = get_canvas_config()
    assignment = await get_assignment(config, args.course_id, args.assignment_id)
    text = MessageSegment.markdown(
        f"## {render_assignment(assignment, detailed=True, tz=config.timezone)}"
    )

    buttons = [
        build_command_entry(
            list_command(ObjectType.ASSIGNMENT, args.course_id),
            label=f"{OBJECT_SPECS[ObjectType.ASSIGNMENT].title} list",
        ),
        build_command_entry(
            detail_command(ObjectType.COURSE, args.course_id),
            label="↩️ Back to course",
        ),
    ]
    if extract_assignment_files(assignment):
        buttons.append(
            build_attachment_entry(
                AttachmentData(
                    src=ObjectType.ASSIGNMENT,
                    course_id=str(args.course_id),
                    item_id=str(args.assignment_id),
                ),
                assignment.name,
            ),
        )
    keyboard = build_keyboard(buttons)

    if keyboard is None:
        return Message(text)
    return text + keyboard


def parse_assignments(parser: ArgumentParser) -> None:
    parser.add_argument("course_id", type=int, help="the id of the course")
    parser.add_argument(
        "--bucket",
        type=AssignmentBucket,
        choices=list(AssignmentBucket),
        default=AssignmentBucket.ALL,
        help="filter assignments by due date and submission status",
    )


async def reply_assignments(args: Namespace, _event: Event) -> Message:
    """回复指定课程的作业列表。"""
    config = get_canvas_config()
    assignments = await list_assignments(config, args.course_id, bucket=args.bucket)
    if not assignments:
        return Message("Nothing there.")
    lines = [f"# {OBJECT_SPECS[ObjectType.ASSIGNMENT].title}"]
    buttons: list[ButtonEntry] = []
    for idx, a in enumerate(assignments, 1):
        lines.append(f"{idx}. {render_assignment(a, config.timezone)}")
        buttons.append(
            build_command_entry(
                detail_command(ObjectType.ASSIGNMENT, args.course_id, a.id),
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
    if keyboard is None:
        return Message(text)
    return text + keyboard


async def reply_todo(_args: Namespace, _event: Event) -> Message:
    """回复当前 Canvas 用户的待办列表。"""
    config = get_canvas_config()
    todo = await list_todo(config)
    assignments = [
        item.assignment
        for item in todo
        if isinstance(getattr(item, "assignment", None), dict)
    ]
    if not assignments:
        return Message("Nothing there.")
    lines = ["# 📌 Todo"]
    buttons = []
    for idx, a in enumerate(assignments, 1):
        lines.append(f"{idx}. {render_assignment(a, config.timezone)}")
        buttons.append(
            build_command_entry(
                detail_command(ObjectType.ASSIGNMENT, a["course_id"], a["id"]),
                label=str(idx),
            ),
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
