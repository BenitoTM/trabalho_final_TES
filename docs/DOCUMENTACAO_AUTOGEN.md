# Documentacao do AutoGen

## Objetivo deste documento

Este arquivo explica o AutoGen de forma visual e pratica, usando diagramas,
fluxos e exemplos conectados ao pipeline deste repositorio.

O foco e responder:

- o que e AutoGen;
- como agentes conversam;
- como `Swarm` e `HandoffMessage` funcionam;
- como o AutoGen foi usado neste projeto;
- quais cuidados tomar em uma execucao real.

## Visao geral

AutoGen e um framework da Microsoft para construir sistemas multiagente baseados
em conversas. Em vez de pensar primeiro em tarefas fixas, como no CrewAI, o
AutoGen modela agentes como participantes de uma conversa compartilhada.

No projeto, o AutoGen foi usado para replicar o mesmo pipeline academico:

```text
Tema -> Pesquisador -> Redator -> Revisor -> rascunho final
```

A diferenca e que a troca de controle acontece por handoffs, isto e, mensagens
especiais que transferem a proxima etapa para outro agente.

## Modelo mental

Pense no AutoGen como uma sala de conversa com regras:

| Conceito | Analogia | Papel no codigo |
| --- | --- | --- |
| `AssistantAgent` | Participante especialista | Gera mensagens e pode chamar ferramentas |
| `Swarm` | Sala coordenada por handoffs | Define quem fala apos uma transferencia |
| `HandoffMessage` | Passagem de bastao | Transfere controle para outro agente |
| `TaskResult` | Ata da conversa | Guarda todas as mensagens produzidas |
| `TerminationCondition` | Regra de parada | Encerra quando o fluxo terminou |
| `ModelClient` | Cliente do LLM | Chama OpenAI, OpenRouter ou endpoint compativel |

## Diagrama conceitual

```mermaid
flowchart TD
    U["Task inicial<br/>Tema academico"] --> S["Swarm"]
    S --> P["AssistantAgent<br/>pesquisador"]
    P --> H1["HandoffMessage<br/>target=redator"]
    H1 --> R["AssistantAgent<br/>redator"]
    R --> H2["HandoffMessage<br/>target=revisor"]
    H2 --> V["AssistantAgent<br/>revisor"]
    V --> F["Texto final + FINALIZADO"]
    F --> T["TextMentionTermination"]
    T --> O["TaskResult<br/>mensagens + metricas"]

    MC["OpenAIChatCompletionClient<br/>OpenRouter/OpenAI"] --> P
    MC --> R
    MC --> V
```

## Fluxo usado neste projeto

```mermaid
sequenceDiagram
    participant CLI as CLI / pipeline.py
    participant Runner as AutoGenAcademicRunner
    participant Team as Swarm
    participant P as pesquisador
    participant R as redator
    participant V as revisor
    participant Out as output/

    CLI->>Runner: PipelineRequest<br/>tema, LLMConfig, referencias
    Runner->>Runner: cria OpenAIChatCompletionClient
    Runner->>Team: cria Swarm com 3 AssistantAgents
    CLI->>Team: task inicial
    Team->>P: primeira mensagem da tarefa
    P-->>Team: HandoffMessage target=redator
    Team->>R: contexto compartilhado
    R-->>Team: rascunho + HandoffMessage target=revisor
    Team->>V: contexto compartilhado
    V-->>Team: texto final + FINALIZADO
    Team-->>Runner: TaskResult com mensagens
    Runner-->>CLI: PipelineResult
    CLI->>Out: rascunho, log, metricas
```

## Como o Swarm escolhe o proximo agente

No `Swarm`, cada agente pode gerar um handoff. O handoff informa quem deve
assumir a conversa em seguida.

```mermaid
flowchart LR
    A["pesquisador"] -- "transfer_to_redator()" --> B["redator"]
    B -- "transfer_to_revisor()" --> C["revisor"]
    C -- "FINALIZADO" --> D["fim"]
```

Esse fluxo depende de tool/function calling, porque o handoff e implementado
como uma chamada de ferramenta. Por isso, o modelo usado no AutoGen precisa
suportar tools.

## Onde esta no codigo

Implementacao principal:

```text
src/assistente_pds/runners/autogen_runner.py
```

Pontos relevantes:

- `AutoGenAcademicRunner.run()` executa o fluxo assincrono;
- `_model_client_kwargs()` monta provider, `api_key`, `base_url` e `model_info`;
- `AssistantAgent(..., handoffs=[...])` define para onde cada agente pode passar;
- `Swarm(..., max_turns=12)` limita custo e evita loops longos;
- `TextMentionTermination("FINALIZADO")` encerra a conversa.

## Exemplo simplificado

```python
import asyncio

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.conditions import TextMentionTermination
from autogen_agentchat.teams import Swarm
from autogen_ext.models.openai import OpenAIChatCompletionClient


async def main() -> None:
    model_client = OpenAIChatCompletionClient(
        model="openai/gpt-4o-mini",
        api_key="OPENROUTER_API_KEY",
        base_url="https://openrouter.ai/api/v1",
        temperature=0.0,
        parallel_tool_calls=False,
        include_name_in_message=False,
        model_info={
            "vision": False,
            "function_calling": True,
            "json_output": False,
            "structured_output": False,
            "family": "unknown",
            "multiple_system_messages": True,
        },
    )

    pesquisador = AssistantAgent(
        "pesquisador",
        model_client=model_client,
        handoffs=["redator"],
        system_message="Sintetize referencias locais e transfira para redator.",
    )

    redator = AssistantAgent(
        "redator",
        model_client=model_client,
        handoffs=["revisor"],
        system_message="Redija o rascunho e transfira para revisor.",
    )

    revisor = AssistantAgent(
        "revisor",
        model_client=model_client,
        handoffs=[],
        system_message="Revise e termine com FINALIZADO.",
    )

    team = Swarm(
        participants=[pesquisador, redator, revisor],
        termination_condition=TextMentionTermination("FINALIZADO"),
        max_turns=12,
    )

    try:
        result = await team.run(task="Tema: Arquiteturas de Agentes LLM")
        final_text = result.messages[-1].content.replace("FINALIZADO", "").strip()
        print(final_text)
    finally:
        await model_client.close()


asyncio.run(main())
```

## Como executar no projeto

Execucao simulada, sem API:

```bash
python pipeline.py \
  --tema "Arquiteturas de Agentes LLM" \
  --framework autogen \
  --demo
```

Execucao real via OpenRouter:

```bash
python pipeline.py \
  --tema "Arquiteturas de Agentes LLM" \
  --framework autogen \
  --provider openrouter \
  --modelo openai/gpt-4o-mini
```

Saidas principais:

```text
output/rascunho.md
output/rascunho_autogen.md
output/log_autogen.txt
output/metricas.csv
```

## O que observar nos resultados

| Ponto | Como avaliar |
| --- | --- |
| Handoffs | Verificar `transfer_to_*` em `log_autogen.txt` |
| Conclusao | Verificar se `FINALIZADO` apareceu no log |
| Uso do corpus | Conferir se `[R1]` a `[R4]` aparecem no texto |
| Custo | Consultar `total_tokens` no CSV |
| Latencia | Consultar `latencia_s` no CSV |
| Ruido de conversa | Procurar handoffs duplicados ou eventos extras |

## Pontos fortes observados

Na execucao com `openai/gpt-4o-mini` via OpenRouter, o AutoGen foi mais rapido e
consumiu menos tokens que o CrewAI. O log tambem deixou a conversa rastreavel:
foi possivel ver o handoff do Pesquisador para o Redator e do Redator para o
Revisor.

Esse comportamento e util quando a apresentacao precisa mostrar como os agentes
trocaram mensagens e como o controle mudou de um agente para outro.

## Limitacoes observadas

- O texto final ficou mais generico que o do CrewAI.
- O resultado usou menos referencias do corpus.
- O log mostrou handoff duplicado do Pesquisador para o Redator.
- O fluxo depende de tool/function calling.
- Modelos sem suporte a tools podem falhar no `Swarm`.

## Boas praticas

1. Usar modelos que suportem tool/function calling.
2. Definir `parallel_tool_calls=False` para evitar multiplos handoffs ao mesmo
   tempo.
3. Usar uma condicao de termino clara, como `TextMentionTermination`.
4. Definir `max_turns` para limitar custo e loops.
5. Escrever prompts que obriguem o agente a produzir conteudo antes do handoff.
6. Conferir o log conversacional para detectar redundancias.

## Quando escolher AutoGen

AutoGen e uma boa escolha quando:

- a rastreabilidade da conversa e importante;
- o fluxo exige handoffs ou transferencia dinamica de controle;
- voce quer registrar eventos detalhados de cada agente;
- a tarefa pode se beneficiar de debate, reflexao ou troca de mensagens;
- eficiencia em tokens e latencia e uma prioridade.

## Diferenca principal para CrewAI

```mermaid
flowchart TB
    subgraph CrewAI
        C1["Tarefas predefinidas"] --> C2["Process.sequential"]
        C2 --> C3["Resultado final"]
    end

    subgraph AutoGen
        A1["Conversa compartilhada"] --> A2["HandoffMessage"]
        A2 --> A3["TerminationCondition"]
    end
```

CrewAI organiza melhor pipelines lineares de tarefas. AutoGen deixa mais claro o
historico conversacional e a transferencia de controle entre agentes.

## Fontes oficiais

- AutoGen AgentChat Teams: https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/tutorial/teams.html
- AutoGen Swarm: https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/swarm.html
- AutoGen Handoffs: https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/design-patterns/handoffs.html
- AutoGen OpenAI client: https://microsoft.github.io/autogen/stable/reference/python/autogen_ext.models.openai.html
