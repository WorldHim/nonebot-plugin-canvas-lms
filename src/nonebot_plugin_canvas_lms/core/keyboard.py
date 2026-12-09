from dataclasses import dataclass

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


@dataclass(frozen=True, slots=True)
class ButtonEntry:
    label: str
    visited_label: str
    data: str
    style: int = 1


def build_keyboard(
    items: list[ButtonEntry],
) -> MessageSegment | None:
    """为带附件的作业或公告列表生成按钮。"""
    rows: list[InlineKeyboardRow] = []

    for item in items:
        idx = len(rows) + 1
        button = Button(
            id=str(idx),
            render_data=RenderData(
                label=item.label,
                visited_label=item.visited_label,
                style=item.style,
            ),
            action=Action(
                type=1,
                permission=Permission(type=2),
                data=item.data,
                unsupport_tips="unsupport qq version",
            ),
        )
        rows.append(InlineKeyboardRow(buttons=[button]))
        if len(rows) >= MAX_ROWS:
            break

    if not rows:
        return None

    return MessageSegment.keyboard(
        MessageKeyboard(content=InlineKeyboard(rows=rows))
    )
