# Política de segurança

[English](SECURITY.md) | **Português (Brasil)**

Agent Skills podem influenciar ferramentas, acesso a arquivos, uso de rede e sistemas externos. Revise as instruções da skill e os arquivos executáveis como código antes de instalá-los ou invocá-los.

## Versões com suporte

Este repositório não publica releases nem branches de suporte versionadas. Correções de segurança se aplicam à revisão mais recente da branch padrão canônica quando um remoto público for estabelecido. Nenhuma outra versão está atualmente designada como suportada.

## Como relatar uma vulnerabilidade

Não divulgue vulnerabilidades, credenciais, logs sensíveis ou detalhes de exploração em uma issue pública.

Este checkout ainda não publica um contato privado de segurança nem uma URL canônica de hospedagem. Até que a manutenção adicione um canal, use o recurso privado de relato de vulnerabilidades do provedor de hospedagem, se estiver habilitado. Se não houver canal privado, abra uma issue pública solicitando contato privado sem incluir detalhes sensíveis.

Um relato útil inclui:

- a skill e os arquivos afetados;
- o comportamento observado e o esperado;
- uma reprodução mínima com dados sintéticos;
- o impacto potencial e as permissões necessárias;
- uma mitigação sugerida, se conhecida.

A manutenção deve confirmar o recebimento, avaliar a severidade e as revisões afetadas, coordenar uma correção e o cronograma de divulgação e creditar a pessoa relatora quando solicitado e apropriado. Nenhum compromisso de prazo de resposta é publicado enquanto não houver um contato privado com equipe responsável.

## Expectativas de segurança

- Inspecione `SKILL.md`, `scripts/`, recursos referenciados e alterações desde a revisão analisada.
- Conceda ao agente e às suas ferramentas somente o acesso necessário para a tarefa.
- Fixe ou registre revisões analisadas quando a reprodutibilidade for importante.
- Nunca versione segredos, chaves privadas, tokens, logs de produção ou dados pessoais desnecessários.
- Use fixtures sintéticas. Higienize logs antes de compartilhá-los com um agente ou validador.
- Exija autorização explícita para mutações externas, alterações de infraestrutura e operações destrutivas.
- Verifique instruções específicas de versão em documentação oficial antes de aplicá-las.
- Trate validadores como controles limitados, não como prova de segurança, privacidade ou conformidade regulatória completa.

O validador de `java-api-logging-standards` executa localmente com a biblioteca padrão do Python e não envia dados. Suas verificações de padrões de segredos são intencionalmente limitadas e não substituem revisão de dados nem modelagem de ameaças.

## Lista de verificação para publicação

Antes do lançamento público, a manutenção deve configurar um remoto canônico, habilitar relatos privados de vulnerabilidades ou publicar um endereço de segurança monitorado, escolher uma licença e atualizar esta política com versões suportadas e expectativas de resposta.
