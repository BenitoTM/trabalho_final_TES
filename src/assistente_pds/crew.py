"""Definicao da crew responsavel pelo relatorio tecnico do prototipo."""

from pathlib import Path

from crewai import Agent, Crew, Process, Task
from crewai_tools import SerperDevTool


class AssistentePesquisaDesenvolvimentoCrew:
    """Constroi a equipe CrewAI do incremento entregue no Checkpoint 2."""

    def __init__(
        self,
        *,
        model: str,
        processo: str,
        output_file: Path,
        log_file: Path,
    ) -> None:
        self.model = model
        self.processo = processo
        self.output_file = output_file
        self.log_file = log_file

    def build(self) -> Crew:
        """Monta agentes, tarefas e processo de orquestracao."""
        pesquisador = Agent(
            role="Pesquisador tecnico",
            goal=(
                "Encontrar fontes confiaveis e evidencias tecnicas sobre o "
                "problema de software solicitado."
            ),
            backstory=(
                "Voce pesquisa documentacao oficial, artigos e referencias "
                "tecnicas, distinguindo evidencia de suposicao."
            ),
            tools=[SerperDevTool()],
            llm=self.model,
            verbose=True,
        )
        analista = Agent(
            role="Analista de requisitos",
            goal=(
                "Converter evidencias e objetivo do usuario em requisitos "
                "funcionais, nao funcionais e criterios de aceite."
            ),
            backstory=(
                "Voce atua em engenharia de requisitos e mantem cada decisao "
                "rastreavel a um problema ou fonte identificada."
            ),
            llm=self.model,
            verbose=True,
        )
        arquiteto = Agent(
            role="Arquiteto de software",
            goal=(
                "Propor uma arquitetura implementavel, riscos e proximos "
                "passos coerentes com os requisitos."
            ),
            backstory=(
                "Voce desenha MVPs pequenos, testaveis e adequados a equipes "
                "academicas com prazos curtos."
            ),
            llm=self.model,
            verbose=True,
        )

        pesquisa = Task(
            description=(
                "Pesquise o tema '{tema}' para apoiar o seguinte objetivo de "
                "software: '{objetivo}'. Considere estas restricoes: "
                "'{restricoes}'. Use busca web e priorize documentacao oficial "
                "ou artigos tecnicos. Liste URLs consultadas, achados e "
                "incertezas; nao invente referencias."
            ),
            expected_output=(
                "Secao Markdown com fontes consultadas, evidencias relevantes "
                "e lacunas que precisam de validacao."
            ),
            agent=pesquisador,
        )
        requisitos = Task(
            description=(
                "Com base na pesquisa e no objetivo informado, defina o escopo "
                "do MVP de '{tema}'. Produza requisitos funcionais e nao "
                "funcionais, fora de escopo e criterios de aceite observaveis."
            ),
            expected_output=(
                "Secao Markdown com escopo, requisitos numerados, fora de "
                "escopo e criterios de aceite verificaveis."
            ),
            agent=analista,
            context=[pesquisa],
        )
        arquitetura = Task(
            description=(
                "Consolide a proposta tecnica de '{tema}' usando a pesquisa e "
                "os requisitos. Inclua componentes, fluxo de dados, stack, "
                "riscos, plano de testes e backlog curto para implementacao."
            ),
            expected_output=(
                "Relatorio Markdown final com resumo executivo, evidencias, "
                "requisitos, arquitetura, riscos, testes e proximos passos."
            ),
            agent=arquiteto,
            context=[pesquisa, requisitos],
            output_file=str(self.output_file),
        )

        processo = (
            Process.hierarchical
            if self.processo == "hierarquico"
            else Process.sequential
        )
        kwargs: dict[str, object] = {
            "agents": [pesquisador, analista, arquiteto],
            "tasks": [pesquisa, requisitos, arquitetura],
            "process": processo,
            "verbose": True,
            "output_log_file": str(self.log_file),
        }
        if processo is Process.hierarchical:
            kwargs["manager_llm"] = self.model
        return Crew(**kwargs)

    def kickoff(self, *, tema: str, objetivo: str, restricoes: str) -> object:
        """Executa a crew e retorna a saida CrewAI."""
        return self.build().kickoff(
            inputs={
                "tema": tema,
                "objetivo": objetivo,
                "restricoes": restricoes,
            }
        )
