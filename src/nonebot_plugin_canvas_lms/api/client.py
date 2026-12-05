import asyncio
from collections.abc import Callable

from canvasapi import Canvas
from canvasapi.exceptions import (
    CanvasException,
    Forbidden,
    InvalidAccessToken,
    Unauthorized,
)

from nonebot_plugin_canvas_lms.core.config import Config
from nonebot_plugin_canvas_lms.core.errors import (
    CanvasAuthError,
    CanvasError,
    CanvasUnavailableError,
)

REQUEST_TIMEOUT = 15


_canvas: Canvas | None = None


def get_canvas(config: Config) -> Canvas:
    """获取与缓存 Canvas 客户端。
    
    :param config: 配置项。
    :returns: ``Canvas`` 实例。
    """
    global _canvas
    if _canvas is None:
        base_url = str(config.canvas_base_url).rstrip("/")
        token = config.canvas_access_token.get_secret_value().strip()
        _canvas = Canvas(base_url, token)
    return _canvas


async def run_canvas_call[T](
        canvas: Canvas,
        call: Callable[[Canvas], T],
        timeout: float = REQUEST_TIMEOUT,
) -> T:
    """在后台线程执行 Canvas 调用，并统一转换 canvasapi 异常。

    :param canvas: 使用的 ``Canvas`` 实例
    :param call: 接收 ``Canvas`` 客户端并返回结果的函数。
    :param timeout: 请求超时时限。
    :returns: ``call`` 的返回值。
    :raise CanvasAuthError: Access Token 无效或无权限。
    :raise CanvasUnavailableError: 请求超时或网络错误。
    :raise CanvasError: Canvas 返回其他错误。
    """
    try:
        return await asyncio.wait_for(
            asyncio.to_thread(call, canvas),
            timeout=timeout,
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
            "Canvas token is not allowed to access the requested resource"
        ) from error
    except CanvasException as error:
        raise CanvasError("Canvas request failed, please try again later") from error
    except OSError as error:
        raise CanvasUnavailableError(
            "Cannot reach Canvas, please try again later"
        ) from error
