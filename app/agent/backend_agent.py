from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import create_react_agent

from app.agent.prompts import BACKEND_AGENT_PROMPT
from app.config import settings
from app.tools import backend_tools

_llm = ChatNVIDIA(
    model=settings.NVIDIA_MODEL,
    api_key=settings.NVIDIA_API_KEY,
    temperature=0.1,
    timeout=settings.NVIDIA_LLM_TIMEOUT,
)

_memory = InMemorySaver()

backend_agent = create_react_agent(
    model=_llm,
    tools=backend_tools,
    checkpointer=_memory,
    prompt=BACKEND_AGENT_PROMPT,
)
