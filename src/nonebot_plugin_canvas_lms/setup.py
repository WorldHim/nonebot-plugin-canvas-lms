from nonebot import get_driver

from .check import check_canvas_token
from .command import setup as setup_command
from .interactions import setup as setup_interaction
from .menu import setup as setup_menu
from .poll import setup as setup_poll


def setup() -> None:
    setup_command()
    setup_menu()
    setup_interaction()
    setup_poll()
    get_driver().on_startup(check_canvas_token)
