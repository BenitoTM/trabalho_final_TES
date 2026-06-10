"""Carregamento do corpus bibliografico local."""

from __future__ import annotations

from importlib import resources

from assistente_pds.domain import ReferenceDocument


CORPUS_PACKAGE = "assistente_pds.reference_corpus"


def _metadata_value(lines: list[str], prefix: str) -> str:
    for line in lines:
        if line.startswith(prefix):
            return line.removeprefix(prefix).strip()
    return ""


def parse_reference_document(identifier: str, raw_text: str) -> ReferenceDocument:
    """Converte um arquivo Markdown do corpus em um documento estruturado."""
    lines = raw_text.splitlines()
    title = next((line.removeprefix("#").strip() for line in lines if line.startswith("# ")), identifier)
    citation = _metadata_value(lines, "Fonte:")
    content_lines = [
        line
        for line in lines
        if not line.startswith("# ") and not line.startswith("Fonte:")
    ]
    content = "\n".join(content_lines).strip()
    return ReferenceDocument(
        identifier=identifier,
        title=title,
        citation=citation,
        content=content,
    )


def load_reference_corpus() -> list[ReferenceDocument]:
    """Le as referencias fixas empacotadas no repositorio."""
    corpus_root = resources.files(CORPUS_PACKAGE)
    documents = []
    for path in sorted(corpus_root.iterdir()):
        if path.name.endswith(".md") and path.name != "__init__.py":
            identifier = path.name.removesuffix(".md")
            documents.append(
                parse_reference_document(identifier, path.read_text(encoding="utf-8"))
            )
    if not documents:
        raise RuntimeError("nenhuma referencia local encontrada no corpus")
    return documents


def render_reference_context(documents: list[ReferenceDocument]) -> str:
    """Renderiza as referencias para envio identico aos dois frameworks."""
    blocks = []
    for index, document in enumerate(documents, start=1):
        blocks.append(
            "\n".join(
                [
                    f"[R{index}] {document.title}",
                    f"Citation: {document.citation}",
                    document.content,
                ]
            )
        )
    return "\n\n---\n\n".join(blocks)
