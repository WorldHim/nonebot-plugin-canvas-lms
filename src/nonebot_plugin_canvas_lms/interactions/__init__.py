from nonebot import on_type
from nonebot.adapters.qq import Bot as QQBot
from nonebot.adapters.qq import InteractionCreateEvent, MessageSegment
from nonebot.adapters.qq.models import Media
from nonebot.matcher import Matcher

from nonebot_plugin_canvas_lms.api import (
    download_file_bytes,
    get_announcement_files,
    get_assignment_files,
)
from nonebot_plugin_canvas_lms.core.config import get_canvas_config


async def _send_file(
    bot: QQBot,
    event: InteractionCreateEvent,
    file_name: str,
    data: bytes,
    seq: int,
) -> None:
    if event.user_openid:
        media_info = await bot.post_c2c_upload(
            openid=event.user_openid,
            file_type=4,
            file_name=file_name,
            file_data=data,
            srv_send_msg=False,
        )
        if media_info.file_info:
            await bot.post_c2c_messages(
                openid=event.user_openid,
                msg_type=7,
                media=Media(file_info=media_info.file_info),
                event_id=event.event_id,
                msg_seq=seq,
            )
    elif event.group_openid:
        media_info = await bot.post_group_upload(
            group_openid=event.group_openid,
            file_type=4,
            file_name=file_name,
            file_data=data,
            srv_send_msg=False,
        )
        if media_info.file_info:
            await bot.post_group_messages(
                group_openid=event.group_openid,
                msg_type=7,
                media=Media(file_info=media_info.file_info),
                event_id=event.event_id,
                msg_seq=seq,
            )


async def _handle_attachment_click(
    bot: QQBot,
    event: InteractionCreateEvent,
    matcher: Matcher,
) -> None:
    button_data = event.data.resolved.button_data or ""
    if not button_data.startswith("att:"):
        return

    await bot.put_interaction(interaction_id=event.id, code=0)

    _att, kind, course_id, item_id = button_data.split(":")

    config = get_canvas_config()
    if kind == "assignment":
        files = await get_assignment_files(config, int(course_id), int(item_id))
    elif kind == "announcement":
        files = await get_announcement_files(config, int(course_id), int(item_id))

    for seq, item in enumerate(files, 1):
        file, data = await download_file_bytes(config, item["file_id"])

        if data is None:
            await matcher.send(MessageSegment.markdown(
                f"[📎{file.display_name}]({file.url})"
            ))
        else:
            await _send_file(bot, event, file.display_name, data, seq)

    await matcher.finish()


def setup() -> None:
    att_matcher = on_type(InteractionCreateEvent, priority=10, block=False)
    att_matcher.append_handler(_handle_attachment_click)
