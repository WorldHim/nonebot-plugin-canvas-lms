from nonebot import get_driver

from nonebot_plugin_canvas_lms.core.keyboard import ButtonEntry, CommandData
from nonebot_plugin_canvas_lms.core.obj_type import (
    ObjectType,
    get_detail_subcommand,
    get_list_subcommand,
)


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


def detail_command(type: ObjectType, course_id: int | str, item_id: int | str) -> CommandData:
    """``/canvas assignment <course_id> <item_id>``"""
    return canvas_command(get_detail_subcommand(type), course_id, item_id)


def list_command(type: ObjectType, course_id: int | str) -> CommandData:
    """``/canvas assignments <course_id>``"""
    return canvas_command(get_list_subcommand(type), course_id)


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
