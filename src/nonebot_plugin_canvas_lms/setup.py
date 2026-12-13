from nonebot import get_driver

from nonebot_plugin_canvas_lms.check import check_canvas_token
from nonebot_plugin_canvas_lms.command import setup as setup_command
from nonebot_plugin_canvas_lms.interactions import setup as setup_interaction
from nonebot_plugin_canvas_lms.menu import setup as setup_menu
from nonebot_plugin_canvas_lms.poll import setup as setup_poll


def setup() -> None:
    setup_command()
    setup_interaction()
    setup_poll()
    setup_menu()
    get_driver().on_startup(check_canvas_token)
