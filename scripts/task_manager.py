#!/usr/bin/env python3
"""Gestor local de tarefas, checklists e prazos processuais (CPC dias úteis / CPP dias corridos)."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import uuid
from pathlib import Path


def _tasks_path() -> Path:
    custom = os.environ.get("TEDJUS_DATA_DIR", "").strip()
    base = Path(custom) if custom else Path.home() / ".ted-jus-ecosystem" / "data"
    base.mkdir(parents=True, exist_ok=True)
    return base / "tasks.json"


def _load() -> list[dict]:
    p = _tasks_path()
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8"))


def _save(tasks: list[dict]) -> None:
    _tasks_path().write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")


def compute_deadline(start_date: str, days: int, regime: str = "CPC_DIAS_UTEIS", holidays: list[str] | None = None) -> dict:
    """Calcula vencimento excluindo o dia do início e incluindo o do vencimento (Art. 224 CPC / Art. 798 CPP)."""
    d = dt.date.fromisoformat(start_date)
    holiday_set = {dt.date.fromisoformat(h.strip()) for h in (holidays or []) if h.strip()}
    reg = regime.upper()

    # Início da contagem no primeiro dia útil seguinte se CPC/CLT, ou dia seguinte no CPP
    cur = d + dt.timedelta(days=1)
    if reg in ("CPC_DIAS_UTEIS", "CLT_DIAS_UTEIS"):
        while cur.weekday() >= 5 or cur in holiday_set:
            cur += dt.timedelta(days=1)
        counted = 1
        while counted < days:
            cur += dt.timedelta(days=1)
            if cur.weekday() < 5 and cur not in holiday_set:
                counted += 1
    else:
        # CPP dias corridos (art. 798 §1º e §3º): prorroga apenas o termo final se cair em fim de semana/feriado
        cur = d + dt.timedelta(days=days)
        while cur.weekday() >= 5 or cur in holiday_set:
            cur += dt.timedelta(days=1)

    return {
        "data_ato_ou_publicacao": start_date,
        "prazo_dias": days,
        "regime": reg,
        "data_fatal": cur.isoformat(),
        "dia_semana": cur.strftime("%A"),
        "aviso": "Confira sempre feriados locais do tribunal e recesso forense (art. 220 CPC) no DJE/portaria oficial.",
    }


def add_task(title: str, priority: str = "P2", due_date: str = "", owner: str = "Advogado", case_cnj: str = "") -> dict:
    tasks = _load()
    task = {
        "id": str(uuid.uuid4())[:8],
        "title": title.strip(),
        "priority": priority.upper(),
        "status": "PENDENTE",
        "due_date": due_date,
        "owner": owner,
        "case_cnj": case_cnj,
        "created_at": dt.datetime.now(dt.timezone.utc).isoformat(),
    }
    tasks.append(task)
    _save(tasks)
    return task


def update_status(task_id: str, status: str) -> dict | None:
    tasks = _load()
    for t in tasks:
        if t["id"] == task_id:
            t["status"] = status.upper()
            _save(tasks)
            return t
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Gestão de Tarefas e Prazos Ted JUS")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_add = sub.add_parser("add")
    p_add.add_argument("--title", required=True)
    p_add.add_argument("--priority", default="P2", choices=["P0", "P1", "P2", "P3"])
    p_add.add_argument("--due-date", default="")
    p_add.add_argument("--owner", default="Advogado")
    p_add.add_argument("--case-cnj", default="")

    p_list = sub.add_parser("list")
    p_list.add_argument("--status", default="")

    p_done = sub.add_parser("status")
    p_done.add_argument("--id", required=True)
    p_done.add_argument("--status", required=True, choices=["PENDENTE", "EM_ANDAMENTO", "CONCLUIDA", "BLOQUEADA"])

    p_dl = sub.add_parser("deadline")
    p_dl.add_argument("--start", required=True, help="YYYY-MM-DD (data da disponibilização/ciência)")
    p_dl.add_argument("--days", required=True, type=int)
    p_dl.add_argument("--regime", default="CPC_DIAS_UTEIS", choices=["CPC_DIAS_UTEIS", "CLT_DIAS_UTEIS", "CPP_DIAS_CORRIDOS"])
    p_dl.add_argument("--holidays", default="", help="Lista CSV YYYY-MM-DD")

    args = parser.parse_args(argv)
    if args.cmd == "add":
        print(json.dumps(add_task(args.title, args.priority, args.due_date, args.owner, args.case_cnj), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "list":
        tasks = [t for t in _load() if not args.status or t["status"] == args.status.upper()]
        print(json.dumps(tasks, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "status":
        res = update_status(args.id, args.status)
        print(json.dumps(res or {"erro": "ID não encontrado"}, ensure_ascii=False, indent=2))
        return 0 if res else 1
    if args.cmd == "deadline":
        res = compute_deadline(args.start, args.days, args.regime, args.holidays.split(","))
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
