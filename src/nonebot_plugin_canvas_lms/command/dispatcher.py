from argparse import Namespace
from typing import Annotated

from nonebot import logger
from nonebot.adapters import Event
from nonebot.adapters.qq import MessageSegment
from nonebot.exception import ActionFailed, NetworkError, ParserExit
from nonebot.params import ShellCommandArgs

from nonebot_plugin_canvas_lms.command.handler import SUBCOMMANDS
from nonebot_plugin_canvas_lms.command.registry import build_matcher
from nonebot_plugin_canvas_lms.core.errors import CanvasConfigError, CanvasError

canvas_cmd, HANDLERS = build_matcher(SUBCOMMANDS)


@canvas_cmd.handle()
async def _(
    args: Annotated[Namespace | ParserExit, ShellCommandArgs()],
    event: Event,
) -> None:
    """按子命令分发 ``/canvas <subcommand>``。"""
    if isinstance(args, ParserExit):
        await canvas_cmd.finish(args.message or "Invalid arguments")
    handler = HANDLERS.get(args.subcommand)
    if handler is None:
        await canvas_cmd.finish(
            f"Unknown subcommand: {args.subcommand}\nAvailable: {', '.join(HANDLERS)}"
        )
    try:
        result = await handler(args, event)
    except CanvasConfigError as error:
        logger.error(f"Canvas config invalid: {error}")
        await canvas_cmd.finish(str(error))
    except CanvasError as error:
        logger.warning(f"Canvas request failed: {error}")
        await canvas_cmd.finish(str(error))
    await canvas_cmd.send(result.message)
    for idx, data in enumerate(result.images, 1):
        try:
            await canvas_cmd.send(
                MessageSegment.file_image(data, f"canvas_body_{idx}.png")
            )
        except (ActionFailed, NetworkError) as e:
            logger.warning(f"Cannot send Canvas body image: {e}")
    await canvas_cmd.finish()
