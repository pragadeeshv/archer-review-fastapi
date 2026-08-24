import time
from dataclasses import dataclass, field

from langchain_core.messages import ToolMessage


_TOOL_TO_AGENT_LABEL = {
    "backend_sub_agent": "Backend Sub-Agent",
    "git_sub_agent": "Git Sub-Agent",
}

_COORDINATOR_LABEL = "Coordinator Agent"


@dataclass
class ExecutionMetadata:
    agents_used: list[str] = field(default_factory=list)
    response_time_seconds: float = 0.0

    def format_footer(self) -> str:
        if not self.agents_used or self.agents_used == [_COORDINATOR_LABEL]:
            agent_line = f"Agent Used: {_COORDINATOR_LABEL}"
        elif len(self.agents_used) == 1:
            agent_line = f"Agent Used: {self.agents_used[0]}"
        else:
            agent_names = "\n".join(f"- {a}" for a in self.agents_used)
            agent_line = f"Agents Used:\n{agent_names}"

        duration = f"{self.response_time_seconds:.1f} seconds"
        return f"\n---\n{agent_line}\nResponse Time: {duration}"


class ExecutionTimer:
    def __init__(self) -> None:
        self._start: float = 0.0

    def start(self) -> None:
        self._start = time.monotonic()

    def elapsed(self) -> float:
        return time.monotonic() - self._start


def extract_metadata(messages: list, elapsed: float) -> ExecutionMetadata:
    """Build ExecutionMetadata from the agent result messages and measured elapsed time."""
    agents: list[str] = [_COORDINATOR_LABEL]

    for msg in messages:
        if not isinstance(msg, ToolMessage):
            continue
        label = _TOOL_TO_AGENT_LABEL.get(msg.name)
        if label and label not in agents:
            agents.append(label)

    return ExecutionMetadata(agents_used=agents, response_time_seconds=elapsed)
