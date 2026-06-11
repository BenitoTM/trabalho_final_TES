"""Adaptador CrewAI para o pipeline academico."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

from assistente_pds.domain import AgentMessage, PipelineRequest, PipelineResult, TokenUsage
from assistente_pds.metrics import count_loc, usage_from_messages
from assistente_pds.prompts import research_prompt, reviewer_prompt, writer_prompt


def _text_from_output(output: Any) -> str:
    raw = getattr(output, "raw", None)
    if raw:
        return str(raw)
    return str(output)


def _usage_value(usage: Any, *names: str) -> int:
    if usage is None:
        return 0
    if isinstance(usage, dict):
        for name in names:
            value = usage.get(name)
            if isinstance(value, int):
                return value
    for name in names:
        value = getattr(usage, name, None)
        if isinstance(value, int):
            return value
    return 0


def _token_usage(result: Any, messages: list[AgentMessage], final_text: str) -> TokenUsage:
    usage = getattr(result, "token_usage", None)
    prompt_tokens = _usage_value(usage, "prompt_tokens", "prompt")
    completion_tokens = _usage_value(usage, "completion_tokens", "completion")
    total_tokens = _usage_value(usage, "total_tokens", "total")
    if total_tokens and not completion_tokens:
        completion_tokens = max(0, total_tokens - prompt_tokens)
    if prompt_tokens or completion_tokens:
        return TokenUsage(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            estimated=False,
        )
    return usage_from_messages(messages, final_text)


class CrewAIAcademicRunner:
    """Executa Pesquisador, Redator e Revisor com Process.sequential."""

    framework = "crewai"

    def run(self, request: PipelineRequest) -> PipelineResult:
        """Executa o pipeline CrewAI real."""
        from crewai import Agent, Crew, LLM, Process, Task

        llm = LLM(
            model=request.model,
            temperature=request.temperature,
            api_key=request.llm.api_key,
            base_url=request.llm.base_url,
            provider=request.llm.provider,
        )
        researcher = Agent(
            role="Pesquisador",
            goal="Sintetizar referencias locais sobre o tema informado.",
            backstory=(
                "Especialista em leitura academica controlada, focado em "
                "rastreabilidade e ausencia de busca externa."
            ),
            llm=llm,
            verbose=True,
            allow_delegation=False,
        )
        writer = Agent(
            role="Redator",
            goal="Transformar a sintese em um rascunho academico estruturado.",
            backstory="Pesquisador-escritor com foco em clareza e organizacao textual.",
            llm=llm,
            verbose=True,
            allow_delegation=False,
        )
        reviewer = Agent(
            role="Revisor",
            goal="Revisar clareza, coerencia e rigor do rascunho final.",
            backstory="Editor academico critico, preciso e conservador com fontes.",
            llm=llm,
            verbose=True,
            allow_delegation=False,
        )

        research_task = Task(
            description=research_prompt(request),
            expected_output="Sintese estruturada com achados, conceitos, limitacoes e referencias.",
            agent=researcher,
        )
        writing_task = Task(
            description=writer_prompt(request),
            expected_output="Rascunho academico em Markdown com introducao, desenvolvimento e conclusao.",
            agent=writer,
            context=[research_task],
        )
        review_task = Task(
            description=reviewer_prompt(),
            expected_output="Texto final revisado em Markdown, sem fontes externas.",
            agent=reviewer,
            context=[writing_task],
        )
        crew = Crew(
            agents=[researcher, writer, reviewer],
            tasks=[research_task, writing_task, review_task],
            process=Process.sequential,
            verbose=True,
        )

        started_at = time.perf_counter()
        result = crew.kickoff()
        latency = time.perf_counter() - started_at

        final_text = _text_from_output(result).replace("FINALIZADO", "").strip()
        messages = []
        task_outputs = getattr(result, "tasks_output", None) or []
        roles = ["Pesquisador", "Redator", "Revisor"]
        for role, task_output in zip(roles, task_outputs):
            messages.append(AgentMessage(source=role, content=_text_from_output(task_output)))
        if not messages:
            messages.append(AgentMessage(source="CrewAI", content=final_text, kind="final"))

        return PipelineResult(
            framework="crewai",
            topic=request.topic,
            final_text=final_text,
            messages=messages,
            token_usage=_token_usage(result, messages, final_text),
            latency_seconds=latency,
            loc=count_loc(Path(__file__)),
            metadata={
                "processo": "sequential",
                "provider": request.llm.provider,
                "base_url": request.llm.base_url or "",
            },
        )
