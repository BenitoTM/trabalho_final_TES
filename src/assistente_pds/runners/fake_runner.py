"""Runner deterministico para testes, demo e apresentacao sem API."""

from __future__ import annotations

import time
from pathlib import Path

from assistente_pds.domain import AgentMessage, FrameworkName, PipelineRequest, PipelineResult
from assistente_pds.metrics import count_loc, usage_from_messages


def _runner_loc(framework: FrameworkName) -> int:
    filename = "crewai_runner.py" if framework == "crewai" else "autogen_runner.py"
    return count_loc(Path(__file__).with_name(filename))


class FakeAcademicRunner:
    """Simula o pipeline completo preservando o contrato dos runners reais."""

    def __init__(self, framework: FrameworkName) -> None:
        self.framework = framework

    def run(self, request: PipelineRequest) -> PipelineResult:
        """Executa uma versao local, sem LLM, dos tres agentes."""
        started_at = time.perf_counter()
        references = ", ".join(f"[R{index}]" for index, _ in enumerate(request.references, start=1))
        synthesis = (
            f"O tema '{request.topic}' combina orquestracao de agentes, "
            f"handoffs conversacionais e avaliacao controlada com referencias {references}."
        )
        draft = f"""# {request.topic}

## Introducao

Este rascunho sintetiza o tema {request.topic} a partir de referencias locais
e controladas. O objetivo e comparar CrewAI e AutoGen sob as mesmas condicoes.

## Desenvolvimento

CrewAI organiza a colaboracao por papeis, tarefas e processos sequenciais,
enquanto AutoGen enfatiza conversas entre agentes, equipes e handoffs. A
comparacao deve manter modelo, temperatura, corpus e rubrica constantes para
evitar conclusoes enviesadas {references}.

## Conclusao

O experimento mostra como a mesma tarefa academica pode ser expressa em dois
modelos de orquestracao: um orientado a tarefas e outro orientado a mensagens.

## Referencias utilizadas

{references}
"""
        final_text = draft.strip()
        messages = [
            AgentMessage(source="Pesquisador", content=synthesis),
            AgentMessage(source="Redator", content=draft),
            AgentMessage(
                source="Revisor",
                content=final_text,
                kind="final",
            ),
        ]
        latency = time.perf_counter() - started_at
        return PipelineResult(
            framework=self.framework,
            topic=request.topic,
            final_text=final_text,
            messages=messages,
            token_usage=usage_from_messages(messages, final_text),
            latency_seconds=latency,
            loc=_runner_loc(self.framework),
            metadata={"modo": "demo", "tokens": "estimados"},
        )
