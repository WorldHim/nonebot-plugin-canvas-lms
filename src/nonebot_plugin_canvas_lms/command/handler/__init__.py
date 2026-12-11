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

__ALL__ = [
    parse_assignment,
    parse_assignments,
    parse_announcement,
    parse_files,
    reply_user,
    reply_courses,
    reply_announcement,
    reply_announcements,
    reply_assignment,
    reply_assignments,
    reply_todo,
    reply_files,
    reply_subscribe,
    reply_unsubscribe,
    reply_refresh,
]
