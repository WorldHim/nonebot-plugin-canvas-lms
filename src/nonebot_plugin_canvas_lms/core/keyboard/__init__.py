from dataclasses import dataclass
from enum import IntEnum

from nonebot import logger
from nonebot.adapters.qq import MessageSegment
from nonebot.adapters.qq.models import (
    Action,
    Button,
    InlineKeyboard,
    InlineKeyboardRow,
    MessageKeyboard,
    Permission,
    RenderData,
)

# QQ 最大 10x5
MAX_ROWS = 5
MAX_COLUMNS = 10


class ActionType(IntEnum):
    REDIRECT = 0
    CALLBACK = 1
    COMMAND = 2


@dataclass(frozen=True, slots=True)
class ButtonData:
    prefix: str
    args: list[str]

    def __str__(self) -> str:
        return ":".join([self.prefix] + self.args)


@dataclass(frozen=True, slots=True)
class ButtonEntry:
    label: str
    visited_label: str
    data: ButtonData
    type: ActionType
    style: int = 1
    enter: bool | None = None

    def build_button(self, idx: int) -> Button:
        return Button(
            id=str(idx),
            render_data=RenderData(
                label=self.label,
                visited_label=self.visited_label,
                style=self.style,
            ),
            action=Action(
                type=self.type,
                permission=Permission(type=2),
                data=str(self.data),
                enter=self.enter,
                unsupport_tips="unsupport qq version",
            ),
        )


def _split_rows(items: list[ButtonEntry], columns: int) -> list[list[ButtonEntry]]:
    return [
        items[i:i + columns]
        for i in range(0, len(items), columns)
    ]


def build_keyboard(
    items: list[ButtonEntry],
    columns: int = 1
) -> MessageSegment | None:
    """从按钮列表生成按钮消息。"""
    if len(items) > MAX_ROWS * columns:
        logger.warning(f"Too many buttons ({len(items)}): limited to {MAX_ROWS * columns}")
        items = items[:MAX_ROWS * columns]
    button_rows = _split_rows(items, columns)
    rows: list[InlineKeyboardRow] = []

    for ri, button_row in enumerate(button_rows, 1):
        row = []
        for ci, button in enumerate(button_row, 1):
            row.append(button.build_button(ri * ci))
        rows.append(InlineKeyboardRow(buttons=row))

    if not rows:
        return None
    return MessageSegment.keyboard(
        MessageKeyboard(content=InlineKeyboard(rows=rows))
    )


def parse_data(data: str) -> ButtonData:
    """把 ``button_data`` 转成前缀与参数。"""
    prefix, _, rest = data.partition(":")
    return ButtonData(prefix=prefix, args=rest.split(":") if rest else [])