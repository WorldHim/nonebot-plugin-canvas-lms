import html
import re
from typing import Any

from canvasapi.assignment import Assignment
from canvasapi.discussion_topic import DiscussionTopic
from canvasapi.file import File

from nonebot_plugin_canvas_lms.api.client import get_canvas, run_canvas_call
from nonebot_plugin_canvas_lms.core.config import Config

# 允许直接发进 QQ 的单文件最大大小（默认 50 MB，你可以按需要改）
MAX_DIRECT_FILE_SIZE = 50 * 1024 * 1024
DOWNLOAD_TIMEOUT = 60.0

# 从 HTML 正文里匹配出类似 href="https://.../files/173439?...">名字</a>
_HTML_FILE_RE = re.compile(
    r'href="([^"]*?/files/(\d+)[^"]*)"[^>]*>(.*?)</a>',
    re.DOTALL,
)


def _clean_html_text(text: str) -> str:
    """去掉 HTML 标签，只留下纯文字作为文件名。"""
    plain = re.sub(r"<[^>]+>", "", html.unescape(text))
    return plain.strip()


def _extract_item_files(obj: Any, html_field: str) -> list[dict[str, Any]]:
    """同时从对象的 ``attachments`` 列表和 HTML 正文字段里找出全部附件。"""
    files: list[dict[str, Any]] = []
    seen_ids: set[int] = set()

    for item in getattr(obj, "attachments", None) or []:
        if not isinstance(item, dict):
            continue
        file_id = item.get("id")
        if isinstance(file_id, int):
            seen_ids.add(file_id)
        files.append({
            "file_id": file_id,
            "name": item.get("display_name") or item.get("filename") or "附件",
            "url": item.get("url") or item.get("html_url") or "",
            "size": item.get("size"),
        })

    body = getattr(obj, html_field, None) or ""
    for url, id_str, link_text in _HTML_FILE_RE.findall(body):
        file_id = int(id_str)
        if file_id in seen_ids:
            continue
        seen_ids.add(file_id)

        name = _clean_html_text(link_text)
        if not name or name.lower() == "link":
            name = f"file_{file_id}"

        files.append({
            "file_id": file_id,
            "name": name,
            "url": html.unescape(url),
            "size": None,
        })

    return files


def extract_assignment_files(assignment: Assignment) -> list[dict[str, Any]]:
    """从作业对象里找出所有附件"""
    return _extract_item_files(assignment, "description")


def extract_announcement_files(announcement: DiscussionTopic) -> list[dict[str, Any]]:
    """从公告对象里找出所有附件。"""
    return _extract_item_files(announcement, "message")


async def get_assignment_files(
    config: Config,
    course_id: int,
    assignment_id: int,
) -> list[dict[str, Any]]:
    """按课程 ID 和作业 ID 去 Canvas 查出这条作业的附件列表。"""
    canvas = get_canvas(config)
    assignment = await run_canvas_call(
        canvas,
        lambda c: c.get_course(course_id).get_assignment(assignment_id),
    )
    return _extract_item_files(assignment,"description")


async def get_announcement_files(
    config: Config,
    course_id: int,
    topic_id: int,
) -> list[dict[str, Any]]:
    """按课程 ID 和公告 ID 去 Canvas 查出这条公告的附件列表。"""
    canvas = get_canvas(config)
    topic = await run_canvas_call(
        canvas,
        lambda c: c.get_course(course_id).get_discussion_topic(topic_id),
    )
    return _extract_item_files(announcement,"message")


async def download_file_bytes(
    config: Config,
    file_id: int,
    max_bytes: int = MAX_DIRECT_FILE_SIZE,
) -> tuple[File, bytes | None]:
    """先看文件大小：没超过上限就下载字节数据；太大就只返回 File 对象，不下载。"""
    canvas = get_canvas(config)
    file_obj = await run_canvas_call(canvas, lambda c: c.get_file(file_id))

    size = getattr(file_obj, "size", None)
    if isinstance(size, int) and size > max_bytes:
        return file_obj, None

    data = await run_canvas_call(
        canvas,
        lambda _c: file_obj.get_contents(binary=True),
        timeout=DOWNLOAD_TIMEOUT,
    )
    if isinstance(data, str):
        data = data.encode("utf-8")
    if len(data) > max_bytes:
        return file_obj, None
    return file_obj, data
