# ADR 002: Contrato comum para runners

## Contexto

CrewAI e AutoGen possuem APIs e modelos mentais diferentes. Se a CLI dependesse
diretamente desses detalhes, a comparacao ficaria acoplada aos frameworks.

## Decisao

Foi criado o protocolo `PipelineRunner`, que recebe `PipelineRequest` e retorna
`PipelineResult`. CrewAI, AutoGen e demo implementam esse contrato.

## Consequencias

- A CLI e os artefatos nao conhecem detalhes de cada framework.
- Os testes podem usar `FakeAcademicRunner` sem chamadas externas.
- Novos frameworks podem ser adicionados com baixo impacto.
