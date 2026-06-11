"""Tipos centrais do pipeline academico."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal, Protocol


FrameworkName = Literal["crewai", "autogen"]
ProviderName = Literal["openai", "openrouter"]


@dataclass(frozen=True)
class LLMConfig:
    """Configuracao do provedor de LLM usado pelos runners reais."""

    provider: ProviderName
    model: str
    temperature: float
    api_key: str | None = None
    base_url: str | None = None
    referer: str | None = None
    app_title: str | None = None

    @property
    def default_headers(self) -> dict[str, str]:
        """Cabecalhos opcionais usados por APIs OpenAI-compatible."""
        headers = {}
        if self.referer:
            headers["HTTP-Referer"] = self.referer
        if self.app_title:
            headers["X-OpenRouter-Title"] = self.app_title
        return headers

    @property
    def is_openrouter(self) -> bool:
        """Indica se a chamada usa OpenRouter."""
        return self.provider == "openrouter"


@dataclass(frozen=True)
class ReferenceDocument:
    """Referencia local usada como contexto controlado pelos agentes."""

    identifier: str
    title: str
    citation: str
    content: str


@dataclass(frozen=True)
class PipelineRequest:
    """Entrada unica compartilhada entre CrewAI e AutoGen."""

    topic: str
    llm: LLMConfig
    references: list[ReferenceDocument]

    @property
    def model(self) -> str:
        """Atalho para manter consumidores e metricas simples."""
        return self.llm.model

    @property
    def temperature(self) -> float:
        """Atalho para manter consumidores e metricas simples."""
        return self.llm.temperature


@dataclass(frozen=True)
class AgentMessage:
    """Mensagem normalizada de um agente ou evento de orquestracao."""

    source: str
    content: str
    kind: str = "text"
    target: str | None = None


@dataclass(frozen=True)
class TokenUsage:
    """Uso de tokens reportado pelo framework ou estimado no modo demo."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    estimated: bool = False

    @property
    def total_tokens(self) -> int:
        """Total de tokens de prompt e resposta."""
        return self.prompt_tokens + self.completion_tokens

    def add(self, other: "TokenUsage") -> "TokenUsage":
        """Soma dois registros de uso."""
        return TokenUsage(
            prompt_tokens=self.prompt_tokens + other.prompt_tokens,
            completion_tokens=self.completion_tokens + other.completion_tokens,
            estimated=self.estimated or other.estimated,
        )


@dataclass(frozen=True)
class QualityScores:
    """Rubrica simples de qualidade em escala 1-5."""

    coherence: int
    rigor: int
    completeness: int

    @property
    def average(self) -> float:
        """Media aritmetica da rubrica."""
        return round((self.coherence + self.rigor + self.completeness) / 3, 2)


@dataclass(frozen=True)
class PipelineResult:
    """Saida comum retornada por qualquer runner."""

    framework: FrameworkName
    topic: str
    final_text: str
    messages: list[AgentMessage]
    token_usage: TokenUsage
    latency_seconds: float
    loc: int
    metadata: dict[str, str] = field(default_factory=dict)


class PipelineRunner(Protocol):
    """Contrato implementado pelos adaptadores CrewAI, AutoGen e demo."""

    framework: FrameworkName

    def run(self, request: PipelineRequest) -> PipelineResult:
        """Executa o pipeline para um framework especifico."""
