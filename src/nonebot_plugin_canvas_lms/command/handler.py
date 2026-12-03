from argparse import Namespace

from nonebot.adapters.qq import MessageSegment
from nonebot.rule import ArgumentParser

from nonebot_plugin_canvas_lms.api.announcement import format_announcements, list_announcements
from nonebot_plugin_canvas_lms.api.assignment import format_assignments, list_assignments
from nonebot_plugin_canvas_lms.api.course import format_courses, list_courses
from nonebot_plugin_canvas_lms.api.todo import list_todo
from nonebot_plugin_canvas_lms.api.user import get_current_user
from nonebot_plugin_canvas_lms.command.registry import SubCommand
from nonebot_plugin_canvas_lms.core.config import get_canvas_config


async def reply_user(args: Namespace) -> str:
    """回复当前 Canvas 用户的用户名与 id。"""
    user = await get_current_user(get_canvas_config())
    return f"Canvas user: {user.name} (id={user.id})"


async def reply_courses(args: Namespace) -> MessageSegment:
    """回复当前 Canvas 用户的课程列表。"""
    courses = await list_courses(get_canvas_config())
    return MessageSegment.markdown("# Courses:\n" + format_courses(courses))


async def reply_todo(args: Namespace) -> MessageSegment:
    """回复当前 Canvas 用户的待办列表。"""
    config = get_canvas_config()
    todo = await list_todo(config)
    assignments = [
        item.assignment
        for item in todo
        if isinstance(getattr(item, "assignment", None), dict)
    ]
    return MessageSegment.markdown(
        "# Todo:\n" + format_assignments(assignments, config.timezone)
    )


async def reply_announcements(args: Namespace) -> MessageSegment:
    """回复当前 Canvas 用户的公告列表。"""
    config = get_canvas_config()
    courses = await list_courses(config)
    announcements = await list_announcements(config, [c.id for c in courses])
    return MessageSegment.markdown(
        "# Announcements:\n" + format_announcements(announcements)
    )


def _assignment_arguments(parser: ArgumentParser) -> None:
    parser.add_argument("course_id", type=int, help="the id of the course")
    parser.add_argument(
        "--bucket",
        default="unsubmitted",
        choices=[
            "past", "overdue", "undated", "ungraded",
            "unsubmitted", "upcoming", "future",
        ],
        help="filter assignments by due date and submission status",
    )


async def reply_assignments(args: Namespace) -> MessageSegment:
    """回复指定课程的作业列表。"""
    config = get_canvas_config()
    assignments = await list_assignments(config, args.course_id, args.bucket)
    return MessageSegment.markdown(
        "# Assignments:\n" + format_assignments(assignments, config.timezone)
    )


SUBCOMMANDS = [
    SubCommand("user", "show the current Canvas user name and id", reply_user),
    SubCommand("courses", "list the courses of the current user", reply_courses),
    SubCommand("todo", "show todo list", reply_todo),
    SubCommand("announcements", "show announcements", reply_announcements),
    SubCommand(
        "assignments",
        "list the assignments of the selected course",
        reply_assignments,
        _assignment_arguments,
    ),
]