from dataclasses import dataclass
from enum import StrEnum


class ObjectType(StrEnum):
    COURSE = "course"
    ASSIGNMENT = "assignment"
    ANNOUNCEMENT = "announcement"


@dataclass(frozen=True, slots=True)
class ObjectSpec:
    title: str
    detail_subcommand: str | None = None
    list_subcommand: str | None = None
    attachable: bool = False


OBJECT_SPECS: dict[ObjectType, ObjectSpec] = {
    ObjectType.COURSE: ObjectSpec(
        title="📚 Courses",
        detail_subcommand="course",
        list_subcommand="courses",
    ),
    ObjectType.ASSIGNMENT: ObjectSpec(
        title="📝 Assignments",
        detail_subcommand="assignment",
        list_subcommand="assignments",
        attachable=True,
    ),
    ObjectType.ANNOUNCEMENT: ObjectSpec(
        title="📢 Announcements",
        detail_subcommand="announcement",
        list_subcommand="announcements",
        attachable=True,
    ),
}


def get_detail_subcommand(type: ObjectType) -> str:
    sub = OBJECT_SPECS[type].detail_subcommand
    if sub is None:
        raise ValueError(f"{type} has no detail subcommand")
    return sub


def get_list_subcommand(type: ObjectType) -> str:
    sub = OBJECT_SPECS[type].list_subcommand
    if sub is None:
        raise ValueError(f"{type} has no list subcommand")
    return sub
