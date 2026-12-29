#!/usr/bin/env python3
"""Czy liczone i otwarte tezy są prognozami (docs/definicja-prognozy.md). Ocena jest ślepa.

  rodzaje.py glos --runda 1 --model M     pierwszy głos o wszystkich tezach
  rodzaje.py glos --runda 2 --model M     drugi głos: tezy odrzucone w pierwszym i próbka kontrolna
  rodzaje.py scal                         zapisuje rodzaje.json (odrzucenie wymaga dwóch głosów);
                                          rodzaje/uzgodnione.json to decyzje spoza rund, a rodzaje/zostaje.json
                                          tezy przywrócone w przeglądzie, z uzasadnieniem
Przerwaną pracę wznawia to samo polecenie. --probka N i --ids ograniczają zakres (pilotaż: --kat osobny katalog)."""
import argparse, json, random, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import silnik

ROOT = Path(__file__).resolve().parents[1]
PRED = ROOT / "lib/analiza/predykcje"
PORCJA, RODZAJE, ODPADA = 40, ("prognoza", "warunkowa", "mozliwosc", "opis"), ("mozliwosc", "opis")
KONTROLA = 150  # tyle tez uznanych za prognozy dostaje drugi głos, żeby zmierzyć przeoczenia


def teza(p): return p.get("thesis") or p["title"]
def load(f): return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def blok(kod, p, st):
    out = [f"### {kod}", f"DATA: {p['firstDate']}", f"TEZA: {teza(p)}"]
    for i in p["statementIds"]:
        s, = (st[i],); c = s.get("context") or {}
        srodek = c.get("paragraph") or s["quote"] or ""
        out.append(f"WYPOWIEDŹ {s['date']}: {(c.get('before') or '')[-350:]} >>> {srodek[:900]} <<< {(c.get('after') or '')[:350]}"
                   + (f"\n  SŁOWA: {s['quote']}" if s["quote"] and s["quote"] not in srodek[:900] else ""))
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("krok", choices=("glos", "scal")); ap.add_argument("--runda", type=int, default=1)
    ap.add_argument("--silnik", choices=("codex", "claude"), default="codex"); ap.add_argument("--model", default="gpt-6-luna"); ap.add_argument("--effort", default="medium")
    ap.add_argument("--rownolegle", type=int, default=4); ap.add_argument("--probka", type=int, default=0)
    ap.add_argument("--ids", nargs="*", default=[]); ap.add_argument("--kat", type=Path, default=PRED / "rodzaje")
    a = ap.parse_args()
    d = json.loads((ROOT / "lib/dane/predyktor.json").read_text(encoding="utf-8")); st = d["statements"]
    stare = load(PRED / "rodzaje.json")  # już odrzucone mają w danych wynik „nierozstrzygalna”
    tezy = {p["id"]: p for p in d["predictions"] if p["outcome"] != "nierozstrzygalna" or p["id"] in stare}
    a.kat.mkdir(parents=True, exist_ok=True)
    g = lambda r: {k: v for k, v in load(a.kat / f"glos-{r}.json").items() if k in tezy and v["teza"] == teza(tezy[k])}
    if a.krok == "scal":
        g1, g2, zostaje = g(1), g(2), load(a.kat / "zostaje.json"); wynik = {}
        for k, v in g1.items():
            w = g2.get(k)
            if k not in zostaje and v["rodzaj"] in ODPADA and w and w["rodzaj"] in ODPADA:
                wynik[k] = {"teza": v["teza"], "rodzaj": w["rodzaj"], "powod": w["powod"] or v["powod"]}
        wynik.update({k: v for k, v in load(PRED / "rodzaje" / "uzgodnione.json").items() if k in tezy and v["teza"] == teza(tezy[k])})
        (PRED / "rodzaje.json").write_text(json.dumps(wynik, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        print("ocenione", len(g1), "z", len(tezy), "odrzucone", len(wynik), Counter(tezy[k]["outcome"] for k in wynik)); return
    ids = sorted(tezy); random.Random(28).shuffle(ids)
    ids.sort(key=lambda k: tezy[k]["outcome"] == "otwarta")  # najpierw tezy, które już są w wyniku; oceniający tego nie wie
    if a.runda == 2 and not a.probka:
        g1 = g(1); zle = [k for k in ids if k in g1 and g1[k]["rodzaj"] in ODPADA]
        ids = zle + [k for k in ids if k in g1 and k not in zle][:KONTROLA]; random.Random(29).shuffle(ids)
    if a.probka:
        ids = a.ids + [k for k in ids if k not in a.ids][:a.probka - len(a.ids)]
    plik = a.kat / f"glos-{a.runda}.json"; mam = g(a.runda); ids = [k for k in ids if k not in mam]
    prompt = (ROOT / "scripts/prompty/rodzaje.txt").read_text(encoding="utf-8"); zasady = (ROOT / "docs/definicja-prognozy.md").read_text(encoding="utf-8")
    stop = []

    def zlec(porcja):
        if stop: return
        kody = {f"T{i:02}": k for i, k in enumerate(porcja, 1)}
        def sprawdz(w):
            b = [f"brak {c}" for c in kody if c not in w]
            return b + [f"{c}: zły rodzaj, zakres albo brak powodu" for c in kody if c in w and (w[c].get("rodzaj") not in RODZAJE or w[c].get("zakres") not in ("ok", "zgubiony") or (w[c]["rodzaj"] in ODPADA and not w[c].get("powod")))]
        try:
            return kody, *silnik.zadanie(a.silnik, prompt, {"tezy.txt": "\n\n".join(blok(c, tezy[k], st) for c, k in kody.items()), "zasady.md": zasady}, "wynik.json", sprawdz, model=a.model, effort=a.effort)
        except silnik.LimitSubskrypcji as e:
            stop.append(str(e))
    with ThreadPoolExecutor(a.rownolegle) as ex:
        for r in ex.map(zlec, [ids[i:i + PORCJA] for i in range(0, len(ids), PORCJA)]):
            if not r: continue
            kody, w, bledy = r
            if bledy: print("BŁĄD", bledy[:2], flush=True); continue
            for c, k in kody.items(): mam[k] = {"teza": teza(tezy[k]), "model": a.model, **{x: w[c].get(x) or "" for x in ("rodzaj", "zakres", "powod")}}
            plik.write_text(json.dumps(mam, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8"); print(len(mam), flush=True)
    if stop: print("LIMIT subskrypcji:", stop[0][:200]); sys.exit(2)


if __name__ == "__main__":
    main()
