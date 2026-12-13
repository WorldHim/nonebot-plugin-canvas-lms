from typing import Any


def get_field(obj: Any, key: str, default: Any = None) -> Any:
    """兼容 dict 与对象属性的字段获取。

    :param obj: 访问的对象。
    :param key: 字段名。
    :param default: 字段不存在时的默认值。
    :returns: 字段值。
    """
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)
