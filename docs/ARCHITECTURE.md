# Arquitetura

## Objetivo

O sistema implementa um pipeline academico comparativo entre CrewAI e AutoGen.
A preocupacao principal e comparar frameworks sob as mesmas condicoes, nao
maximizar autonomia dos agentes.

## Decisoes centrais

1. **Contrato comum**: todo framework implementa `PipelineRunner` e retorna
   `PipelineResult`.
2. **Corpus local**: o Pesquisador recebe apenas referencias versionadas em
   `src/assistente_pds/reference_corpus/`.
3. **Configuracao de LLM centralizada**: `LLMConfig` define provider, modelo,
   temperatura, chave e `base_url`. Os runners usam essa configuracao para
   OpenAI direto ou OpenRouter.
4. **Artefatos centralizados**: runners nao decidem nomes de arquivos. A camada
   `artifacts.py` grava rascunhos, logs, metricas e comparacao.
5. **Comparacao justa**: modelo, temperatura, corpus e rubrica sao definidos
   uma vez em `PipelineRequest`.

## Fluxo

```mermaid
flowchart LR
    CLI["main.py / pipeline.py"] --> REQ["PipelineRequest"]
    REQ --> APP["AcademicWritingPipeline"]
    APP --> CREW["CrewAIAcademicRunner"]
    APP --> AUTO["AutoGenAcademicRunner"]
    APP --> DEMO["FakeAcademicRunner"]
    CREW --> RES["PipelineResult"]
    AUTO --> RES
    DEMO --> RES
    RES --> ART["write_artifacts"]
    ART --> OUT["output/"]
```

## Modulos

| Modulo | Responsabilidade |
| --- | --- |
| `domain.py` | Dataclasses e protocolo `PipelineRunner` |
| `main.py` | CLI e resolucao de provider OpenAI/OpenRouter |
| `references.py` | Leitura e renderizacao do corpus local |
| `prompts.py` | Prompts dos tres agentes |
| `pipeline.py` | Caso de uso que executa runners |
| `runners/crewai_runner.py` | Adaptador CrewAI com `Process.sequential` |
| `runners/autogen_runner.py` | Adaptador AutoGen com `Swarm` e handoffs |
| `runners/fake_runner.py` | Execucao deterministica sem API |
| `metrics.py` | Tokens, LOC, CSV e logs |
| `evaluation.py` | Rubrica automatica igual para os frameworks |
| `artifacts.py` | Escrita dos arquivos esperados pela entrega |

## Limites conhecidos

- A rubrica automatica e uma aproximacao; a avaliacao final deve incluir leitura
  humana.
- Tokens do modo demo sao estimados, e o CSV marca isso explicitamente.
- A execucao real depende de pacotes AutoGen e CrewAI instalados e de
  `OPENAI_API_KEY`.
