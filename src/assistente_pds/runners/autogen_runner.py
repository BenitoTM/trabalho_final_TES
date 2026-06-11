"""Adaptador AutoGen Swarm para o pipeline academico."""

from __future__ import annotations

import asyncio
import time
from pathlib import Path
from typing import Any

from assistente_pds.domain import AgentMessage, PipelineRequest, PipelineResult, TokenUsage
from assistente_pds.metrics import count_loc, usage_from_messages
from assistente_pds.prompts import autogen_system_messages


def _message_content(content: Any) -> str:
    if isinstance(content, str):
        return content
    return repr(content)


def _usage_from_autogen(messages: list[Any], normalized: list[AgentMessage], final_text: str) -> TokenUsage:
    prompt_tokens = 0
    completion_tokens = 0
    for message in messages:
        usage = getattr(message, "models_usage", None)
        if usage is None:
            continue
        prompt_tokens += int(getattr(usage, "prompt_tokens", 0) or 0)
        completion_tokens += int(getattr(usage, "completion_tokens", 0) or 0)
    if prompt_tokens or completion_tokens:
        return TokenUsage(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            estimated=False,
        )
    return usage_from_messages(normalized, final_text)


def _final_text(messages: list[Any]) -> str:
    for message in reversed(messages):
        if getattr(message, "source", None) == "revisor":
            content = _message_content(getattr(message, "content", ""))
            if content.strip():
                return content.replace("FINALIZADO", "").strip()
    for message in reversed(messages):
        content = _message_content(getattr(message, "content", ""))
        if content.strip():
            return content.replace("FINALIZADO", "").strip()
    return ""


def _normalize_messages(messages: list[Any]) -> list[AgentMessage]:
    normalized = []
    for message in messages:
        normalized.append(
            AgentMessage(
                source=str(getattr(message, "source", "autogen")),
                target=getattr(message, "target", None),
                kind=str(getattr(message, "type", type(message).__name__)),
                content=_message_content(getattr(message, "content", "")),
            )
        )
    return normalized


def _model_client_kwargs(request: PipelineRequest) -> dict[str, Any]:
    """Monta argumentos do cliente AutoGen para OpenAI ou OpenRouter."""
    kwargs: dict[str, Any] = {
        "model": request.model,
        "temperature": request.temperature,
        "parallel_tool_calls": False,
        "api_key": request.llm.api_key,
    }
    if request.llm.base_url:
        kwargs["base_url"] = request.llm.base_url
    if request.llm.default_headers:
        kwargs["default_headers"] = request.llm.default_headers
    if request.llm.is_openrouter:
        kwargs["include_name_in_message"] = False
        kwargs["model_info"] = {
            "vision": False,
            "function_calling": True,
            "json_output": False,
            "structured_output": False,
            "family": "unknown",
            "multiple_system_messages": True,
        }
    return kwargs


class AutoGenAcademicRunner:
    """Executa Pesquisador, Redator e Revisor com Swarm e HandoffMessage."""

    framework = "autogen"

    def run(self, request: PipelineRequest) -> PipelineResult:
        """Executa o pipeline AutoGen real."""
        return asyncio.run(self._run_async(request))

    async def _run_async(self, request: PipelineRequest) -> PipelineResult:
        from autogen_agentchat.agents import AssistantAgent
        from autogen_agentchat.conditions import TextMentionTermination
        from autogen_agentchat.teams import Swarm
        from autogen_ext.models.openai import OpenAIChatCompletionClient

        model_client = OpenAIChatCompletionClient(**_model_client_kwargs(request))
        system_messages = autogen_system_messages(request)
        researcher = AssistantAgent(
            "pesquisador",
            model_client=model_client,
            handoffs=["redator"],
            system_message=system_messages["pesquisador"],
        )
        writer = AssistantAgent(
            "redator",
            model_client=model_client,
            handoffs=["revisor"],
            system_message=system_messages["redator"],
        )
        reviewer = AssistantAgent(
            "revisor",
            model_client=model_client,
            handoffs=[],
            system_message=system_messages["revisor"],
        )
        team = Swarm(
            participants=[researcher, writer, reviewer],
            termination_condition=TextMentionTermination("FINALIZADO"),
            max_turns=12,
        )

        task = (
            f"Tema: {request.topic}\n"
            "Execute o fluxo Pesquisador -> Redator -> Revisor. "
            "Use somente o corpus fornecido nas mensagens de sistema."
        )
        started_at = time.perf_counter()
        try:
            result = await team.run(task=task)
        finally:
            await model_client.close()
        latency = time.perf_counter() - started_at

        raw_messages = list(getattr(result, "messages", []))
        messages = _normalize_messages(raw_messages)
        final_text = _final_text(raw_messages)
        return PipelineResult(
            framework="autogen",
            topic=request.topic,
            final_text=final_text,
            messages=messages,
            token_usage=_usage_from_autogen(raw_messages, messages, final_text),
            latency_seconds=latency,
            loc=count_loc(Path(__file__)),
            metadata={
                "team": "Swarm",
                "termination": "TextMentionTermination(FINALIZADO)",
                "max_turns": "12",
                "provider": request.llm.provider,
                "base_url": request.llm.base_url or "",
            },
        )
