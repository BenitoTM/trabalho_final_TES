"""Escrita padronizada dos artefatos do experimento."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from assistente_pds.domain import PipelineRequest, PipelineResult
from assistente_pds.evaluation import evaluate_quality
from assistente_pds.metrics import render_log, write_metrics_csv


@dataclass(frozen=True)
class ArtifactPaths:
    """Caminhos gerados para uma execucao."""

    final_draft: Path
    metrics_csv: Path
    comparison_md: Path
    logs: dict[str, Path]
    drafts: dict[str, Path]


def _primary_result(results: list[PipelineResult]) -> PipelineResult:
    for result in results:
        if result.framework == "crewai":
            return result
    return results[0]


def _render_comparison(request: PipelineRequest, results: list[PipelineResult]) -> str:
    lines = [
        f"# Comparacao CrewAI vs AutoGen: {request.topic}",
        "",
        f"- Provider: `{request.llm.provider}`",
        f"- Modelo: `{request.model}`",
        f"- Temperatura: `{request.temperature}`",
        f"- Referencias locais: `{len(request.references)}`",
        "",
        "| Framework | Latencia (s) | Tokens | LOC runner | Qualidade media |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for result in results:
        quality = evaluate_quality(result.final_text, request)
        lines.append(
            "| {framework} | {latency:.3f} | {tokens} | {loc} | {quality:.2f} |".format(
                framework=result.framework,
                latency=result.latency_seconds,
                tokens=result.token_usage.total_tokens,
                loc=result.loc,
                quality=quality.average,
            )
        )
    lines.extend(
        [
            "",
            "## Observacoes",
            "",
            "- O corpus de referencias e identico para todos os frameworks.",
            "- A rubrica automatica usa os mesmos criterios para todas as saidas.",
            "- Em modo demo, tokens sao estimados e marcados no CSV.",
        ]
    )
    return "\n".join(lines) + "\n"


def write_artifacts(
    output_dir: Path, request: PipelineRequest, results: list[PipelineResult]
) -> ArtifactPaths:
    """Grava rascunhos, logs, metricas e comparacao."""
    if not results:
        raise ValueError("nenhum resultado para gravar")

    output_dir.mkdir(parents=True, exist_ok=True)
    logs: dict[str, Path] = {}
    drafts: dict[str, Path] = {}

    for result in results:
        log_path = output_dir / f"log_{result.framework}.txt"
        log_path.write_text(render_log(result.messages), encoding="utf-8")
        logs[result.framework] = log_path

        draft_path = output_dir / f"rascunho_{result.framework}.md"
        draft_path.write_text(result.final_text.strip() + "\n", encoding="utf-8")
        drafts[result.framework] = draft_path

    primary = _primary_result(results)
    final_draft = output_dir / "rascunho.md"
    final_draft.write_text(primary.final_text.strip() + "\n", encoding="utf-8")

    metrics_csv = output_dir / "metricas.csv"
    write_metrics_csv(metrics_csv, request, results)

    comparison_md = output_dir / "comparacao.md"
    comparison_md.write_text(_render_comparison(request, results), encoding="utf-8")

    return ArtifactPaths(
        final_draft=final_draft,
        metrics_csv=metrics_csv,
        comparison_md=comparison_md,
        logs=logs,
        drafts=drafts,
    )
