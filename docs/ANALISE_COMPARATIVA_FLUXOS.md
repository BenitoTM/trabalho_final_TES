# Analise Comparativa Passo a Passo dos Fluxos

## 1. Entrada do teste

Os dois fluxos partiram da mesma entrada:

- Tema: `Arquiteturas de Agentes LLM`
- Corpus local: `[R1]`, `[R2]`, `[R3]`, `[R4]`
- Modelo: `openai/gpt-4o-mini`
- Provider: OpenRouter
- Temperatura: `0.0`

Isso e importante porque a comparacao fica justa: a diferenca observada vem
principalmente da forma como CrewAI e AutoGen orquestram os agentes.

## 2. Inicio da execucao

No CrewAI, o terminal mostra claramente:

```text
Crew Execution Started
Task Started
Agent Started
Agent Final Answer
Task Completion
```

Ou seja, o CrewAI organiza a execucao como uma sequencia explicita de tarefas.
Cada agente recebe uma tarefa formal, executa e entrega uma resposta final antes
da proxima tarefa comecar.

No AutoGen, pelo log salvo, o fluxo aparece como uma conversa com eventos:

```text
TextMessage
ToolCallRequestEvent
ToolCallExecutionEvent
HandoffMessage
TextMessage
```

Ou seja, o AutoGen registra mais a troca de mensagens e os handoffs entre
agentes.

## 3. Etapa do Pesquisador

No CrewAI, o `Pesquisador` funcionou muito bem. Ele recebeu o corpus completo e
gerou uma sintese estruturada com:

- achados relevantes;
- conceitos-chave;
- lacunas das referencias;
- uso explicito de `[R1]`, `[R2]`, `[R3]` e `[R4]`.

Essa etapa foi forte porque criou uma base de contexto rica para o `Redator`.

No AutoGen, o `pesquisador` nao produziu uma sintese textual equivalente. Ele
chamou diretamente `transfer_to_redator`, e ainda fez isso duas vezes. Entao o
fluxo funcionou, mas a etapa de pesquisa ficou fraca.

Comparacao: CrewAI venceu claramente na etapa de pesquisa.

## 4. Etapa do Redator

No CrewAI, o `Redator` recebeu a sintese do pesquisador e produziu um texto
academico estruturado com:

- introducao;
- desenvolvimento;
- conclusao;
- referencias utilizadas.

O texto mencionou CrewAI, AutoGen, handoffs, coordenacao, rastreabilidade,
reprodutibilidade e custo. Tambem manteve as quatro referencias.

No AutoGen, o `redator` produziu um rascunho coerente, mas mais generico. Ele
falou sobre agentes LLM de forma ampla, mas usou apenas `[R1]` e `[R2]`,
deixando de explorar melhor `[R3]` e `[R4]`.

Comparacao: CrewAI gerou um rascunho mais alinhado ao corpus; AutoGen foi mais
direto, mas menos completo.

## 5. Etapa do Revisor

No CrewAI, o `Revisor` refinou o texto, melhorou acentuacao e linguagem, manteve
a estrutura academica e preservou as referencias. O ponto negativo e que a saida
final veio dentro de um bloco:

````text
```markdown
...
```
````

Isso nao quebra o conteudo, mas e um detalhe de pos-processamento a corrigir.

No AutoGen, o `revisor` manteve boa parte do texto do redator e encerrou com
`FINALIZADO`, que e o marcador usado para parar o `Swarm`. Porem, ele nao
recuperou as referencias ausentes `[R3]` e `[R4]`.

Comparacao: CrewAI revisou mantendo melhor rigor; AutoGen encerrou corretamente,
mas nao melhorou muito a completude.

## 6. Controle do fluxo

CrewAI:

```text
Pesquisador -> Redator -> Revisor
```

Esse controle e fixo, previsivel e facil de explicar. O proprio framework mostra
cada tarefa comecando e terminando.

AutoGen:

```text
pesquisador --handoff--> redator --handoff--> revisor --FINALIZADO--> fim
```

Esse controle e mais conversacional. Ele e bom para rastrear mensagens e
transferencias, mas exige mais cuidado com prompts e handoffs. No teste, apareceu
o problema do handoff duplicado.

## 7. Resultado final

CrewAI teve melhor qualidade final:

- usou `[R1]` a `[R4]`;
- produziu texto mais completo;
- teve qualidade media `4.33`;
- consumiu `14.802` tokens;
- levou `21.671s`.

AutoGen teve melhor eficiencia:

- usou apenas `[R1]` e `[R2]`;
- produziu texto mais generico;
- teve qualidade media `3.67`;
- consumiu `2.900` tokens;
- levou `14.161s`.

## Conclusao comparativa

O CrewAI foi melhor para um pipeline academico linear, porque cada agente
executou uma etapa bem definida e passou um contexto mais forte para a proxima
etapa. Ele gerou o melhor resultado textual, mas com maior custo.

O AutoGen foi melhor em eficiencia e rastreabilidade conversacional. Ele deixou
claro quando houve handoff entre agentes, mas precisou de mais ajuste para
obrigar o pesquisador a sintetizar antes de transferir e para garantir uso
completo do corpus.

Resumo para apresentacao:

```text
CrewAI = melhor qualidade e completude em fluxo sequencial.
AutoGen = melhor eficiencia e rastreabilidade, mas exige mais controle dos handoffs.
```
