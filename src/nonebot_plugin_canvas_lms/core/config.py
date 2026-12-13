from datetime import UTC, datetime, tzinfo
from itertools import pairwise
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from nonebot import logger
from nonebot.plugin import get_plugin_config
from pydantic import BaseModel, Field, HttpUrl, SecretStr, field_validator

from nonebot_plugin_canvas_lms.core.errors import CanvasConfigError

DEFAULT_REMIND_HOURS = [24, 12, 6, 3, 0]
DEFAULT_REMIND_GRACE_DAYS = 90


class Config(BaseModel):
    canvas_base_url: HttpUrl
    canvas_access_token: SecretStr
    tz: ZoneInfo | None = None
    canvas_poll_interval_minutes: int = Field(default=5, ge=1)
    canvas_remind_hours: list[int] = Field(
        default_factory=lambda: DEFAULT_REMIND_HOURS.copy()
    )
    canvas_remind_grace_days: int = Field(default=DEFAULT_REMIND_GRACE_DAYS, ge=0)
    canvas_menu_enabled: bool = True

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

    @field_validator("canvas_remind_hours")
    @classmethod
    def _check_remind_hours(cls, value: list[int]) -> list[int]:
        if not value:
            raise ValueError("CANVAS_REMIND_HOURS must not be empty")
        if any(hour < 0 for hour in value):
            raise ValueError("CANVAS_REMIND_HOURS must be non-negative")
        if any(a <= b for a, b in pairwise(value)):
            raise ValueError("CANVAS_REMIND_HOURS must be strictly descending")
        return value

    @property
    def timezone(self) -> tzinfo:
        """展示时间用的时区；``TZ`` 未设置或无效时使用系统本地时区。"""
        return self.tz or datetime.now().astimezone().tzinfo or UTC


def get_canvas_config() -> Config:
    """获取插件配置。

    :returns: 当前配置。
    :raise ConfigError: 配置项缺失。
    """
    config = get_plugin_config(Config)
    if not str(config.canvas_base_url).strip():
        raise CanvasConfigError("CANVAS_BASE_URL must not be empty")
    if not config.canvas_access_token.get_secret_value().strip():
        raise CanvasConfigError("CANVAS_ACCESS_TOKEN must not be empty")
    return config
