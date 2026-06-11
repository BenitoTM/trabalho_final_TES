import csv

import pytest

from assistente_pds.main import (
    build_llm_config,
    build_parser,
    run,
    selected_frameworks,
    slugify,
)
from assistente_pds.references import load_reference_corpus


def test_slugify_normalizes_portuguese_text() -> None:
    assert slugify("Arquiteturas de Agentes LLM!") == "arquiteturas-de-agentes-llm"


def test_selected_frameworks_expands_both() -> None:
    assert selected_frameworks("both") == ["crewai", "autogen"]
    assert selected_frameworks("crewai") == ["crewai"]


def test_reference_corpus_is_versioned_and_loaded() -> None:
    references = load_reference_corpus()
    assert len(references) >= 4
    assert all(reference.content for reference in references)


def test_demo_creates_required_artifacts_without_external_keys(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "")
    monkeypatch.setenv("OPENROUTER_API_KEY", "")

    exit_code = run(
        [
            "--tema",
            "Arquiteturas de Agentes LLM",
            "--output-dir",
            str(tmp_path),
            "--demo",
        ]
    )

    assert exit_code == 0
    assert (tmp_path / "rascunho.md").exists()
    assert (tmp_path / "log_crewai.txt").exists()
    assert (tmp_path / "log_autogen.txt").exists()
    assert (tmp_path / "metricas.csv").exists()
    assert (tmp_path / "comparacao.md").exists()

    draft = (tmp_path / "rascunho.md").read_text(encoding="utf-8")
    assert "## Introducao" in draft
    assert "## Desenvolvimento" in draft
    assert "## Conclusao" in draft

    with (tmp_path / "metricas.csv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    assert [row["framework"] for row in rows] == ["crewai", "autogen"]
    assert all(row["tokens_estimados"] == "true" for row in rows)


def test_live_mode_explains_required_openai_key(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "")
    monkeypatch.setenv("OPENROUTER_API_KEY", "")

    with pytest.raises(SystemExit) as exc_info:
        run(
            [
                "--tema",
                "Arquiteturas de Agentes LLM",
                "--provider",
                "openai",
                "--output-dir",
                str(tmp_path),
            ]
        )

    assert exc_info.value.code == 2


def test_live_openrouter_mode_requires_openrouter_key(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "")

    with pytest.raises(SystemExit) as exc_info:
        run(
            [
                "--tema",
                "Arquiteturas de Agentes LLM",
                "--provider",
                "openrouter",
                "--output-dir",
                str(tmp_path),
            ]
        )

    assert exc_info.value.code == 2


def test_openrouter_config_uses_expected_key_and_base_url(monkeypatch) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test")
    parser = build_parser()
    args = parser.parse_args(
        [
            "--tema",
            "Arquiteturas de Agentes LLM",
            "--provider",
            "openrouter",
            "--modelo",
            "openai/gpt-4o-mini",
        ]
    )

    config = build_llm_config(args)

    assert config.provider == "openrouter"
    assert config.api_key == "sk-or-test"
    assert config.base_url == "https://openrouter.ai/api/v1"
    assert config.model == "openai/gpt-4o-mini"
