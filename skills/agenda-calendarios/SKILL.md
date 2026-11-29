---
name: agenda-calendarios
description: >-
  Orquestração de agendas, audiências judiciais, sustentações orais, reuniões com clientes,
  compromissos técnicos e lembretes sincronizados. Integra o plugin oficial `gcalendar`
  (Google Calendar via OAuth) quando conectado e gera arquivos `.ics` padrão RFC 5545 via
  `scripts/ics_helper.py` como fallback universal (Outlook, Apple Calendar, Google Calendar).
  Gatilhos: "agendar audiência", "marcar reunião", "ver minha agenda", "criar lembrete de
  prazo", "gerar convite .ics", "verificar conflito de horários".
---

# Agendas e Calendários (`gcalendar` + `.ics`)

## 1. Modos de Integração e Requisitos
1. **Modo Conectado — Plugin/CLI `gcalendar` (Google Calendar):**
   - Requer o plugin `antigravity-plugins-official/plugin/gcalendar` instalado e autenticado via OAuth Google no Gerenciador de Plugins do Antigravity.
   - Permite consultar disponibilidade, listar compromissos, criar/editar eventos, adicionar participantes e definir lembretes.
2. **Modo Offline / Universal — Gerador `.ics` (`scripts/ics_helper.py`):**
   - Zero autenticação ou dependência externa. Gera eventos RFC 5545 prontos para importar em Google Calendar, Microsoft Outlook ou Apple Calendar.

## 2. Fluxo Operacional
1. **Conferir Disponibilidade Antes de Agendar:** em compromissos com horário fixo (audiência/reunião), consultar eventos no mesmo dia para evitar choques de agenda.
2. **Padronização de Eventos Jurídicos:**
   - **Título:** `[AUDIÊNCIA]` / `[PRAZO FATAL]` / `[REUNIÃO]` + Resumo + Número CNJ (sem expor CPF/dados sensíveis se agenda for compartilhada).
   - **Lembretes Recomendados:**
     - Prazos Fatais: alertas com 7 dias, 3 dias, 1 dia e 2 horas de antecedência (evento de dia inteiro ou bloco reservado para protocolo).
     - Audiências/Sustentações: link da sala virtual (PJe/Zoom/Teams) ou endereço da Vara, com antecedência mínima de 1 dia + 1 hora.
3. **Execução via Fallback `.ics` Local:**
   ```bash
   python scripts/ics_helper.py \
     --summary "[AUDIÊNCIA] Instrução e Julgamento - Proc. 0001234-56.2024.8.26.0100" \
     --start "2026-12-10T14:00:00" \
     --minutes 60 \
     --location "2ª Vara Cível / Sala Virtual PJe" \
     --description "Conferir testemunhas e memoriais 48h antes."
   ```

## 3. Regras de Segurança e Transparência
- **Confirmação de Escrita Externa:** antes de enviar convites por e-mail a terceiros/clientes via Google Calendar, exibir resumo (título, data/hora, participantes, descrição) para confirmação do usuário.
- Se `gcalendar` não estiver autenticado no ambiente, informar claramente que falta login OAuth no Plugins Manager e gerar imediatamente o `.ics` local para não bloquear o fluxo.

## 4. Exemplos de Uso
- *"Verifique meus horários livres amanhã à tarde no `gcalendar` e agende reunião de alinhamento contratual de 45 minutos."*
- *"Converta o prazo fatal calculado para a Contestação em evento `.ics` com descrição do processo e envie um lembrete prévio."*
