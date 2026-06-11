"""Metricas e serializacao dos resultados comparativos."""

from __future__ import annotations

import csv
from pathlib import Path

from assistente_pds.domain import AgentMessage, PipelineRequest, PipelineResult, TokenUsage
from assistente_pds.evaluation import evaluate_quality


def count_loc(path: Path) -> int:
    """Conta linhas fisicas de codigo de um arquivo Python."""
    return sum(1 for _ in path.read_text(encoding="utf-8").splitlines())


def estimate_tokens(text: str) -> int:
    """Estimativa conservadora para o modo demo, sem tokenizador externo."""
    return max(1, round(len(text.split()) * 1.35))


def usage_from_messages(messages: list[AgentMessage], final_text: str) -> TokenUsage:
    """Estima tokens a partir de mensagens normalizadas."""
    prompt_text = "\n".join(message.content for message in messages[:-1])
    return TokenUsage(
        prompt_tokens=estimate_tokens(prompt_text),
        completion_tokens=estimate_tokens(final_text),
        estimated=True,
    )


def render_log(messages: list[AgentMessage]) -> str:
    """Renderiza o log completo em texto legivel."""
    blocks = []
    for message in messages:
        target = f" -> {message.target}" if message.target else ""
        blocks.append(
            "\n".join(
                [
                    f"[{message.source}{target}] {message.kind}",
                    message.content.strip(),
                ]
            )
        )
    return "\n\n".join(blocks).strip() + "\n"


def write_metrics_csv(
    path: Path, request: PipelineRequest, results: list[PipelineResult]
) -> None:
    """Grava metricas comparaveis em CSV."""
    fieldnames = [
        "framework",
        "tema",
        "provider",
        "modelo",
        "temperatura",
        "latencia_s",
        "prompt_tokens",
        "completion_tokens",
        "total_tokens",
        "tokens_estimados",
        "loc_runner",
        "qualidade_coerencia",
        "qualidade_rigor",
        "qualidade_completude",
        "qualidade_media",
        "caracteres_saida",
    ]
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for result in results:
            quality = evaluate_quality(result.final_text, request)
            writer.writerow(
                {
                    "framework": result.framework,
                    "tema": result.topic,
                    "provider": request.llm.provider,
                    "modelo": request.model,
                    "temperatura": request.temperature,
                    "latencia_s": f"{result.latency_seconds:.3f}",
                    "prompt_tokens": result.token_usage.prompt_tokens,
                    "completion_tokens": result.token_usage.completion_tokens,
                    "total_tokens": result.token_usage.total_tokens,
                    "tokens_estimados": str(result.token_usage.estimated).lower(),
                    "loc_runner": result.loc,
                    "qualidade_coerencia": quality.coherence,
                    "qualidade_rigor": quality.rigor,
                    "qualidade_completude": quality.completeness,
                    "qualidade_media": f"{quality.average:.2f}",
                    "caracteres_saida": len(result.final_text),
                }
            )
