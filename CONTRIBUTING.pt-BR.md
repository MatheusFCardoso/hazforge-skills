# Como contribuir com hazforge-skills

[English](CONTRIBUTING.md) | **Português (Brasil)**

Agradecemos sua ajuda para aprimorar `hazforge-skills`. As contribuições devem continuar precisas, ter escopo restrito, ser seguras para inspeção e fáceis de manter.

## Antes de começar

1. Leia o `SKILL.md` de destino e apenas os arquivos de apoio relevantes para a alteração.
2. Pesquise o trabalho existente antes de propor uma skill ou convenção duplicada.
3. Para uma nova skill, explique público, condições de ativação, limites, requisitos e efeitos colaterais esperados.
4. Quando possível, separe mudanças de comportamento de alterações apenas documentais.
5. Não inclua credenciais, logs de produção, dados pessoais ou material proprietário.

## Estrutura e metadados da skill

Cada skill fica em um diretório em minúsculas e separado por hífens na raiz do repositório. Seu `SKILL.md` obrigatório começa com um frontmatter YAML válido:

```yaml
---
name: skill-directory-name
description: State what the skill does and when an agent should use it.
---
```

Siga a [especificação Agent Skills](https://agentskills.io/specification):

- `name` deve corresponder ao diretório pai e usar somente letras minúsculas, dígitos e hífens simples.
- `description` deve identificar tanto a capacidade quanto o contexto de ativação.
- Mantenha `SKILL.md` focado; coloque material detalhado em `references/` e carregue-o condicionalmente.
- Coloque auxiliares executáveis determinísticos em `scripts/` e templates ou fixtures reutilizáveis em `assets/`.
- Use caminhos relativos e garanta que todo arquivo referenciado exista.
- Declare explicitamente dependências, necessidades de rede, permissões, mutações e ações destrutivas ou externas.
- Não alegue compatibilidade com um agente, versão de framework ou serviço sem evidências.

Não altere acidentalmente o comportamento de uma skill existente ao reorganizar ou traduzir a documentação.

## Documentação

Inglês é o idioma padrão do repositório e português brasileiro é mantido em paralelo. Quando o conteúdo compartilhado mudar, atualize o arquivo `*.pt-BR.md` correspondente na mesma contribuição. Preserve comandos, caminhos, identificadores e exemplos de código entre traduções; traduza a explicação de forma natural, não palavra por palavra.

Links devem ser relativos para arquivos do repositório e apontar para fontes oficiais em alegações técnicas externas. Não adicione badges de CI, versões, cobertura, pacotes ou licenças que não existam.

## Validação

Antes de enviar uma alteração:

1. Confirme que o frontmatter YAML é válido e que o nome de cada skill corresponde ao diretório.
2. Verifique todos os links Markdown relativos e caminhos referenciados.
3. Execute scripts novos ou modificados com fixtures sintéticas seguras.
4. Para `java-api-logging-standards`, execute:

   ```bash
   python3 java-api-logging-standards/scripts/validate_logging.py \
     java-api-logging-standards/assets/examples/valid-events.jsonl
   ```

   A fixture válida deve passar. Espera-se que a fixture inválida retorne um status diferente de zero.

5. Confirme que as documentações em inglês e português possuem seções e comandos equivalentes.
6. Revise o diff em busca de segredos, caches gerados, alterações não relacionadas e alegações sem suporte.

## Validação da skill Docker

Para `docker-best-practices`, execute o auxiliar em um projeto com entradas Docker conhecidas e confira tanto os resultados quanto a cobertura:

```bash
bash -n docker-best-practices/scripts/validate.sh
bash docker-best-practices/scripts/validate.sh --project-dir /path/to/project
python3 -m unittest discover -s tests
```

Os testes usam fixtures sintéticas temporárias e ferramentas simuladas; não precisam de daemon Docker nem de pacotes opcionais. Execute ShellCheck quando disponível. Ferramentas opcionais ausentes são informadas, nunca instaladas automaticamente. Confira que o padrão não faz verificações pela rede nem aciona BuildKit e que os erros não expõem segredos. Valide os templates somente após substituir os placeholders documentados com dados da aplicação. Separe mudanças de conteúdo dos releases no catálogo; uma skill ainda não publicada pode ser instalada pelo checkout antes do registro de seu release.

## Revisão de alterações

Uma contribuição deve descrever:

- o problema e o público pretendido;
- arquivos e comportamento afetados;
- evidências para alegações específicas de versão ou compatibilidade;
- validações executadas e resultados;
- considerações de segurança, privacidade, compatibilidade e rollback, quando aplicáveis.

Revisões podem solicitar escopo menor, evidências mais fortes, padrões mais seguros ou fixtures adicionais. A participação é regida por [CODE_OF_CONDUCT.pt-BR.md](CODE_OF_CONDUCT.pt-BR.md). Relate vulnerabilidades conforme [SECURITY.pt-BR.md](SECURITY.pt-BR.md), não em uma issue pública.

## Observação sobre licenciamento

Este checkout não contém uma licença. Pessoas contribuidoras não devem presumir termos de redistribuição, e a manutenção deve tomar uma decisão de licenciamento antes de aceitar contribuições externas sob termos definidos.
