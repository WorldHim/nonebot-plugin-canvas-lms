from collections.abc import Sequence

from canvasapi.course import Course

from nonebot_plugin_canvas_lms.core.store import CourseRecord


def _render_course(c: Course | CourseRecord) -> str:
    if isinstance(c, Course):
        return f"[{c.course_code} {c.name}]({c.html_url}) ({c.id})"
    return f"[{c['course_code']} {c['name']}]({c['html_url']}) ({c['id']})"


def render_courses(courses: Sequence[Course | CourseRecord]) -> list[str]:
    """渲染课程列表。

    :param assignment: 课程列表。
    :returns: 渲染后的课程列表。
    """
    if not courses:
        return ["Nothing there."]
    return [_render_course(c) for c in courses]
