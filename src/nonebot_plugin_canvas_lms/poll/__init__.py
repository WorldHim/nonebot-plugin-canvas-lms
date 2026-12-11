from nonebot import logger
from nonebot_plugin_apscheduler import scheduler

from nonebot_plugin_canvas_lms.core.config import get_canvas_config
from nonebot_plugin_canvas_lms.poll.runner import run_poll


def setup() -> None:
    """注册 Canvas 定时轮询任务。"""
    interval = get_canvas_config().canvas_poll_interval_minutes
    scheduler.add_job(
        run_poll,
        "interval",
        minutes=interval,
        id="canvas_poll",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        misfire_grace_time=60,
    )
    logger.info(f"Canvas poll scheduled every {interval} minute(s)")
