# MCP `precedentes-oficiais-br`

Servidor MCP local (transporte `stdio`, Python `>= 3.10`, sem dependências externas) para consulta verificável em bases públicas brasileiras:

- `buscar_lexml_sru` → API SRU oficial do LexML Brasil
- `consultar_datajud_processo` → API Pública do DataJud/CNJ *(exige `DATAJUD_API_KEY` válida no ambiente; veja `https://datajud-wiki.cnj.jus.br/api-publica/acesso/`)*
- `consultar_comunica_djen` → API Pública DJEN / Comunica PJe *(requer IP brasileiro conforme regra do CNJ)*
- `gerar_links_oficiais_tribunais` → links oficiais STF, STJ, TST, LexML e normas.leg.br / Planalto
- `validar_numero_cnj_e_citacao` → validação matemática Módulo 97 (Res. CNJ 65/2008) e checagem de URL oficial
