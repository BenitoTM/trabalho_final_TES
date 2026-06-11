# Relatorio de Analise dos Resultados

## Contexto da execucao

Este relatorio analisa a execucao do pipeline de redacao academica para o tema
**"Arquiteturas de Agentes LLM"**, comparando as implementacoes com CrewAI e
AutoGen.

| Parametro | Valor |
| --- | --- |
| Provider | OpenRouter |
| Modelo | `openai/gpt-4o-mini` |
| Temperatura | `0.0` |
| Frameworks avaliados | CrewAI e AutoGen |
| Modo de execucao | Real, com tokens medidos |
| Corpus | 4 referencias locais versionadas |

## Resultados quantitativos

| Framework | Latencia | Prompt tokens | Completion tokens | Total tokens | Qualidade media | Caracteres |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CrewAI | 21.671s | 8.583 | 6.219 | 14.802 | 4.33 | 3.070 |
| AutoGen | 14.161s | 1.884 | 1.016 | 2.900 | 3.67 | 2.385 |

O AutoGen foi mais eficiente em custo e tempo: consumiu aproximadamente 80% menos
tokens e terminou cerca de 35% mais rapido que o CrewAI. Por outro lado, o CrewAI
obteve nota automatica maior e produziu uma resposta mais completa.

## Analise qualitativa

### CrewAI

O resultado do CrewAI foi o mais alinhado ao objetivo do trabalho. O texto final
abordou explicitamente CrewAI, AutoGen, handoffs, rastreabilidade,
reprodutibilidade, desafios de coordenacao e lacunas de avaliacao. Tambem usou
as quatro referencias do corpus local, de `[R1]` a `[R4]`, o que indica melhor
aproveitamento do contexto fornecido.

O principal ponto negativo foi o custo: o pipeline CrewAI consumiu 14.802 tokens,
mais de cinco vezes o consumo do AutoGen. A saida tambem veio envolvida em bloco
de codigo Markdown, o que deve ser limpo automaticamente em uma melhoria futura.

### AutoGen

O AutoGen foi mais rapido e economico. A execucao registrou 2.900 tokens e
latencia de 14.161 segundos, mostrando vantagem operacional clara.

Contudo, a qualidade textual foi inferior. O texto ficou mais generico, perdeu a
comparacao direta entre CrewAI e AutoGen e citou apenas `[R1]` e `[R2]`, deixando
fora referencias importantes sobre handoffs e sistemas agenticos. O log tambem
mostrou dois handoffs duplicados do Pesquisador para o Redator, indicando que o
fluxo funcionou, mas ainda precisa de ajustes nos prompts ou na configuracao de
handoff.

## Interpretacao

Os resultados sustentam a hipotese inicial do projeto:

- CrewAI e mais adequado para pipelines lineares quando a prioridade e qualidade,
  completude e uso fiel do corpus.
- AutoGen oferece maior eficiencia operacional e boa rastreabilidade de eventos,
  mas exige mais cuidado para preservar rigor academico e evitar handoffs
  redundantes.

Para a entrega academica, o CrewAI deve ser apresentado como melhor resultado
textual nesta execucao. O AutoGen deve ser apresentado como alternativa mais
economica e rastreavel, com necessidade de refinamento de prompts para atingir a
mesma qualidade.

## Conclusao

Nesta execucao com `openai/gpt-4o-mini` via OpenRouter, o CrewAI venceu em
qualidade e completude, enquanto o AutoGen venceu em latencia e consumo de
tokens. A comparacao mostra um trade-off claro entre qualidade do produto final e
eficiencia operacional.

Para proximas execucoes, recomenda-se:

1. Limpar automaticamente fences Markdown nas saidas.
2. Reforcar no prompt AutoGen que todas as referencias `[R1]` a `[R4]` devem ser
   consideradas.
3. Ajustar o agente Pesquisador do AutoGen para produzir sintese antes do
   handoff.
4. Rodar os tres temas obrigatorios para reduzir risco de conclusao baseada em
   apenas uma amostra.
