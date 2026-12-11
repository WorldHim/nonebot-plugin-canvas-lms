from collections.abc import Awaitable, Callable

from nonebot import on_type
from nonebot.adapters.qq import Bot as QQBot
from nonebot.adapters.qq import InteractionCreateEvent
from nonebot.matcher import Matcher

from nonebot_plugin_canvas_lms.core.keyboard import ButtonData, parse_data
from nonebot_plugin_canvas_lms.core.keyboard.attachment import ATTACHMENT_PREFIX
from nonebot_plugin_canvas_lms.interactions.handler.attachment import (
    handle_attachment_button,
)

ButtonHandler = Callable[[QQBot, InteractionCreateEvent, Matcher, ButtonData], Awaitable[None]]
_BUTTON_HANDLERS: dict[str, ButtonHandler] = {
    ATTACHMENT_PREFIX: handle_attachment_button,
}


async def _handle_button_click(
    bot: QQBot,
    event: InteractionCreateEvent,
    matcher: Matcher,
) -> None:
    button_data = parse_data(event.data.resolved.button_data or "")
    if button_data.prefix in _BUTTON_HANDLERS:
        await bot.put_interaction(interaction_id=event.id, code=0)
        await _BUTTON_HANDLERS[button_data.prefix](bot, event, matcher, button_data)


def setup() -> None:
    att_matcher = on_type(InteractionCreateEvent, priority=10, block=False)
    att_matcher.append_handler(_handle_button_click)
