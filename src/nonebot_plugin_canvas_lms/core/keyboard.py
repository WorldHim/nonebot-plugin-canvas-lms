from typing import Any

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

# QQ 按钮组件最多支持 5 行；这里每行放 1 个按钮，对应某一条带附件的作业/公告
MAX_ROWS = 5


def build_attachment_keyboard(
    items: list[dict[str, Any]],
) -> MessageSegment | None:
    """为带附件的作业或公告列表生成按钮。"""
    rows: list[InlineKeyboardRow] = []

    for item in items:
        kind = item.get("kind")
        course_id = item.get("course_id")
        item_id = item.get("item_id")
        if not kind or not course_id or not item_id:
            continue

        idx = len(rows) + 1
        button = Button(
            id=str(idx),
            render_data=RenderData(
                label=f"{idx}.file",
                visited_label=f"✅{idx}.file",
                style=1,
            ),
            action=Action(
                type=1,
                permission=Permission(type=2),
                data=f"att:{kind}:{course_id}:{item_id}",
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
