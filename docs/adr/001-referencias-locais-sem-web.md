# ADR 001: Referencias locais sem busca web

## Contexto

O plano do trabalho pede que o Pesquisador sintetize referencias fixas do
repositorio, sem busca web ou APIs externas.

## Decisao

O corpus foi versionado em `src/assistente_pds/reference_corpus/`. Os runners
recebem o mesmo texto renderizado por `references.py`.

## Consequencias

- O experimento fica reproduzivel.
- O custo de API e menor e mais previsivel.
- A qualidade da pesquisa depende da curadoria previa do corpus.
