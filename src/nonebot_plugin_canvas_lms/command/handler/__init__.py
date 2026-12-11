from nonebot_plugin_canvas_lms.command.handler.announcement import (
    parse_announcement,
    reply_announcement,
    reply_announcements,
)
from nonebot_plugin_canvas_lms.command.handler.assignment import (
    parse_assignment,
    parse_assignments,
    reply_assignment,
    reply_assignments,
    reply_todo,
)
from nonebot_plugin_canvas_lms.command.handler.course import reply_courses
from nonebot_plugin_canvas_lms.command.handler.file import parse_files, reply_files
from nonebot_plugin_canvas_lms.command.handler.notify import (
    reply_refresh,
    reply_subscribe,
    reply_unsubscribe,
)
from nonebot_plugin_canvas_lms.command.handler.user import reply_user
from nonebot_plugin_canvas_lms.command.registry import SubCommand

SUBCOMMANDS = [
    SubCommand("user", "show the current Canvas user name and id", reply_user),
    SubCommand("courses", "list the courses of the current user", reply_courses),
    SubCommand(
        "announcement",
        "show announcement detail",
        reply_announcement,
        parse_announcement,
    ),
    SubCommand("announcements", "show announcements", reply_announcements),
    SubCommand(
        "assignment",
        "show assignment detail",
        reply_assignment,
        parse_assignment,
    ),
    SubCommand(
        "assignments",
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
