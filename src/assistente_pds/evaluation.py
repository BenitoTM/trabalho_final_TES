"""Avaliacao local e deterministica da qualidade do rascunho."""

from __future__ import annotations

import re

from assistente_pds.domain import PipelineRequest, QualityScores


def _score_from_count(count: int, thresholds: tuple[int, int, int, int]) -> int:
    if count >= thresholds[3]:
        return 5
    if count >= thresholds[2]:
        return 4
    if count >= thresholds[1]:
        return 3
    if count >= thresholds[0]:
        return 2
    return 1


def evaluate_quality(text: str, request: PipelineRequest) -> QualityScores:
    """Aplica uma rubrica simples, igual para CrewAI e AutoGen."""
    normalized = text.lower()
    headings = sum(
        1
        for heading in ("introducao", "introdução", "desenvolvimento", "conclusao", "conclusão")
        if heading in normalized
    )
    reference_markers = len(set(re.findall(r"\[R\d+\]", text)))
    topic_terms = sum(1 for term in request.topic.lower().split() if term in normalized)

    coherence = _score_from_count(headings, (1, 2, 3, 4))
    rigor = _score_from_count(reference_markers, (1, 2, 3, 4))
    completeness = _score_from_count(topic_terms + headings, (2, 4, 6, 8))
    return QualityScores(
        coherence=coherence,
        rigor=rigor,
        completeness=completeness,
    )
