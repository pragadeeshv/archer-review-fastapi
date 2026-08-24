import asyncio
import logging
import time

import httpx
from langchain_core.messages import AIMessage, HumanMessage

from app.agent.coordinator import coordinator
from app.agent.metadata import ExecutionTimer, extract_metadata
from app.config import settings

logger = logging.getLogger(__name__)

TELEGRAM_API = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}"


async def send_chat_action(client: httpx.AsyncClient, chat_id: int) -> None:
    """Send 'typing...' indicator to the user."""
    await client.post(
        f"{TELEGRAM_API}/sendChatAction",
        json={"chat_id": chat_id, "action": "typing"},
    )


async def keep_typing(client: httpx.AsyncClient, chat_id: int, stop_event: asyncio.Event) -> None:
    """Continuously send typing indicator every 4 seconds until stopped."""
    while not stop_event.is_set():
        await send_chat_action(client, chat_id)
        try:
            await asyncio.wait_for(stop_event.wait(), timeout=4)
        except asyncio.TimeoutError:
            pass


async def send_message(client: httpx.AsyncClient, chat_id: int, text: str) -> None:
    await client.post(
        f"{TELEGRAM_API}/sendMessage",
        json={"chat_id": chat_id, "text": text, "parse_mode": "Markdown"},
    )


async def handle_message(client: httpx.AsyncClient, chat_id: int, text: str) -> None:
    t0 = time.monotonic()
    logger.info("━━━ [chat_id=%s] TG REQUEST START ━━━ message: %s", chat_id, text)

    stop_typing = asyncio.Event()
    typing_task = asyncio.create_task(keep_typing(client, chat_id, stop_typing))

    thread_id = str(chat_id)
    config = {"configurable": {"thread_id": thread_id}}
    inputs = {"messages": [HumanMessage(content=text)]}
    timer = ExecutionTimer()

    try:
        logger.info("[chat_id=%s] Invoking coordinator (routing + sub-agent + tool calls)...", chat_id)
        timer.start()
        result = await coordinator.ainvoke(inputs, config=config)
        elapsed = timer.elapsed()

        reply = ""
        for msg in reversed(result["messages"]):
            if not isinstance(msg, AIMessage):
                continue
            content = msg.content
            if isinstance(content, list):
                text_parts = [
                    c["text"]
                    for c in content
                    if isinstance(c, dict) and c.get("type") == "text" and c.get("text", "").strip()
                ]
                if text_parts:
                    reply = " ".join(text_parts).strip()
                    break
            elif isinstance(content, str) and content.strip():
                reply = content.strip()
                break

        if not reply:
            logger.warning(
                "[chat_id=%s] No text in coordinator messages: %s",
                chat_id,
                [(type(m).__name__, repr(m.content)[:120]) for m in result["messages"][-5:]],
            )
            reply = "Sorry, I couldn't generate a response. Please try again."
        else:
            metadata = extract_metadata(result["messages"], elapsed)
            logger.info(
                "━━━ [chat_id=%s] TG REQUEST DONE in %.2fs — agents=%s",
                chat_id, elapsed, metadata.agents_used,
            )
            reply = reply + metadata.format_footer()

    except Exception:
        logger.exception("[chat_id=%s] Coordinator invocation failed after %.2fs", chat_id, time.monotonic() - t0)
        reply = "Sorry, something went wrong. Please try again."
    finally:
        stop_typing.set()
        await typing_task

    await send_message(client, chat_id, reply)
    logger.info("[chat_id=%s] Response sent to Telegram (total wall time: %.2fs)", chat_id, time.monotonic() - t0)


async def poll_telegram() -> None:
    """Long-poll Telegram for new messages. Runs as a background task."""
    if not settings.TELEGRAM_BOT_TOKEN:
        logger.warning("TELEGRAM_BOT_TOKEN not set, skipping Telegram polling")
        return

    offset = 0
    logger.info("Telegram polling started")

    async with httpx.AsyncClient(timeout=60) as client:
        while True:
            try:
                logger.debug("Polling for updates (offset=%s)...", offset)
                resp = await client.get(
                    f"{TELEGRAM_API}/getUpdates",
                    params={"offset": offset, "timeout": 5},
                )
                data = resp.json()

                if not data.get("ok"):
                    logger.error("Telegram API error: %s", data)
                    await asyncio.sleep(5)
                    continue

                updates = data.get("result", [])
                if updates:
                    logger.info("Received %d update(s)", len(updates))

                for update in updates:
                    offset = update["update_id"] + 1
                    message = update.get("message")
                    if not message or not message.get("text"):
                        continue

                    chat_id = message["chat"]["id"]
                    text = message["text"]
                    logger.info("[chat_id=%s] New message: %s", chat_id, text)

                    if text.startswith("/start"):
                        await send_message(
                            client,
                            chat_id,
                            "Hello! I'm your AI assistant. I can help you with user profiles, orders, and GitHub information. What would you like to know?",
                        )
                        continue

                    asyncio.create_task(handle_message(client, chat_id, text))

            except httpx.TimeoutException:
                continue
            except Exception:
                logger.exception("Telegram polling error")
                await asyncio.sleep(5)
