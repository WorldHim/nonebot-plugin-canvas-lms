from __future__ import annotations

from typing import Any, Protocol, cast

from nonebot.adapters.qq import Bot
from nonebot.adapters.qq.utils import API
from nonebot.drivers import Request


class MenuBot(Protocol):
    """扩展了自定义菜单接口的 QQ Bot。"""

    async def put_menu(self, *, menu: dict[str, Any]) -> int: ...


def as_menu_bot(bot: Bot) -> MenuBot:
    """把 QQ Bot 视为支持菜单接口的对象。"""
    return cast("MenuBot", bot)


@API
async def _put_menu(self: Bot, *, menu: dict[str, Any]) -> int:
    """修改全局自定义菜单，返回新的菜单版本号。"""
    request = Request(
        "PUT",
        self.adapter.get_api_base().joinpath("v2", "menu"),
        json={"menu": menu},
    )
    data = await self._request(request)
    return int(data["version"])


def install() -> None:
    """把菜单接口挂到 QQ Bot 上，使其可通过 ``bot.call_api`` 调用。"""
    _put_menu.__set_name__(Bot, "put_menu")
    Bot.put_menu = _put_menu  # type: ignore[attr-defined]


install()
