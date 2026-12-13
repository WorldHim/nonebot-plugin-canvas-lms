from nonebot import get_driver

from nonebot_plugin_canvas_lms.core.keyboard import ButtonEntry, CommandData
from nonebot_plugin_canvas_lms.core.obj_type import (
    ObjectType,
    get_detail_subcommand,
    get_list_subcommand,
)


def get_command_start() -> str:
    """获取当前生效的命令前缀。"""
    starts = get_driver().config.command_start
    if "/" in starts:
        return "/"
    return next((s for s in sorted(starts) if s), "")


def canvas_command(subcommand: str, *args: int | str | None) -> CommandData:
    return CommandData(
        prefix=get_command_start(),
        subcommand=subcommand,
        args=tuple(str(a) for a in args if a is not None),
    )


def detail_command(
    type: ObjectType, course_id: int | str, item_id: int | str | None = None
) -> CommandData:
    return canvas_command(get_detail_subcommand(type), course_id, item_id)


def list_command(type: ObjectType, course_id: int | str | None = None) -> CommandData:
    return canvas_command(get_list_subcommand(type), course_id)


def build_command_entry(
    command: CommandData,
    *,
    label: str,
    visited_label: str | None = None,
    enter: bool = True,
    style: int = 1,
) -> ButtonEntry:
    return ButtonEntry(
        label=label,
        visited_label=visited_label or label,
        data=command,
        style=style,
        enter=enter,
    )
