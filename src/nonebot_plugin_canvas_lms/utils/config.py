from datetime import datetime, timezone, tzinfo
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from nonebot import logger
from nonebot.plugin import get_plugin_config
from pydantic import BaseModel, HttpUrl, SecretStr, field_validator


class Config(BaseModel):
    canvas_base_url: HttpUrl
    canvas_access_token: SecretStr
    tz: ZoneInfo | None = None
    """展示时间用的时区，由环境变量 ``TZ`` 直接解析。"""

    @field_validator("tz", mode="before")
    @classmethod
    def _fallback_tz(cls, value: object) -> object:
        if not isinstance(value, str):
            return value
        try:
            return ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError):
            logger.warning(f"Invalid TZ {value!r}, falling back to local timezone")
            return None

    @property
    def timezone(self) -> tzinfo:
        """展示时间用的时区；``TZ`` 未设置或无效时使用系统本地时区。"""
        return self.tz or datetime.now().astimezone().tzinfo or timezone.utc


class ConfigError(Exception):
    """Canvas 未配置完整。"""


def get_canvas_config() -> Config:
    """获取插件配置。

    :returns: 当前配置。
    :raise ConfigError: 配置项缺失。
    """
    config = get_plugin_config(Config)
    if not str(config.canvas_base_url).strip():
        raise ConfigError("CANVAS_BASE_URL must not be empty")
    if not config.canvas_access_token.get_secret_value().strip():
        raise ConfigError("CANVAS_ACCESS_TOKEN must not be empty")
    return config
