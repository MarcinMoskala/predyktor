#!/usr/bin/env python3
"""Teza z książki, którą oba przeszukania uznały za podważoną we wnioskach autora, musi być wycofana albo zostawiona z powodem."""
import json
from rodzaje import PRED, ROOT, load, teza
from wnioski import KAT, ZBIORY_ARTYKULOW

d = json.loads((ROOT / "lib/dane/predyktor.json").read_text(encoding="utf-8"))
ksiazkowe = {p["id"]: teza(p) for p in d["predictions"] if p["outcome"] not in ("nierozstrzygalna", "otwarta")
             and any(i.startswith("ksiazka-") and d["statements"][i]["sourceId"].removeprefix("ksiazka-") not in ZBIORY_ARTYKULOW for i in p["statementIds"])}
g1, g2, kontrola, zostaje = (load(KAT / f"{n}.json") for n in ("szukaj-1", "szukaj-2", "kontrola", "zostaje"))
jest = lambda g, k: k in g and g[k]["teza"] == ksiazkowe[k]
assert not (b := [k for k in ksiazkowe if not (jest(g1, k) and jest(g2, k))]), f"brak dwóch przeszukań: {b[:10]} ({len(b)})"
wskazane = [k for k in ksiazkowe if "podwaza" in (g1[k]["werdykt"], g2[k]["werdykt"])]
assert not (b := [k for k in wskazane if not jest(kontrola, k)]), f"brak kontroli: {b}"
assert not (b := [k for k in wskazane if g1[k]["werdykt"] == g2[k]["werdykt"] == "podwaza" and k not in zostaje]), f"nierozstrzygnięte: {b}"
assert all(zostaje.values()), "każda zostawiona teza musi mieć powód"
print("OK:", len(ksiazkowe), "tez z książek porównanych z wnioskami autorów,", len(zostaje), "zostawionych mimo zastrzeżeń")
