---
name: memoria-aprendizado-continuo
description: >-
  Sistema de memória persistente e aprendizado contínuo para reter preferências do usuário,
  padrões de escrita jurídica/técnica, histórico de casos e projetos, decisões arquiteturais
  e correções aprendidas entre sessões. Integra `scripts/memory_store.py` (JSONL local) e
  MCPs de memória (`claude-mem` / `omniroute` quando disponíveis). Gatilhos: "lembre disso",
  "salve minha preferência", "o que aprendemos sobre", "padrão do escritório", "histórico
  deste caso", "não repita esse erro".
---

# Memória e Aprendizado Contínuo

## 1. O que Armazenar (Categorias Estritas)
- `preferencia`: idioma, estilo de formatação, motor de IA preferido, tribunal de atuação frequente, modelos de cabeçalho/assinatura.
- `padrao_escrita`: tom da argumentação (técnico-conciso, combativo, acadêmico), padrão de citações ABNT/CNJ, estrutura favorita de petições.
- `caso`: síntese factual consolidada de processos recorrentes, número CNJ validado, partes e teses já aprovadas pelo advogado.
- `aprendizado`: heurísticas descobertas em produção (ex.: comportamento de APIs, padrões de código aprovados).
- `erro_evitado`: correções explícitas dadas pelo usuário para nunca serem repetidas.

## 2. Fluxo Operacional
1. **Recuperar antes de agir:** no início de tarefas contínuas ou ao retomar um processo/projeto, consultar memórias relevantes:
   ```bash
   python scripts/memory_store.py search --query "<tema_ou_caso>" --limit 15
   ```
   *(Se o ambiente possuir MCP `claude-mem_mcp-search` ou `omniroute_memory_search`, consultar em paralelo.)*
2. **Registrar aprendizados e preferências confirmadas:**
   ```bash
   python scripts/memory_store.py add \
     --category padrao_escrita \
     --title "Estilo de Petições Cíveis" \
     --content "Usar tópicos numerados, tabelas comparativas de valores e caixas de síntese antes dos pedidos." \
     --tags "civel,redacao,estilo" \
     --confidence 0.95
   ```
3. **Promoção por Recorrência:** quando um mesmo `aprendizado` ou `erro_evitado` ocorrer em 2+ tarefas distintas, propor a atualização da respectiva `SKILL.md` ou regra do projeto.

## 3. Regras de Segurança e Privacidade (LGPD)
- **Proibido salvar segredos:** nunca armazenar senhas, chaves de API, tokens Bearer, certificados ou segredos de justiça sem anonimização em memória compartilhada.
- **Transparência:** sempre informar ao usuário o que foi salvo e onde fica armazenado (`~/.ted-jus-ecosystem/data/memory.jsonl`, configurável via `TEDJUS_DATA_DIR`).

## 4. Exemplos de Uso
- *"Lembre que nas minhas petições trabalhistas sempre coloco tabela discriminada de reflexos antes dos pedidos."*
- *"Busque na memória contínua quais decisões técnicas tomamos para a integração do DataJud."*
