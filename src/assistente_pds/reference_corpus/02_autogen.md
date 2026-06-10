# AutoGen: conversa multiagente e equipes
Fonte: WU, Q. et al. AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation. arXiv:2308.08155, 2023; MICROSOFT. AutoGen Stable Documentation, acesso em jun. 2026.

AutoGen modela agentes como participantes conversaveis que trocam mensagens
para resolver tarefas. A abordagem favorece rastreabilidade do dialogo, pois a
solucao emerge de uma sequencia de mensagens, eventos e respostas de agentes
especializados.

A API AgentChat da versao estavel oferece abstracoes de agentes assistentes,
equipes e condicoes de termino. Essa separacao permite montar fluxos de alto
nivel sem implementar manualmente toda a infraestrutura de runtime.

Para comparar com CrewAI, o ponto relevante e que AutoGen tende a tornar mais
visivel o historico conversacional e a transferencia de controle, enquanto exige
mais configuracao para encerrar o fluxo no momento correto.
