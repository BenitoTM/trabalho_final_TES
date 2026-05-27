import json

import pytest

from assistente_pds.main import artifact_paths, run, slugify


def test_slugify_normalizes_portuguese_text() -> None:
    assert slugify("Aplicacao de Revisao Tecnica!") == "aplicacao-de-revisao-tecnica"


def test_demo_creates_report_and_log_without_external_keys(tmp_path, monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("SERPER_API_KEY", raising=False)

    exit_code = run(
        [
            "--tema",
            "API de chamados",
            "--objetivo",
            "Priorizar tickets para uma equipe pequena.",
            "--output-dir",
            str(tmp_path),
            "--demo",
        ]
    )

    report, log = artifact_paths("API de chamados", tmp_path)
    assert exit_code == 0
    assert "Execucao de demonstracao" in report.read_text(encoding="utf-8")
    assert json.loads(log.read_text(encoding="utf-8"))["modo"] == "demo"


def test_live_mode_explains_required_keys(tmp_path, monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("SERPER_API_KEY", raising=False)

    with pytest.raises(SystemExit) as exc_info:
        run(
            [
                "--tema",
                "API de chamados",
                "--objetivo",
                "Priorizar tickets.",
                "--output-dir",
                str(tmp_path),
            ]
        )

    assert exc_info.value.code == 2
