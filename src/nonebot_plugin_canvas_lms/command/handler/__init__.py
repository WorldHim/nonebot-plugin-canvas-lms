from nonebot_plugin_canvas_lms.command.registry import SubCommand
from nonebot_plugin_canvas_lms.core.obj_type import (
    ObjectType,
    get_detail_subcommand,
    get_list_subcommand,
)

from .announcement import (
    parse_announcement,
    parse_announcements,
    reply_announcement,
    reply_announcements,
)
from .assignment import (
    parse_assignment,
    parse_assignments,
    reply_assignment,
    reply_assignments,
    reply_todo,
)
from .course import parse_course, reply_course, reply_courses
from .file import parse_files, reply_files
from .notify import (
    reply_refresh,
    reply_subscribe,
    reply_unsubscribe,
)
from .user import reply_user

USER = "user"
ASSIGNMENT_DETAIL = get_detail_subcommand(ObjectType.ASSIGNMENT)
ASSIGNMENT_LIST = get_list_subcommand(ObjectType.ASSIGNMENT)
ANNOUNCEMENT_DETAIL = get_detail_subcommand(ObjectType.ANNOUNCEMENT)
ANNOUNCEMENT_LIST = get_list_subcommand(ObjectType.ANNOUNCEMENT)
COURSE_DETAIL = get_detail_subcommand(ObjectType.COURSE)
COURSE_LIST = get_list_subcommand(ObjectType.COURSE)

SUBCOMMANDS = [
    SubCommand(USER, "show the current Canvas user name and id", reply_user),
    SubCommand(COURSE_DETAIL, "show course detail", reply_course, parse_course),
    SubCommand(COURSE_LIST, "list the courses of the current user", reply_courses),
    SubCommand(
        ANNOUNCEMENT_DETAIL,
        "show announcement detail",
        reply_announcement,
        parse_announcement,
    ),
    SubCommand(
        ANNOUNCEMENT_LIST,
        "show announcements of the selected course",
        reply_announcements,
        parse_announcements,
    ),
    SubCommand(
        ASSIGNMENT_DETAIL,
        "show assignment detail",
        reply_assignment,
        parse_assignment,
    ),
    SubCommand(
        ASSIGNMENT_LIST,
        "list the assignments of the selected course",
        reply_assignments,
        parse_assignments,
    ),
    SubCommand("todo", "show todo list", reply_todo),
    SubCommand(
        "files",
        "show files of the selected course",
        reply_files,
        parse_files,
    ),
    SubCommand("subscribe", "subscribe Canvas updates", reply_subscribe),
    SubCommand("unsubscribe", "unsubscribe Canvas updates", reply_unsubscribe),
    SubCommand("refresh", "manual trigger poll to fetch Canvas updates", reply_refresh),
]
