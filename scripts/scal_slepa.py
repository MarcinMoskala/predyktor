#!/usr/bin/env python3
"""Scala wyniki ślepej oceny (porcje bez nazwisk) w lib/analiza/predykcje/slepa-ocena.json.

Użycie: python3 scripts/scal_slepa.py KATALOG_SLEPEJ_OCENY [--bez-wyszukiwania 12 17 ...]

KATALOG zawiera mapa.json (P0001 → {person, id}) i wynik-NN.json. Porcje oznaczone jako
„bez wyszukiwania” (oceniający nie mógł sprawdzić faktów w sieci) wnoszą tylko tezę i tło,
a ich rozstrzygnięcie jest pomijane – zostaje wtedy wcześniejsza ocena redakcyjna.
Plik wynikowy jest scalany z istniejącym (nowsze porcje nadpisują starsze wpisy).
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "lib" / "analiza" / "predykcje" / "slepa-ocena.json"
OUTCOMES = {"sprawdzona", "chybiona", "kierunek-zgodny", "kierunek-niezgodny", "otwarta", "nierozstrzygalna"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("katalog")
    ap.add_argument("--bez-wyszukiwania", nargs="*", default=[])
    ap.add_argument("--tylko", nargs="*", help="scal tylko te porcje")
    a = ap.parse_args()
    d = Path(a.katalog)
    mapa = json.loads((d / "mapa.json").read_text(encoding="utf-8"))
    nosearch = {f"{int(x):02d}" for x in a.bez_wyszukiwania}
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    n = 0
    for f in sorted(d.glob("wynik-*.json")):
        nr = f.stem.split("-")[1]
        if a.tylko and int(nr) not in {int(x) for x in a.tylko}:
            continue
        res = json.loads(f.read_text(encoding="utf-8"))
        for key, r in res.items():
            m = mapa[key]
            if r.get("outcome") not in OUTCOMES:
                print("pomijam (zły wynik)", key, r.get("outcome"))
                continue
            prior = r.get("prior")
            if prior is not None:
                prior = min(max(float(prior), 0.01), 0.99)
            entry = {
                "person": m["person"], "thesis": r["thesis"].strip(),
                "prior": prior, "priorConfidence": r.get("priorConfidence"),
                "priorContext": r.get("priorContext") or "", "priorReference": r.get("priorReference") or [],
                "searched": nr not in nosearch, "batch": nr,
            }
            if nr not in nosearch:
                entry.update(outcome=r["outcome"], outcomeNote=r.get("outcomeNote", ""),
                             evidence=r.get("evidence") or [], outcomeDate=r.get("outcomeDate"))
            else:  # zachowaj wcześniejsze rozstrzygnięcie z wyszukiwaniem, jeśli było
                old = out.get(m["id"], {})
                if old.get("searched"):
                    entry = {**old, **{k: v for k, v in entry.items() if k in ("thesis",)}}
                entry["blindOutcome"] = r["outcome"]
            out[m["id"]] = entry
            n += 1
    OUT.write_text(json.dumps(dict(sorted(out.items())), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Scalono {n} ocen; w pliku {len(out)} predykcji, z wyszukiwaniem: {sum(1 for v in out.values() if v.get('searched'))}")


if __name__ == "__main__":
    main()
