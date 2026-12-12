from nonebot import logger
from nonebot.adapters.qq import ActionFailed, InteractionCreateEvent
from nonebot.adapters.qq import Bot as QQBot
from nonebot.adapters.qq.models import Media, MessageMarkdown
from nonebot.matcher import Matcher

from nonebot_plugin_canvas_lms.api.file import (
    FileInfo,
    download_file_bytes,
    get_announcement_files,
    get_assignment_files,
)
from nonebot_plugin_canvas_lms.core.config import Config, get_canvas_config
from nonebot_plugin_canvas_lms.core.errors import CanvasError
from nonebot_plugin_canvas_lms.core.keyboard import CallbackData
from nonebot_plugin_canvas_lms.core.keyboard.attachment import parse_attachment_data
from nonebot_plugin_canvas_lms.core.obj_type import ObjectType


async def _upload_file(
    bot: QQBot,
    event: InteractionCreateEvent,
    file_name: str,
    data: bytes,
) -> str | None:
    openid = event.user_openid
    if openid is None:
        return None
    media_info = await bot.post_c2c_upload(
        openid=openid,
        file_type=4,
        file_name=file_name,
        file_data=data,
        srv_send_msg=False,
    )
    return media_info.file_info


async def _send_file(
    bot: QQBot,
    event: InteractionCreateEvent,
    file_info: str,
    seq: int,
) -> bool:
    openid = event.user_openid
    if openid is None:
        return False
    media = Media(file_info=file_info)
    try:
        await bot.post_c2c_messages(
            openid=openid,
            msg_type=7,
            media=media,
        )
        return True
    except ActionFailed as e:
        logger.warning(f"Active media message failed, retry as passive: {e}")
    try:
        await bot.post_c2c_messages(
            openid=openid,
            msg_type=7,
            media=media,
            event_id=event.event_id,
            msg_seq=seq,
        )
        return True
    except ActionFailed as e:
        logger.warning(f"Cannot send Canvas file: {e}")
        return False


async def _fallback_markdown(
    bot: QQBot,
    event: InteractionCreateEvent,
    seq: int,
    text: str,
) -> None:
    openid = event.user_openid
    if openid is None:
        return
    md = MessageMarkdown(content=text)
    try:
        await bot.post_c2c_messages(
            openid=openid,
            msg_type=2,
            markdown=md,
        )
        return
    except ActionFailed as error:
        logger.warning(f"Active markdown message failed, retry as passive: {error}")
    try:
        await bot.post_c2c_messages(
            openid=openid,
            msg_type=2,
            markdown=md,
            event_id=event.event_id,
            msg_seq=seq,
        )
        return
    except ActionFailed as error:
        logger.warning(f"Cannot send Canvas attachment notice: {error}")


def build_file_link(config: Config, course_id: str, item: FileInfo) -> str:
    """生成文件链接；Canvas 未给出下载地址时退回文件页面地址。"""
    url = item.url or (
        f"{str(config.canvas_base_url).rstrip('/')}"
        f"/courses/{course_id}/files/{item.file_id}"
    )
    return f"[📎{item.name}]({url})"


async def handle_attachment_button(
    bot: QQBot,
    event: InteractionCreateEvent,
    matcher: Matcher,
    button_data: CallbackData,
) -> None:
    config = get_canvas_config()
    att_data = parse_attachment_data(button_data)
    if att_data is None:
        await matcher.finish()
        return
    try:
        match att_data.src:
            case ObjectType.ASSIGNMENT:
                files = await get_assignment_files(
                    config,
                    int(att_data.course_id),
                    int(att_data.item_id),
                )
            case ObjectType.ANNOUNCEMENT:
                files = await get_announcement_files(
                    config,
                    int(att_data.course_id),
                    int(att_data.item_id),
                )
            case _:
                await matcher.finish()
                return
    except CanvasError as e:
        logger.warning(f"Cannot list Canvas attachments: {e}")
        await _fallback_markdown(bot, event, 1, text=f"Get attachments failed: {e}")
        await matcher.finish()
        return

    if not files:
        await _fallback_markdown(bot, event, 1, "No attachments.")
        await matcher.finish()
        return

    fallback: list[FileInfo] = []
    seq = 0
    for item in files:
        try:
            file, data = await download_file_bytes(config, item.file_id)
        except CanvasError as error:
            logger.warning(f"Cannot download Canvas file {item.file_id}: {error}")
            fallback.append(item)
            continue
        if data is None:
            fallback.append(item)
            continue

        seq += 1
        try:
            file_info = await _upload_file(bot, event, file.display_name, data)
        except ActionFailed as error:
            logger.warning(f"Cannot upload Canvas file {item.file_id}: {error}")
            fallback.append(item)
            continue
        if file_info is None or not await _send_file(bot, event, file_info, seq):
            fallback.append(item)

    if fallback:
        await _fallback_markdown(
            bot,
            event,
            seq + 1,
            "\n".join(build_file_link(config, att_data.course_id, f) for f in fallback),
        )

    await matcher.finish()
