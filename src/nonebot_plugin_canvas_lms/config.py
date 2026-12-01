from nonebot.plugin import get_plugin_config
from pydantic import BaseModel, HttpUrl, SecretStr


class Config(BaseModel):
    canvas_base_url: HttpUrl
    canvas_access_token: SecretStr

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
