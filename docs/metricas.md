# Metricas

O arquivo `output/metricas.csv` e gerado por `src/assistente_pds/metrics.py`.

## Campos

| Campo | Descricao |
| --- | --- |
| `framework` | `crewai` ou `autogen` |
| `tema` | Tema de entrada |
| `provider` | `openai` ou `openrouter` |
| `modelo` | Modelo configurado |
| `temperatura` | Temperatura configurada |
| `latencia_s` | Tempo total do runner em segundos |
| `prompt_tokens` | Tokens de entrada reportados ou estimados |
| `completion_tokens` | Tokens de saida reportados ou estimados |
| `total_tokens` | Soma de prompt e completion |
| `tokens_estimados` | `true` quando nao houve medicao real |
| `loc_runner` | Linhas do adaptador do framework |
| `qualidade_*` | Rubrica automatica de 1 a 5 |
| `caracteres_saida` | Tamanho do texto final |

## Rubrica automatica

A rubrica em `evaluation.py` mede:

- coerencia: presenca das secoes esperadas;
- rigor: uso de marcadores de referencia `[R1]`, `[R2]`;
- completude: cobertura de termos do tema e secoes principais.

Essa rubrica e propositalmente simples e reproduzivel. A apresentacao deve
combina-la com leitura qualitativa dos rascunhos e logs.
