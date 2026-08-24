# Backward-compatibility shim. New code should import from app.agent.coordinator directly.
from app.agent.coordinator import coordinator as agent

__all__ = ["agent"]
