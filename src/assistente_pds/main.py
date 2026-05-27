"""CLI do Assistente Automatizado de Pesquisa e Desenvolvimento de Software."""

from __future__ import annotations

import argparse
import json
import os
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Briefing:
    """Entrada fornecida ao pipeline de agentes."""

    tema: str
    objetivo: str
    restricoes: str
    processo: str
    modelo: str


def slugify(value: str) -> str:
    """Gera um identificador ASCII pequeno para nomes de artefatos."""
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore")
    slug = re.sub(r"[^a-z0-9]+", "-", normalized.decode().lower()).strip("-")
    return slug[:60] or "projeto"


def artifact_paths(tema: str, output_dir: Path) -> tuple[Path, Path]:
    """Define os arquivos de relatorio e log para uma execucao."""
    stem = slugify(tema)
    return (
        output_dir / f"relatorio_{stem}.md",
        output_dir / f"log_{stem}.json",
    )


def render_demo(briefing: Briefing) -> str:
    """Produz uma demonstracao deterministica do contrato de saida da crew."""
    return f"""# Relatorio de Planejamento: {briefing.tema}

> Execucao de demonstracao: este arquivo valida a CLI e o formato de saida.
> Para pesquisa e analise geradas por agentes, execute sem `--demo` com as
> chaves de API configuradas.

## Objetivo

{briefing.objetivo}

## Restricoes informadas

{briefing.restricoes}

## Pipeline configurado

1. **Pesquisador tecnico**: busca fontes oficiais e registra evidencias.
2. **Analista de requisitos**: deriva escopo, requisitos e criterios de aceite.
3. **Arquiteto de software**: consolida arquitetura, riscos e plano de testes.

Processo selecionado: **{briefing.processo}**. Modelo configurado: **{briefing.modelo}**.

## Estrutura do relatorio em execucao real

- Resumo executivo
- Fontes consultadas e evidencias
- Requisitos funcionais e nao funcionais
- Arquitetura proposta e fluxo de dados
- Riscos, testes e backlog imediato
"""


def write_demo_artifacts(
    briefing: Briefing, report_file: Path, log_file: Path
) -> None:
    """Grava uma saida local reprodutivel para apresentacao e testes."""
    report_file.write_text(render_demo(briefing), encoding="utf-8")
    log = {
        "modo": "demo",
        "tema": briefing.tema,
        "processo": briefing.processo,
        "modelo": briefing.modelo,
        "agentes": [
            "Pesquisador tecnico",
            "Analista de requisitos",
            "Arquiteto de software",
        ],
        "observacao": "Sem chamadas de LLM ou busca web.",
    }
    log_file.write_text(
        json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def build_parser() -> argparse.ArgumentParser:
    """Cria o parser de argumentos da CLI."""
    parser = argparse.ArgumentParser(
        description=(
            "Executa uma crew para pesquisar, especificar e arquitetar um "
            "artefato minimo de software."
        )
    )
    parser.add_argument("--tema", required=True, help="Tema do artefato a planejar.")
    parser.add_argument(
        "--objetivo",
        required=True,
        help="Problema ou objetivo principal do artefato.",
    )
    parser.add_argument(
        "--restricoes",
        default="MVP executavel, pequeno e testavel.",
        help="Restricoes tecnicas, de prazo ou de escopo.",
    )
    parser.add_argument(
        "--processo",
        choices=("hierarquico", "sequencial"),
        default="hierarquico",
        help="Processo CrewAI usado na execucao (padrao: hierarquico).",
    )
    parser.add_argument(
        "--modelo",
        default=os.getenv("MODEL", "gpt-4o-mini"),
        help="Modelo LLM para agentes e gerente.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs"),
        help="Diretorio onde relatorio e log serao gravados.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Valida a CLI e gera artefatos locais sem chamar APIs externas.",
    )
    return parser


def run(argv: list[str] | None = None) -> int:
    """Interpreta os argumentos e executa o pipeline selecionado."""
    load_dotenv()
    parser = build_parser()
    args = parser.parse_args(argv)
    briefing = Briefing(
        tema=args.tema,
        objetivo=args.objetivo,
        restricoes=args.restricoes,
        processo=args.processo,
        modelo=args.modelo,
    )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    report_file, log_file = artifact_paths(briefing.tema, args.output_dir)

    if args.demo:
        write_demo_artifacts(briefing, report_file, log_file)
        print(f"Demonstracao criada em: {report_file}")
        print(f"Log de demonstracao criado em: {log_file}")
        return 0

    missing = [
        key for key in ("OPENAI_API_KEY", "SERPER_API_KEY") if not os.getenv(key)
    ]
    if missing:
        parser.error(
            "configure as variaveis antes da execucao real: " + ", ".join(missing)
        )

    from assistente_pds.crew import AssistentePesquisaDesenvolvimentoCrew

    result = AssistentePesquisaDesenvolvimentoCrew(
        model=briefing.modelo,
        processo=briefing.processo,
        output_file=report_file,
        log_file=log_file,
    ).kickoff(
        tema=briefing.tema,
        objetivo=briefing.objetivo,
        restricoes=briefing.restricoes,
    )
    print(str(result))
    print(f"Relatorio salvo em: {report_file}")
    print(f"Log da interacao salvo em: {log_file}")
    return 0


def main() -> None:
    """Ponto de entrada instalado pelo pacote."""
    raise SystemExit(run())


if __name__ == "__main__":
    main()
