import asyncio
import json
import os
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TypedDict

from nonebot_plugin_localstore import get_plugin_data_file

_lock = asyncio.Lock()


class CourseRecord(TypedDict):
    name: str | None
    course_code: str | None
    html_url: str | None
    id: int | None


class AssignmentRecord(TypedDict):
    name: str | None
    due_at: str | None
    html_url: str | None
    submission: dict[str, Any] | None
    points_possible: float | None
    grading_type: str | None
    has_file: bool | None
    if_reminded: list[bool]


class AnnouncementRecord(TypedDict):
    title: str | None
    read_state: str | None
    html_url: str | None
    has_file: bool | None


@dataclass(frozen=True, slots=True)
class FullRecord:
    courses: dict[str, CourseRecord]
    assignments: dict[str, dict[str, AssignmentRecord]]
    announcements: dict[str, dict[str, AnnouncementRecord]]

    def to_state(self) -> dict[str, Any]:
        return {
            "courses": self.courses,
            "assignments": self.assignments,
            "announcements": self.announcements,
        }



def _state_path() -> Path:
    return get_plugin_data_file("state.json")


def default_state() -> dict[str, Any]:
    """初始化本地状态。"""
    return {
        "initialized": False,
        "last_poll_at": None,
        "last_error": None,
        "courses": {},
        "assignments": {},
        "announcements": {},
        "files": {},
    }


def load_state() -> dict[str, Any]:
    """加载状态。
    
    :returns: 状态数据。
    """
    path = _state_path()
    if not path.exists():
        return default_state()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default_state()
    state = default_state()
    state.update(data)
    return state


def save_state(state: dict[str, Any]) -> None:
    """存储状态。
    
    :param state: 状态数据。
    """
    path = _state_path()
    tmp = path.parent / f"{path.name}.tmp"
    tmp.write_text(
        json.dumps(
            state,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )
    os.replace(tmp, path)


async def update_state[T](action: Callable[[dict[str, Any]], T]) -> T:
    """更新状态。
    
    :param action: 更新函数。
    :returns: ``action`` 的返回值。
    """
    async with _lock:
        state = load_state()
        result = action(state)
        save_state(state)
        return result
