import asyncio

from canvasapi import Canvas
from canvasapi.current_user import CurrentUser
from canvasapi.exceptions import (
    CanvasException,
    Forbidden,
    InvalidAccessToken,
    Unauthorized,
)

from nonebot_plugin_canvas_lms.config import Config


class CanvasError(Exception):
    """Canvas 访问失败。"""


class CanvasAuthError(CanvasError):
    """Access Token 无效或无权限，需要更新配置。"""


class CanvasUnavailableError(CanvasError):
    """Canvas 暂时不可用（超时或网络错误），可稍后重试。"""


def fetch_current_user(base_url: str, token: str) -> CurrentUser:
    """获取当前用户。

    :param base_url: Canvas API 地址。
    :param token: Canvas Access Token。
    :returns: 当前用户。
    """
    return Canvas(base_url, token).get_current_user()


async def get_current_user(config: Config) -> CurrentUser:
    """异步获取当前 Canvas 用户。

    :param config: 配置项。
    :returns: 当前用户。
    :raise CanvasAuthError: Access Token 无效或无权限。
    :raise CanvasUnavailableError: 请求超时或网络错误。
    :raise CanvasError: Canvas 返回其他错误。
    """
    base_url = str(config.canvas_base_url).rstrip("/")
    token = config.canvas_access_token.get_secret_value().strip()
    try:
        return await asyncio.wait_for(
            asyncio.to_thread(fetch_current_user, base_url, token), timeout=15
        )
    except TimeoutError as error:
        raise CanvasUnavailableError(
            "Canvas request timed out, please try again later"
        ) from error
    except (InvalidAccessToken, Unauthorized) as error:
        raise CanvasAuthError(
            "Canvas token is invalid or expired, please update CANVAS_ACCESS_TOKEN"
        ) from error
    except Forbidden as error:
        raise CanvasAuthError(
            "Canvas token is not allowed to access the current user"
        ) from error
    except CanvasException as error:
        raise CanvasError("Canvas request failed, please try again later") from error
    except OSError as error:
        raise CanvasUnavailableError(
            "Cannot reach Canvas, please try again later"
        ) from error
