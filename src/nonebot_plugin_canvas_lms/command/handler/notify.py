from argparse import Namespace
from datetime import UTC, datetime

from nonebot.adapters import Event
from nonebot.adapters.qq import Message, MessageSegment

from ...core.subscribe import Subscription, edit_subscription
from ...poll.runner import PollStatus, run_poll
from ..registry import CommandReply


async def reply_subscribe(_args: Namespace, event: Event) -> CommandReply:
    """订阅 Canvas 更新通知。"""
    edit_subscription(
        Subscription(
            openid=event.get_user_id(), created_at=datetime.now(UTC).isoformat()
        )
    )
    return CommandReply(message=Message("🔔 Canvas notify subscribed."))


async def reply_unsubscribe(_args: Namespace, _event: Event) -> CommandReply:
    """取消订阅 Canvas 更新通知。"""
    edit_subscription(None)
    return CommandReply(message=Message("🔕 Canvas notify unsubscribed."))


async def reply_refresh(_args: Namespace, _event: Event) -> CommandReply:
    """手动触发 Canvas 更新检查。"""
    result = await run_poll(manual=True)
    match result.status:
        case PollStatus.BUSY:
            text = "⏳ Canvas poll is already running, try again later."
        case PollStatus.SKIPPED:
            text = MessageSegment.markdown(
                "🔕 Canvas notify is not subscribed. Use `/canvas subscribe` first."
            )
        case PollStatus.INITIALIZED:
            text = f"🛠️ Canvas state initialized: {len(result.courses or {})} course(s)."
        case PollStatus.UNCHANGED:
            text = "😐 No Canvas changes."
        case PollStatus.NOTIFIED:
            text = f"📤 Canvas notify sent: {len(result.events or [])} change(s)."
        case PollStatus.FAILED:
            text = f"❌ Canvas poll failed: {result.error}"
    return CommandReply(message=Message(text))
