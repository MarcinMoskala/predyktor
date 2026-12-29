#!/usr/bin/env python3
"""Tezy uznane w obu głosach za ironię albo cudzy głos muszą być rozstrzygnięte: poprawione, wycofane albo zostawione z powodem."""
import json
from rodzaje import PRED, ROOT, load, teza

d = json.loads((ROOT / "lib/dane/predyktor.json").read_text(encoding="utf-8"))
liczone = {p["id"]: teza(p) for p in d["predictions"] if p["outcome"] not in ("nierozstrzygalna", "otwarta")}
g1, g2, zostaje = (load(PRED / "ironia" / f"{n}.json") for n in ("glos-1", "glos-2", "zostaje"))
zle = [k for k, t in liczone.items() if all(k in g and g[k]["teza"] == t and g[k]["ton"] != "doslowny" for g in (g1, g2)) and k not in zostaje]
assert not zle, f"nierozstrzygnięta ironia: {zle}"
wycofane = load(PRED / "nie-prognoza.json").keys() | load(PRED / "nie-ten-mowca.json").keys()
assert not wycofane & d["statements"].keys(), "wycofane wypowiedzi nadal są w danych"
assert all(zostaje.values()), "każda zostawiona teza musi mieć powód"
print("OK:", len(g1), "tez sprawdzonych,", len(zostaje), "zostawionych mimo dwóch głosów")
