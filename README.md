# tedjus — Ecossistema Jurídico Completo (183 Skills + MCP)

[![License: MIT](https://img.shields.io/badge/License-MIT%20%7C%20Apache--2.0%20%7C%20CC--BY--4.0-blue.svg)](LICENSE)

Pacote universal e portátil para **Antigravity**, **Claude Code** e **Claude Desktop**, reunindo **183 skills especializadas (`SKILL.md`)**, **10 subagentes**, **12 perfis jurídicos**, **1 servidor MCP próprio de fontes jurídicas brasileiras (`precedentes-oficiais-br`)**, scripts de produtividade locais e integração com servidores MCP comunitários (**`garimpo`**, **`leis`**, **`juridico-brasil`** e **`gcalendar`**).

---

## Visão Geral das 183 Skills & Módulos

1. **Núcleo Ted JUS (`8 skills`) — Advocacia, Precedentes, Produtividade, Bots & Web:**
   - `advocacia-geral-estrategia` · `redator-pecas-juridicas` · `base-precedentes-reais`
   - `memoria-aprendizado-continuo` (`scripts/memory_store.py`) · `gestao-tarefas-prazos` (`scripts/task_manager.py`) · `agenda-calendarios` (`scripts/ics_helper.py` + `gcalendar`)
   - `bots-automacao` · `design-criacao-web`
2. **Pacote Direito Brasileiro (`25 skills`):**
   - **21 skills** de `ma-serra/lex-intelligentia-skills` (MIT): `peticao-analyzer`, `sentenca-judicial-br`, `jurisprudencia-miner`, `tese-juridica-validator`, `contrato-analyzer-br`, `calculadora-processual`, `checklist-saneamento`, `audiencia-analyzer`, `dje-monitor`, `despacho-generator`, etc.
   - **`auditor-estrategico-juridico`** (`pizaniadv`, CC BY 4.0): auditoria pré-redacional com matriz probatória.
   - **`datajud` & `djen`** (`rvsanches`, MIT): conhecimento de produção DataJud/Comunica PJe.
   - **`direito-penal-dosimetria-e-acordaos-br`** (MIT): dosimetria trifásica (arts. 59–68 CP + Súmulas STJ) e análise de votos/acórdãos conectada aos MCPs reais.
3. **Pacote `claude-for-legal` (`150 skills` + `10 subagentes` + `12 perfis`, Apache-2.0):**
   - Cobertura completa das 12 áreas jurídicas (`commercial-legal`, `litigation-legal`, `employment-legal`, `corporate-legal`, `ip-legal`, `privacy-legal`, `ai-governance-legal`, `regulatory-legal`, `product-legal`, `legal-clinic`, `law-student`, `legal-builder-hub`).
4. **Servidor MCP Próprio (`mcp-servers/precedentes-oficiais-br/server.py`):**
   - 5 ferramentas com regra anti-alucinação: `buscar_lexml_sru`, `consultar_datajud_processo`, `consultar_comunica_djen`, `gerar_links_oficiais_tribunais`, `validar_numero_cnj_e_citacao`.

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
- **Via instalador automático:** copia as 183 skills para `~/.claude/skills/` (e os 10 subagentes para `~/.claude/agents/`) e registra `mcpServers` em `~/.claude.json` e `claude_desktop_config.json` (sem sobrescrever entradas existentes).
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
