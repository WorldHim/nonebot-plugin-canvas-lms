# on_type: NoneBot 用来“只监听某一种固定事件类型”的注册函数
from nonebot import on_type

# QQBot: 当前 QQ 机器人实例；改名叫 QQBot 方便区分其他平台
from nonebot.adapters.qq import Bot as QQBot

# InteractionCreateEvent: 用户点击 QQ 按钮时触发的事件
from nonebot.adapters.qq import InteractionCreateEvent
from nonebot.adapters.qq.models import Media

# Matcher: 用来往当前这次对话发消息的“回复器”（支持 send / finish）
from nonebot.matcher import Matcher

# 从台阶 1 写好的 api/file.py 导入“查作业/公告附件”和“下载文件字节”函数
from nonebot_plugin_canvas_lms.api import (
    download_file_bytes,
    get_announcement_files,
    get_assignment_files,
)

# 读取 .env 里的 Canvas 网址和 Token 配置
from nonebot_plugin_canvas_lms.core.config import get_canvas_config


async def _send_file(
    bot: QQBot,
    event: InteractionCreateEvent,
    file_name: str,
    data: bytes,
    seq: int,
) -> None:
    if event.user_openid:
        # 私聊：先分片上传把 file_name 传上去，再用返回的 file_info 发文件消息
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
# 这一部分由AI 完成


async def _handle_attachment_click(
    bot: QQBot,                      # 框架自动传入：用于调用 QQ 接口（如停掉转圈）
    event: InteractionCreateEvent,   # 框架自动传入：装着本次按钮点击的所有信息
    matcher: Matcher,                # 框架自动传入：用于向触发按钮的人发回消息
) -> None:
    """处理 QQ 回调按钮点击：拆出暗语、拉取附件清单并逐个发回 QQ。"""
    # 1. 从事件层层剥出按钮背后的回调暗语；没有的话当成空字符串 ""
    button_data = event.data.resolved.button_data or ""
    # 如果不是我们约定以 "att:" 开头的附件按钮，直接退出不管（留给别的按钮处理）
    if not button_data.startswith("att:"):
        return

    # 2. 通知 QQ 服务器“已收到本次点击”，手机端按钮上的转圈提示就会立刻停下
    await bot.put_interaction(interaction_id=event.id, code=0)

    # 3. 按冒号拆开暗语，例如 "att:assignment:2350:8409"
    #    第一个 "_" 用来接住不需要用到的 "att" 前缀占位
    _, kind, course_id, item_id = button_data.split(":")

    # 4. 读取配置，按类型去 Canvas 现查这条作业或公告有哪些附件
    config = get_canvas_config()
    if kind == "assignment":
        files = await get_assignment_files(config, int(course_id), int(item_id))
    else:
        files = await get_announcement_files(config, int(course_id), int(item_id))

    # 5. 遍历附件清单，挨个下载并发送给用户
    for seq, item in enumerate(files, 1):
        file_obj, data = await download_file_bytes(config, item["file_id"])

        if data is None:
            # 超过大小上限没下载，只把文件名和下载链接发出去
            await matcher.send(f"📎 {file_obj.display_name}\n{file_obj.url}")
        else:
            # 正常大小：直接走 upload 接口把文件名（含后缀）一并传给 QQ
            await _send_file(bot, event, file_obj.display_name, data, seq)

    await matcher.finish()


def setup() -> None:
    """在 setup.py 启动时被调用，把按钮点击监听器挂到 NoneBot 上。"""
    # 只监听 InteractionCreateEvent（按钮交互事件），block=False 表示不拦截其他插件
    att_matcher = on_type(InteractionCreateEvent, priority=10, block=False)
    # 把上面的处理函数绑定到这个监听器上
    att_matcher.append_handler(_handle_attachment_click)
