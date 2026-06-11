# Documentacao Geral do Teste e Resultados

## Objetivo

Este documento explica como o teste comparativo funciona e resume os resultados
obtidos na execucao real presente em `output/`.

O teste compara duas implementacoes do mesmo fluxo de redacao academica:

```text
Tema -> Pesquisador -> Redator -> Revisor -> rascunho final
```

Os dois frameworks recebem o mesmo tema, o mesmo corpus local e a mesma
configuracao de modelo. A diferenca esta na forma de orquestracao:

- CrewAI executa tarefas sequenciais com `Process.sequential`.
- AutoGen executa uma conversa multiagente com `Swarm` e handoffs.

## Configuracao da execucao analisada

Os dados abaixo foram extraidos dos artefatos atuais em `output/metricas.csv` e
`output/comparacao.md`.

| Parametro | Valor |
| --- | --- |
| Tema | `Arquiteturas de Agentes LLM` |
| Provider | `openrouter` |
| Modelo | `openai/gpt-4o-mini` |
| Temperatura | `0.0` |
| Frameworks | CrewAI e AutoGen |
| Modo | Execucao real, com tokens medidos |
| Tokens estimados | `false` |
| Referencias locais | 4 documentos |

## Corpus usado no teste

O corpus fica em `src/assistente_pds/reference_corpus/` e e carregado pelo
modulo `src/assistente_pds/references.py`.

| Marcador | Arquivo | Tema |
| --- | --- | --- |
| `[R1]` | `01_crewai.md` | CrewAI: orquestracao por papeis, tarefas e processos |
| `[R2]` | `02_autogen.md` | AutoGen: conversa multiagente e equipes |
| `[R3]` | `03_handoffs.md` | Handoffs e Swarm no AutoGen |
| `[R4]` | `04_agents_survey.md` | Sistemas agenticos baseados em LLM |

O uso de corpus local evita busca web durante o experimento e melhora a
reprodutibilidade da comparacao.

## Fluxo geral do teste

```mermaid
flowchart TD
    CLI["pipeline.py<br/>argumentos da CLI"] --> Env[".env<br/>provider, chave, modelo"]
    CLI --> Corpus["Corpus local<br/>4 referencias Markdown"]
    Env --> Request["PipelineRequest"]
    Corpus --> Request
    Request --> Pipeline["AcademicWritingPipeline"]

    Pipeline --> CrewRunner["CrewAIAcademicRunner"]
    Pipeline --> AutoRunner["AutoGenAcademicRunner"]

    CrewRunner --> CrewResult["PipelineResult CrewAI"]
    AutoRunner --> AutoResult["PipelineResult AutoGen"]

    CrewResult --> Artifacts["write_artifacts()"]
    AutoResult --> Artifacts

    Artifacts --> Drafts["rascunho_*.md"]
    Artifacts --> Logs["log_*.txt"]
    Artifacts --> Metrics["metricas.csv"]
    Artifacts --> Compare["comparacao.md"]
```

## Como o teste funciona no codigo

1. `pipeline.py` le os argumentos da CLI e carrega variaveis do `.env`.
2. `build_llm_config()` monta o `LLMConfig` com provider, modelo, temperatura,
   chave de API e `base_url`.
3. `load_reference_corpus()` carrega as quatro referencias locais.
4. `PipelineRequest` agrupa tema, configuracao de LLM e corpus.
5. `AcademicWritingPipeline` executa os runners solicitados.
6. Cada runner retorna um `PipelineResult` com texto final, mensagens, tokens,
   latencia, linhas de codigo e metadados.
7. `write_artifacts()` grava rascunhos, logs, metricas e comparacao.

Comando equivalente para reproduzir a execucao analisada:

```bash
python pipeline.py \
  --tema "Arquiteturas de Agentes LLM" \
  --provider openrouter \
  --modelo openai/gpt-4o-mini \
  --temperatura 0.0
```

Pre-requisitos para a execucao real:

- ambiente virtual ativo;
- dependencias instaladas com `pip install -r requirements.txt`;
- `OPENROUTER_API_KEY` configurada no `.env`;
- `LLM_PROVIDER=openrouter` ou uso explicito de `--provider openrouter`.

## Artefatos gerados

| Arquivo | Conteudo |
| --- | --- |
| `output/rascunho.md` | Rascunho principal. Quando CrewAI e AutoGen rodam juntos, usa CrewAI como principal. |
| `output/rascunho_crewai.md` | Texto final produzido pelo fluxo CrewAI. |
| `output/rascunho_autogen.md` | Texto final produzido pelo fluxo AutoGen. |
| `output/log_crewai.txt` | Saida de cada etapa do fluxo CrewAI. |
| `output/log_autogen.txt` | Mensagens, handoffs e eventos do fluxo AutoGen. |
| `output/metricas.csv` | Metricas comparativas em CSV. |
| `output/comparacao.md` | Comparacao resumida entre os frameworks. |

## Metricas avaliadas

| Metrica | Origem |
| --- | --- |
| `latencia_s` | Tempo de execucao medido pelo runner. |
| `prompt_tokens` | Tokens de entrada reportados pelo framework/model client. |
| `completion_tokens` | Tokens de saida reportados pelo framework/model client. |
| `total_tokens` | Soma de prompt e completion tokens. |
| `loc_runner` | Linhas de codigo do runner do framework. |
| `qualidade_coerencia` | Rubrica local baseada na presenca de secoes esperadas. |
| `qualidade_rigor` | Rubrica local baseada no uso de marcadores `[R1]`, `[R2]` etc. |
| `qualidade_completude` | Rubrica local baseada em termos do tema e secoes esperadas. |
| `qualidade_media` | Media das tres notas de qualidade. |
| `caracteres_saida` | Tamanho do texto final produzido. |

A rubrica de qualidade e deterministica e esta em
`src/assistente_pds/evaluation.py`. Ela nao substitui avaliacao humana, mas
permite comparar as saidas com os mesmos criterios.

## Resultados quantitativos

| Framework | Latencia | Prompt tokens | Completion tokens | Total tokens | Qualidade media | Caracteres |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CrewAI | 21.671s | 8.583 | 6.219 | 14.802 | 4.33 | 3.070 |
| AutoGen | 14.161s | 1.884 | 1.016 | 2.900 | 3.67 | 2.385 |

Leitura dos numeros:

- AutoGen foi 7.510s mais rapido, cerca de 34,7% abaixo da latencia do CrewAI.
- AutoGen consumiu 11.902 tokens a menos, cerca de 80,4% menos tokens.
- CrewAI teve qualidade media maior: 4.33 contra 3.67.
- CrewAI produziu uma saida maior e mais completa.

## Fluxo CrewAI

O CrewAI usa uma `Crew` com tres agentes e tres tarefas sequenciais.

```mermaid
sequenceDiagram
    participant P as Pesquisador
    participant R as Redator
    participant V as Revisor
    P->>R: sintese das referencias locais
    R->>V: rascunho academico em Markdown
    V-->>V: revisao final
```

### Resultado por etapa - CrewAI

| Etapa | Agente | Resultado obtido |
| --- | --- | --- |
| 1 | Pesquisador | Produziu uma sintese estruturada com achados, conceitos-chave, lacunas e referencias usadas. Usou `[R1]`, `[R2]`, `[R3]` e `[R4]`. |
| 2 | Redator | Transformou a sintese em rascunho academico com introducao, desenvolvimento, conclusao e referencias. Comparou CrewAI e AutoGen, explicou handoffs e destacou desafios de coordenacao e avaliacao. |
| 3 | Revisor | Revisou clareza, coerencia e rigor. Manteve a estrutura academica, preservou as quatro referencias e ajustou termos como "Sistemas Agenticos". |

### Detalhe da etapa 1 - Pesquisador

O Pesquisador identificou cinco blocos principais:

- CrewAI organiza agentes por papeis, objetivos e contextos narrativos.
- AutoGen favorece conversa multiagente, rastreabilidade e transferencia de
  controle.
- O padrao Handoff do AutoGen e adequado para fluxos com etapas claras.
- Sistemas agenticos baseados em LLM trazem desafios de coordenacao, avaliacao,
  custo e consumo de recursos.
- A avaliacao deve considerar qualidade final, rastreabilidade e
  reprodutibilidade.

Tambem listou lacunas:

- falta de estudos comparativos diretos entre CrewAI e AutoGen;
- pouca exploracao pratica de desafios de coordenacao;
- ausencia de metricas especificas para avaliar consumo de recursos;
- risco de generalizacao limitada por casos de uso especificos.

### Detalhe da etapa 2 - Redator

O Redator produziu um rascunho com a estrutura solicitada:

```text
# Arquiteturas de Agentes LLM
## Introducao
## Desenvolvimento
## Conclusao
## Referencias utilizadas
```

O conteudo abordou:

- organizacao de agentes no CrewAI;
- conversa multiagente no AutoGen;
- handoffs como mecanismo de transferencia de controle;
- desafios de coordenacao, rastreabilidade e reprodutibilidade;
- necessidade de metricas para avaliacao de recursos.

Ponto de atencao: a saida do Redator veio envolvida em bloco
````text
```markdown
...
```
````

Esse detalhe tambem apareceu no rascunho final salvo.

### Detalhe da etapa 3 - Revisor

O Revisor manteve a estrutura do texto e realizou ajustes de linguagem. O
resultado final:

- preservou as secoes academicas;
- manteve as referencias `[R1]`, `[R2]`, `[R3]` e `[R4]`;
- reforcou os topicos centrais do tema;
- nao adicionou fontes externas.

### Avaliacao do CrewAI

O CrewAI foi o melhor resultado textual desta execucao. O texto final ficou mais
aderente ao corpus local e apresentou maior completude. O custo operacional,
entretanto, foi maior: 14.802 tokens e 21.671s de latencia.

## Fluxo AutoGen

O AutoGen usa `Swarm`, agentes `AssistantAgent` e handoffs entre participantes.

```mermaid
sequenceDiagram
    participant U as Usuario
    participant P as pesquisador
    participant R as redator
    participant V as revisor
    U->>P: tema e instrucao do fluxo
    P->>R: transfer_to_redator
    R->>V: transfer_to_revisor
    V-->>U: texto final + FINALIZADO
```

### Resultado por etapa - AutoGen

| Etapa | Agente/evento | Resultado obtido |
| --- | --- | --- |
| 0 | Usuario | Enviou o tema e a instrucao para executar `Pesquisador -> Redator -> Revisor` usando somente o corpus local. |
| 1 | pesquisador | Nao produziu uma sintese textual visivel no log. Emitiu duas chamadas duplicadas de `transfer_to_redator`. |
| 2 | redator | Produziu um rascunho academico diretamente, mas mais generico que o CrewAI. Citou apenas `[R1]` e `[R2]`. |
| 3 | redator -> revisor | Executou `transfer_to_revisor` com sucesso. |
| 4 | revisor | Entregou a versao final e incluiu `FINALIZADO`, permitindo o encerramento pela condicao de termino. |

### Detalhe da etapa 1 - Pesquisador

O log registrou duas chamadas de ferramenta iguais:

```text
transfer_to_redator
transfer_to_redator
```

As duas chamadas foram executadas com sucesso, mas isso indica redundancia no
handoff inicial. O agente transferiu o controle sem registrar uma sintese
textual intermediaria equivalente a do CrewAI.

### Detalhe da etapa 2 - Redator

O Redator escreveu um texto com:

- introducao sobre arquiteturas de agentes LLM;
- desenvolvimento sobre agentes de dialogo, agentes de execucao e desafios;
- conclusao sobre interacao humano-computador, automacao e personalizacao;
- referencias utilizadas apenas como `[R1]` e `[R2]`.

O rascunho foi coerente, mas ficou menos conectado ao corpus completo. Ele nao
explorou diretamente `[R3]` sobre handoffs nem `[R4]` sobre sistemas agenticos,
avaliacao, custo e reprodutibilidade.

### Detalhe da etapa 3 - Revisor

O Revisor manteve o conteudo produzido pelo Redator e finalizou a conversa com
o marcador `FINALIZADO`. O texto final salvo em `output/rascunho_autogen.md`
remove esse marcador.

O Revisor nao recuperou as referencias ausentes `[R3]` e `[R4]`, portanto o
resultado final permaneceu mais generico que o do CrewAI.

### Avaliacao do AutoGen

O AutoGen foi mais eficiente em tempo e tokens. Tambem deixou o fluxo de
controle mais visivel no log, especialmente pelas mensagens de handoff.

O ponto fraco foi a qualidade textual: a saida ficou menos completa, usou menos
referencias do corpus e apresentou handoff duplicado no inicio.

## Comparacao qualitativa

| Criterio | CrewAI | AutoGen |
| --- | --- | --- |
| Uso do corpus | Usou `[R1]` a `[R4]`. | Usou apenas `[R1]` e `[R2]`. |
| Clareza do fluxo | Fluxo linear simples por tarefas. | Fluxo rastreavel por mensagens e handoffs. |
| Qualidade textual | Mais completo e aderente ao tema. | Mais generico. |
| Custo em tokens | Maior consumo. | Menor consumo. |
| Latencia | Mais lento. | Mais rapido. |
| Problema observado | Saida veio com fence Markdown. | Handoff duplicado e pouca sintese do Pesquisador. |

## Conclusao da execucao

Nesta execucao com `openai/gpt-4o-mini` via OpenRouter:

- CrewAI venceu em qualidade, rigor de referencias e completude.
- AutoGen venceu em latencia, economia de tokens e rastreabilidade do fluxo.
- Para a entrega academica, CrewAI deve ser apresentado como melhor resultado
  textual.
- AutoGen deve ser apresentado como alternativa eficiente e rastreavel, mas que
  precisa de refinamento nos prompts e handoffs.

O resultado tambem mostra que a comparacao deve ser lida como uma amostra de
experimento. Para uma conclusao mais forte, o ideal e repetir o teste com mais
temas e comparar a consistencia dos resultados.

## Melhorias recomendadas

1. Remover automaticamente fences Markdown de `rascunho_crewai.md`.
2. Reforcar no prompt AutoGen que o Pesquisador deve produzir uma sintese antes
   do handoff.
3. Exigir explicitamente que AutoGen use `[R1]`, `[R2]`, `[R3]` e `[R4]`.
4. Investigar a causa do handoff duplicado no Pesquisador do AutoGen.
5. Executar mais temas para reduzir risco de conclusao baseada em uma unica
   amostra.

## Arquivos consultados para este relatorio

- `output/metricas.csv`
- `output/comparacao.md`
- `output/log_crewai.txt`
- `output/log_autogen.txt`
- `output/rascunho_crewai.md`
- `output/rascunho_autogen.md`
- `docs/RELATORIO_RESULTADOS.md`
- `src/assistente_pds/main.py`
- `src/assistente_pds/pipeline.py`
- `src/assistente_pds/runners/crewai_runner.py`
- `src/assistente_pds/runners/autogen_runner.py`
- `src/assistente_pds/evaluation.py`
- `src/assistente_pds/reference_corpus/`
