# CrewAI & AutoGen: Pipeline de Redacao Academica

Projeto do grupo G3 para a disciplina **Topicos em Engenharia de Software**
da PUC-Campinas. O repositorio implementa um mini-projeto comparativo entre
**CrewAI** e **AutoGen**: uma CLI recebe um tema academico e executa tres
agentes especializados.

```text
Tema -> Pesquisador -> Redator -> Revisor -> rascunho.md
```

O Pesquisador sintetiza apenas o corpus local versionado em
`src/assistente_pds/reference_corpus/`. Nao ha busca web em tempo de execucao,
para manter o experimento reproduzivel.

## Entregaveis tecnicos

Comando principal:

```bash
python pipeline.py --tema "Arquiteturas de Agentes LLM" --demo
```

Artefatos gerados em `output/`:

```text
output/rascunho.md
output/log_crewai.txt
output/log_autogen.txt
output/metricas.csv
output/comparacao.md
```

Quando `--framework both` e usado, tambem sao gravados
`rascunho_crewai.md` e `rascunho_autogen.md` para inspecionar as duas saidas.

## Arquitetura

O codigo segue portas e adaptadores:

```text
CLI
  -> AcademicWritingPipeline
      -> PipelineRunner (CrewAI | AutoGen | Demo)
          -> PipelineResult
  -> ArtifactWriter
  -> Metrics CSV
```

CrewAI e AutoGen ficam isolados em runners com o mesmo contrato. A camada de
aplicacao controla entrada, referencias, metricas e nomes dos arquivos.

Toda a documentacao complementar esta concentrada em `docs/`.

Principais documentos:

- [Arquitetura](docs/ARCHITECTURE.md)
- [Experimentos](docs/EXPERIMENTS.md)
- [Referencias](docs/REFERENCIAS.md)
- [Prompts](docs/prompts.md)
- [Metricas](docs/metricas.md)
- [Documentacao CrewAI](docs/DOCUMENTACAO_CREWAI.md)
- [Documentacao AutoGen](docs/DOCUMENTACAO_AUTOGEN.md)
- [Documentacao geral do teste e resultados](docs/DOCUMENTACAO_TESTE_RESULTADOS.md)
- [Analise comparativa dos fluxos](docs/ANALISE_COMPARATIVA_FLUXOS.md)
- [Relatorio de resultados](docs/RELATORIO_RESULTADOS.md)

Diagramas de fluxo:

- [Fluxo CrewAI](docs/fluxo_crewai.png)
- [Fluxo AutoGen](docs/fluxo_autogen.png)
- [Fluxo comparativo CrewAI vs AutoGen](docs/fluxo_comparativo_crewai_autogen.png)

## Instalar

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
```

O projeto requer Python `>=3.11,<3.14`.

## Executar sem API

Modo recomendado para validar a entrega localmente:

```bash
python pipeline.py \
  --tema "Arquiteturas de Agentes LLM" \
  --demo
```

Tambem e possivel rodar apenas um framework simulado:

```bash
pipeline-academico \
  --tema "Protocolos de Comunicacao Multiagente (A2A e MCP)" \
  --framework crewai \
  --demo
```

## Executar com LLM via OpenAI

```bash
cp .env.example .env
# Preencha OPENAI_API_KEY no .env

pipeline-academico \
  --tema "Avaliacao e Benchmarks para Sistemas Agenticos" \
  --framework both \
  --modelo gpt-4o-mini \
  --temperatura 0.7
```

## Executar com LLM via OpenRouter

OpenRouter usa uma API compativel com OpenAI. Para usar esse provedor, preencha
`OPENROUTER_API_KEY` e selecione `--provider openrouter`.

```bash
cp .env.example .env
# Preencha OPENROUTER_API_KEY no .env

pipeline-academico \
  --tema "Arquiteturas de Agentes LLM" \
  --framework both \
  --provider openrouter \
  --modelo openai/gpt-4o-mini
```

Tambem e possivel configurar pelo `.env`:

```env
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=sk-or-substitua-pela-chave
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=openai/gpt-4o-mini
```

Para usar AutoGen com `Swarm`, escolha um modelo do OpenRouter que suporte
tool/function calling, pois os handoffs dependem dessa capacidade.

O modo real usa:

- CrewAI com `Process.sequential`;
- AutoGen AgentChat com `Swarm` e handoffs;
- mesmo modelo, temperatura, corpus e rubrica para os dois frameworks.

## Testes

```bash
pytest
```

Os testes nao chamam LLM. Eles cobrem CLI, selecao de framework, corpus local,
modo demo, artefatos exigidos e CSV de metricas.

## Estrutura

```text
.
├── pipeline.py
├── requirements.txt
├── src/assistente_pds/
│   ├── artifacts.py
│   ├── domain.py
│   ├── evaluation.py
│   ├── main.py
│   ├── metrics.py
│   ├── pipeline.py
│   ├── prompts.py
│   ├── references.py
│   ├── reference_corpus/
│   └── runners/
├── tests/
├── docs/
└── output/
```
