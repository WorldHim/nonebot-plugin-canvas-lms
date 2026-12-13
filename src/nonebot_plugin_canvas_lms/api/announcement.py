from canvasapi.discussion_topic import DiscussionTopic

from nonebot_plugin_canvas_lms.api.client import get_canvas, run_canvas_call
from nonebot_plugin_canvas_lms.core.config import Config


async def get_announcement(
    config: Config, course_id: int, topic_id: int
) -> DiscussionTopic | None:
    """获取指定公告。若不存在或不为公告则返回 ``None``。

    :param config: 配置项。
    :param course_id: 公告归属的课程。
    :param topic_id: 公告 ID。
    :returns: 公告类型。
    """
    canvas = get_canvas(config)
    course = await run_canvas_call(canvas, lambda canvas: canvas.get_course(course_id))
    topic = await run_canvas_call(
        canvas,
        lambda _canvas: course.get_discussion_topic(topic_id),
    )
    if not topic.is_announcement:
        return None
    return topic


async def list_announcements(config: Config, course_id: int) -> list[DiscussionTopic]:
    """列出指定课程公告。

    :param config: 配置项。
    :param course_ids: 待查询的课程列表。
    :returns: 公告列表。
    """
    canvas = get_canvas(config)
    course = await run_canvas_call(canvas, lambda canvas: canvas.get_course(course_id))
    return await run_canvas_call(
        canvas,
        lambda _canvas: list(course.get_discussion_topics(only_announcements=True)),
    )
