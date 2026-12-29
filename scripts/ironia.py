#!/usr/bin/env python3
"""Czy ocenione tezy nie biorą dosłownie ironii, żartu albo cudzego głosu. Ocena jest ślepa, u wszystkich taka sama.

  ironia.py --runda 1    pierwszy głos o wszystkich ocenionych tezach
  ironia.py --runda 2    drugi głos o tezach, w których pierwszy widzi ironię albo cudzy głos
  ironia.py --pokaz      tezy z dwoma takimi głosami, do przeglądu; decyzje zapisuje się w nie-prognoza.json albo korekty.json
Przerwaną pracę wznawia to samo polecenie. Głosy: lib/analiza/predykcje/ironia/."""
import argparse, json, sys
from concurrent.futures import ThreadPoolExecutor
import silnik
from rodzaje import PRED, ROOT, blok, load, teza

PORCJA, TONY = 40, ("doslowny", "ironia", "cudzy_glos")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--runda", type=int, choices=(1, 2), default=1); ap.add_argument("--pokaz", action="store_true")
    ap.add_argument("--silnik", choices=("codex", "claude"), default="codex"); ap.add_argument("--model", default="gpt-6-luna")
    ap.add_argument("--effort", default="medium"); ap.add_argument("--rownolegle", type=int, default=4)
    a = ap.parse_args()
    d = json.loads((ROOT / "lib/dane/predyktor.json").read_text(encoding="utf-8")); st = d["statements"]
    tezy = {p["id"]: p for p in d["predictions"] if p["outcome"] not in ("nierozstrzygalna", "otwarta")}
    kat = PRED / "ironia"; kat.mkdir(exist_ok=True)
    g = lambda r: {k: v for k, v in load(kat / f"glos-{r}.json").items() if k in tezy and v["teza"] == teza(tezy[k])}
    zle = lambda v: v["ton"] != "doslowny"
    if a.pokaz:
        g1, g2 = g(1), g(2)
        for k in sorted(k for k in g1 if zle(g1[k]) and k in g2 and zle(g2[k])):
            print(blok(k, tezy[k], st), "\nGŁOS 1:", g1[k]["ton"], g1[k]["sens"], g1[k]["powod"], "\nGŁOS 2:", g2[k]["ton"], g2[k]["sens"], g2[k]["powod"], "\n")
        return
    mam = g(a.runda); ids = [k for k in (sorted(tezy) if a.runda == 1 else sorted(k for k, v in g(1).items() if zle(v))) if k not in mam]
    prompt = (ROOT / "scripts/prompty/ironia.txt").read_text(encoding="utf-8"); stop = []

    def zlec(porcja):
        if stop: return
        kody = {f"T{i:02}": k for i, k in enumerate(porcja, 1)}
        def sprawdz(w):
            return [f"{c}: brak albo zły ton, sens lub powód" for c in kody if (w.get(c) or {}).get("ton") not in TONY or (zle(w[c]) and not (w[c].get("sens") and w[c].get("powod")))]
        try:
            return kody, *silnik.zadanie(a.silnik, prompt, {"tezy.txt": "\n\n".join(blok(c, tezy[k], st) for c, k in kody.items())}, "wynik.json", sprawdz, model=a.model, effort=a.effort)
        except silnik.LimitSubskrypcji as e:
            stop.append(str(e))
    with ThreadPoolExecutor(a.rownolegle) as ex:
        for r in ex.map(zlec, [ids[i::max(1, -(-len(ids) // PORCJA))] for i in range(-(-len(ids) // PORCJA))]):
            if not r: continue
            kody, w, bledy = r
            if bledy: print("BŁĄD", bledy[:2], flush=True); continue
            for c, k in kody.items(): mam[k] = {"teza": teza(tezy[k]), "model": a.model, **{x: w[c].get(x) or "" for x in ("ton", "sens", "powod")}}
            (kat / f"glos-{a.runda}.json").write_text(json.dumps(mam, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print("ocenione", len(mam), "z ironią lub cudzym głosem", sum(map(zle, mam.values())), "zostało", len([k for k in ids if k not in mam]))
    if stop: print("LIMIT subskrypcji:", stop[0][:200]); sys.exit(2)


if __name__ == "__main__":
    main()
