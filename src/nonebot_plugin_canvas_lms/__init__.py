from argparse import Namespace
from collections.abc import Awaitable, Callable

from nonebot import get_driver, logger, on_shell_command
from nonebot.exception import ParserExit
from nonebot.params import ShellCommandArgs
from nonebot.plugin import require
from nonebot.rule import ArgumentParser

require("nonebot_plugin_apscheduler")
require("nonebot_plugin_localstore")
from nonebot_plugin_apscheduler import scheduler

from nonebot_plugin_canvas_lms.check import check_canvas_access
from nonebot_plugin_canvas_lms.config import ConfigError, get_canvas_config
from nonebot_plugin_canvas_lms.user import CanvasError, get_current_user

canvas_parser = ArgumentParser("canvas")
canvas_parser.set_defaults(subcommand="user")
canvas_subparsers = canvas_parser.add_subparsers(dest="subcommand")
canvas_subparsers.add_parser("user", help="show the current Canvas user name and id")

canvas_cmd = on_shell_command("canvas", parser=canvas_parser, priority=10, block=True)


async def reply_canvas_user() -> None:
    """回复当前 Canvas 用户的用户名与 id。"""
    try:
        user = await get_current_user(get_canvas_config())
    except ConfigError as error:
        logger.error(f"Canvas config invaild: {error}")
        await canvas_cmd.finish(str(error))
    except CanvasError as error:
        logger.warning(f"Canvas request failed: {error}")
        await canvas_cmd.finish(str(error))

    await canvas_cmd.finish(f"Canvas user: {user.name} (id={user.id})")


CANVAS_HANDLERS: dict[str, Callable[[], Awaitable[None]]] = {
    "user": reply_canvas_user,
}


@canvas_cmd.handle()
async def _(args: Namespace | ParserExit = ShellCommandArgs()) -> None:
    """按子命令分发 `/canvas <subcommand>`。"""
    if isinstance(args, ParserExit):
        await canvas_cmd.finish(args.message or "Invalid arguments")
    subcommand = args.subcommand
    handler = CANVAS_HANDLERS.get(subcommand)
    if handler is None:
        await canvas_cmd.finish(
            f"Unknown subcommand: {subcommand}\nAvailable: {', '.join(CANVAS_HANDLERS)}"
        )
    await handler()


get_driver().on_startup(check_canvas_access)
