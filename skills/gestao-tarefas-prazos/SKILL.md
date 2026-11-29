---
name: gestao-tarefas-prazos
description: >-
  Gestão operacional de tarefas, checklists, delegação, priorização (P0–P3) e cálculo
  determinístico de prazos processuais brasileiros (CPC dias úteis art. 219/224, CLT dias
  úteis e CPP dias corridos art. 798). Utiliza `scripts/task_manager.py` e pode integrar-se
  aos andamentos reais do DataJud (`juridico-brasil` / `precedentes-oficiais-br`). Gatilhos:
  "calcule o prazo", "crie tarefa", "organize meus prazos", "checklist de protocolo",
  "pendências do processo", "priorize as entregas".
---

# Gestão de Tarefas e Prazos Processuais

## 1. Matriz de Priorização
- **`P0` (Crítico / Prazo Fatal Hoje ou 48h):** contestações, recursos, audiências iminentes, incidentes de produção.
- **`P1` (Urgente / Semana Corrente):** manifestações, cumprimentos de despacho, revisões contratuais críticas.
- **`P2` (Planejado):** pareceres, minutas preventivas, evoluções técnicas.
- **`P3` (Backlog):** melhorias internas, estudos doutrinários.

## 2. Procedimento Operacional
1. **Cálculo Determinístico de Prazos (`scripts/task_manager.py`):**
   - **Cível / Trabalhista (`CPC_DIAS_UTEIS` / `CLT_DIAS_UTEIS`):** exclui o dia do começo, inicia no 1º dia útil seguinte (arts. 219 e 224 CPC / art. 775 CLT) e conta apenas dias úteis (segunda a sexta), aceitando lista `--holidays` de feriados locais.
   - **Penal (`CPP_DIAS_CORRIDOS`):** contagem em dias corridos (art. 798 CPP), prorrogando o vencimento apenas se o termo final cair em sábado, domingo ou feriado.
   ```bash
   python scripts/task_manager.py deadline --start 2026-11-27 --days 15 --regime CPC_DIAS_UTEIS --holidays "2026-12-08"
   ```
2. **Criar, Listar e Atualizar Tarefas Persistentes:**
   ```bash
   python scripts/task_manager.py add --title "Protocolar Apelação Cível" --priority P0 --due-date 2026-12-18 --case-cnj "0001234-56.2024.8.26.0100"
   python scripts/task_manager.py list
   python scripts/task_manager.py status --id <ID> --status CONCLUIDA
   ```
3. **Checklist de Entrega / Protocolo:** verificar anexos obrigatórios (procuração, guias/custas, documentos numerados), revisão de prazos em DJE/DJEN e criação de lembrete na agenda (`agenda-calendarios`).

## 3. Regras de Segurança e Precisão
- **Feriados Locais e Recesso Forense:** o script automatiza fins de semana e os feriados informados em `--holidays`, mas **sempre** emitir alerta expresso para conferência de portaria local de suspensão de expediente e recesso forense (20/12 a 20/01, art. 220 CPC) no portal do Tribunal.
- Em caso de dúvida entre prazos simples e em dobro (ex.: litisconsortes com procuradores distintos em autos físicos, Fazenda Pública, MP, Defensoria), sinalizar explicitamente antes de gravar a data fatal.

## 4. Exemplos de Uso
- *"Recebi intimação eletrônica em 27/11/2026 no TJSP com prazo de 15 dias pelo CPC: calcule a data fatal considerando feriado local em 08/12/2026 e crie tarefa P0."*
- *"Monte um checklist completo de protocolo e priorize as entregas jurídicas e técnicas desta semana."*
