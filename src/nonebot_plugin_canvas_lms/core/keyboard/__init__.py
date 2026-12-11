from dataclasses import dataclass
from enum import IntEnum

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


def build_keyboard(
    items: list[ButtonEntry],
) -> MessageSegment | None:
    """从按钮列表生成按钮消息。"""
    rows: list[InlineKeyboardRow] = []

    for idx, item in enumerate(items[:MAX_ROWS], 1):
        button = item.build_button(idx)
        rows.append(InlineKeyboardRow(buttons=[button]))

    if not rows:
        return None

    return MessageSegment.keyboard(
        MessageKeyboard(content=InlineKeyboard(rows=rows))
    )


def parse_data(data: str) -> ButtonData:
    """把 ``button_data`` 转成前缀与参数。"""
    prefix, _, rest = data.partition(":")
    return ButtonData(prefix=prefix, args=rest.split(":") if rest else [])