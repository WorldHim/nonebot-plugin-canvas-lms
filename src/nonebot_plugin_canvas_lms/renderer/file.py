from nonebot_plugin_canvas_lms.core.file import TreeNode

DIR_ICON = "📂"
FILE_ICON = "📄"
LOCK_ICON = "🔒"


def _render_node(node: TreeNode, depth: int) -> list[str]:
    icon = DIR_ICON if node.is_dir else FILE_ICON
    lock = LOCK_ICON if node.locked else ""
    indent = "  " * depth
    lines = [f"{indent}- {icon}{node.name}{lock}"]
    for c in node.children:
        lines += _render_node(c, depth + 1)
    return lines


def render_file_tree(roots: list[TreeNode]) -> str:
    """渲染文件树。

    :param roots: 根目录节点列表。
    :returns: 渲染后的文件树。
    """
    lines = []
    for node in roots:
        lines += _render_node(node, depth=0)
    return "\n".join(lines)
