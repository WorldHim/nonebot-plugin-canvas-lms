from argparse import ArgumentParser, Namespace

from nonebot.adapters import Event
from nonebot.adapters.qq import Message, MessageSegment

from nonebot_plugin_canvas_lms.api.course import get_course, list_courses
from nonebot_plugin_canvas_lms.core.config import get_canvas_config
from nonebot_plugin_canvas_lms.renderer.course import render_course, render_courses


def parse_course(parser: ArgumentParser) -> None:
    parser.add_argument("course_id", type=int, help="the id of the course")


async def reply_course(args: Namespace, _event: Event):
    """回复指定课程的详细信息。"""
    config = get_canvas_config()
    course = await get_course(config, args.course_id)
    text = f"## {render_course(course, detailed=True)}"
    return Message(MessageSegment.markdown(text))

async def reply_courses(_args: Namespace, _event: Event) -> Message:
    """回复当前 Canvas 用户的课程列表。"""
    config = get_canvas_config()
    courses = await list_courses(config)
    return Message(MessageSegment.markdown(
        "# Courses\n" + "\n".join(
            f"- {c}" for c in render_courses(courses)
        )
    ))
