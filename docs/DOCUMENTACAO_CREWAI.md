# Documentacao do CrewAI

## Objetivo deste documento

Este arquivo explica o CrewAI de forma visual e pratica, usando diagramas,
fluxos e exemplos conectados ao pipeline deste repositorio.

O foco e responder:

- o que e CrewAI;
- quais sao seus conceitos principais;
- como o fluxo de agentes funciona;
- como ele foi usado neste projeto;
- quais cuidados tomar em uma execucao real.

## Visao geral

CrewAI e um framework Python para orquestrar agentes autonomos. A ideia central
e montar uma equipe, chamada `Crew`, composta por agentes especializados que
executam tarefas em uma ordem definida.

No projeto, o CrewAI foi usado para implementar um pipeline academico linear:

```text
Tema -> Pesquisador -> Redator -> Revisor -> rascunho final
```

Cada agente tem um papel claro e cada tarefa recebe o contexto da tarefa
anterior.

## Modelo mental

Pense no CrewAI como uma equipe de trabalho:

| Conceito | Analogia | Papel no codigo |
| --- | --- | --- |
| `Agent` | Pessoa especialista | Executa uma responsabilidade especifica |
| `Task` | Atividade atribuida | Descreve o que o agente deve entregar |
| `Crew` | Equipe | Junta agentes, tarefas e processo |
| `Process` | Modo de trabalho | Define a ordem de execucao |
| `LLM` | Motor cognitivo | Modelo usado pelos agentes |

## Diagrama conceitual

```mermaid
flowchart TD
    LLM["LLM<br/>openai/gpt-4o-mini via OpenRouter"] --> A1["Agent: Pesquisador"]
    LLM --> A2["Agent: Redator"]
    LLM --> A3["Agent: Revisor"]

    T1["Task 1<br/>Sintetizar referencias locais"] --> A1
    T2["Task 2<br/>Redigir rascunho academico"] --> A2
    T3["Task 3<br/>Revisar texto final"] --> A3

    A1 --> O1["Sintese"]
    O1 --> T2
    A2 --> O2["Rascunho"]
    O2 --> T3
    A3 --> O3["Texto revisado"]

    C["Crew<br/>Process.sequential"] -.coordena.-> T1
    C -.coordena.-> T2
    C -.coordena.-> T3
```

## Fluxo usado neste projeto

```mermaid
sequenceDiagram
    participant CLI as CLI / pipeline.py
    participant Runner as CrewAIAcademicRunner
    participant Crew as CrewAI Crew
    participant P as Pesquisador
    participant R as Redator
    participant V as Revisor
    participant Out as output/

    CLI->>Runner: PipelineRequest<br/>tema, LLMConfig, referencias
    Runner->>Crew: cria Agent, Task e Process.sequential
    Crew->>P: Task 1 - sintetizar corpus local
    P-->>Crew: sintese estruturada
    Crew->>R: Task 2 com contexto da sintese
    R-->>Crew: rascunho academico
    Crew->>V: Task 3 com contexto do rascunho
    V-->>Crew: texto final revisado
    Crew-->>Runner: resultado e uso de tokens
    Runner-->>CLI: PipelineResult
    CLI->>Out: rascunho, log, metricas
```

## Processo sequencial

O projeto usa `Process.sequential`. Esse processo e adequado quando cada etapa
depende da etapa anterior.

```mermaid
flowchart LR
    Input["Tema + referencias locais"] --> T1["Task 1<br/>Pesquisa"]
    T1 --> T2["Task 2<br/>Redacao"]
    T2 --> T3["Task 3<br/>Revisao"]
    T3 --> Final["rascunho_crewai.md"]
```

Vantagens para este trabalho:

- fluxo facil de explicar no painel;
- menor ambiguidade de controle;
- boa aderencia ao pipeline pesquisador -> redator -> revisor;
- comparacao direta com o fluxo AutoGen.

## Onde esta no codigo

Implementacao principal:

```text
src/assistente_pds/runners/crewai_runner.py
```

Pontos relevantes:

- `CrewAIAcademicRunner.run()` cria os agentes e tarefas;
- `LLM(...)` recebe provider, modelo, temperatura, chave e `base_url`;
- `Crew(..., process=Process.sequential)` executa o fluxo linear;
- o runner retorna um `PipelineResult` padronizado.

## Exemplo simplificado

```python
from crewai import Agent, Crew, LLM, Process, Task

llm = LLM(
    model="openai/gpt-4o-mini",
    provider="openrouter",
    api_key="OPENROUTER_API_KEY",
    base_url="https://openrouter.ai/api/v1",
    temperature=0.0,
)

pesquisador = Agent(
    role="Pesquisador",
    goal="Sintetizar referencias locais sobre o tema.",
    backstory="Especialista em leitura academica controlada.",
    llm=llm,
)

redator = Agent(
    role="Redator",
    goal="Transformar a sintese em rascunho academico.",
    backstory="Escritor academico focado em clareza.",
    llm=llm,
)

revisor = Agent(
    role="Revisor",
    goal="Revisar clareza, coerencia e rigor.",
    backstory="Editor academico conservador com fontes.",
    llm=llm,
)

pesquisa = Task(
    description="Sintetize as referencias locais sobre {tema}.",
    expected_output="Sintese estruturada com achados e referencias.",
    agent=pesquisador,
)

redacao = Task(
    description="Redija um texto academico com base na sintese.",
    expected_output="Rascunho em Markdown.",
    agent=redator,
    context=[pesquisa],
)

revisao = Task(
    description="Revise o texto final.",
    expected_output="Texto final revisado em Markdown.",
    agent=revisor,
    context=[redacao],
)

crew = Crew(
    agents=[pesquisador, redator, revisor],
    tasks=[pesquisa, redacao, revisao],
    process=Process.sequential,
)

resultado = crew.kickoff(inputs={"tema": "Arquiteturas de Agentes LLM"})
```

## Como executar no projeto

Execucao simulada, sem API:

```bash
python pipeline.py \
  --tema "Arquiteturas de Agentes LLM" \
  --framework crewai \
  --demo
```

Execucao real via OpenRouter:

```bash
python pipeline.py \
  --tema "Arquiteturas de Agentes LLM" \
  --framework crewai \
  --provider openrouter \
  --modelo openai/gpt-4o-mini
```

Saidas principais:

```text
output/rascunho.md
output/rascunho_crewai.md
output/log_crewai.txt
output/metricas.csv
```

## O que observar nos resultados

| Ponto | Como avaliar |
| --- | --- |
| Uso do corpus | Verificar se `[R1]` a `[R4]` aparecem no texto |
| Clareza | Verificar introducao, desenvolvimento e conclusao |
| Rigor | Conferir se o texto nao inventa fontes |
| Custo | Consultar `total_tokens` em `output/metricas.csv` |
| Latencia | Consultar `latencia_s` em `output/metricas.csv` |

## Pontos fortes observados

Na execucao com `openai/gpt-4o-mini` via OpenRouter, o CrewAI produziu o texto
mais completo. Ele usou todas as referencias locais, abordou CrewAI, AutoGen,
handoffs, rastreabilidade, reprodutibilidade e desafios de coordenacao.

Isso confirma que o modelo de tarefas sequenciais funciona bem para pipelines
academicos lineares.

## Limitacoes observadas

- O custo em tokens foi maior que no AutoGen.
- A saida pode vir envolvida em bloco de codigo Markdown.
- O processo sequencial e simples, mas menos flexivel para fluxos dinamicos.
- Se a tarefa exigir tomada de decisao aberta, um processo hierarquico ou um
  Flow poderia ser mais adequado.

## Boas praticas

1. Definir papeis pequenos e claros.
2. Usar `expected_output` especifico em cada `Task`.
3. Passar contexto explicitamente entre tarefas.
4. Evitar busca web quando a comparacao precisa ser reproduzivel.
5. Registrar tokens, latencia e qualidade em artefatos separados.
6. Usar temperatura baixa em experimentos comparativos.

## Quando escolher CrewAI

CrewAI e uma boa escolha quando:

- o fluxo pode ser modelado como tarefas;
- as responsabilidades dos agentes sao bem definidas;
- a ordem de execucao e previsivel;
- voce quer menos codigo de orquestracao;
- a prioridade e qualidade e completude do resultado final.

## Fontes oficiais

- CrewAI Introduction: https://docs.crewai.com/en/introduction
- CrewAI Agents: https://docs.crewai.com/en/concepts/agents
- CrewAI Crews: https://docs.crewai.com/en/concepts/crews
- CrewAI LLM connections: https://docs.crewai.com/en/learn/llm-connections
