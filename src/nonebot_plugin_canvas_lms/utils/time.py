from datetime import datetime, timezone, tzinfo, UTC


def format_date(date: str | None, tz: tzinfo, fmt: str) -> str:
    """把 ISO8601 格式时间转换为指定时区的易读时间。

    :param date: ISO8601 格式时间。
    :param tz: 目标时区，通常来自环境变量 ``TZ``。
    :param fmt: 目标格式。
    :returns: 按照目标时区和格式转换后的时间。
    """
    if date is None:
        return "Unknown date"
    try:
        parsed = datetime.fromisoformat(date)
    except ValueError:
        return date
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed.astimezone(tz).strftime(fmt)
