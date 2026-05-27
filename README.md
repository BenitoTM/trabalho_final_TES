# Sistemas Multi-Agentes com CrewAI e AutoGen

Protótipo do Grupo 2 para a disciplina **Tópicos em Engenharia de Software**
da PUC-Campinas. O projeto investiga como dois paradigmas de orquestração de
agentes apoiam tarefas de engenharia de software: crews orientadas a papéis e
processos no **CrewAI**, e conversas com handoffs no **AutoGen**.

## Checkpoint 2: estado atual

Neste incremento foi implementada a etapa aprovada no Checkpoint 1:
um **Assistente Automatizado de Pesquisa e Desenvolvimento de Software** em
CrewAI. A CLI recebe o tema de um produto e coordena três especialidades para
produzir um relatório técnico em Markdown e um log de execução.

| Item avaliado | Evidência neste repositório |
| --- | --- |
| Código funcional | Pacote instalável em `src/assistente_pds` e comando `assistente-pds` |
| Execução demonstrável | Modo `--demo`, sem credenciais ou custo de API |
| Execução com agentes | Modo real com CrewAI, OpenAI e busca Serper |
| Documentação | Este README e [REFERENCIAS.md](REFERENCIAS.md) |
| Testes | Testes da CLI em `tests/test_main.py` |

O incremento AutoGen, incluindo agente programador, revisor e execução
controlada em Docker, pertence ao próximo sprint conforme o escopo entregue
no Checkpoint 1.

## Arquitetura do protótipo

```mermaid
flowchart LR
    I["Tema, objetivo e restrições"] --> M["Gerente<br/>Process.hierarchical"]
    M --> P["Pesquisador técnico<br/>SerperDevTool"]
    M --> R["Analista de requisitos"]
    M --> A["Arquiteto de software"]
    P --> R
    P --> A
    R --> A
    A --> O["relatorio_&lt;tema&gt;.md"]
    M --> L["log_&lt;tema&gt;.json"]
```

O processo padrão é `hierarquico`: um gerente CrewAI delega e valida as
tarefas. A opção `sequencial` também está disponível para permitir uma
comparação simples de comportamento. Em uma execução real:

1. O pesquisador consulta fontes externas e registra evidências e URLs.
2. O analista deriva escopo, requisitos e critérios de aceite.
3. O arquiteto consolida componentes, riscos, testes e backlog imediato.
4. O CrewAI grava o relatório final e o log das interações em `outputs/`.

Essa decisão explora o processo hierárquico do CrewAI agora e cria o ponto de
comparação para o padrão conversacional/handoff do AutoGen na Sprint 3.

## Dependências

- Python `>=3.10,<3.14` (`python3.13` está disponível no ambiente usado pelo grupo)
- CrewAI `1.14.5` com ferramentas oficiais
- Chave OpenAI para a execução com LLM (`OPENAI_API_KEY`)
- Chave Serper para pesquisa web (`SERPER_API_KEY`)

O modo `--demo` não chama serviços externos e não requer chaves.

## Como instalar

```bash
git clone https://github.com/BenitoTM/trabalho_final_TES.git
cd trabalho_final_TES
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Como executar

### Demonstração local sem API

Este comando valida a instalação, os argumentos e o formato dos artefatos:

```bash
assistente-pds \
  --tema "Sistema de triagem de issues" \
  --objetivo "Priorizar bugs e sugerir um backlog de MVP" \
  --restricoes "API Python; entrega em uma semana" \
  --demo
```

Arquivos gerados:

```text
outputs/relatorio_sistema-de-triagem-de-issues.md
outputs/log_sistema-de-triagem-de-issues.json
```

O relatório de demonstração sinaliza explicitamente que não contém resultados
gerados por LLM; ele serve para verificar a execução do protótipo.

### Execução real da crew

```bash
cp .env.example .env
# Preencha OPENAI_API_KEY e SERPER_API_KEY no arquivo .env.

assistente-pds \
  --tema "Sistema de triagem de issues" \
  --objetivo "Priorizar bugs e sugerir um backlog de MVP" \
  --restricoes "API Python; entrega em uma semana; citar fontes" \
  --processo hierarquico
```

Para executar os agentes sem gerente, altere para `--processo sequencial`.
O relatório e o log ficam em `outputs/`, diretório ignorado pelo Git para
evitar publicar chaves ou dados de experimentos acidentalmente.

## Testes

```bash
pytest
```

Os testes cobrem normalização dos nomes de saída, execução demonstrativa sem
credenciais e mensagem de erro ao iniciar uma execução real sem chaves.

## Estrutura

```text
.
├── .env.example
├── REFERENCIAS.md
├── README.md
├── pyproject.toml
├── outputs/
├── src/assistente_pds/
│   ├── crew.py
│   └── main.py
└── tests/
    └── test_main.py
```

## Equipe e próximos commits

| Integrante | Responsabilidade planejada |
| --- | --- |
| Alexandre Covolan | Roteiro de avaliação e casos de demonstração |
| Benito Marino | Configuração inicial, CLI e crew CrewAI |
| Gustavo Lessio | Pipeline AutoGen com programador e revisor |
| João Vitor Oresco | Testes, métricas e comparação das execuções |
| Leonardo Danna | Documentação, painel e síntese dos resultados |

Esta tabela organiza o trabalho futuro; cada integrante deve realizar e
publicar seus próprios commits significativos para que o histórico represente
a autoria real exigida na avaliação.

## Roadmap

- **Checkpoint 2 (atual):** CLI e pipeline CrewAI de pesquisa, requisitos e arquitetura.
- **Sprint 3:** pipeline AutoGen com handoffs, revisão de código e execução em Docker.
- **Sprint 4:** integração, métricas de tokens/sucesso, painel e vídeo curto da demo.

## Referências

A bibliografia oficial e seminal do projeto está em
[REFERENCIAS.md](REFERENCIAS.md).
