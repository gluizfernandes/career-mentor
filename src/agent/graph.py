from langchain_anthropic import ChatAnthropic
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver
from .tools import get_tools
from .prompts import build_system_prompt


def build_agent():
    llm = ChatAnthropic(
        model="claude-sonnet-4-6",
        temperature=0,
    )

    agent = create_react_agent(
        llm,
        get_tools(),
        checkpointer=MemorySaver(),
        prompt=build_system_prompt(),
    )

    return agent
