# Handoffs e Swarm no AutoGen
Fonte: MICROSOFT. Swarm; Handoffs - AutoGen Core Design Patterns. Documentacao oficial, acesso em jun. 2026.

O padrao Handoff transfere explicitamente o controle de um agente para outro.
Em AutoGen AgentChat, a equipe Swarm usa mensagens de handoff para escolher o
proximo participante com base no estado da conversa compartilhada.

Esse desenho e adequado para pipelines em que cada agente tem uma etapa clara.
No caso deste projeto, o Pesquisador transfere para o Redator, e o Redator
transfere para o Revisor. A finalizacao e controlada por uma condicao de termino
baseada em marcador textual.

Como handoffs usam chamadas de ferramenta do modelo, a configuracao do cliente
deve evitar handoffs paralelos quando o fluxo precisa ser linear. Por isso o
runner AutoGen desativa chamadas paralelas de ferramenta.
