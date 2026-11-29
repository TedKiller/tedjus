# tedjus — Ecossistema Modular de Skills (`SKILL.md`) e Servidores MCP

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Pacote universal e portátil para **Antigravity**, **Claude Code** e **Claude Desktop**, reunindo **8 skills especializadas (`SKILL.md`)**, **1 servidor MCP próprio de fontes jurídicas brasileiras (`precedentes-oficiais-br`)**, scripts de produtividade locais e integração opcional com servidores MCP comunitários (`garimpo-mcp`, `leis-mcp`, `mcp-juridico-brasil`).

---

## Visão Geral dos Módulos

1. **Módulo Jurídico, Advocacia e Justiça (`skills/` + `mcp-servers/`)**
   - **`advocacia-geral-estrategia`**: análise processual multirramo (Civil, Penal, Trabalhista, Tributário, Bancário, Constitucional, Administrativo, Empresarial e Processual), matriz probatória e revisão contratual.
   - **`redator-pecas-juridicas`**: petições iniciais, contestações, recursos, pareceres e notificações extrajudiciais com qualificação forense e revisão de coerência.
   - **`base-precedentes-reais` + MCP `precedentes-oficiais-br`**: pesquisa verificável com regra estrita anti-alucinação em APIs oficiais (**DataJud/CNJ**, **DJEN/Comunica PJe**, **LexML SRU**, portais **STF/STJ/TST/TRFs/TJs/Planalto** e validação matemática CNJ Módulo 97).
2. **Módulo de Inteligência, Memória e Produtividade**
   - **`memoria-aprendizado-continuo`** (`scripts/memory_store.py`): armazenamento persistente JSONL de preferências, padrões redacionais, histórico de casos e erros evitados.
   - **`gestao-tarefas-prazos`** (`scripts/task_manager.py`): tarefas `P0`–`P3`, checklists e cálculo determinístico de prazos (`CPC_DIAS_UTEIS`, `CLT_DIAS_UTEIS`, `CPP_DIAS_CORRIDOS`).
   - **`agenda-calendarios`** (`scripts/ics_helper.py`): integração com plugin/OAuth Google Calendar (`gcalendar`) e geração offline `.ics` RFC 5545.
3. **Módulo de Automação e Web**
   - **`bots-automacao`**: arquitetura segura de bots Telegram/Discord, webhooks HMAC, filas e polling de diários oficiais.
   - **`design-criacao-web`**: UI/UX, acessibilidade WCAG AA/AAA, HTML5/CSS3/JS autocontido ou React/Tailwind.

---

## Instalação Rápida (1 Passo)

### Windows (PowerShell)
```powershell
git clone https://github.com/TedKiller/tedjus.git ; cd tedjus ; .\scripts\install.ps1
```

### macOS e Linux (Bash / Zsh)
```bash
git clone https://github.com/TedKiller/tedjus.git && cd tedjus && chmod +x scripts/install.sh && ./scripts/install.sh
```

> O instalador **detecta automaticamente** se sua máquina possui **Antigravity**, **Claude Code / Claude Desktop** ou **ambos**, faz backup `.bak` antes de qualquer alteração, realiza *merge* não destrutivo de `mcpServers` e executa verificação automática ao final.

### Opções do Instalador
| Ambiente | Windows (PowerShell) | macOS / Linux |
| :--- | :--- | :--- |
| Auto-detectar | `.\scripts\install.ps1` | `./scripts/install.sh` |
| Somente Antigravity | `.\scripts\install.ps1 -Antigravity` | `./scripts/install.sh --antigravity` |
| Somente Claude (Code + Desktop) | `.\scripts\install.ps1 -Claude` | `./scripts/install.sh --claude` |
| Ambos (`all`) | `.\scripts\install.ps1 -All` | `./scripts/install.sh --all` |
| Simulação sem escrita | `.\scripts\install.ps1 -DryRun` | `./scripts/install.sh --dry-run` |

---

## Uso no Antigravity e no Claude

### No Antigravity
- As skills são instaladas em `~/.gemini/config/plugins/tedjus/` e os MCPs em `~/.gemini/config/mcp_config.json`.
- Inicie uma nova conversa e confira os servidores em **Additional Options (...) > MCP Servers**.
- Para sincronizar agendas com sua conta Google no Antigravity, instale o plugin oficial **Google Calendar** (`gcalendar`) no Plugins Manager e conclua o login OAuth.

### No Claude Code / Claude Desktop
- **Via instalador automático:** copia as 8 skills para `~/.claude/skills/` e registra `mcpServers` em `~/.claude.json` e `claude_desktop_config.json` (sem sobrescrever entradas existentes).
- **Via Marketplace de Plugins no Claude Code:**
  ```text
  /plugin marketplace add TedKiller/tedjus
  /plugin install tedjus@tedjus
  ```

---

## Variáveis de Ambiente e Chaves de API

Copie `.env.example` para `.env` apenas se for utilizar recursos que exigem credenciais:

| Variável / Integração | Obrigatoriedade | Onde Obter / Observações |
| :--- | :--- | :--- |
| `DATAJUD_API_KEY` | Obrigatória p/ `consultar_datajud_processo` | Chave pública oficial divulgada pelo CNJ em [datajud-wiki.cnj.jus.br](https://datajud-wiki.cnj.jus.br/api-publica/acesso/). |
| `garimpo` (`npx -y garimpo-mcp`) | Opcional (MCP comunitário) | Requer **Node.js `>= 22.13`**. Sem chave; STJ restringe download automático por `robots.txt` (retorna link oficial). |
| `leis` (`uvx leis-mcp serve`) | Opcional (MCP comunitário) | Requer **Python `>= 3.12`** e **`uv`/`uvx`**. Baixa índice SQLite local (~100 MB) na 1ª execução. |
| `juridico-brasil` (`uvx mcp-juridico-brasil`) | Opcional (MCP comunitário) | Requer **Python `>= 3.10`** e **`uv`/`uvx`**. |
| `TELEGRAM_BOT_TOKEN` / `DISCORD_BOT_TOKEN` | Somente se criar bots ativos | `@BotFather` (Telegram) / Discord Developer Portal. |
| `GOOGLE_CALENDAR_CREDENTIALS` | Somente CLI externo | No Antigravity prefira o login OAuth do plugin `gcalendar`; sem OAuth, use `scripts/ics_helper.py` offline. |

---

## Validação e Solução de Problemas

Execute manualmente a suíte de verificação a qualquer momento:

```bash
python -m unittest discover -s tests -v
```

- **Windows — `python3` abre a Microsoft Store:** use `python` em vez de `python3` (o `install.ps1` e `install.sh` já ignoram o stub `WindowsApps` automaticamente).
- **DJEN / Comunica PJe retorna HTTP 403:** a API pública do CNJ bloqueia acessos originados de IPs fora do Brasil.
- **LexML SRU retorna página HTML de verificação:** o portal do Senado Federal aplica desafio anti-bot em requisições automatizadas; o servidor `precedentes-oficiais-br` sinaliza `BLOQUEADO_DESAFIO_HTML` e fornece o link direto para abertura no navegador.
