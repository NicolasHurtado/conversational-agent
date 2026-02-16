import logging
import os
from typing import Annotated, List, TypedDict

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import BaseMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

logger = logging.getLogger("app.graph")

SYSTEM_PROMPT = (
    "You are a helpful, friendly conversational assistant. "
    "Be concise but thorough in your responses. "
    "Respond in the same language the user writes to you."
)


class ConversationState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    prepared_messages: List[BaseMessage]


llm = ChatAnthropic(
    model="claude-haiku-4-5-20251001",
    api_key=os.getenv("ANTHROPIC_API_KEY"),
    streaming=True,
)


def process_input(state: ConversationState) -> dict:
    """Prepend system prompt and prepare messages for the LLM."""
    prepared = [SystemMessage(content=SYSTEM_PROMPT)] + list(state["messages"])
    logger.info("process_input: %d messages prepared (system + %d history)", len(prepared), len(state["messages"]))
    return {"prepared_messages": prepared}


def generate_response(state: ConversationState) -> dict:
    """Call the LLM with prepared messages and return the response."""
    logger.info("generate_response: calling LLM")
    response = llm.invoke(state["prepared_messages"])
    logger.info("generate_response: LLM responded (%d chars)", len(response.content))
    return {"messages": [response]}


def build_graph() -> StateGraph:
    builder = StateGraph(ConversationState)
    builder.add_node("process_input", process_input)
    builder.add_node("generate_response", generate_response)
    builder.add_edge(START, "process_input")
    builder.add_edge("process_input", "generate_response")
    builder.add_edge("generate_response", END)
    return builder.compile()


graph = build_graph()
logger.info("LangGraph conversation graph compiled")
