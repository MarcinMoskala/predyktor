#!/usr/bin/env python3
"""Ślepa klasyfikacja predykcji według dziedzin (do profilu analityka).

Użycie:
  python3 scripts/dziedziny.py przygotuj [--rozmiar 350]   # porcje bez nazwisk: lib/analiza/dziedziny/porcja-NN.txt
  python3 scripts/codex_zadania.py dziedziny              # Codex klasyfikuje porcje
  python3 scripts/dziedziny.py scal                       # → lib/analiza/predykcje/dziedziny.json {id predykcji: klucz}

Klasyfikujący widzi tylko tezę (bez autora i bez wyniku). Przygotowanie obejmuje predykcje, które
nie mają jeszcze dziedziny; identyfikatory D0001… są mieszane między analitykami.
"""
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "lib/analiza/dziedziny"
OUT = ROOT / "lib/analiza/predykcje/dziedziny.json"
DANE = ROOT / "lib/dane/predyktor.json"
DOMAINS = {
    "rosja-ukraina": "Rosja, Ukraina i Białoruś",
    "usa": "USA i ich polityka",
    "chiny-azja": "Chiny, Tajwan i Azja",
    "bliski-wschod": "Bliski Wschód i Afryka",
    "europa": "Europa, UE i NATO",
    "polska-polityka": "Polska: polityka wewnętrzna",
    "polska-bezpieczenstwo": "Polska: bezpieczeństwo i sojusze",
    "gospodarka": "Gospodarka, energia i finanse",
    "inne": "Technologia, społeczeństwo i inne",
}
NAMES = re.compile(r"\b(Bartosia\w*|Wojczal\w*|Dym(ek|ka|kiem|kowi|ku)|Jeżowsk\w*)\b")


def przygotuj(rozmiar):
    D.mkdir(parents=True, exist_ok=True)
    mapa_p = D / "mapa.json"
    mapa = json.loads(mapa_p.read_text(encoding="utf-8")) if mapa_p.exists() else {}
    known = set(mapa.values()) | set(json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {})
    preds = [p for p in json.loads(DANE.read_text(encoding="utf-8"))["predictions"] if p["id"] not in known]
    random.Random(len(mapa)).shuffle(preds)
    nr = max([int(f.stem.split("-")[1]) for f in D.glob("porcja-*.txt")] or [0])
    for i in range(0, len(preds), rozmiar):
        nr += 1
        lines = []
        for p in preds[i:i + rozmiar]:
            did = f"D{len(mapa) + 1:04d}"
            mapa[did] = p["id"]
            text = NAMES.sub("[autor]", (p.get("thesis") or p.get("title") or "").replace("\n", " "))
            lines.append(f"{did} | {text}")
        (D / f"porcja-{nr:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"porcja-{nr:02d}.txt: {len(lines)}")
    mapa_p.write_text(json.dumps(mapa, ensure_ascii=False, indent=1), encoding="utf-8")


def scal():
    mapa = json.loads((D / "mapa.json").read_text(encoding="utf-8"))
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    bad = 0
    for f in sorted(D.glob("wynik-*.json")):
        for did, key in json.loads(f.read_text(encoding="utf-8")).items():
            if did in mapa and key in DOMAINS:
                out[mapa[did]] = key
            else:
                bad += 1
    OUT.write_text(json.dumps(dict(sorted(out.items())), ensure_ascii=False, indent=1), encoding="utf-8")
    cnt = {}
    for v in out.values():
        cnt[v] = cnt.get(v, 0) + 1
    print(f"dziedziny: {len(out)} predykcji, odrzucone wpisy: {bad}; {cnt}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["przygotuj"]:
        przygotuj(int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[2] == "--rozmiar" else 350)
    elif sys.argv[1:2] == ["scal"]:
        scal()
    else:
        sys.exit(__doc__)
