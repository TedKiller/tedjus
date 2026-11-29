---
name: base-precedentes-reais
description: >-
  Orquestrador de pesquisa jurídica verificável conectado aos servidores MCP
  `precedentes-oficiais-br`, `garimpo`, `leis` e `juridico-brasil`. Consulta LexML SRU,
  DataJud/CNJ, DJEN/Comunica PJe, STF, STJ, TST, TRFs, TJs e normas.leg.br/Planalto para
  buscar ementas, acórdãos, votos (vencedor e vencido), súmulas, temas repetitivos e
  repercussão geral. Proíbe estritamente a invenção de julgados. Gatilhos: "busque
  jurisprudência", "consulte precedentes", "veja o inteiro teor", "confira este acórdão",
  "pesquise súmula ou tema repetitivo", "consulte o processo no DataJud".
---

# Base de Precedentes Reais (Anti-Alucinação)

## 1. Hierarquia de Fontes Verificáveis (Ordem de Execução)
1. **Legislação Oficial:** usar `leis` (`buscar_norma`, `ler_artigo`) ou `garimpo` (`texto_de_lei`) para confirmar redação vigente, vigência e revogações.
2. **Jurisprudência, Súmulas, Temas & Inteiro Teor / Votos:**
   - Usar **`garimpo`** (`busca_direta`, `busca_ampla`, `consultar_precedente`, `obter_inteiro_teor`, `ler_inteiro_teor`, `conferir_citacao`, `conferir_acordao_citado`) para STF, STJ, TST, TRF2/TRF4, TNU, 27 TJs, 24 TRTs e TCU.
   - Usar **`precedentes-oficiais-br`** (`buscar_lexml_sru` e `gerar_links_oficiais_tribunais`) para busca complementar na API SRU oficial do **LexML Brasil** e links diretos verificáveis.
3. **Andamento Processual e Publicações Oficiais:**
   - Usar **`juridico-brasil`** ou **`precedentes-oficiais-br`** (`consultar_datajud_processo`, `consultar_comunica_djen`, `validar_numero_cnj_e_citacao`).

## 2. Regras Inegociáveis de Confiabilidade
- **PROIBIÇÃO ABSOLUTA DE ALUCINAÇÃO:** é proibido inventar número de REsp, RE, HC, ADI, processo CNJ, nome de relator, data de julgamento ou trecho entre aspas de ementa/voto.
- **Sinalização Obrigatória de Indisponibilidade:**
  - Se o servidor retornar `INDISPONIVEL`, `INDISPONIVEL_SEM_CHAVE_DATAJUD` (falta de `DATAJUD_API_KEY`), `HTTP_403` (geo-bloqueio DJEN) ou bloqueio de `robots.txt` (ex.: download automático de PDF do STJ): **informar exatamente a limitação retornada**, entregar o **link oficial gerado** (`gerar_links_oficiais_tribunais`) e **não preencher com memória probabilística**.
- **Análise de Votos Colegiados:** ao analisar acórdãos retornados, distinguir claramente:
  - *Ementa Oficial* × *Voto Condutor (Vencedor)* × *Voto Vencido / Divergente* × *Voto-Vista* × *Observação sobre Prequestionamento*.
- **Auditoria Pré-Protocolo:** antes de aprovar qualquer citação vinda de terceiros ou rascunho, validar com `conferir_acordao_citado` (`garimpo`) ou `validar_numero_cnj_e_citacao` (`precedentes-oficiais-br`).

## 3. Requisitos Transparentes de Acesso
- **`garimpo` / `leis` / `buscar_lexml_sru`:** gratuitos, sem necessidade de cadastro.
- **`consultar_datajud_processo` (em `precedentes-oficiais-br`):** requer definir `DATAJUD_API_KEY` (chave pública divulgada pelo CNJ em `https://datajud-wiki.cnj.jus.br/api-publica/acesso/`).
- **`consultar_comunica_djen`:** API pública CNJ sujeita a bloqueio para IPs fora do Brasil (`HTTP 403`).

## 4. Exemplos de Uso
- *"Consulte no `garimpo` e no `buscar_lexml_sru` precedentes vinculantes do STJ sobre prescrição intercorrente na execução fiscal e valide o texto do art. 40 da LEF no `leis`."*
- *"Valide se o número CNJ `0001234-56.2024.8.26.0100` possui dígito verificador válido e consulte suas últimas movimentações no DataJud."*
