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

## Registro — Claude, 2026-12-01
- Objetivo: diagnóstico técnico do assistente-de-venda-no-whatsapp-n1 (commit fdf0550), sem alterar código.
- Arquivos alterados: `docs/diagnostico-venda-em-dia-2026-12-01.md` (novo) e este `HANDOFF.md`.
- Testes executados: leitura de arquivos e busca por segredos. Execução da extensão não realizada.
- Resultado: diagnóstico com itens implementados, correções, lacunas para a Cloud API oficial e riscos de LGPD e termos da Meta.
- Bloqueios: nenhum no diagnóstico. Testes reais dependem de Chrome e de chave de API.
- Próximo passo: ChatGPT revisa o diagnóstico e propõe o plano de implementação. Nenhuma alteração de código sem aprovação.

## Regras de passagem
- Cada agente informa: autor, data, objetivo, arquivos alterados, testes executados, resultado, bloqueios e próximo passo.
- Não editar o mesmo arquivo simultaneamente. Preferir branch e pull request para alterações no código.
- Nunca afirmar execução sem prova.
