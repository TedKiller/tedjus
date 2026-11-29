#!/usr/bin/env python3
"""Armazenamento persistente local de memória, preferências e aprendizados (JSONL)."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import uuid
from pathlib import Path


def _data_dir() -> Path:
    custom = os.environ.get("TEDJUS_DATA_DIR", "").strip()
    base = Path(custom) if custom else Path.home() / ".ted-jus-ecosystem" / "data"
    base.mkdir(parents=True, exist_ok=True)
    return base


def _store_path() -> Path:
    return _data_dir() / "memory.jsonl"


def add_memory(category: str, title: str, content: str, tags: list[str] | None = None, confidence: float = 0.85) -> dict:
    entry = {
        "id": str(uuid.uuid4())[:8],
        "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(),
        "category": category.strip().lower(),
        "title": title.strip(),
        "content": content.strip(),
        "tags": [t.strip().lower() for t in (tags or []) if t.strip()],
        "confidence": max(0.0, min(1.0, float(confidence))),
    }
    with open(_store_path(), "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def list_memories(category: str = "", query: str = "", limit: int = 20) -> list[dict]:
    p = _store_path()
    if not p.exists():
        return []
    items = []
    q = query.strip().lower()
    cat = category.strip().lower()
    with open(p, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if cat and obj.get("category") != cat:
                continue
            hay = f"{obj.get('title','')} {obj.get('content','')} {' '.join(obj.get('tags',[]))}".lower()
            if q and q not in hay:
                continue
            items.append(obj)
    return items[-limit:]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Memória contínua Ted JUS Ecosystem")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_add = sub.add_parser("add")
    p_add.add_argument("--category", required=True, choices=["preferencia", "padrao_escrita", "caso", "aprendizado", "erro_evitado"])
    p_add.add_argument("--title", required=True)
    p_add.add_argument("--content", required=True)
    p_add.add_argument("--tags", default="")
    p_add.add_argument("--confidence", type=float, default=0.85)

    p_search = sub.add_parser("search")
    p_search.add_argument("--category", default="")
    p_search.add_argument("--query", default="")
    p_search.add_argument("--limit", type=int, default=20)

    args = parser.parse_args(argv)
    if args.cmd == "add":
        res = add_memory(args.category, args.title, args.content, args.tags.split(","), args.confidence)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "search":
        res = list_memories(args.category, args.query, args.limit)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
