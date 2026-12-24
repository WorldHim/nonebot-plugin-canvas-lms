from argparse import Namespace
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass, field

from nonebot import on_shell_command
from nonebot.adapters import Event
from nonebot.adapters.qq import Message
from nonebot.matcher import Matcher
from nonebot.rule import ArgumentParser

ArgumentsAdder = Callable[[ArgumentParser], None]


@dataclass(frozen=True, slots=True)
class CommandReply:
    message: Message
    images: list[bytes] = field(default_factory=list)


Handler = Callable[[Namespace, Event], Awaitable[CommandReply]]


@dataclass(frozen=True, slots=True)
class SubCommand:
    name: str
    help: str
    handler: Handler
    add_arguments: ArgumentsAdder | None = None


def build_matcher(
    subcommands: Sequence[SubCommand],
    default: str = "user",
) -> tuple[type[Matcher], dict[str, Handler]]:
    """构建 ``/canvas`` 命令及其子命令分发表。

    :param subcommands: 子命令声明列表。
    :param default: 未指定子命令时使用的默认子命令。
    :returns: 命令 matcher 与 ``子命令名 -> 处理函数`` 的映射。
    """
    parser = ArgumentParser("canvas")
    subparsers = parser.add_subparsers(dest="subcommand")
    for subcommand in subcommands:
        subparser = subparsers.add_parser(subcommand.name, help=subcommand.help)
        if subcommand.add_arguments is not None:
            subcommand.add_arguments(subparser)
    parser.set_defaults(subcommand=default)
    matcher = on_shell_command("canvas", parser=parser, priority=10, block=True)
    return matcher, {subcmd.name: subcmd.handler for subcmd in subcommands}
