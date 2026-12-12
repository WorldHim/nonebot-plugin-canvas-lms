from collections.abc import Sequence

from canvasapi.course import Course

from nonebot_plugin_canvas_lms.core.store import CourseRecord
from nonebot_plugin_canvas_lms.core.utils import get_field


def render_course(
    c: Course | CourseRecord,
    detailed: bool = False,
) -> str:
    course_code = get_field(c, "course_code", "")
    name = get_field(c, "name", "")
    html_url = get_field(c, "html_url", "")
    id = get_field(c, "id", "")
    if not detailed:
        return f"[{course_code} {name}]({html_url}) ({id})"
    term = get_field(c, "term")
    teachers = get_field(c, "teachers")
    title = f"[{name}]({html_url})"
    body = "\n".join([
        f"Course code: {course_code}",
        f"Term: {term.get("name")}",
        f"Teachers: {", ".join(t.get("display_name") for t in teachers)}",
    ])
    return f"{title}\n\n{body}"


def render_courses(courses: Sequence[Course | CourseRecord]) -> list[str]:
    """渲染课程列表。

    :param assignment: 课程列表。
    :returns: 渲染后的课程列表。
    """
    if not courses:
        return ["Nothing there."]
    return [render_course(c) for c in courses]
