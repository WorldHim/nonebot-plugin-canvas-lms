from nonebot.plugin import require

require("nonebot_plugin_localstore")
require("nonebot_plugin_apscheduler")

from nonebot_plugin_canvas_lms.setup import setup

setup()