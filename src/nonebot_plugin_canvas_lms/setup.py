from nonebot import get_driver

from nonebot_plugin_canvas_lms.check import check_canvas_token
from nonebot_plugin_canvas_lms.command import setup as setup_command


def setup() -> None:
    setup_command()
    get_driver().on_startup(check_canvas_token)