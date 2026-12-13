from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING

from nonebot import get_driver, logger
from nonebot.adapters import Bot as BaseBot  # noqa: TC002 - NoneBot resolves hook annotations at runtime
from nonebot.adapters.qq import Bot
from nonebot.adapters.qq.exception import ActionFailed, NetworkError
from nonebot.plugin import get_plugin_config
from nonebot_plugin_localstore import get_plugin_cache_file

from nonebot_plugin_canvas_lms.core.config import Config
from nonebot_plugin_canvas_lms.core.keyboard.command import get_command_start
from nonebot_plugin_canvas_lms.menu.api import as_menu_bot
from nonebot_plugin_canvas_lms.menu.schema import Menu, build_menu

if TYPE_CHECKING:
    from pathlib import Path

_CACHE_NAME = "menu.json"


class MenuSyncStatus(StrEnum):
    SYNCED = "synced"
    UNCHANGED = "unchanged"
    DISABLED = "disabled"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class MenuSyncResult:
    status: MenuSyncStatus
    version: int | None = None
    error: str | None = None


def _cache_path() -> Path:
    return get_plugin_cache_file(_CACHE_NAME)


def _fingerprint(menu: Menu) -> str:
    payload = json.dumps(menu.to_dict(), ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _load_cached_fingerprint() -> str | None:
    path = _cache_path()
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    value = data.get("fingerprint")
    return value if isinstance(value, str) else None


def _save_cached_fingerprint(fingerprint: str, version: int) -> None:
    _cache_path().write_text(
        json.dumps({"fingerprint": fingerprint, "version": version}, indent=2),
        encoding="utf-8",
    )


def current_menu() -> Menu:
    """按当前配置构建菜单。"""
    return build_menu(get_command_start())


async def sync_menu(bot: Bot) -> MenuSyncResult:
    """把菜单同步到 QQ 平台。

    菜单内容由代码决定，指纹未变化时跳过请求，避免重连触发 5 QPM 限流。

    :param bot: 已连接的 QQ Bot。
    :returns: 同步结果。
    """
    if not get_plugin_config(Config).canvas_menu_enabled:
        logger.debug("Canvas menu disabled, skip syncing")
        return MenuSyncResult(status=MenuSyncStatus.DISABLED)

    menu = current_menu()
    fingerprint = _fingerprint(menu)
    if _load_cached_fingerprint() == fingerprint:
        logger.debug("Canvas menu unchanged, skip syncing")
        return MenuSyncResult(status=MenuSyncStatus.UNCHANGED)

    try:
        version = await as_menu_bot(bot).put_menu(menu=menu.to_dict())
    except (ActionFailed, NetworkError) as error:
        logger.warning(f"Canvas menu sync failed: {error}")
        return MenuSyncResult(status=MenuSyncStatus.FAILED, error=str(error))

    _save_cached_fingerprint(fingerprint, version)
    logger.info(f"Canvas menu synced, version={version}")
    return MenuSyncResult(status=MenuSyncStatus.SYNCED, version=version)


def setup() -> None:
    """注册 Bot 连接时的菜单同步钩子。"""
    driver = get_driver()

    @driver.on_bot_connect
    async def _sync_menu_on_connect(bot: BaseBot) -> None:
        if not isinstance(bot, Bot):
            return
        await sync_menu(bot)
