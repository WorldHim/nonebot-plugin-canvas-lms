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
from nonebot_plugin_canvas_lms.core.keyboard import build_keyboard
from nonebot_plugin_canvas_lms.core.keyboard.attachment import (
    AttachmentData,
    AttachmentSrc,
    build_attachment_entry,
)
from nonebot_plugin_canvas_lms.core.keyboard.command import (
    build_command_entry,
    canvas_command,
)
from nonebot_plugin_canvas_lms.renderer.assignment import (
    render_assignment,
    render_assignments,
)


def parse_assignment(parser: ArgumentParser) -> None:
    parser.add_argument("course_id", type=int, help="the id of the course")
    parser.add_argument("assignment_id", type=int, help="the id of the assignment")


async def reply_assignment(args: Namespace, _event: Event) -> Message:
    """回复指定作业的详细信息。"""
    config = get_canvas_config()
    assignment = await get_assignment(config, args.course_id, args.assignment_id)
    text = MessageSegment.markdown(f"## {render_assignment(assignment, detailed=True, tz=config.timezone)}")

    buttons = [
        build_command_entry(
            canvas_command(
                "assignments",
                args.course_id,
            ),
            label="📋Assignments list",
            enter=True,
        ),
    ]
    if extract_assignment_files(assignment):
        buttons.append(
            build_attachment_entry(
                AttachmentData(
                    src=AttachmentSrc.ASSIGNMENT,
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
    assignments = await list_assignments(
        config,
        course_id=args.course_id,
        bucket=args.bucket,
    )
    return Message(MessageSegment.markdown(
        "# Assignments\n" + "\n".join(
            f"- {a}" for a in render_assignments(assignments, config.timezone)
        )
    ))


async def reply_todo(_args: Namespace, _event: Event) -> Message:
    """回复当前 Canvas 用户的待办列表。"""
    config = get_canvas_config()
    todo = await list_todo(config)
    assignments = [
        item.assignment
        for item in todo
        if isinstance(getattr(item, "assignment", None), dict)
    ]
    return Message(MessageSegment.markdown(
        "# Todo\n" + "\n".join(
            f"- {a}" for a in render_assignments(assignments, config.timezone)
        )
    ))
