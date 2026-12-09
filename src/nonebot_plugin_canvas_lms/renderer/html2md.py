import re

from markdownify import MarkdownConverter

MAX_BYTES = 1800

_LIST_LINE = re.compile(r"^( +)([-*+]|\d+\.) ")


class QQConverter(MarkdownConverter):
    """把 Canvas 的 HTML 正文转成 QQ Markdown 支持的子集。"""

    def convert_table(self, el, text, parent_tags):
        rows = []
        for tr in el.find_all("tr"):
            cells = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"])]
            if any(cells):
                rows.append("- " + " | ".join(cells))
        return "\n\n" + "\n".join(rows) + "\n\n" if rows else ""

    def convert_pre(self, el, text, parent_tags):
        body = (text or "").strip()
        if not body:
            return ""
        return "\n\n" + "\n".join(f"> {line}" for line in body.splitlines()) + "\n\n"

    def convert_hr(self, el, text, parent_tags):
        return "\n\n***\n\n"


def _widen_list_indent(markdown: str, width: int = 4) -> str:
    out = []
    for line in markdown.splitlines():
        m = _LIST_LINE.match(line)
        if m:
            spaces = len(m.group(1))
            level = max(1, spaces // 2)
            line = " " * (level * width) + line[spaces:]
        out.append(line)
    return "\n".join(out)


def html_to_markdown(html: str | None) -> str:
    if not html:
        return ""
    raw = QQConverter(
        heading_style="atx",
        bullets="-",
        strip=["img", "script", "style"],
        escape_asterisks=False,
        escape_underscores=False,
    ).convert(html)
    return _widen_list_indent(raw).strip()


def truncate_bytes(text: str, limit: int = MAX_BYTES) -> str:
    data = text.encode("utf-8")
    if len(data) <= limit:
        return text
    ellipsis = "..."
    budget = limit - len(ellipsis.encode("utf-8"))
    return data[:budget].decode("utf-8", "ignore").rstrip() + ellipsis
