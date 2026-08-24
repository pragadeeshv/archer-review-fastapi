import logging
import time
from typing import Any
from uuid import UUID

from langchain_core.callbacks import AsyncCallbackHandler
from langchain_core.outputs import LLMResult

logger = logging.getLogger(__name__)


class LLMTimingCallback(AsyncCallbackHandler):
    """Logs the wall-clock time of every individual LLM call.

    inheritable=False prevents LangGraph from propagating this callback into
    child graph runs, so each agent only sees its own LLM calls.
    """

    raise_error = False
    inheritable = False  # do not propagate into sub-graphs / child agents

    def __init__(self, agent_label: str) -> None:
        super().__init__()
        self._label = agent_label
        self._starts: dict[str, float] = {}

    async def on_llm_start(
        self,
        serialized: dict[str, Any],
        prompts: list[str],
        *,
        run_id: UUID,
        **kwargs: Any,
    ) -> None:
        self._starts[str(run_id)] = time.monotonic()
        model = (serialized.get("kwargs") or {}).get("model", "unknown")
        logger.info(
            "[%s] LLM call START — model=%s run=%s",
            self._label,
            model,
            str(run_id)[:8],
        )

    async def on_llm_end(
        self,
        response: LLMResult,
        *,
        run_id: UUID,
        **kwargs: Any,
    ) -> None:
        key = str(run_id)
        elapsed = time.monotonic() - self._starts.pop(key, time.monotonic())
        tokens_in = response.llm_output.get("token_usage", {}).get("prompt_tokens") if response.llm_output else None
        tokens_out = response.llm_output.get("token_usage", {}).get("completion_tokens") if response.llm_output else None
        token_info = f" — tokens in={tokens_in} out={tokens_out}" if tokens_in is not None else ""
        logger.info(
            "[%s] LLM call DONE  — %.2fs%s run=%s",
            self._label,
            elapsed,
            token_info,
            str(run_id)[:8],
        )

    async def on_llm_error(
        self,
        error: BaseException,
        *,
        run_id: UUID,
        **kwargs: Any,
    ) -> None:
        key = str(run_id)
        elapsed = time.monotonic() - self._starts.pop(key, time.monotonic())
        logger.error(
            "[%s] LLM call ERROR — %.2fs — %s run=%s",
            self._label,
            elapsed,
            type(error).__name__,
            str(run_id)[:8],
        )
