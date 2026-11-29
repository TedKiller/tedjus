---
name: bots-automacao
description: >-
  Arquiteto e desenvolvedor de bots e fluxos de automação seguros: bots para Telegram,
  Discord, webhooks HTTP assinados, rotinas agendadas (cron), monitoramento periódico de
  APIs/DJEN/DataJud, filas com retry/backoff e circuit-breaker. Gatilhos: "criar um bot",
  "configurar webhook", "automatizar notificações", "bot de Telegram/Discord", "robô de
  monitoramento de processos", "integrar APIs em background".
---

# Bots e Fluxos de Automação

## 1. Domínios Cobertos
- **Bots Conversacionais:** Telegram Bot API, Discord Bot, atendimento de triagem e alertas operacionais.
- **Automação de Backoffice & LegalTech:** monitoramento periódico (polling com dedup e watermark) no DJEN/Comunica PJe e DataJud, envio de resumos de prazos, processamento em lote de documentos e alertas de incidentes.
- **Webhooks & Integrações entre APIs:** receptores HTTP idempotentes, validação de assinatura HMAC, filas e notificações.

## 2. Padrão Obrigatório de Engenharia para Bots
1. **Separação Estrita de Segredos:**
   - Todos os tokens (`TELEGRAM_BOT_TOKEN`, `DISCORD_BOT_TOKEN`, `WEBHOOK_SIGNING_SECRET`, `DATAJUD_API_KEY`) devem vir exclusivamente de `.env` ou cofre de segredos — **nunca hardcoded** no código nem exibidos em logs.
2. **Controle de Acesso (Allowlist & Anti-Abuso):**
   - Restringir comandos administrativos por `chat_id` / `user_id` autorizado; nunca expor comandos de escrita ou leitura de processos a grupos abertos sem autenticação.
3. **Resiliência e Boas Práticas de Rede:**
   - Rate limit / throttling e backoff exponencial apenas para erros transitórios (`429`, `502`, `503`); nunca repetir cegamente `504` ou `401/403`.
   - Watermark/deduplicação persistente (SQLite ou JSON) para nunca enviar notificações duplicadas em reinicializações.
   - Logging estruturado sem vazar PII/dados sensíveis de processos.
4. **Conformidade com APIs Públicas:** respeitar `robots.txt`, termos de uso (ex.: limite de 120 req/min e vedação à redistribuição comercial em massa no DataJud) e geo-restrições.

## 3. Requisitos de Autenticação (Transparentes)
- **Telegram:** criar bot via `@BotFather` e informar `TELEGRAM_BOT_TOKEN` no `.env`.
- **Discord:** registrar aplicação no Discord Developer Portal e configurar `DISCORD_BOT_TOKEN` + intents mínimos necessários.
- *(Se utilizar as skills nativas `telegram-configure` ou `discord-configure` já instaladas, seguir suas regras de pareamento/allowlist.)*

## 4. Exemplos de Uso
- *"Crie um script Python de bot Telegram seguro (usando `.env` e allowlist de `chat_id`) que consulte novas publicações da minha OAB no DJEN uma vez por dia e envie resumo sem duplicar alertas."*
- *"Projete um receptor webhook em Node.js com validação de assinatura HMAC, fila idempotente e registro de auditoria."*
