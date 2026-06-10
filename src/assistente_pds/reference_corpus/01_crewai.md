# CrewAI: orquestracao por papeis, tarefas e processos
Fonte: CREWAI INC. Introduction; Crews; Build Your First Crew. Documentacao oficial, acesso em jun. 2026.

CrewAI organiza sistemas agenticos a partir de agentes especializados, tarefas
e uma crew que define a estrategia de execucao. Um agente e descrito por papel,
objetivo e contexto narrativo, o que torna a distribuicao de responsabilidades
mais explicita para equipes pequenas.

No processo sequencial, as tarefas sao executadas em ordem e podem receber como
contexto a saida de tarefas anteriores. Essa estrutura e adequada para pipelines
lineares como pesquisa, escrita e revisao, pois reduz ambiguidade de controle e
facilita a demonstracao do fluxo em sala.

No processo hierarquico, um gerente coordena delegacoes e validacoes. Esse modo
e util para tarefas abertas, mas adiciona variaveis extras ao experimento. Para
uma comparacao justa com AutoGen, o pipeline deste repositorio usa o processo
sequencial.
