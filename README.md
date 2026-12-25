> [!CAUTION]
> **This repository is no longer maintained.**
>
> Moved to [astrbot_plugin_canvas_lms](https://github.com/WorldHim/astrbot_plugin_canvas_lms)

<p align="center">
  <a href="https://nonebot.dev/"><img src="https://nonebot.dev/logo.png" width="200" height="200" alt="nonebot"></a>
</p>

<div align="center">

# nonebot-plugin-canvas-lms

[![python](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org)
[![uv](https://img.shields.io/badge/package%20manager-uv-black?style=flat-square&logo=uv)](https://github.com/astral-sh/uv)
<br/>
[![ruff](https://img.shields.io/badge/code%20style-ruff-black?style=flat-square&logo=ruff)](https://github.com/astral-sh/ruff)
[![wakatime](https://wakatime.com/badge/github/WorldHim/nonebot-plugin-canvas-lms.svg)](https://wakatime.com/@WorldHim/projects/gnbnueshlc)

_Query Canvas courses, assignments, announcements, and files from QQ, and push updates and deadline reminders_

</div>

## Usage

| Command | Description |
| --- | --- |
| /canvas user | Show the current Canvas account |
| /canvas courses | List courses |
| /canvas course <course_id> | Show course detail |
| /canvas assignments <course_id> [--bucket ...] | List assignments of a course |
| /canvas assignment <course_id> <assignment_id> | Show assignment detail|
| /canvas announcements <course_id> | List announcements of a course |
| /canvas announcement <course_id> <topic_id> | Show announcement detail |
| /canvas todo | Show the todo list |
| /canvas files <course_id> | Show the course file tree |
| /canvas subscribe | Subscribe to Canvas updates |
| /canvas unsubscribe | Unsubscribe from Canvas updates |
| /canvas refresh | Trigger a poll manually |

### `--bucket`

Filters `/canvas assignments` by due date and submission status. Defaults to `all`.

| Value | Description |
| --- | --- |
| `all` | Every assignment (no `bucket` is sent to Canvas) |
| `past` | Has a due date that has already passed |
| `overdue` | Past due, still submittable, and not submitted or graded |
| `undated` | Has no due date |
| `ungraded` | Submitted and waiting to be graded |
| `unsubmitted` | Expects a submission and has not been submitted or graded |
| `upcoming` | Due within the next 7 days |
| `future` | Due now or later, including assignments without a due date |

## Configuration

```dotenv
CANVAS_BASE_URL=
CANVAS_ACCESS_TOKEN=
TZ=Asia/Shanghai
# CANVAS_POLL_INTERVAL_MINUTES=5
# CANVAS_REMIND_HOURS=[24,12,6,3,0]
# CANVAS_REMIND_GRACE_DAYS=90
# CANVAS_MENU_ENABLED=true
```
