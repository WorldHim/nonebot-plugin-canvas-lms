from dataclasses import dataclass
from enum import StrEnum

from nonebot_plugin_canvas_lms.api import ObjectType
from nonebot_plugin_canvas_lms.core.keyboard import ActionType, ButtonData, ButtonEntry

ATTACHMENT_PREFIX = "att"

class AttachmentSrc(StrEnum):
    ASSIGNMENT = ObjectType.ASSIGNMENT
    ANNOUNCEMENT = ObjectType.ANNOUNCEMENT


@dataclass(frozen=True, slots=True)
class AttachmentData:
    src: AttachmentSrc
    course_id: str
    item_id: str


def build_attachment_entry(
    data: AttachmentData,
    raw_label: str,
) -> ButtonEntry:
    return ButtonEntry(
        label=f"📦{raw_label}",
        visited_label=f"✅{raw_label}",
        data=ButtonData(
            prefix=ATTACHMENT_PREFIX,
            args=[data.src, data.course_id, data.item_id],
        ),
        type=ActionType.CALLBACK,
    )


def parse_attachment_data(data: ButtonData) -> AttachmentData | None:
    if not data or data.prefix != ATTACHMENT_PREFIX:
        return None
    if len(data.args) != 3:
        return None
    src, course_id, item_id = data.args
    try:
        return AttachmentData(AttachmentSrc(src), course_id, item_id)
    except ValueError:
        return None