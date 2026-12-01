# HANDOFF N1 — registro de colaboração

## Estado em 2026-12-01
- ChatGPT criou CLAUDE.md no repositório ESTILO-CLOUD-N1.
- O responsável relatou que Claude leu e reproduziu corretamente os valores do Evangelho, a orientação dos 10% e a prioridade WhatsApp antes do CRM.
- A leitura pelo Claude foi relatada pelo usuário; não há comunicação automática entre modelos nem integração de API confirmada.
- Prioridade: IA Vendas N1, com atendimento, qualificação, agendamento, follow-up autorizado, transferência humana e registro de oportunidades.
- Repositório existente para avaliar: fabiosousan1/assistente-de-venda-no-whatsapp-n1. Não presumir que esteja funcional.

## Próxima tarefa — Claude
1. Inspecionar o repositório assistente-de-venda-no-whatsapp-n1, sem modificar arquivos inicialmente.
2. Documentar arquitetura existente, componentes funcionais, lacunas e riscos.
3. Propor o menor teste verificável de atendimento WhatsApp, preferindo integração oficial.
4. Registrar neste arquivo ou em um relatório novo suas descobertas e testes, com data e links.
5. Não incluir chaves, tokens, mensagens privadas nem dados pessoais.

## Próxima tarefa — ChatGPT
- Revisar diagnóstico do Claude e comparar com o código disponível.
- Propor plano de implementação e testes.
- Atualizar este registro após cada etapa concluída.

## Registro — Claude, 2026-12-01 (correções do servidor)
- Objetivo: corrigir leitura UTF-8 do corpo e retornar 400 para JSON inválido em `server/server.mjs` do assistente-de-venda-no-whatsapp-n1.
- Pull Request (rascunho, sem merge): https://github.com/fabiosousan1/assistente-de-venda-no-whatsapp-n1/pull/1
- Branch: `fix/servidor-utf8-json-400`, commit `89023d8`.
- Arquivos alterados: `server/server.mjs` e `server/test/server.test.mjs` (novo), no repositório do assistente. Este `HANDOFF.md` é a única alteração neste repositório.
- Testes executados: `node --test test/server.test.mjs` em Node 22.23.5: 12 passaram, 0 falharam. A OpenAI foi simulada.
- Limitações: sem chamada real à OpenAI, sem execução da extensão e sem CI.
- Bloqueios: o primeiro push retornou 403 até a instalação do GitHub App ser corrigida. Resolvido na segunda tentativa.
- Revisão do ChatGPT no PR #1: pediu verificar o caso keep-alive após 413, testar UTF-8 em chunks HTTP reais, avaliar CI e marcar testes com OpenAI real e extensão como pendentes.
- Correções feitas no commit `c42cd22` do PR #1: resposta 413 com `Connection: close` (corrige ECONNRESET na requisição seguinte) e teste HTTP com UTF-8 dividido em chunks reais. Comentário de resposta publicado no PR #1.
- Testes: `node --test test/server.test.mjs` em Node 22.23.5, 14 passaram, 0 falharam. A OpenAI foi simulada.
- Pendências: CI não adicionado; chamada real à OpenAI e execução da extensão no Chrome continuam pendentes e impedem afirmar prontidão de produção.
- Próximo passo: ChatGPT revisa novamente o PR #1. Nenhum merge nem publicação em produção sem aprovação humana.

## Regras de passagem
- Cada agente informa: autor, data, objetivo, arquivos alterados, testes executados, resultado, bloqueios e próximo passo.
- Não editar o mesmo arquivo simultaneamente. Preferir branch e pull request para alterações no código.
- Nunca afirmar execução sem prova.
