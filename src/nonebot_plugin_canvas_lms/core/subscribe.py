import json
import os
from pathlib import Path
from typing import TypedDict

from nonebot_plugin_localstore import get_plugin_config_file


class Subscription(TypedDict):
    openid: str
    created_at: str


def _subscription_path() -> Path:
    return get_plugin_config_file("subscription.json")


def load_subscription() -> Subscription | None:
    """加载订阅。
    
    :returns: 订阅信息。
    """
    path = _subscription_path()
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    openid = data.get("openid")
    if not isinstance(openid, str):
        return None
    return Subscription(
        openid=openid,
        created_at=data.get("created_at", ""),
    )


def edit_subscription(subscription: Subscription | None):
    """写入订阅配置。

    :param subscription: 订阅信息；``None`` 视为取消订阅。
    """
    path = _subscription_path()
    if subscription is None:
        path.unlink(missing_ok=True)
        return
    tmp = path.parent / f"{path.name}.tmp"
    tmp.write_text(
        json.dumps(subscription, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    os.replace(tmp, path)
