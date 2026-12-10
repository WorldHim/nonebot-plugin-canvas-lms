from argparse import Namespace
from datetime import UTC, datetime

from nonebot.adapters import Event
from nonebot.adapters.qq import MessageSegment
from nonebot.rule import ArgumentParser

from nonebot_plugin_canvas_lms.api import *
from nonebot_plugin_canvas_lms.command.registry import SubCommand
from nonebot_plugin_canvas_lms.core.config import get_canvas_config
from nonebot_plugin_canvas_lms.core.subscribe import (
    Subscription,
    edit_subscription,
)
from nonebot_plugin_canvas_lms.poll.runner import PollStatus, run_poll
from nonebot_plugin_canvas_lms.renderer import *


async def reply_user(_args: Namespace, _event: Event) -> str:
    """回复当前 Canvas 用户的用户名与 id。"""
    user = await get_current_user(get_canvas_config())
    return f"Canvas user: {user.name} (id={user.id})"


async def reply_courses(args: Namespace, _event: Event) -> MessageSegment:
    """回复当前 Canvas 用户的课程列表。"""
    courses = await list_courses(get_canvas_config())
    return MessageSegment.markdown(
        "# Courses\n" + "\n".join(
            f"- {c}" for c in render_courses(courses)
        )
    )


async def reply_todo(_args: Namespace, _event: Event) -> MessageSegment:
    """回复当前 Canvas 用户的待办列表。"""
    config = get_canvas_config()
    todo = await list_todo(config)
    assignments = [
        item.assignment
        for item in todo
        if isinstance(getattr(item, "assignment", None), dict)
    ]
    return MessageSegment.markdown(
        "# Todo\n" + "\n".join(
            f"- {a}" for a in render_assignments(assignments, config.timezone)
        )
    )


def _announcement_arguments(parser: ArgumentParser) -> None:
    parser.add_argument("course_id", type=int, help="the id of the course")
    parser.add_argument("topic_id", type=int, help="the id of the announcement topic")


async def reply_announcement(args: Namespace, _event: Event) -> MessageSegment:
    """回复指定公告的详细信息。"""
    config = get_canvas_config()
    announcement = await get_announcement(config, args.course_id, args.topic_id)
    if announcement is None:
        return MessageSegment.markdown("No such announcement.")
    return MessageSegment.markdown(f"## {render_announcement(announcement, detailed=True)}")


async def reply_announcements(_args: Namespace, _event: Event) -> MessageSegment:
    """回复当前 Canvas 用户的公告列表。"""
    config = get_canvas_config()
    courses = await list_courses(config)
    announcements = await list_announcements(config, [c.id for c in courses])
    return MessageSegment.markdown(
        "# Announcements\n" + "\n".join(
            f"- {a}" for a in render_announcements(announcements)
        )
    )


def _assignment_arguments(parser: ArgumentParser) -> None:
    parser.add_argument("course_id", type=int, help="the id of the course")
    parser.add_argument("assignment_id", type=int, help="the id of the assignment")


async def reply_assignment(args: Namespace, _event: Event) -> MessageSegment:
    """回复指定作业的详细信息。"""
    config = get_canvas_config()
    assignment = await get_assignment(config, args.course_id, args.assignment_id)
    return MessageSegment.markdown(f"## {render_assignment(assignment, detailed=True, tz=config.timezone)}")


def _assignments_arguments(parser: ArgumentParser) -> None:
    parser.add_argument("course_id", type=int, help="the id of the course")
    parser.add_argument(
        "--bucket",
        type=AssignmentBucket,
        choices=list(AssignmentBucket),
        default=AssignmentBucket.ALL,
        help="filter assignments by due date and submission status",
    )


async def reply_assignments(args: Namespace, _event: Event) -> MessageSegment:
    """回复指定课程的作业列表。"""
    config = get_canvas_config()
    assignments = await list_assignments(config, args.course_id, args.bucket)
    return MessageSegment.markdown(
        "# Assignments\n" + "\n".join(
            f"- {a}" for a in render_assignments(assignments, config.timezone)
        )
    )


def _files_arguments(parser: ArgumentParser) -> None:
    parser.add_argument("course_id", type=int, help="the id of the course")


async def reply_files(args: Namespace, _event: Event) -> MessageSegment:
    """回复指定课程的文件树。"""
    config = get_canvas_config()
    roots = await get_course_files(config, args.course_id)
    return MessageSegment.markdown("# Files\n" + render_file_tree(roots))


async def reply_subscribe(_args: Namespace, event: Event) -> MessageSegment:
    """订阅 Canvas 更新通知。"""
    edit_subscription(Subscription(
        openid=event.get_user_id(),
        created_at=datetime.now(UTC).isoformat()
    ))
    return MessageSegment.markdown("Canvas notify subscribed.")


async def reply_unsubscribe(_args: Namespace, _event: Event):
    """取消订阅 Canvas 更新通知。"""
    edit_subscription(None)
    return MessageSegment.markdown("Canvas notify unsubscribed.")


async def reply_refresh(_args: Namespace, _event: Event) -> MessageSegment:
    """手动触发 Canvas 更新检查。"""
    result = await run_poll(manual=True)
    match result.status:
        case PollStatus.BUSY:
            text = "Canvas poll is already running, try again later."
        case PollStatus.SKIPPED:
            text = "Canvas notify is not subscribed. Use /canvas subscribe first."
        case PollStatus.INITIALIZED:
            text = f"Canvas state initialized: {len(result.courses or {})} course(s)."
        case PollStatus.UNCHANGED:
            text = "No Canvas changes."
        case PollStatus.NOTIFIED:
            text = f"Canvas notify sent: {len(result.events or [])} change(s)."
        case PollStatus.FAILED:
            text = f"Canvas poll failed: {result.error}"
    return MessageSegment.markdown(text)


SUBCOMMANDS = [
    SubCommand("user", "show the current Canvas user name and id", reply_user),
    SubCommand("courses", "list the courses of the current user", reply_courses),
    SubCommand("todo", "show todo list", reply_todo),
    SubCommand(
        "announcement",
        "show announcement detail",
        reply_announcement,
        _announcement_arguments,
    ),
    SubCommand("announcements", "show announcements", reply_announcements),
    SubCommand(
        "assignment",
        "show assignment detail",
        reply_assignment,
        _assignment_arguments,
    ),
    SubCommand(
        "assignments",
        "list the assignments of the selected course",
        reply_assignments,
        _assignments_arguments,
    ),
    SubCommand(
        "files",
        "show files of the selected course",
        reply_files,
        _files_arguments,
    ),
    SubCommand("subscribe", "subscribe Canvas updates", reply_subscribe),
    SubCommand("unsubscribe", "unsubscribe Canvas updates", reply_unsubscribe),
    SubCommand("refresh", "manual trigger poll to fetch Canvas updates", reply_refresh),
]
