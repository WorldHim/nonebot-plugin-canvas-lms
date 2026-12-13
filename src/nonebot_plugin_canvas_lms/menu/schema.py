from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

MAX_ITEMS = 10
MAX_SUB_ITEMS = 5
MAX_ITEM_NAME = 10
MAX_SUB_ITEM_NAME = 14


class MenuValidationError(ValueError):
    """菜单配置不合法。"""


class MenuItemType(StrEnum):
    SWITCH = "switch"
    SEND_MESSAGE = "send_message"
    LINK = "link"
    MENU = "menu"


class SubMenuItemType(StrEnum):
    SEND_MESSAGE = "send_message"
    LINK = "link"


def display_width(text: str) -> int:
    """按 QQ 的计法计算字符宽度：全角字符算 2，其余算 1。"""
    return sum(
        2 if unicodedata.east_asian_width(char) in {"W", "F"} else 1 for char in text
    )


def _check_name(name: str, limit: int, label: str) -> None:
    if not name:
        msg = f"{label} name must not be empty"
        raise MenuValidationError(msg)
    if display_width(name) > limit:
        msg = f"{label} name {name!r} exceeds {limit} chars"
        raise MenuValidationError(msg)


def _check_link(link: str | None, label: str) -> None:
    if not link:
        msg = f"{label} requires link"
        raise MenuValidationError(msg)
    if not link.startswith("https://"):
        msg = f"{label} link must start with https://"
        raise MenuValidationError(msg)


@dataclass(frozen=True, slots=True)
class Switch:
    switch_id: str
    default: bool = False

    def __post_init__(self) -> None:
        if not self.switch_id:
            msg = "switch_id must not be empty"
            raise MenuValidationError(msg)

    def to_dict(self) -> dict[str, Any]:
        return {"switch_id": self.switch_id, "default": self.default}


@dataclass(frozen=True, slots=True)
class SubMenuItem:
    name: str
    kind: SubMenuItemType
    send_message: str | None = None
    link: str | None = None

    def __post_init__(self) -> None:
        _check_name(self.name, MAX_SUB_ITEM_NAME, "sub menu item")
        if self.kind is SubMenuItemType.SEND_MESSAGE:
            if not self.send_message:
                msg = "sub menu item requires send_message"
                raise MenuValidationError(msg)
        else:
            _check_link(self.link, "sub menu item")

    def to_dict(self) -> dict[str, Any]:
        data: dict[str, Any] = {"name": self.name, "type": self.kind.value}
        if self.kind is SubMenuItemType.SEND_MESSAGE:
            data["send_message"] = self.send_message
        else:
            data["link"] = self.link
        return data


@dataclass(frozen=True, slots=True)
class MenuItem:
    name: str
    kind: MenuItemType
    send_message: str | None = None
    link: str | None = None
    switch: Switch | None = None
    sub_menu_items: tuple[SubMenuItem, ...] = ()

    def __post_init__(self) -> None:
        _check_name(self.name, MAX_ITEM_NAME, "menu item")
        if self.kind is MenuItemType.SEND_MESSAGE:
            if not self.send_message:
                msg = "menu item requires send_message"
                raise MenuValidationError(msg)
        elif self.kind is MenuItemType.LINK:
            _check_link(self.link, "menu item")
        elif self.kind is MenuItemType.SWITCH:
            if self.switch is None:
                msg = "menu item requires switch"
                raise MenuValidationError(msg)
        else:
            if not self.sub_menu_items:
                msg = "menu item requires sub_menu_items"
                raise MenuValidationError(msg)
            if len(self.sub_menu_items) > MAX_SUB_ITEMS:
                msg = f"sub menu items exceed {MAX_SUB_ITEMS}"
                raise MenuValidationError(msg)

    def to_dict(self) -> dict[str, Any]:
        data: dict[str, Any] = {"name": self.name, "type": self.kind.value}
        if self.kind is MenuItemType.SEND_MESSAGE:
            data["send_message"] = self.send_message
        elif self.kind is MenuItemType.LINK:
            data["link"] = self.link
        elif self.kind is MenuItemType.SWITCH:
            data["switch"] = self.switch.to_dict() if self.switch else None
        else:
            data["sub_menu_items"] = [item.to_dict() for item in self.sub_menu_items]
        return data


@dataclass(frozen=True, slots=True)
class Menu:
    items: tuple[MenuItem, ...]

    def __post_init__(self) -> None:
        if len(self.items) > MAX_ITEMS:
            msg = f"menu items exceed {MAX_ITEMS}"
            raise MenuValidationError(msg)

    def to_dict(self) -> dict[str, Any]:
        return {"items": [item.to_dict() for item in self.items]}


def build_menu(command_start: str = "/") -> Menu:
    """构建单聊自定义菜单。

    菜单项只使用 ``send_message``，点击后把命令填入输入框，因此每项都必须
    在不带额外参数的情况下可用。

    :param command_start: 命令前缀。
    :returns: 菜单配置。
    """

    def canvas(subcommand: str) -> str:
        return f"{command_start}canvas {subcommand}"

    return Menu(
        items=(
            MenuItem(
                name="我的信息",
                kind=MenuItemType.SEND_MESSAGE,
                send_message=canvas("user"),
            ),
            MenuItem(
                name="待办",
                kind=MenuItemType.SEND_MESSAGE,
                send_message=canvas("todo"),
            ),
            MenuItem(
                name="课程列表",
                kind=MenuItemType.SEND_MESSAGE,
                send_message=canvas("courses"),
            ),
            MenuItem(
                name="订阅通知",
                kind=MenuItemType.SEND_MESSAGE,
                send_message=canvas("subscribe"),
            ),
            MenuItem(
                name="取消订阅",
                kind=MenuItemType.SEND_MESSAGE,
                send_message=canvas("unsubscribe"),
            ),
            MenuItem(
                name="刷新",
                kind=MenuItemType.SEND_MESSAGE,
                send_message=canvas("refresh"),
            ),
            MenuItem(
                name="更多",
                kind=MenuItemType.MENU,
                sub_menu_items=(
                    SubMenuItem(
                        name="帮助",
                        kind=SubMenuItemType.SEND_MESSAGE,
                        send_message=canvas("--help"),
                    ),
                ),
            ),
        )
    )
