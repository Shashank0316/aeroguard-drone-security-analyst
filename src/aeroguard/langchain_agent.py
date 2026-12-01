"""Optional LangChain tool-calling agent over AEROGUARD's indexed evidence.

Enable with AEROGUARD_LANGCHAIN_ENABLED=true and configure an OpenAI-compatible
chat endpoint. The deterministic SecurityAnalyst remains available as fallback.
"""

from __future__ import annotations

import json
from typing import Any

from aeroguard.agent import SecurityAnalyst
from aeroguard.config import settings
from aeroguard.storage import Storage


class LangChainUnavailable(RuntimeError):
    pass


def build_langchain_agent(storage: Storage, session_id: str):
    try:
        from langchain.agents import AgentExecutor, create_tool_calling_agent
        from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
        from langchain_core.tools import StructuredTool
        from langchain_openai import ChatOpenAI
    except ImportError as exc:
        raise LangChainUnavailable(
            "Install the agent extras with `pip install -e .[agent]` before enabling LangChain."
        ) from exc

    analyst = SecurityAnalyst(storage)

    def search_frames(query: str, zone: str = "") -> str:
        """Search indexed frames by words or property zone."""
        return json.dumps(
            analyst.tool_search_frames(session_id, query, zone or None), ensure_ascii=False, default=str
        )

    def entity_history(entity_key: str) -> str:
        """Retrieve all indexed observations for one appearance-group key."""
        return json.dumps(analyst.tool_entity_history(session_id, entity_key), ensure_ascii=False, default=str)

    def list_security_alerts() -> str:
        """List rule-generated security and safety alerts for this session."""
        return json.dumps(analyst.tool_alerts(session_id), ensure_ascii=False, default=str)

    def get_session_summary() -> str:
        """Return the session summary, object counts, zones and important observations."""
        return json.dumps(analyst.tool_summary(session_id), ensure_ascii=False, default=str)

    tools = [
        StructuredTool.from_function(search_frames),
        StructuredTool.from_function(entity_history),
        StructuredTool.from_function(list_security_alerts),
        StructuredTool.from_function(get_session_summary),
    ]
    llm = ChatOpenAI(
        model=settings.agent_model,
        temperature=0,
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url,
    )
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are AEROGUARD, a careful drone-security analyst. Use tools for factual claims. "
                "Distinguish observed facts from inferences. Never claim identity from appearance alone. "
                "Never infer criminal intent. Cite frame IDs and timestamps in answers. Recommend human review "
                "for consequential actions. If indexed evidence is insufficient, say so.",
            ),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )
    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=False, max_iterations=5, handle_parsing_errors=True)


def ask_with_langchain(storage: Storage, session_id: str, question: str) -> str:
    executor = build_langchain_agent(storage, session_id)
    result: dict[str, Any] = executor.invoke({"input": question})
    return str(result.get("output", "The agent did not return an answer."))
