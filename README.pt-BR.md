# hazforge-skills

Agent Skills reutilizáveis mantidas sob a marca HazForge.

[English](README.md) | **Português (Brasil)**

[![Especificação Agent Skills](https://img.shields.io/badge/Agent%20Skills-especifica%C3%A7%C3%A3o-2f6feb)](https://agentskills.io/specification)

## Sobre o projeto

`hazforge-skills` é uma coleção de instruções, referências, recursos e ferramentas locais focadas em ajudar agentes de IA a executar tarefas de engenharia com consistência. Cada skill fica em seu próprio diretório e segue a [especificação Agent Skills](https://agentskills.io/specification).

O repositório contém skills para logging estruturado em APIs Java, Docker em diferentes stacks, desenvolvimento em Python, MCP Servers em Python e modelagem de dados. Elas oferecem orientação baseada em evidências, preservando os contratos da aplicação e do ambiente de implantação.

## Recursos

- Orientação sensível à versão para APIs Java com Spring Boot e Quarkus.
- Contrato de logging em JSON Lines independente de framework.
- Orientação para correlação de traces e spans com OpenTelemetry.
- Separação clara entre logging da aplicação e transporte ou administração do Splunk.
- Proteções de segurança e privacidade para eventos estruturados.
- Validação em Python sem dependências, com fixtures válidas e inválidas.
- Divulgação progressiva por meio de referências focadas e exemplos reutilizáveis de configuração.

- Criação, otimização, auditoria e refatoração de Dockerfiles e Docker Compose.
- Seleção de imagens considerando tamanho, segurança, manutenção e compatibilidade.
- Referências para Java, Node.js, Python, Go, Rust e frontend, com templates e validação local por padrão.

## Skills disponíveis

### Observabilidade

| Skill | Finalidade | Stack e recursos |
| --- | --- | --- |
| [`java-api-logging-standards`](java-api-logging-standards/SKILL.md) | Audita, planeja, aplica, migra, valida e explica logging JSON estruturado para APIs Java. | Spring Boot, Quarkus, JSON Lines, OpenTelemetry, limites de integração com Splunk, validador Python |

A skill oferece seis modos: `audit` (padrão), `plan`, `apply`, `validate`, `migrate` e `explain`. Alterações só são autorizadas nos modos `apply` ou `migrate` quando a solicitação do usuário permitir.

### Containers

| Skill | Finalidade | Stack e recursos |
| --- | --- | --- |
| [`docker-best-practices`](docker-best-practices/SKILL.md) | Cria, otimiza, audita e refatora Dockerfiles, Docker Compose e dockerignore. | Orientação geral agnóstica de linguagem; Java, Node.js, Python, Go, Rust e frontend; templates, checklist de produção e validador Bash |

A intenção seleciona `CREATE`, `OPTIMIZE`, `AUDIT` ou `REFACTOR`; solicitações ambíguas usam `AUDIT`, sem editar arquivos. Melhorias preservam o comportamento e a implantação existentes. A escolha de imagens considera ABI, arquitetura, manutenção, segurança e tamanho; resultados de otimização só são apresentados como medidos quando há evidências.

Instale apenas esta skill pelo instalador existente:

```bash
python3 "/path/to/hazforge-skills/install.py" --skill docker-best-practices
```

Exemplos de uso:

```text
Use docker-best-practices in CREATE mode to containerize this project using its actual build and runtime requirements.
Use docker-best-practices in OPTIMIZE mode to improve image size and build caching. Report measured comparisons when available.
Use docker-best-practices in AUDIT mode to review Dockerfile and Compose security and production readiness without changing files.
Use docker-best-practices in REFACTOR mode to modernize these Docker files while preserving deployment behavior.
```

Valide o projeto a partir da raiz deste checkout:

```bash
bash docker-best-practices/scripts/validate.sh --project-dir /path/to/project
```

O auxiliar usa Bash 3.2+ e utilitários comuns de macOS/Linux. Detecta Hadolint, Trivy, Docker Scout, Buildx, Compose, Dive e Syft; automatiza lint com Hadolint, validação estrutural do Compose e análise de configuração de Dockerfiles com Trivy quando disponíveis e compatíveis. Scout, Dive e Syft são ferramentas complementares documentadas. Nenhuma ferramenta é instalada automaticamente.

O padrão é local: não interpola variáveis, não resolve arquivos de ambiente e não aciona BuildKit. Casos Compose com `include`, `extends` ou YAML fora do subconjunto seguro são informados como não verificados. `--allow-network` permite resolução e atualização de checks; Buildx exige também `--build-check` e um builder local existente em execução. O script nunca inicia aplicações, publica imagens ou remove recursos. O retorno `0` pode indicar cobertura parcial; `1` indica falha, `2` entrada inválida e `3` nenhuma checagem executada. Consulte [segurança e validação](docker-best-practices/references/security-standards.md) para detalhes, limitações de secrets, códigos de saída e permissões.

### Python

[Python Best Practices](python-best-practices/SKILL.md) orienta a criação, manutenção, revisão e refatoração de projetos Python nas versões do interpretador que eles suportam. Consulte as referências relevantes para a tarefa. O instalador reconhece a skill no checkout local. O [catálogo](registry.json) fixa a versão `0.1.0` no commit que contém a skill.

### Model Context Protocol

[Python MCP Best Practices](python-mcp-best-practices/SKILL.md) orienta MCP Servers em Python construídos com o SDK oficial ou FastMCP, do projeto à implantação, em cinco modos: `CREATE`, `EXTEND`, `REFACTOR`, `AUDIT` e `OPTIMIZE`. A skill identifica as versões do projeto antes de propor código, e pedidos ambíguos usam `AUDIT` sem editar arquivos. O [catálogo](registry.json) fixa a versão `0.1.0` no commit que contém a skill.

```text
Use python-mcp-best-practices in AUDIT mode to review this MCP server and report findings by severity without changing files.
```

### Arquitetura de dados

[Database Design](database-design/SKILL.md) planeja a camada de dados de um projeto: levanta requisitos, compara tecnologias de armazenamento, modela os dados e documenta as decisões como proposta para sua validação. Não executa SQL, não cria migrations nem escreve código de persistência. O [catálogo](registry.json) fixa a versão `0.1.0` no commit de conteúdo.

```text
Use database-design to propose a data architecture for this project, stating assumptions and open questions.
```

## Compatibilidade

O repositório segue o formato portátil de diretórios e arquivos `SKILL.md` da especificação Agent Skills. O suporte efetivo depende de o agente ou cliente implementar essa especificação. O instalador incluído é voltado ao Codex.

O arquivo [`agents/openai.yaml`](java-api-logging-standards/agents/openai.yaml) fornece metadados opcionais de exibição para hosts baseados em OpenAI que reconheçam esse arquivo. Ele não comprova compatibilidade com todos os produtos OpenAI nem com qualquer outro agente. Este repositório ainda não publica uma matriz testada de compatibilidade entre agentes.

## Instalação

Baixe ou clone este repositório e confira se o Python 3 está disponível. Na raiz do projeto de destino, execute o instalador usando o caminho do seu checkout.

```bash
# Instalar todas as skills neste projeto
python3 "/caminho/hazforge-skills/install.py"

# Instalar todas as skills para seu usuário
python3 "/caminho/hazforge-skills/install.py" --global
```

O destino no projeto é `.agents/skills/`. A instalação global usa `~/.agents/skills/`. Ao rodar o instalador novamente, ele preserva as pastas de skills existentes e adiciona as que faltam. Depois da instalação, abra uma nova sessão do Codex no projeto de destino.

### Instalar apenas uma skill em outro repositório

1. No terminal, entre na raiz do repositório onde você quer usar a skill.

   ```bash
   cd "/caminho/do/seu-repositorio"
   ```

2. Use o caminho da sua cópia do `hazforge-skills` para rodar o instalador com `--skill NOME`.

   ```bash
   python3 "/caminho/hazforge-skills/install.py" --skill java-api-logging-standards
   ```

   Para consultar os nomes disponíveis, execute `python3 "/caminho/hazforge-skills/install.py" --list`.

3. Abra uma nova sessão do Codex no repositório de destino. Neste exemplo, a skill fica em `.agents/skills/java-api-logging-standards/`.

## Início rápido

Após a instalação, peça ao agente para usar a skill e informe o modo desejado. Por exemplo:

```text
Use java-api-logging-standards in audit mode to review structured logging in this Spring Boot API. Report evidence, gaps, risks, and prioritized recommendations without changing files.
```

Para uma implementação autorizada:

```text
Use java-api-logging-standards in apply mode to implement the approved logging plan. Preserve the current framework and logging backend, add the necessary tests, and report rollback steps.
```

Valide diretamente um arquivo JSON Lines capturado a partir do diretório da skill:

```bash
python3 scripts/validate_logging.py path/to/events.jsonl
```

O validador usa apenas a biblioteca padrão do Python, não envia dados e retorna um status diferente de zero quando um evento viola o contrato v1.

## Estrutura do repositório

```text
hazforge-skills/
├── install.py
├── README.md
├── README.pt-BR.md
├── CONTRIBUTING.md
├── CONTRIBUTING.pt-BR.md
├── SECURITY.md
├── SECURITY.pt-BR.md
├── CODE_OF_CONDUCT.md
├── CODE_OF_CONDUCT.pt-BR.md
├── java-api-logging-standards/
│   ├── SKILL.md
│   ├── agents/
│   │   └── openai.yaml
│   ├── assets/
│   │   ├── examples/
│   │   ├── quarkus/
│   │   └── spring/
│   ├── references/
│   └── scripts/
│       └── validate_logging.py
├── database-design/
│   ├── SKILL.md
│   ├── agents/
│   ├── assets/templates/
│   └── references/
├── python-best-practices/
│   ├── SKILL.md
│   ├── agents/
│   └── references/
├── python-mcp-best-practices/
│   ├── SKILL.md
│   ├── agents/
│   ├── evals/
│   └── references/
└── docker-best-practices/
    ├── SKILL.md
    ├── agents/
    ├── assets/templates/
    ├── references/
    │   └── stacks/
    └── scripts/validate.sh
```

As skills são armazenadas atualmente na raiz do repositório. Contribuidores devem preservar essa convenção, salvo se uma migração analisada separadamente atualizar a instalação e os links com segurança.

## Como criar uma skill

Crie um diretório em minúsculas, separado por hífens, cujo nome corresponda ao campo obrigatório `name` em `SKILL.md`:

```text
my-skill/
├── SKILL.md
├── scripts/       # ferramentas executáveis opcionais
├── references/    # orientações detalhadas opcionais
└── assets/        # templates e recursos opcionais
```

No mínimo, `SKILL.md` deve conter um frontmatter YAML seguido de instruções em Markdown:

```yaml
---
name: my-skill
description: Explain what the skill does and when an agent should use it.
---
```

Mantenha o arquivo principal conciso e direcione o agente para materiais de apoio somente quando necessário. Documente requisitos e efeitos colaterais explicitamente, use links relativos, inclua scripts determinísticos para operações frágeis e nunca versione credenciais ou dados sensíveis reais. Consulte [CONTRIBUTING.pt-BR.md](CONTRIBUTING.pt-BR.md) para a lista de verificação da revisão.

## Como contribuir

Contribuições que aprimorem orientações existentes ou adicionem skills com escopo bem definido são bem-vindas. Leia [CONTRIBUTING.md](CONTRIBUTING.md) ou [CONTRIBUTING.pt-BR.md](CONTRIBUTING.pt-BR.md) antes de abrir uma alteração. Mudanças de documentação que afetem informações compartilhadas devem atualizar juntas as versões em inglês e português brasileiro.

Todas as pessoas contribuidoras devem seguir o [Código de Conduta](CODE_OF_CONDUCT.pt-BR.md). Para vulnerabilidades ou comportamento inseguro de uma skill, siga [SECURITY.pt-BR.md](SECURITY.pt-BR.md) em vez de abrir um relato público com detalhes sensíveis.

## Segurança

Trate toda skill de terceiros e todo script executável como código: revise antes da instalação, entenda seus efeitos externos e conceda o menor acesso necessário. O validador de logging é local e usa apenas a biblioteca padrão do Python. O auxiliar Docker usa ferramentas opcionais existentes e permanece local por padrão; opções explícitas permitem os efeitos de rede documentados. Validadores não comprovam segurança completa nem conformidade legal, de privacidade ou de ingestão. Consulte [SECURITY.pt-BR.md](SECURITY.pt-BR.md) para procedimentos de relato e orientações operacionais.

## Licença

Não existe arquivo `LICENSE` nem decisão explícita de licenciamento neste checkout. A disponibilidade do código-fonte, por si só, não concede permissão para usar, modificar ou redistribuir o repositório. A manutenção deve escolher e adicionar uma licença antes de apresentar o projeto como código aberto licenciado.

## Manutenção

Mantido sob a marca **HazForge**. Uma URL pública canônica do repositório e um contato privado da manutenção não estão configurados neste checkout; ambos continuam sendo pré-requisitos para publicação.

## Catálogo e versões das skills

O [`registry.json`](registry.json) é o contrato da futura Hazforge CLI. A
`schemaVersion` é a versão do formato, não a versão da CLI nem das skills.
Cada skill tem um ID estável, um caminho na raiz, uma versão `latest` e um
histórico. Por exemplo, `java-api-logging-standards@0.1.0` aponta para um
commit completo e para o caminho da skill naquele commit, nunca para `main`.
A versão inicial é um snapshot do conteúdo já existente no Git.

Skills presentes no checkout podem ainda não ter release no catálogo. O instalador descobre essas pastas normalmente; o validador exige que toda skill registrada exista, mas permite conteúdo ainda não publicado. Registre os releases separadamente, usando o SHA completo do conteúdo após o merge na `main`.

Para registrar uma nova versão de uma skill:

1. Faça merge da alteração de conteúdo e anote o SHA completo do commit na main.
2. Em outro PR, adicione uma entrada em `versions`, com o SHA e o caminho
   dentro desse commit. Atualize `latest` para a maior versão estável.
3. Rode `python3 scripts/validate_registry.py` e
   `python3 -m unittest discover -s tests`. O CI também compara o histórico
   anterior e rejeita alterações ou remoções de versões já registradas.

Use [SemVer](https://semver.org/lang/pt-BR/) estável (`X.Y.Z`):
patch para correções compatíveis, minor para capacidades compatíveis e major
para mudanças incompatíveis após a versão 1.0. Em `0.x`, registre as mudanças
incompatíveis em uma nova versão minor e destaque-as no PR. O catálogo v1
não registra pré-releases. Nunca reutilize um número já registrado.

Mantenha as pastas das skills na raiz. O `install.py` continua listando e
instalando o conteúdo do checkout, sem usar o catálogo; a instalação
por versão fica para a futura CLI. Não é necessário publicar no npm.
