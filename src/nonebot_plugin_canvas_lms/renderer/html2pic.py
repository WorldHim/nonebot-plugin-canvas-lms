import asyncio
import re
import struct
from html import unescape
from urllib.parse import urlsplit

from nonebot import logger

from ..api.file import download_file_bytes
from ..core.config import Config
from ..core.errors import CanvasError

MAX_HTML_CHARS = 20000
MAX_IMAGE_HEIGHT = 4096
MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_SOURCE_BYTES = 10 * 1024 * 1024

_PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

_DROP_BLOCK = re.compile(
    r"<(script|style|iframe|object)\b[^>]*>.*?</\1\s*>",
    re.IGNORECASE | re.DOTALL,
)
_DROP_TAG = re.compile(
    r"</?(?:script|style|iframe|object|embed|link)\b[^>]*>",
    re.IGNORECASE,
)
_IMG_TAG = re.compile(r"<img\b", re.IGNORECASE)
_TAG = re.compile(r"<[^>]+>")
_FILE_ID = re.compile(r"/files/(\d+)")

_STYLE = """
body {
  margin: 0;
  padding: 12px;
  font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC",
    "Source Han Sans SC", "WenQuanYi Micro Hei", sans-serif;
  font-size: 14px;
  line-height: 1.6;
  color: #1f2328;
  word-break: break-word;
}
img { max-width: 100%; height: auto; }
table { border-collapse: collapse; max-width: 100%; }
td, th { border: 1px solid #d0d7de; padding: 4px 6px; }
pre { white-space: pre-wrap; word-break: break-all; }
a { color: #0969da; }
"""


def _prepare_html(content: str | None) -> str:
    """清理正文 HTML 并截断到安全长度；无可见内容时返回空串。"""
    if not content:
        return ""
    cleaned = _DROP_BLOCK.sub("", content)
    cleaned = _DROP_TAG.sub("", cleaned)
    if len(cleaned) > MAX_HTML_CHARS:
        cut = cleaned.rfind(">", 0, MAX_HTML_CHARS)
        if cut == -1:
            return ""
        cleaned = f"{cleaned[: cut + 1]}<p>…</p>"
    if _IMG_TAG.search(cleaned):
        return cleaned.strip()
    text = unescape(_TAG.sub(" ", cleaned)).replace("\xa0", " ")
    return cleaned.strip() if text.strip() else ""


def _wrap_html(content: str) -> str:
    return (
        '<!DOCTYPE html><html><head><meta charset="utf-8">'
        f"<style>{_STYLE}</style></head><body>{content}</body></html>"
    )


def _origin(url: str) -> tuple[str, str, int | None]:
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError:
        return "", "", None
    if port is None:
        port = {"http": 80, "https": 443}.get(parts.scheme.lower())
    return parts.scheme.lower(), (parts.hostname or "").lower(), port


def _png_size(data: bytes) -> tuple[int, int] | None:
    if len(data) < 24 or not data.startswith(_PNG_SIGNATURE):
        return None
    if data[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", data[16:24])


async def render_body_image(
    content: str | None,
    *,
    config: Config,
    base_url: str | None = None,
) -> bytes | None:
    """把公告/作业正文 HTML 渲染成 PNG 图片。

    :param content: Canvas 正文原始 HTML。
    :param config: 配置项。
    :param base_url: 用于解析正文内相对链接的基准地址。
    :returns: PNG 图片字节；无可见内容、渲染失败或图片过大时返回 ``None``。
    """
    prepared = _prepare_html(content)
    if not prepared:
        return None

    from nonebot_plugin_htmlkit import data_scheme_img_fetcher, html_to_pic

    canvas_base = str(config.canvas_base_url).rstrip("/") + "/"
    resolved_base = base_url or canvas_base
    base_origin = _origin(canvas_base)
    cache: dict[int, asyncio.Future[bytes | None]] = {}

    async def download(file_id: int) -> bytes | None:
        try:
            _, data = await download_file_bytes(
                config, file_id, max_bytes=MAX_SOURCE_BYTES
            )
        except CanvasError as error:
            logger.warning(f"Cannot download Canvas body image {file_id}: {error}")
            return None
        return data

    async def fetch_image(url: str) -> bytes | None:
        if url.startswith("data:"):
            return await data_scheme_img_fetcher(url)
        if _origin(url) != base_origin:
            logger.debug(f"Skip external Canvas body image: {url}")
            return None
        match = _FILE_ID.search(urlsplit(url).path)
        if match is None:
            logger.debug(f"Skip Canvas body image without file id: {url}")
            return None
        file_id = int(match.group(1))
        task = cache.get(file_id)
        if task is None:
            task = asyncio.ensure_future(download(file_id))
            cache[file_id] = task
        return await asyncio.shield(task)

    try:
        data = await html_to_pic(
            _wrap_html(prepared),
            base_url=resolved_base,
            max_width=600,
            default_font_size=14,
            allow_refit=False,
            img_fetch_fn=fetch_image,
        )
    except (TimeoutError, RuntimeError, ValueError, OSError) as error:
        logger.warning(f"Cannot render Canvas body HTML: {error}")
        return None

    size = _png_size(data)
    if size is None:
        logger.warning("Canvas body renderer returned an invalid PNG")
        return None
    _, height = size
    if height > MAX_IMAGE_HEIGHT or len(data) > MAX_IMAGE_BYTES:
        logger.warning(
            f"Canvas body image too large: height={height}, bytes={len(data)}"
        )
        return None
    return data
