#!/usr/bin/env python3
"""Łączy grupy-<osoba>.json (etap A) i oceny-<osoba>*.json (etap B) w predykcje/<osoba>.json.

Użycie: python3 scripts/scal_predykcje.py [<osoba-id> ...]
"""
import glob
import json
import sys
from pathlib import Path

DIR = Path(__file__).resolve().parents[1] / "lib" / "analiza" / "predykcje"
OUTCOMES = {"sprawdzona", "chybiona", "kierunek-zgodny", "kierunek-niezgodny", "otwarta", "nierozstrzygalna"}


def merge(person):
    groups = json.loads((DIR / f"grupy-{person}.json").read_text(encoding="utf-8"))
    oceny = {}
    for f in sorted(glob.glob(str(DIR / f"oceny-{person}*.json"))):
        oceny.update(json.loads(Path(f).read_text(encoding="utf-8")))
    out, missing = [], []
    for g in groups:
        o = oceny.get(g["id"])
        if not o or o.get("outcome") not in OUTCOMES:
            missing.append(g["id"])
            o = {"outcome": "otwarta", "outcomeNote": "Brak oceny redakcji.", "evidence": []}
        out.append({
            "id": g["id"], "title": g["title"], "claim": g.get("claim"), "topic": g.get("topic"),
            "horizon": g.get("horizon"), "statementIds": g["statementIds"],
            "statementNotes": g.get("stances", {}), "outcome": o["outcome"],
            "outcomeNote": o.get("outcomeNote", ""), "evidence": o.get("evidence") or [],
            "outcomeDate": o.get("outcomeDate"), "unreviewed": not bool(oceny.get(g["id"])),
        })
    (DIR / f"{person}.json").write_text(json.dumps({"person": person, "predictions": out}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{person}: {len(out)} predykcji, bez oceny: {len(missing)}")


if __name__ == "__main__":
    people = sys.argv[1:] or [p.name[6:-5] for p in DIR.glob("grupy-*.json")]
    for p in people:
        merge(p)
