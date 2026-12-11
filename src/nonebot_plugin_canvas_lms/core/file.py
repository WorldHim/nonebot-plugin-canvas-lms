from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Any


def format_filename(name: str) -> str:
    """将可能含有非法字符的原始文件名格式化成合法文件名。
    
    :param name: 原始文件名。
    :returns: 格式化结果。
    """
    name = re.sub(r'[\\/:*?"<>|\r\n\t]', "_", name)
    return name.strip()


@dataclass(slots=True)
class TreeNode:
    id: int
    name: str
    parent_id: int | None = None
    size: int | None = None
    locked: bool = False
    parent: TreeNode | None = None
    children: list[TreeNode] = field(default_factory=list)
    is_dir: bool = False

    @property
    def is_root(self) -> bool:
        return self.parent_id is None

    @property
    def path(self) -> str:
        segments: list[str] = []
        node: TreeNode | None = self
        while node is not None:
            segments.append(node.name)
            node = node.parent
        segments.reverse()
        return "/".join(segments)


def build_file_tree(folders: Iterable[Any], files: Iterable[Any]) -> list[TreeNode]:
    """使用 Canvas API 返回的 folders 和 files 建文件树。

    :param folders: ``list[Folder]`` 类型的文件夹列表。
    :param files: ``list[Files]`` 类型的文件列表。
    :returns: 根目录节点列表。
    """
    roots: list[TreeNode] = []
    nodes: dict[int, TreeNode] = {}

    for f in folders:
        nodes[f.id] = TreeNode(
            id = f.id,
            name = f.name,
            parent_id=f.parent_folder_id,
            is_dir=True,
        )

    for f in folders:
        parent_id = f.parent_folder_id
        if parent_id not in nodes:
            roots.append(nodes[f.id])
        else:
            nodes[parent_id].children.append(nodes[f.id])
            nodes[f.id].parent=nodes[parent_id]

    for f in files:
        node = TreeNode(
            id=f.id,
            name=f.display_name,
            parent_id=f.folder_id,
            size=f.size,
            locked=f.locked_for_user,
        )
        pid = node.parent_id
        if pid not in nodes:
            roots.append(node)
        else:
            nodes[pid].children.append(node)
            node.parent=nodes[pid]
    return roots
