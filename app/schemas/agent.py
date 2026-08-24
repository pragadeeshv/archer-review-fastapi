import re
from typing import Any, Optional

from pydantic import BaseModel, model_validator


class AgentRequest(BaseModel):
    message: str
    thread_id: str = ""

    @model_validator(mode="after")
    def auto_generate_thread_id(self) -> "AgentRequest":
        if not self.thread_id:
            match = re.search(r"[\w.+-]+@", self.message)
            if match:
                self.thread_id = match.group(0).rstrip("@")
            else:
                self.thread_id = "default"
        return self


class AgentResponse(BaseModel):
    success: bool = True
    response: str
    thread_id: str
    profile: Optional[dict[str, Any]] = None
    agents_used: list[str] = []
    response_time_seconds: float = 0.0
