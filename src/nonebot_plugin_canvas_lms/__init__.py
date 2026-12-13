from nonebot.plugin import PluginMetadata, require

require("nonebot_plugin_localstore")
require("nonebot_plugin_apscheduler")

from nonebot_plugin_canvas_lms.core.config import Config
from nonebot_plugin_canvas_lms.setup import setup

__plugin_meta__ = PluginMetadata(
    name="Canvas LMS Assistant",
    description="Query Canvas courses, assignments, announcements, and files from QQ, and push updates and deadline reminders",
    type="application",
    homepage="https://github.com/WorldHim/nonebot-plugin-canvas-lms",
    config=Config,
    supported_adapters={"~qq"},
    usage="""\
/canvas user                                    Show the current Canvas account
/canvas courses                                 List courses
/canvas course <course_id>                      Show course detail
/canvas assignments <course_id> [--bucket ...]  List assignments of a course
/canvas assignment <course_id> <assignment_id>  Show assignment detail
/canvas announcements <course_id>               List announcements of a course
/canvas announcement <course_id> <topic_id>     Show announcement detail
/canvas todo                                    Show the todo list
/canvas files <course_id>                       Show the course file tree
/canvas subscribe                               Subscribe to Canvas updates
/canvas unsubscribe                             Unsubscribe from Canvas updates
/canvas refresh                                 Trigger a poll manually

--bucket: all | past | overdue | undated | ungraded | unsubmitted | upcoming | future
""",
)

setup()
