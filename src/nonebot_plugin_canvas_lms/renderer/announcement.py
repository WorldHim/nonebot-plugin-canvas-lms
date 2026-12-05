from canvasapi.discussion_topic import DiscussionTopic


def render_announcements(announcements: list[DiscussionTopic ]) -> str:
    """渲染公告列表。

    :param announcements: 公告列表。
    :returns: 渲染后的公告列表。
    """
    if not announcements:
        return "Nothing there"
    return "\n".join(
        f"- {"🔔" if a.read_state != "read" else ""}"
        f"[{a.title}]({a.html_url})"
        for a in announcements
    )