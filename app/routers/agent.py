import json
import logging
import time
from typing import Any, Optional

from fastapi import APIRouter
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from app.agent.callbacks import LLMTimingCallback
from app.agent.coordinator import coordinator
from app.agent.metadata import ExecutionTimer, extract_metadata
from app.schemas.agent import AgentRequest, AgentResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["Agent"])


def extract_reply(messages: list) -> str:
    """Walk messages in reverse to find the last AI message with actual text content."""
    for msg in reversed(messages):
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
                return " ".join(text_parts).strip()
        elif isinstance(content, str) and content.strip():
            return content.strip()
    return ""


def get_current_turn_messages(messages: list) -> list:
    """Return only messages from the current turn (after the last HumanMessage)."""
    for i in range(len(messages) - 1, -1, -1):
        if isinstance(messages[i], HumanMessage):
            return messages[i:]
    return messages


def extract_profile(messages: list) -> Optional[dict[str, Any]]:
    """Find a user profile ToolMessage in the current turn only."""
    turn_messages = get_current_turn_messages(messages)
    for msg in reversed(turn_messages):
        if not isinstance(msg, ToolMessage):
            continue
        if msg.name != "get_user_info":
            continue
        try:
            data = json.loads(msg.content)
            if isinstance(data, dict) and data.get("found") is True and "id" in data:
                data.pop("_summary", None)
                data.pop("found", None)
                return data
        except (json.JSONDecodeError, TypeError):
            continue
    return None


@router.post("/agent", response_model=AgentResponse)
async def invoke_agent(request: AgentRequest):
    t0 = time.monotonic()
    logger.info("━━━ [thread=%s] REQUEST START ━━━ message: %s", request.thread_id, request.message[:120])
    config = {"configurable": {"thread_id": request.thread_id}}
    inputs = {"messages": [HumanMessage(content=request.message)]}
    timer = ExecutionTimer()

    timing_cb = LLMTimingCallback(agent_label=f"coordinator/{request.thread_id}")

    try:
        logger.info("[thread=%s] Invoking coordinator (LLM step 1: intent detection + routing)...", request.thread_id)
        timer.start()
        result = await coordinator.ainvoke(inputs, config={**config, "callbacks": [timing_cb]})
        elapsed = timer.elapsed()

        reply = extract_reply(result["messages"])
        profile = extract_profile(result["messages"])
        metadata = extract_metadata(result["messages"], elapsed)

        logger.info(
            "━━━ [thread=%s] REQUEST DONE in %.2fs — agents=%s — reply: %s",
            request.thread_id,
            elapsed,
            metadata.agents_used,
            reply[:200],
        )
    except Exception:
        logger.exception("[thread=%s] Coordinator invocation failed after %.2fs", request.thread_id, time.monotonic() - t0)
        return AgentResponse(
            success=False,
            response="Sorry, something went wrong while processing your request.",
            thread_id=request.thread_id,
        )

    if not reply:
        return AgentResponse(
            success=False,
            response="Sorry, I couldn't generate a response. Please try again.",
            thread_id=request.thread_id,
        )

    return AgentResponse(
        success=True,
        response=reply,
        thread_id=request.thread_id,
        profile=profile,
        agents_used=metadata.agents_used,
        response_time_seconds=metadata.response_time_seconds,
    )
