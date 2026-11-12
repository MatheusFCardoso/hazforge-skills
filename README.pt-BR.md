# hazforge-skills

Agent Skills reutilizáveis mantidas sob a marca HazForge.

[English](README.md) | **Português (Brasil)**

[![Especificação Agent Skills](https://img.shields.io/badge/Agent%20Skills-especifica%C3%A7%C3%A3o-2f6feb)](https://agentskills.io/specification)

## Sobre o projeto

`hazforge-skills` é uma coleção de instruções, referências, recursos e ferramentas locais focadas em ajudar agentes de IA a executar tarefas de engenharia com consistência. Cada skill fica em seu próprio diretório e segue a [especificação Agent Skills](https://agentskills.io/specification).

O repositório contém atualmente uma skill para logging estruturado em APIs Java. Ela oferece auditoria, planejamento, implementação, migração, explicação e validação baseadas em evidências, preservando versões, bibliotecas, convenções de ingestão e contratos públicos do projeto analisado.

## Recursos

- Orientação sensível à versão para APIs Java com Spring Boot e Quarkus.
- Contrato de logging em JSON Lines independente de framework.
- Orientação para correlação de traces e spans com OpenTelemetry.
- Separação clara entre logging da aplicação e transporte ou administração do Splunk.
- Proteções de segurança e privacidade para eventos estruturados.
- Validação em Python sem dependências, com fixtures válidas e inválidas.
- Divulgação progressiva por meio de referências focadas e exemplos reutilizáveis de configuração.

## Skills disponíveis

### Observabilidade

| Skill | Finalidade | Stack e recursos |
| --- | --- | --- |
| [`java-api-logging-standards`](java-api-logging-standards/SKILL.md) | Audita, planeja, aplica, migra, valida e explica logging JSON estruturado para APIs Java. | Spring Boot, Quarkus, JSON Lines, OpenTelemetry, limites de integração com Splunk, validador Python |

A skill oferece seis modos: `audit` (padrão), `plan`, `apply`, `validate`, `migrate` e `explain`. Alterações só são autorizadas nos modos `apply` ou `migrate` quando a solicitação do usuário permitir.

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
└── java-api-logging-standards/
    ├── SKILL.md
    ├── agents/
    │   └── openai.yaml
    ├── assets/
    │   ├── examples/
    │   ├── quarkus/
    │   └── spring/
    ├── references/
    └── scripts/
        └── validate_logging.py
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

Trate toda skill de terceiros e todo script executável como código: revise antes da instalação, entenda seus efeitos externos e conceda o menor acesso necessário. O validador incluído é local e não possui dependências, mas não pode comprovar conformidade legal, de privacidade ou de ingestão. Consulte [SECURITY.pt-BR.md](SECURITY.pt-BR.md) para procedimentos de relato e orientações operacionais.

## Licença

Não existe arquivo `LICENSE` nem decisão explícita de licenciamento neste checkout. A disponibilidade do código-fonte, por si só, não concede permissão para usar, modificar ou redistribuir o repositório. A manutenção deve escolher e adicionar uma licença antes de apresentar o projeto como código aberto licenciado.

## Manutenção

Mantido sob a marca **HazForge**. Uma URL pública canônica do repositório e um contato privado da manutenção não estão configurados neste checkout; ambos continuam sendo pré-requisitos para publicação.
