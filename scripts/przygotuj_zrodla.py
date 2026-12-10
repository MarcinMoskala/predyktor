#!/usr/bin/env python3
"""Przygotowuje porcje zadania „źródła z czasu wypowiedzi” (lib/analiza/zrodla-tla/) bez śladu autora.

Każda prognoza dostaje anonimowy identyfikator Z0001…; mapa Z → id predykcji trafia do
lib/analiza/zrodla-tla/mapa.json (czyta ją scripts/scal_zrodla.py). Z tekstu usuwane są nazwiska
analityków. Porcje już istniejące (i ich identyfikatory) zostają; nowe dopisywane są na końcu.

Użycie:
  python3 scripts/przygotuj_zrodla.py --przeksztalc        # anonimizuje istniejące porcje z id predykcji
  python3 scripts/przygotuj_zrodla.py --nowe 10 [--rozmiar 15] [--kategorie kierunek-zgodny ...]

Kolejność nowych: prognozy z rozstrzygnięciem kierunkowym, potem otwarte, potem pozostałe
(nierozstrzygalne na końcu); tylko te, które nie mają jeszcze źródła tła ani nie są w mapie.
"""
import argparse
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "lib/analiza/zrodla-tla"
MAPA = D / "mapa.json"
DANE = ROOT / "lib/dane/predyktor.json"
SLEPA = ROOT / "lib/analiza/predykcje/slepa-ocena.json"
KOLEJNOSC = ["kierunek-zgodny", "kierunek-niezgodny", "otwarta", "sprawdzona", "chybiona", None, "nierozstrzygalna"]
NAZWISKA = re.compile(r"\b(Jac(ek|ka|kiem|ku)\s+)?Bartosia(k|ka|kowi|kiem|ku)\b|"
                      r"\b(Krzysztof(a|em|owi)?\s+)?Wojczal(a|em|owi|u)?\b|"
                      r"\b(Jakub(a|em|owi)?\s+)?Dym(ek|ka|kiem|kowi|ku)\b")


def scrub(t):
    return NAZWISKA.sub("[autor]", t or "").replace("\n", " ").strip()


def blok(zid, p, b, quote):
    return (f"### {zid}\nDATA WYPOWIEDZI: {p.get('firstDate')}\nTEZA: {scrub(b.get('thesis') or p.get('thesis'))}\n"
            f"SZANSA (oszacowana): {b.get('prior', p.get('prior'))}\n"
            f"KONTEKST (oszacowany): {scrub(b.get('priorContext') or p.get('priorContext'))}\n"
            f"CYTAT: {scrub(quote)}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--przeksztalc", action="store_true")
    ap.add_argument("--nowe", type=int, default=0, help="ile nowych porcji dopisać")
    ap.add_argument("--rozmiar", type=int, default=15)
    ap.add_argument("--kategorie", nargs="*")
    a = ap.parse_args()
    dane = json.loads(DANE.read_text(encoding="utf-8"))
    preds = {p["id"]: p for p in dane["predictions"]}
    st = dane["statements"]
    slepa = json.loads(SLEPA.read_text(encoding="utf-8"))
    mapa = json.loads(MAPA.read_text(encoding="utf-8")) if MAPA.exists() else {}

    def quote(p):
        for sid in p.get("statementIds", []):
            if sid in st and st[sid].get("quote"):
                return st[sid]["quote"]
        return ""

    def nowy_zid():
        return f"Z{len(mapa) + 1:04d}"

    if a.przeksztalc:
        for f in sorted(D.glob("porcja-*.txt")):
            txt = f.read_text(encoding="utf-8")
            ids = re.findall(r"^### (\S+)", txt, re.M)
            if all(re.fullmatch(r"Z\d{4}", i) for i in ids):
                continue
            out = []
            for pid in ids:
                zid = next((z for z, v in mapa.items() if v == pid), None) or nowy_zid()
                mapa[zid] = pid
                out.append(blok(zid, preds[pid], slepa.get(pid, {}), quote(preds[pid])))
            f.write_text("\n".join(out), encoding="utf-8")
            print("zanonimizowano", f.name, len(ids))

    if a.nowe:
        znane = set(mapa.values())
        kat = a.kategorie or KOLEJNOSC
        kand = [pid for pid, b in slepa.items() if pid in preds and pid not in znane and not b.get("priorReference")
                and b.get("outcome") in kat and preds[pid].get("firstDate")]
        rnd = random.Random(7)
        rnd.shuffle(kand)  # miesza analityków w porcjach
        kand.sort(key=lambda pid: kat.index(slepa[pid].get("outcome")))
        nr = max([int(f.stem.split("-")[1]) for f in D.glob("porcja-*.txt")] or [0])
        for i in range(a.nowe):
            chunk = kand[i * a.rozmiar:(i + 1) * a.rozmiar]
            if not chunk:
                break
            nr += 1
            out = []
            for pid in chunk:
                zid = nowy_zid()
                mapa[zid] = pid
                out.append(blok(zid, preds[pid], slepa[pid], quote(preds[pid])))
            (D / f"porcja-{nr:02d}.txt").write_text("\n".join(out), encoding="utf-8")
            print(f"porcja-{nr:02d}.txt: {len(chunk)} ({', '.join(sorted({str(slepa[p].get('outcome')) for p in chunk}))})")
        print("pozostało kandydatów:", max(0, len(kand) - a.nowe * a.rozmiar))
    MAPA.write_text(json.dumps(mapa, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
