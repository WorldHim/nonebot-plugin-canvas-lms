from nonebot.adapters.qq import Bot as QQBot
from nonebot.adapters.qq import InteractionCreateEvent, MessageSegment
from nonebot.adapters.qq.models import Media
from nonebot.matcher import Matcher

from nonebot_plugin_canvas_lms.api.file import (
    download_file_bytes,
    get_announcement_files,
    get_assignment_files,
)
from nonebot_plugin_canvas_lms.core.config import get_canvas_config
from nonebot_plugin_canvas_lms.core.keyboard import ButtonData
from nonebot_plugin_canvas_lms.core.keyboard.attachment import (
    AttachmentSrc,
    parse_attachment_data,
)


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


async def handle_attachment_button(
    bot: QQBot,
    event: InteractionCreateEvent,
    matcher: Matcher,
    button_data: ButtonData,
) -> None:
    config = get_canvas_config()
    att_data = parse_attachment_data(button_data)
    if att_data is None:
        await matcher.finish()
        return
    if att_data.src == AttachmentSrc.ASSIGNMENT:
        files = await get_assignment_files(config, int(att_data.course_id), int(att_data.item_id))
    elif att_data.src == AttachmentSrc.ANNOUNCEMENT:
        files = await get_announcement_files(config, int(att_data.course_id), int(att_data.item_id))

    for seq, item in enumerate(files, 1):
        file, data = await download_file_bytes(config, item.file_id)

        if data is None:
            await matcher.send(MessageSegment.markdown(
                f"[📎{file.display_name}]({file.url})"
            ))
        else:
            await _send_file(bot, event, file.display_name, data, seq)

    await matcher.finish()