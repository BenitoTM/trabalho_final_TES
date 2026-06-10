# ADR 003: Metricas e artefatos centralizados

## Contexto

O plano exige `rascunho.md`, logs por framework e `metricas.csv`. Frameworks
podem escrever arquivos diretamente, mas isso dificultaria padronizacao.

## Decisao

Os runners retornam dados em memoria. `artifacts.py` grava todos os arquivos em
`output/` e `metrics.py` gera o CSV comparativo.

## Consequencias

- Os nomes dos arquivos sao previsiveis.
- A comparacao usa as mesmas regras para CrewAI e AutoGen.
- Runners ficam menores e focados apenas na execucao do framework.
