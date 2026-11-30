import asyncio

from canvasapi import Canvas
from canvasapi.current_user import CurrentUser
from canvasapi.exceptions import (
    CanvasException,
    Forbidden,
    InvalidAccessToken,
    Unauthorized,
)
from nonebot import get_driver, logger
from nonebot.plugin import get_plugin_config, require
from pydantic import BaseModel, HttpUrl, SecretStr

require("nonebot_plugin_apscheduler")
require("nonebot_plugin_localstore")
from nonebot_plugin_apscheduler import scheduler


class Config(BaseModel):
    canvas_base_url: HttpUrl
    canvas_access_token: SecretStr


def get_canvas_config() -> Config:
    """获取插件配置。

    :returns: 相应配置。
    :raise ValueError: 配置项缺失。
    """
    config = get_plugin_config(Config)
    if not str(config.canvas_base_url).strip():
        raise ValueError("CANVAS_BASE_URL must not be empty")
    if not config.canvas_access_token.get_secret_value().strip():
        raise ValueError("CANVAS_ACCESS_TOKEN must not be empty")
    return config


def fetch_current_user(base_url: str, token: str) -> CurrentUser:
    """获取当前用户。

    :param base_url: Canvas API 地址。
    :param token: Canvas Access Token。
    :returns: 当前用户。
    """
    return Canvas(base_url, token).get_current_user()


async def check_canvas_access() -> None:
    """检查 Canvas Access Token 有效性。

    :raise RuntimeError: Access Token 无效。
    """
    config = get_canvas_config()
    base_url = str(config.canvas_base_url).rstrip("/")
    token = config.canvas_access_token.get_secret_value().strip()
    try:
        user = await asyncio.wait_for(
            asyncio.to_thread(fetch_current_user, base_url, token), timeout=15
        )
    except TimeoutError:
        logger.warning("Canvas token check timed out, skipping validation")
        return
    except (InvalidAccessToken, Unauthorized) as error:
        raise RuntimeError(
            "Canvas token is invalid or expired, please update CANVAS_ACCESS_TOKEN"
        ) from error
    except Forbidden as error:
        raise RuntimeError(
            "Canvas token is not allowed to access the current user"
        ) from error
    except CanvasException as error:
        raise RuntimeError(f"Canvas token check failed: {error}") from error
    except OSError as error:
        logger.warning(
            f"Cannot reach Canvas, skipping token validation: {type(error).__name__}"
        )
        return

    logger.info(f"Canvas token check passed: {user.name} (id={user.id})")


get_driver().on_startup(check_canvas_access)

