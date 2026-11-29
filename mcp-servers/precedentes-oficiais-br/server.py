#!/usr/bin/env python3
"""Servidor MCP stdio (JSON-RPC 2.0) para consulta real de bases jurídicas brasileiras.

Fontes reais suportadas (sem dependências externas, Python >= 3.10):
- LexML Brasil SRU (https://www.lexml.gov.br/busca/SRU)
- DataJud CNJ Elasticsearch Public API (https://api-publica.datajud.cnj.jus.br) [requer DATAJUD_API_KEY]
- DJEN / Comunica PJe (https://comunicaapi.pje.jus.br/api/v1/comunicacao)
- Portais Oficiais (STF, STJ, TST, TRFs, TJs, normas.leg.br / Planalto)
"""

from __future__ import annotations

import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any

SERVER_INFO = {"name": "precedentes-oficiais-br", "version": "1.0.0"}
PROTOCOL_VERSION = "2024-11-05"

CNJ_SEGMENT_MAP: dict[tuple[str, str], str] = {
    ("3", "00"): "stj",
    ("5", "00"): "tst",
    ("6", "00"): "tse",
    ("7", "00"): "stm",
    ("4", "01"): "trf1",
    ("4", "02"): "trf2",
    ("4", "03"): "trf3",
    ("4", "04"): "trf4",
    ("4", "05"): "trf5",
    ("4", "06"): "trf6",
    ("8", "01"): "tjac",
    ("8", "02"): "tjal",
    ("8", "03"): "tjap",
    ("8", "04"): "tjam",
    ("8", "05"): "tjba",
    ("8", "06"): "tjce",
    ("8", "07"): "tjdft",
    ("8", "08"): "tjes",
    ("8", "09"): "tjgo",
    ("8", "10"): "tjma",
    ("8", "11"): "tjmt",
    ("8", "12"): "tjms",
    ("8", "13"): "tjmg",
    ("8", "14"): "tjpa",
    ("8", "15"): "tjpb",
    ("8", "16"): "tjpr",
    ("8", "17"): "tjpe",
    ("8", "18"): "tjpi",
    ("8", "19"): "tjrj",
    ("8", "20"): "tjrn",
    ("8", "21"): "tjrs",
    ("8", "22"): "tjro",
    ("8", "23"): "tjrr",
    ("8", "24"): "tjsc",
    ("8", "25"): "tjse",
    ("8", "26"): "tjsp",
    ("8", "27"): "tjto",
}


def validate_cnj_number(numero: str) -> dict[str, Any]:
    """Valida número único de processo (Res. CNJ nº 65/2008) pelo algoritmo Módulo 97."""
    digits = re.sub(r"\D", "", numero or "")
    if len(digits) != 20:
        return {
            "valido": False,
            "motivo": f"Número CNJ deve conter 20 dígitos (recebidos {len(digits)}).",
            "digitos": digits,
        }
    nnnnnnn = digits[:7]
    dd = digits[7:9]
    aaaa = digits[9:13]
    j = digits[13]
    tr = digits[14:16]
    oooo = digits[16:20]
    formatted = f"{nnnnnnn}-{dd}.{aaaa}.{j}.{tr}.{oooo}"
    # Fórmula CNJ Mod 97 Base 10: (NNNNNNN + AAAA + J + TR + OOOO + 00) mod 97 -> DD = 98 - resto
    body_for_mod = int(f"{nnnnnnn}{aaaa}{j}{tr}{oooo}00")
    expected_dd = f"{98 - (body_for_mod % 97):02d}"
    alias = f"trt{int(tr)}" if j == "5" and 1 <= int(tr) <= 24 else CNJ_SEGMENT_MAP.get((j, tr), "")
    return {
        "valido": dd == expected_dd,
        "formatado": formatted,
        "digito_informado": dd,
        "digito_esperado": expected_dd,
        "segmento_justica": j,
        "codigo_tribunal": tr,
        "alias_datajud": alias or None,
        "motivo": "OK (Módulo 97 válido)." if dd == expected_dd else f"Dígito verificador inválido (esperado {expected_dd}, encontrado {dd}).",
    }


def _strip_html(text: str) -> str:
    unescaped = html.unescape(text or "")
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", unescaped)).strip()


def tool_buscar_lexml_sru(args: dict[str, Any]) -> dict[str, Any]:
    query = str(args.get("query", "")).strip()
    if not query:
        return {"status": "ERRO_PARAMETRO", "mensagem": "Informe o parâmetro 'query'."}
    tribunal = str(args.get("tribunal", "TODOS")).upper()
    limite = min(max(int(args.get("limite", 8) or 8), 1), 20)

    authority_filters = {
        "STF": ' AND autoridade="Supremo Tribunal Federal"',
        "STJ": ' AND autoridade="Superior Tribunal de Justiça"',
        "TST": ' AND autoridade="Tribunal Superior do Trabalho"',
        "TRF": ' AND autoridade="Tribunal Regional Federal"',
        "TJ": ' AND autoridade="Tribunal de Justiça"',
        "LEGISLACAO": ' AND tipoDocumento="Legislação"',
    }
    cql = f'"{query.replace(chr(34), "")}"{authority_filters.get(tribunal, "")}'
    url = (
        "https://www.lexml.gov.br/busca/SRU?operation=searchRetrieve"
        f"&version=1.1&maximumRecords={limite}&query={urllib.parse.quote(cql)}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "TedJUS-PrecedentesMCP/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            xml_text = resp.read().decode("utf-8", errors="replace")
    except Exception as exc:
        return {
            "status": "INDISPONIVEL",
            "fonte": "LexML Brasil SRU",
            "url_consulta": url,
            "erro": str(exc),
            "aviso": "Não foi possível consultar o LexML SRU no momento; não invente precedentes.",
            "resultados": [],
        }

    if "<html" in xml_text[:400].lower() or "verificação de segurança" in xml_text.lower():
        return {
            "status": "BLOQUEADO_DESAFIO_HTML",
            "fonte": "LexML Brasil SRU",
            "url_consulta": f"https://www.lexml.gov.br/busca/search?keyword={urllib.parse.quote(query)}",
            "aviso": "O endpoint SRU do LexML retornou verificação anti-bot HTML do Senado Federal. Não invente precedentes; consulte pelo navegador no link acima ou use o servidor MCP 'garimpo' / 'leis'.",
            "resultados": [],
        }

    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        return {"status": "ERRO_XML", "fonte": "LexML Brasil SRU", "erro": str(exc), "resultados": []}

    items: list[dict[str, str]] = []
    for rec in root.iter():
        if rec.tag.endswith("recordData"):
            fields: dict[str, str] = {}
            for elem in rec.iter():
                local = elem.tag.split("}")[-1]
                if elem.text and elem.text.strip() and local not in fields:
                    fields[local] = elem.text.strip()
            title = fields.get("title", "")
            desc = fields.get("description", "")
            urn = fields.get("urn") or fields.get("identifier", "")
            if not title and not desc:
                continue
            item_url = (
                urn
                if urn.startswith("http")
                else f"https://www.lexml.gov.br/urn/{urllib.parse.quote(urn)}"
                if urn
                else f"https://www.lexml.gov.br/busca/search?keyword={urllib.parse.quote(title or query)}"
            )
            items.append(
                {
                    "titulo": title,
                    "ementa_resumo": desc[:900],
                    "autoridade": fields.get("autoridade") or fields.get("creator") or "LexML Brasil",
                    "data": fields.get("date", ""),
                    "urn": urn,
                    "url_oficial": item_url,
                }
            )
            if len(items) >= limite:
                break

    return {
        "status": "OK" if items else "SEM_RESULTADOS",
        "fonte": "LexML Brasil SRU (API Pública Oficial)",
        "url_consulta": url,
        "total_retornado": len(items),
        "resultados": items,
    }


def tool_consultar_datajud_processo(args: dict[str, Any]) -> dict[str, Any]:
    numero = str(args.get("numero_cnj", "")).strip()
    check = validate_cnj_number(numero)
    if not check.get("valido"):
        return {"status": "NUMERO_CNJ_INVALIDO", "validacao": check}

    alias = str(args.get("tribunal_alias") or check.get("alias_datajud") or "").strip().lower()
    if not alias:
        return {
            "status": "TRIBUNAL_NAO_MAPEADO",
            "aviso": "Não foi possível derivar o alias DataJud automaticamente; informe 'tribunal_alias' (ex.: tjsp, trf4, trt2, stj).",
            "validacao": check,
        }

    api_key = os.environ.get("DATAJUD_API_KEY", "").strip()
    if not api_key:
        return {
            "status": "INDISPONIVEL_SEM_CHAVE_DATAJUD",
            "aviso": (
                "Defina a variável de ambiente DATAJUD_API_KEY (obtida em "
                "https://datajud-wiki.cnj.jus.br/api-publica/acesso/) ou utilize o MCP 'juridico-brasil'. "
                "Nenhuma chave é embutida no código por segurança."
            ),
            "alias_derivado": alias,
            "endpoint_esperado": f"https://api-publica.datajud.cnj.jus.br/api_publica_{alias}/_search",
            "validacao": check,
        }

    endpoint = f"https://api-publica.datajud.cnj.jus.br/api_publica_{alias}/_search"
    digits = re.sub(r"\D", "", numero)
    body = json.dumps({"query": {"match": {"numeroProcesso": digits}}, "size": 5}).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=body,
        headers={
            "Authorization": f"APIKey {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "TedJUS-PrecedentesMCP/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=35) as resp:
            payload = json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as exc:
        return {
            "status": f"HTTP_{exc.code}",
            "endpoint": endpoint,
            "erro": f"DataJud retornou HTTP {exc.code}. Para 401/403 verifique DATAJUD_API_KEY; para 504 aguarde sem retry imediato.",
        }
    except Exception as exc:
        return {"status": "INDISPONIVEL", "endpoint": endpoint, "erro": str(exc)}

    shards_failed = (payload.get("_shards") or {}).get("failed", 0)
    hits = [h.get("_source", {}) for h in ((payload.get("hits") or {}).get("hits") or [])]
    return {
        "status": "OK" if hits else ("PARCIAL_SHARDS_FALHOS" if shards_failed else "SEM_RESULTADOS"),
        "fonte": "API Pública DataJud / CNJ",
        "endpoint": endpoint,
        "shards_failed": shards_failed,
        "total_encontrado": len(hits),
        "processos": [
            {
                "numeroProcesso": p.get("numeroProcesso"),
                "tribunal": p.get("tribunal"),
                "classe": (p.get("classe") or {}).get("nome"),
                "orgaoJulgador": (p.get("orgaoJulgador") or {}).get("nome"),
                "dataAjuizamento": p.get("dataAjuizamento"),
                "dataHoraUltimaAtualizacao": p.get("dataHoraUltimaAtualizacao"),
                "assuntos": [a.get("nome") for a in (p.get("assuntos") or []) if isinstance(a, dict)],
                "movimentos_recentes": [
                    {"nome": m.get("nome"), "codigo": m.get("codigo"), "dataHora": m.get("dataHora")}
                    for m in (p.get("movimentos") or [])[:15]
                    if isinstance(m, dict)
                ],
            }
            for p in hits
        ],
    }


def tool_consultar_comunica_djen(args: dict[str, Any]) -> dict[str, Any]:
    params: dict[str, str] = {
        "pagina": str(max(1, int(args.get("pagina", 1) or 1))),
        "itensPorPagina": str(min(max(1, int(args.get("itens_por_pagina", 20) or 20)), 50)),
    }
    for src_key, api_key in [
        ("numero_oab", "numeroOab"),
        ("uf_oab", "ufOab"),
        ("numero_processo", "numeroProcesso"),
        ("sigla_tribunal", "siglaTribunal"),
        ("data_inicio", "dataDisponibilizacaoInicio"),
        ("data_fim", "dataDisponibilizacaoFim"),
    ]:
        val = str(args.get(src_key, "")).strip()
        if val:
            params[api_key] = val

    if len(params) <= 2:
        return {
            "status": "ERRO_PARAMETRO",
            "mensagem": "Informe ao menos numero_oab+uf_oab, numero_processo ou sigla_tribunal + datas.",
        }

    url = "https://comunicaapi.pje.jus.br/api/v1/comunicacao?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "TedJUS-PrecedentesMCP/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as exc:
        note = "Geo-bloqueio CNJ (IP fora do Brasil) ou acesso negado." if exc.code == 403 else f"HTTP {exc.code}"
        return {"status": f"HTTP_{exc.code}", "url": url, "aviso": note}
    except Exception as exc:
        return {"status": "INDISPONIVEL", "url": url, "erro": str(exc)}

    items = data.get("items") or []
    return {
        "status": "OK" if items else "SEM_RESULTADOS",
        "fonte": "DJEN / Comunica PJe (CNJ)",
        "url_consulta": url,
        "total_comunicacoes": data.get("count", len(items)),
        "comunicacoes": [
            {
                "id": it.get("id"),
                "siglaTribunal": it.get("siglaTribunal"),
                "numeroProcesso": it.get("numero_processo") or it.get("numeroprocessocommascara"),
                "tipoComunicacao": it.get("tipoComunicacao"),
                "dataDisponibilizacao": it.get("data_disponibilizacao"),
                "nomeOrgao": it.get("nomeOrgao"),
                "link": it.get("link"),
                "texto_limpo": _strip_html(str(it.get("texto", "")))[:1200],
            }
            for it in items
        ],
    }


def tool_gerar_links_oficiais_tribunais(args: dict[str, Any]) -> dict[str, Any]:
    termo = str(args.get("termo", "")).strip()
    if not termo:
        return {"status": "ERRO_PARAMETRO", "mensagem": "Informe o termo de busca."}
    q = urllib.parse.quote(termo)
    return {
        "status": "OK",
        "aviso": "Links oficiais diretos para conferência humana e integridade de citação (STJ restringe scraping automatizado via robots.txt).",
        "links": {
            "LexML_Brasil": f"https://www.lexml.gov.br/busca/search?keyword={q}",
            "STF_Jurisprudencia": f"https://jurisprudencia.stf.jus.br/pages/search?base=acordaos&pesquisa_inteiro_teor=false&sinonimo=true&plural=true&radicais=false&buscaExata=true&page=1&pageSize=10&queryString={q}",
            "STJ_Jurisprudencia_Manual": f"https://scon.stj.jus.br/SCON/pesquisar.jsp?livre={q}",
            "TST_Jurisprudencia": f"https://jurisprudencia.tst.jus.br/?termo={q}",
            "Portal_Legislacao_Normas": "https://www.normas.leg.br/",
            "Planalto_Legislacao": "https://www4.planalto.gov.br/legislacao/",
            "DataJud_Wiki_CNJ": "https://datajud-wiki.cnj.jus.br/api-publica/",
        },
    }


def tool_validar_numero_cnj_e_citacao(args: dict[str, Any]) -> dict[str, Any]:
    numero = str(args.get("numero_cnj", "")).strip()
    url_fonte = str(args.get("url_fonte", "")).strip()
    trecho = str(args.get("trecho_citado", "")).strip()

    cnj_res = validate_cnj_number(numero) if numero else None
    has_official_url = bool(re.match(r"^https?://[^\s]+\.(jus|leg|gov)\.br\b", url_fonte, re.I))
    return {
        "cnj": cnj_res,
        "url_oficial_br_valida": has_official_url,
        "possui_trecho": bool(trecho),
        "veredito": (
            "APTO_PARA_CITACAO_CONFERIDA"
            if (cnj_res is None or cnj_res.get("valido")) and has_official_url and bool(trecho)
            else "NAO_VERIFICADO_REQUER_CONFERENCIA"
        ),
        "regra_anti_alucinacao": "Nunca cite número de processo, acórdão ou súmula sem conferência no portal oficial ou recibo do MCP.",
    }


TOOLS: list[dict[str, Any]] = [
    {
        "name": "buscar_lexml_sru",
        "description": "Pesquisa precedentes e normas reais via API SRU oficial do LexML Brasil (STF, STJ, TST, TRFs, TJs e Legislação).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Termos jurídicos da pesquisa (ex.: 'dano moral extravio bagagem')"},
                "tribunal": {"type": "string", "enum": ["TODOS", "STF", "STJ", "TST", "TRF", "TJ", "LEGISLACAO"], "default": "TODOS"},
                "limite": {"type": "integer", "minimum": 1, "maximum": 20, "default": 8},
            },
            "required": ["query"],
        },
    },
    {
        "name": "consultar_datajud_processo",
        "description": "Consulta metadados e movimentações reais na API Pública do DataJud (CNJ) pelo número CNJ. Requer DATAJUD_API_KEY no ambiente.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "numero_cnj": {"type": "string", "description": "Número único CNJ com 20 dígitos (ex.: 0001234-56.2024.8.26.0100)"},
                "tribunal_alias": {"type": "string", "description": "Alias opcional do índice DataJud (ex.: tjsp, trf4, trt2, stj)"},
            },
            "required": ["numero_cnj"],
        },
    },
    {
        "name": "consultar_comunica_djen",
        "description": "Consulta intimações e publicações oficiais reais no DJEN / Comunica PJe (CNJ).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "numero_oab": {"type": "string"},
                "uf_oab": {"type": "string"},
                "numero_processo": {"type": "string"},
                "sigla_tribunal": {"type": "string"},
                "data_inicio": {"type": "string", "description": "YYYY-MM-DD"},
                "data_fim": {"type": "string", "description": "YYYY-MM-DD"},
                "pagina": {"type": "integer", "default": 1},
                "itens_por_pagina": {"type": "integer", "default": 20, "maximum": 50},
            },
        },
    },
    {
        "name": "gerar_links_oficiais_tribunais",
        "description": "Gera URLs oficiais de pesquisa nos portais de STF, STJ, TST, LexML, normas.leg.br e Planalto para conferência humana.",
        "inputSchema": {
            "type": "object",
            "properties": {"termo": {"type": "string"}},
            "required": ["termo"],
        },
    },
    {
        "name": "validar_numero_cnj_e_citacao",
        "description": "Valida dígito verificador CNJ (Módulo 97 - Res. 65/2008) e integridade de URL oficial antes de citar em peças jurídicas.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "numero_cnj": {"type": "string"},
                "url_fonte": {"type": "string"},
                "trecho_citado": {"type": "string"},
            },
        },
    },
]

TOOL_HANDLERS = {
    "buscar_lexml_sru": tool_buscar_lexml_sru,
    "consultar_datajud_processo": tool_consultar_datajud_processo,
    "consultar_comunica_djen": tool_consultar_comunica_djen,
    "gerar_links_oficiais_tribunais": tool_gerar_links_oficiais_tribunais,
    "validar_numero_cnj_e_citacao": tool_validar_numero_cnj_e_citacao,
}


def handle_request(msg: dict[str, Any]) -> dict[str, Any] | None:
    method = msg.get("method")
    msg_id = msg.get("id")
    params = msg.get("params") or {}

    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": SERVER_INFO,
                "instructions": (
                    "Servidor MCP de consulta a fontes jurídicas oficiais brasileiras (LexML SRU, DataJud/CNJ, DJEN). "
                    "Nunca invente precedentes ou números processuais; sinalize claramente indisponibilidade ou necessidade de DATAJUD_API_KEY."
                ),
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        handler = TOOL_HANDLERS.get(str(name))
        if not handler:
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "error": {"code": -32601, "message": f"Tool desconhecida: {name}"},
            }
        result_obj = handler(params.get("arguments") or {})
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "content": [{"type": "text", "text": json.dumps(result_obj, ensure_ascii=False, indent=2)}],
                "isError": False,
            },
        }
    if msg_id is None:
        return None
    return {
        "jsonrpc": "2.0",
        "id": msg_id,
        "error": {"code": -32601, "message": f"Método não suportado: {method}"},
    }


def main() -> None:
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        try:
            msg = json.loads(raw)
        except json.JSONDecodeError as exc:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
            continue
        resp = handle_request(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
