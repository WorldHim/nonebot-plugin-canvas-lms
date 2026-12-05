from canvasapi.course import Course


def render_courses(courses: list[Course]) -> str:
    """渲染课程列表。

    :param assignment: 课程列表。
    :returns: 渲染后的课程列表。
    """
    if not courses:
        return "Nothing there."
    return "\n".join(f"- [{c.name}]({c.html_url}) ({c.id})" for c in courses)
