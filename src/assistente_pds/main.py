"""CLI do pipeline academico comparativo CrewAI vs AutoGen."""

from __future__ import annotations

import argparse
import os
import re
import unicodedata
from pathlib import Path

from dotenv import load_dotenv

from assistente_pds.artifacts import write_artifacts
from assistente_pds.domain import LLMConfig, PipelineRequest, ProviderName
from assistente_pds.pipeline import AcademicWritingPipeline
from assistente_pds.references import load_reference_corpus
from assistente_pds.runners.fake_runner import FakeAcademicRunner


DEFAULT_OPENAI_MODEL = "gpt-4o-mini"
DEFAULT_OPENROUTER_MODEL = "openai/gpt-4o-mini"
DEFAULT_OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_TEMPERATURE = 0.7
FRAMEWORK_CHOICES = ("both", "crewai", "autogen")
PROVIDER_CHOICES = ("openai", "openrouter")


def slugify(value: str) -> str:
    """Gera um identificador ASCII estavel para nomes de artefatos."""
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore")
    slug = re.sub(r"[^a-z0-9]+", "-", normalized.decode().lower()).strip("-")
    return slug[:60] or "tema"


def selected_frameworks(value: str) -> list[str]:
    """Converte a opcao de CLI em uma lista ordenada de frameworks."""
    if value == "both":
        return ["crewai", "autogen"]
    return [value]


def default_model_for_provider(provider: ProviderName) -> str:
    """Resolve o modelo padrao para o provedor escolhido."""
    if provider == "openrouter":
        return (
            os.getenv("OPENROUTER_MODEL")
            or os.getenv("MODEL")
            or DEFAULT_OPENROUTER_MODEL
        )
    return os.getenv("MODEL", DEFAULT_OPENAI_MODEL)


def default_provider() -> ProviderName:
    """Resolve o provider padrao com fallback conservador."""
    value = os.getenv("LLM_PROVIDER", "openai").lower()
    if value == "openrouter":
        return "openrouter"
    return "openai"


def build_llm_config(args: argparse.Namespace) -> LLMConfig:
    """Monta a configuracao do LLM a partir da CLI e do ambiente."""
    provider = args.provider
    if provider == "openrouter":
        api_key = os.getenv("OPENROUTER_API_KEY")
        base_url = (
            args.base_url
            or os.getenv("OPENROUTER_BASE_URL")
            or DEFAULT_OPENROUTER_BASE_URL
        )
        model = args.modelo or default_model_for_provider("openrouter")
    else:
        api_key = os.getenv("OPENAI_API_KEY")
        base_url = (
            args.base_url
            or os.getenv("OPENAI_BASE_URL")
            or os.getenv("OPENAI_API_BASE")
        )
        model = args.modelo or default_model_for_provider("openai")

    return LLMConfig(
        provider=provider,
        model=model,
        temperature=args.temperatura,
        api_key=api_key,
        base_url=base_url,
        referer=args.referer or os.getenv("OPENROUTER_HTTP_REFERER"),
        app_title=args.app_title or os.getenv("OPENROUTER_APP_TITLE"),
    )


def build_parser() -> argparse.ArgumentParser:
    """Cria o parser de argumentos do experimento."""
    parser = argparse.ArgumentParser(
        description=(
            "Executa um pipeline de redacao academica com agentes Pesquisador, "
            "Redator e Revisor em CrewAI e/ou AutoGen."
        )
    )
    parser.add_argument(
        "--tema",
        required=True,
        help="Tema academico usado como entrada dos agentes.",
    )
    parser.add_argument(
        "--framework",
        choices=FRAMEWORK_CHOICES,
        default="both",
        help="Framework executado: crewai, autogen ou both (padrao).",
    )
    parser.add_argument(
        "--modelo",
        default=None,
        help=(
            "Modelo LLM usado pelos agentes. Padrao: gpt-4o-mini para OpenAI "
            "e openai/gpt-4o-mini para OpenRouter."
        ),
    )
    parser.add_argument(
        "--provider",
        choices=PROVIDER_CHOICES,
        default=default_provider(),
        help="Provedor LLM usado na execucao real: openai ou openrouter.",
    )
    parser.add_argument(
        "--base-url",
        default=None,
        help="Base URL OpenAI-compatible. Para OpenRouter, padrao: https://openrouter.ai/api/v1.",
    )
    parser.add_argument(
        "--referer",
        default=None,
        help="HTTP-Referer opcional enviado ao OpenRouter para atribuicao do app.",
    )
    parser.add_argument(
        "--app-title",
        default=None,
        help="Titulo opcional enviado ao OpenRouter para atribuicao do app.",
    )
    parser.add_argument(
        "--temperatura",
        type=float,
        default=float(os.getenv("TEMPERATURE", str(DEFAULT_TEMPERATURE))),
        help=f"Temperatura compartilhada entre frameworks (padrao: {DEFAULT_TEMPERATURE}).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Diretorio dos artefatos gerados.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Gera artefatos deterministicos sem chamadas a LLM ou APIs externas.",
    )
    return parser


def build_pipeline(frameworks: list[str], *, demo: bool) -> AcademicWritingPipeline:
    """Monta o caso de uso com runners reais ou deterministicos."""
    if demo:
        return AcademicWritingPipeline(
            runners={name: FakeAcademicRunner(name) for name in frameworks}
        )

    runners = {}
    if "crewai" in frameworks:
        from assistente_pds.runners.crewai_runner import CrewAIAcademicRunner

        runners["crewai"] = CrewAIAcademicRunner()
    if "autogen" in frameworks:
        from assistente_pds.runners.autogen_runner import AutoGenAcademicRunner

        runners["autogen"] = AutoGenAcademicRunner()
    return AcademicWritingPipeline(runners=runners)


def run(argv: list[str] | None = None) -> int:
    """Interpreta argumentos, executa o pipeline e grava os artefatos."""
    load_dotenv()
    parser = build_parser()
    args = parser.parse_args(argv)
    topic = args.tema.strip()
    if not topic:
        parser.error("--tema nao pode ser vazio")
    if args.temperatura < 0 or args.temperatura > 2:
        parser.error("--temperatura deve estar entre 0 e 2")

    frameworks = selected_frameworks(args.framework)
    llm_config = build_llm_config(args)
    if not args.demo and not llm_config.api_key:
        key_name = "OPENROUTER_API_KEY" if llm_config.is_openrouter else "OPENAI_API_KEY"
        parser.error(f"configure {key_name} antes da execucao real")

    references = load_reference_corpus()
    request = PipelineRequest(
        topic=topic,
        llm=llm_config,
        references=references,
    )
    pipeline = build_pipeline(frameworks, demo=args.demo)
    results = pipeline.run(request, frameworks)
    artifacts = write_artifacts(args.output_dir, request, results)

    print(f"Rascunho principal salvo em: {artifacts.final_draft}")
    for framework, path in artifacts.logs.items():
        print(f"Log {framework} salvo em: {path}")
    print(f"Metricas salvas em: {artifacts.metrics_csv}")
    return 0


def main() -> None:
    """Ponto de entrada instalado pelo pacote."""
    raise SystemExit(run())


if __name__ == "__main__":
    main()
