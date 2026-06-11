# Experimentos

## Condicoes fixas

| Parametro | Valor padrao |
| --- | --- |
| Provedor | `openai` ou `openrouter` |
| Modelo | `gpt-4o-mini` |
| Temperatura | `0.7` |
| Corpus | `src/assistente_pds/reference_corpus/` |
| Agentes | Pesquisador, Redator, Revisor |
| CrewAI | `Process.sequential` |
| AutoGen | `Swarm` com handoffs |
| Saida | Markdown |

## Temas obrigatorios

1. Arquiteturas de Agentes LLM
2. Protocolos de Comunicacao Multiagente (A2A e MCP)
3. Avaliacao e Benchmarks para Sistemas Agenticos

Exemplo:

```bash
for tema in \
  "Arquiteturas de Agentes LLM" \
  "Protocolos de Comunicacao Multiagente (A2A e MCP)" \
  "Avaliacao e Benchmarks para Sistemas Agenticos"
do
  pipeline-academico --tema "$tema" --framework both --demo --output-dir "output/${tema// /_}"
done
```

## Metricas coletadas

| Metrica | Fonte |
| --- | --- |
| Latencia | `time.perf_counter()` no runner |
| Tokens | Uso reportado pelo framework; estimado no demo |
| LOC | Linhas do arquivo do runner |
| Qualidade | Rubrica local em `evaluation.py` |

## Interpretacao esperada

A hipotese do trabalho e que CrewAI tende a exigir menos codigo para fluxos
lineares orientados a tarefas, enquanto AutoGen torna a conversa e os handoffs
mais explicitos. A conclusao deve considerar os dados coletados e a leitura dos
logs gerados em `output/`.

## OpenRouter

Para testes com OpenRouter, use `--provider openrouter` e um slug de modelo do
catalogo do OpenRouter. No caso do AutoGen Swarm, o modelo precisa suportar
tool/function calling, pois os handoffs usam essa capacidade.
