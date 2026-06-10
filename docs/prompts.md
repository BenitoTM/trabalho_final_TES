# Prompts dos agentes

Os prompts ficam em `src/assistente_pds/prompts.py` para que CrewAI e AutoGen
usem instrucoes equivalentes.

## Pesquisador

Responsavel por sintetizar somente o corpus local. O prompt proibe busca web,
fontes inventadas e referencias fora dos arquivos versionados.

Saida esperada:

- achados relevantes;
- conceitos-chave;
- lacunas ou limitacoes;
- marcadores `[R1]`, `[R2]` etc.

## Redator

Transforma a sintese em Markdown academico com quatro secoes:

- Introducao;
- Desenvolvimento;
- Conclusao;
- Referencias utilizadas.

## Revisor

Revisa clareza, coerencia, completude e rigor. A saida final deve ser apenas o
texto revisado, sem incluir fontes novas.

## Equivalencia entre frameworks

CrewAI recebe os prompts como descricoes de `Task`. AutoGen recebe conteudo
equivalente em `system_message`, com instrucao adicional de handoff para manter
o fluxo `Pesquisador -> Redator -> Revisor`.
