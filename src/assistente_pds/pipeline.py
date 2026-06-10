"""Caso de uso principal do pipeline academico."""

from __future__ import annotations

from assistente_pds.domain import PipelineRequest, PipelineResult, PipelineRunner


class AcademicWritingPipeline:
    """Orquestra runners mantendo a comparacao fora dos frameworks."""

    def __init__(self, runners: dict[str, PipelineRunner]) -> None:
        self._runners = runners

    def run(
        self, request: PipelineRequest, frameworks: list[str]
    ) -> list[PipelineResult]:
        """Executa os frameworks na ordem solicitada."""
        results = []
        for framework in frameworks:
            runner = self._runners.get(framework)
            if runner is None:
                raise ValueError(f"runner nao configurado para: {framework}")
            results.append(runner.run(request))
        return results
