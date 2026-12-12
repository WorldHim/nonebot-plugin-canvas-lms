from nonebot import get_driver

from nonebot_plugin_canvas_lms.api import ObjectType
from nonebot_plugin_canvas_lms.core.keyboard import ButtonEntry, CommandData


def _get_command_start() -> str:
    starts = get_driver().config.command_start
    if "/" in starts:
        return "/"
    return next((s for s in sorted(starts) if s), "")


def canvas_command(subcommand: str, *args: int | str) -> CommandData:
    return CommandData(
        prefix=_get_command_start(),
        subcommand=subcommand,
        args=tuple(str(a) for a in args),
    )


def build_command_entry(
    command: CommandData,
    *,
    label: str,
    visited_label: str | None = None,
    enter: bool = False,
    style: int = 1,
) -> ButtonEntry:
    return ButtonEntry(
        label=label,
        visited_label=visited_label or label,
        data=command,
        style=style,
        enter=enter,
    )


_SUBCOMMAND: dict[ObjectType, str] = {
    ObjectType.ASSIGNMENT: "assignment",
    ObjectType.ANNOUNCEMENT: "announcement",
}


def build_detail_entry(
    src: ObjectType,
    course_id: str,
    item_id: str,
    label: str,
) -> ButtonEntry | None:
    subcommand = _SUBCOMMAND.get(src)
    if subcommand is None:
        return None
    return build_command_entry(
        canvas_command(subcommand, course_id, item_id),
        label=f"🔍{label}",
        enter=True,
    )