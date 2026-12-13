import html
import re
from dataclasses import dataclass

from canvasapi.assignment import Assignment
from canvasapi.discussion_topic import DiscussionTopic
from canvasapi.file import File

from nonebot_plugin_canvas_lms.api.client import get_canvas, run_canvas_call
from nonebot_plugin_canvas_lms.core.config import Config
from nonebot_plugin_canvas_lms.core.file import TreeNode, build_file_tree

MAX_DIRECT_FILE_SIZE = 50 * 1024 * 1024
DOWNLOAD_TIMEOUT = 60.0

_HTML_FILE_REGEX = re.compile(
    r'href="([^"]*?/files/(\d+)[^"]*)"[^>]*>(.*?)</a>',
    re.DOTALL,
)


@dataclass(frozen=True, slots=True)
class FileInfo:
    file_id: int
    name: str
    url: str
    size: int | None


def _clean_html_text(text: str) -> str:
    """去掉 HTML 标签，只留下纯文字作为文件名。

    :param text:
    """
    plain = re.sub(r"<[^>]+>", "", html.unescape(text))
    return plain.strip()


def _extract_item_files(
    obj: Assignment | DiscussionTopic,
    html_field: str,
) -> list[FileInfo]:
    """从对象的 ``attachments`` 列表和 HTML 正文字段中匹配全部附件。

    :param obj: 待查找对象。
    :param html_field: 待查找字段名。
    :returns: 附件列表。
    """
    files: list[FileInfo] = []
    seen_ids: set[int] = set()

    for item in getattr(obj, "attachments", None) or []:
        if not isinstance(item, dict):
            continue
        file_id = item.get("id", -1)
        seen_ids.add(file_id)
        files.append(
            FileInfo(
                file_id=file_id,
                name=item.get("display_name") or item.get("filename") or "附件",
                url=item.get("url") or "",
                size=item.get("size"),
            )
        )

    body = getattr(obj, html_field, None) or ""
    for url, id_str, link_text in _HTML_FILE_REGEX.findall(body):
        file_id = int(id_str)
        if file_id in seen_ids:
            continue
        seen_ids.add(file_id)

        name = _clean_html_text(link_text)
        if not name or name.lower() == "link":
            name = f"file_{file_id}"

        files.append(
            FileInfo(
                file_id=file_id,
                name=name,
                url=html.unescape(url),
                size=None,
            )
        )

    return files


def extract_assignment_files(assignment: Assignment) -> list[FileInfo]:
    """从作业对象里找出所有附件。

    :param assignent: 作业对象。
    :returns: 附件列表。
    """
    return _extract_item_files(assignment, "description")


def extract_announcement_files(announcement: DiscussionTopic) -> list[FileInfo]:
    """从公告对象里找出所有附件。

    :param assignent: 公告对象。
    :returns: 附件列表。
    """
    return _extract_item_files(announcement, "message")


async def get_assignment_files(
    config: Config,
    course_id: int,
    assignment_id: int,
) -> list[FileInfo]:
    """按课程 ID 和作业 ID 查找附件列表。

    :param config: 配置项。
    :param course_id: 课程 ID。
    :param assignment_id: 作业 ID。
    :returns: 附件列表。
    """
    canvas = get_canvas(config)
    assignment = await run_canvas_call(
        canvas,
        lambda c: c.get_course(course_id).get_assignment(assignment_id),
    )
    return extract_assignment_files(assignment)


async def get_announcement_files(
    config: Config,
    course_id: int,
    topic_id: int,
) -> list[FileInfo]:
    """按课程 ID 和公告 ID 去 Canvas 查出这条公告的附件列表。

    :param config: 配置项。
    :param course_id: 课程 ID。
    :param topic_id: 公告 ID。
    :returns: 附件列表。
    """
    canvas = get_canvas(config)
    topic = await run_canvas_call(
        canvas,
        lambda c: c.get_course(course_id).get_discussion_topic(topic_id),
    )
    return extract_announcement_files(topic)


async def get_course_files(
    config: Config,
    course_id: int,
) -> list[TreeNode]:
    """获取文件树。

    :param config: 配置项。
    :course_id: 课程 ID。
    :returns: 文件树，根目录节点列表。
    """
    canvas = get_canvas(config)
    folders = await run_canvas_call(
        canvas, lambda canvas: canvas.get_course(course_id).get_folders()
    )
    files = await run_canvas_call(
        canvas, lambda canvas: canvas.get_course(course_id).get_files()
    )
    return build_file_tree(folders, files)


async def download_file_bytes(
    config: Config,
    file_id: int,
    max_bytes: int = MAX_DIRECT_FILE_SIZE,
) -> tuple[File, bytes | None]:
    """下载文件。

    :param config: 配置项。
    :file_id: 文件 ID。
    :max_bytes: 下载大小阈值，超过则不下载。
    :returns: 文件对象。
    """
    canvas = get_canvas(config)
    file = await run_canvas_call(canvas, lambda canvas: canvas.get_file(file_id))

    size = getattr(file, "size", None)
    if isinstance(size, int) and size > max_bytes:
        return file, None

    data = await run_canvas_call(
        canvas,
        lambda _canvas: file.get_contents(binary=True),
        timeout=DOWNLOAD_TIMEOUT,
    )
    if isinstance(data, str):
        data = data.encode("utf-8")
    if len(data) > max_bytes:
        return file, None
    return (file, data)
