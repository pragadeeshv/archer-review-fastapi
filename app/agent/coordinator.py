import asyncio
import logging
import time

from langchain_core.messages import AIMessage
from langchain_core.tools import tool
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import create_react_agent

from app.agent.backend_agent import backend_agent
from app.agent.callbacks import LLMTimingCallback
from app.agent.git_agent import git_agent
from app.agent.prompts import COORDINATOR_PROMPT
from app.config import settings

logger = logging.getLogger(__name__)


def _extract_reply(messages: list) -> str:
    for msg in reversed(messages):
        if not isinstance(msg, AIMessage):
            continue
        content = msg.content
        if isinstance(content, list):
            parts = [
                c["text"]
                for c in content
                if isinstance(c, dict) and c.get("type") == "text" and c.get("text", "").strip()
            ]
            if parts:
                return " ".join(parts).strip()
        elif isinstance(content, str) and content.strip():
            return content.strip()
    return ""


@tool
async def backend_sub_agent(request: str) -> str:
    """Handle backend API requests: user profile lookups, order history, and database-related operations.
    Use this tool when the user asks about user profiles, email lookups, orders, purchases, or any backend service data."""
    t0 = time.monotonic()
    logger.info("[coordinator→backend] START — request: %s", request[:120])
    config = {
        "configurable": {"thread_id": f"backend-{hash(request)}"},
        "callbacks": [LLMTimingCallback("backend-agent")],
    }
    inputs = {"messages": [{"role": "user", "content": request}]}
    try:
        result = await asyncio.wait_for(
            backend_agent.ainvoke(inputs, config=config),
            timeout=settings.AGENT_INVOKE_TIMEOUT,
        )
        reply = _extract_reply(result["messages"])
        logger.info("[coordinator→backend] DONE in %.2fs — reply: %s", time.monotonic() - t0, reply[:120])
        return reply or "The backend sub-agent could not retrieve the requested information."
    except asyncio.TimeoutError:
        logger.error("[coordinator→backend] TIMED OUT after %.2fs (limit=%ds)", time.monotonic() - t0, settings.AGENT_INVOKE_TIMEOUT)
        return "The backend sub-agent timed out. The request took too long to process."
    except Exception:
        logger.exception("[coordinator→backend] FAILED after %.2fs", time.monotonic() - t0)
        return "The backend sub-agent encountered an error processing the request."


@tool
async def git_sub_agent(request: str) -> str:
    """Handle Git and GitHub requests: repositories, branches, commits, pull requests, issues, and assigned developer tasks.
    Use this tool when the user asks about GitHub repositories, PRs, issues, assigned tasks, or any Git/GitHub operation."""
    t0 = time.monotonic()
    logger.info("[coordinator→git] START — request: %s", request[:120])
    config = {
        "configurable": {"thread_id": f"git-{hash(request)}"},
        "callbacks": [LLMTimingCallback("git-agent")],
    }
    inputs = {"messages": [{"role": "user", "content": request}]}
    try:
        result = await asyncio.wait_for(
            git_agent.ainvoke(inputs, config=config),
            timeout=settings.AGENT_INVOKE_TIMEOUT,
        )
        reply = _extract_reply(result["messages"])
        logger.info("[coordinator→git] DONE in %.2fs — reply: %s", time.monotonic() - t0, reply[:120])
        return reply or "The git sub-agent could not retrieve the requested information."
    except asyncio.TimeoutError:
        logger.error("[coordinator→git] TIMED OUT after %.2fs (limit=%ds)", time.monotonic() - t0, settings.AGENT_INVOKE_TIMEOUT)
        return "The git sub-agent timed out. The request took too long to process."
    except Exception:
        logger.exception("[coordinator→git] FAILED after %.2fs", time.monotonic() - t0)
        return "The git sub-agent encountered an error processing the request."


_coordinator_tools = [backend_sub_agent, git_sub_agent]

_llm = ChatNVIDIA(
    model=settings.NVIDIA_MODEL,
    api_key=settings.NVIDIA_API_KEY,
    temperature=0.1,
    timeout=settings.NVIDIA_LLM_TIMEOUT,
)

_memory = InMemorySaver()

coordinator = create_react_agent(
    model=_llm,
    tools=_coordinator_tools,
    checkpointer=_memory,
    prompt=COORDINATOR_PROMPT,
)
