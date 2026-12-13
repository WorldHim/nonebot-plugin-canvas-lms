from dataclasses import dataclass

from nonebot_plugin_canvas_lms.core.keyboard import ButtonEntry, CallbackData
from nonebot_plugin_canvas_lms.core.obj_type import OBJECT_SPECS, ObjectType

ATTACHMENT_PREFIX = "att"


@dataclass(frozen=True, slots=True)
class AttachmentData:
    src: ObjectType
    course_id: str
    item_id: str


def build_attachment_entry(
    data: AttachmentData,
    raw_label: str,
) -> ButtonEntry:
    return ButtonEntry(
        label=f"📦 {raw_label}",
        visited_label=f"✅ {raw_label}",
        data=CallbackData(
            prefix=ATTACHMENT_PREFIX,
            args=(data.src, data.course_id, data.item_id),
        ),
    )


def parse_attachment_data(data: CallbackData) -> AttachmentData | None:
    if not data or data.prefix != ATTACHMENT_PREFIX:
        return None
    if len(data.args) != 3:
        return None
    type, course_id, item_id = data.args
    try:
        parsed = ObjectType(type)
    except ValueError:
        return None
    if not OBJECT_SPECS[parsed].attachable:
        return None
    return AttachmentData(parsed, course_id, item_id)
