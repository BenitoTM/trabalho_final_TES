"""Prompts compartilhados entre os runners reais."""

from __future__ import annotations

from assistente_pds.domain import PipelineRequest
from assistente_pds.references import render_reference_context


RESEARCHER_ROLE = "Pesquisador"
WRITER_ROLE = "Redator"
REVIEWER_ROLE = "Revisor"


def research_prompt(request: PipelineRequest) -> str:
    """Instrucao do agente pesquisador."""
    return f"""Voce e o Pesquisador do pipeline academico.

Tema: {request.topic}

Sua tarefa e sintetizar somente as referencias locais abaixo. Nao faca busca web,
nao invente fontes e nao cite materiais fora deste corpus. Entregue:

1. tres a cinco achados relevantes;
2. conceitos-chave para explicar o tema;
3. lacunas ou limitacoes observaveis nas referencias;
4. referencias usadas no formato [R1], [R2] etc.

Referencias locais:

{render_reference_context(request.references)}
"""


def writer_prompt(request: PipelineRequest) -> str:
    """Instrucao do agente redator."""
    return f"""Voce e o Redator academico.

Tema: {request.topic}

Redija um rascunho em Markdown a partir da sintese do Pesquisador. Use estrutura:

# {request.topic}

## Introducao
## Desenvolvimento
## Conclusao
## Referencias utilizadas

Mantenha tom academico, claro e direto. Cite apenas referencias do corpus com
marcadores [R1], [R2] etc.
"""


def reviewer_prompt() -> str:
    """Instrucao do agente revisor."""
    return """Voce e o Revisor academico.

Revise o rascunho do Redator quanto a clareza, coerencia, completude e rigor.
Entregue somente o texto final revisado em Markdown. Nao adicione fontes novas.
"""


def autogen_system_messages(request: PipelineRequest) -> dict[str, str]:
    """Mensagens de sistema para AutoGen Swarm."""
    return {
        "pesquisador": (
            research_prompt(request)
            + "\nAo terminar, transfira para redator usando handoff."
        ),
        "redator": (
            writer_prompt(request)
            + "\nAo terminar, transfira para revisor usando handoff."
        ),
        "revisor": reviewer_prompt() + "\nAo terminar, inclua FINALIZADO.",
    }
