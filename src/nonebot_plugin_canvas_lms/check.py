from nonebot import logger

from nonebot_plugin_canvas_lms.api.user import get_current_user
from nonebot_plugin_canvas_lms.core.config import CanvasConfigError, get_canvas_config
from nonebot_plugin_canvas_lms.core.errors import (
    CanvasAuthError,
    CanvasError,
    CanvasUnavailableError,
)


async def check_canvas_token() -> None:
    """检查 Canvas Access Token 有效性。

    :raise RuntimeError: Access Token 无效。
    """
    try:
        user = await get_current_user(get_canvas_config())
    except CanvasConfigError as e:
        raise RuntimeError(str(e)) from e
    except CanvasUnavailableError as e:
        logger.warning(f"Skipping Canvas token validation: {e}")
        return
    except CanvasAuthError as e:
        raise RuntimeError(str(e)) from e
    except CanvasError as e:
        raise RuntimeError(f"Canvas token check failed: {e}") from e

    logger.info(f"Canvas token check passed: {user.name} (id={user.id})")
