#!/usr/bin/env python3
"""Szansa każdej tezy w dniu wypowiedzi, szacowana osobno od wyniku.

  python3 scripts/szanse.py               # brakujące szanse wszystkich analityków i książek
  python3 scripts/szanse.py --porcji 2    # próba na losowych tezach
  python3 scripts/szanse.py --porownaj    # nowe szanse obok tych, które podał oceniający znający wynik

Kto zna wynik, uważa go potem za oczywisty. Dlatego szacujący dostaje tylko tezę, słowa autora i datę: bez wyniku, uzasadnienia
i wyszukiwarki, z tezami wszystkich autorów wymieszanymi. Tezy sprawdzone i chybione
szacują dwa niezależne zlecenia i liczy się średnia; pozostałe co najmniej jedno.
Wyniki: lib/analiza/predykcje/szanse/<analityk albo ksiazka-…>.json; zbuduj.py stawia je przed szansą z oceny.
"""
import argparse
import concurrent.futures as cf
import json
import random
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import silnik as ai  # noqa: E402

DIR = ROOT / "lib/analiza/predykcje/szanse"
PROMPT = ROOT / "scripts/prompty/szanse.txt"
PORCJA, RUNDY = 35, 2
PEWNOSC = ["niska", "srednia", "wysoka"]


def load(p, default=None):
    return json.loads(Path(p).read_text(encoding="utf-8")) if Path(p).exists() else default


def plik(p):
    return f"ksiazka-{p['bookIds'][0]}" if p.get("bookIds") else p["person"]


def tezy(dane, osoba=None):
    """Predykcje z wynikiem, który da się rozliczyć (nierozstrzygalne nie mają szansy)."""
    return {p["id"]: p for p in dane["predictions"] if p.get("thesis") and p["outcome"] != "nierozstrzygalna" and osoba in (None, p["person"])}


def blok(p, st):
    from audyt import scrub  # tutaj, bo zbuduj.py korzysta z tego modułu
    s = [st[i] for i in p["statementIds"]]
    linie = [f"DATA: {p['firstDate']}"] + ([f"TERMIN: {scrub(p['horizon'])}"] if p.get("horizon") else []) + [f"TEZA: {scrub(p['thesis'])}"]
    return "\n".join(linie + [f"SŁOWA AUTORA: „{scrub(x['quote'])[:900]}”" for x in s[:2]])


def oszacuj(tz, st, zlec, rownolegle=6, porcji=0, rund=RUNDY):
    """zlec(prompt, pliki, wynik, sprawdz) → (wynik, błędy). Zapisuje po każdej porcji, więc po limicie wystarczy uruchomić ponownie."""
    DIR.mkdir(parents=True, exist_ok=True)
    stan, lock = {n: load(DIR / f"{n}.json", {}) for n in {plik(p) for p in tz.values()}}, threading.Lock()
    jest = lambda i: [r for r in stan[plik(tz[i])].get(i, {}).get("rundy", []) if stan[plik(tz[i])][i]["thesis"] == tz[i]["thesis"]]
    porcje = []
    for runda in range(rund):
        do = sorted(i for i in tz if len(jest(i)) <= runda)
        random.Random(f"szanse-{runda}").shuffle(do)  # w każdej rundzie inne sąsiedztwo tez
        porcje.append([(runda, do[n:n + PORCJA]) for n in range(0, len(do), PORCJA)][:porcji or None])
    porcje = [x for r in porcje for x in r]

    def jedna(runda, ids):
        mapa = {f"T{n + 1:02d}": i for n, i in enumerate(ids)}

        def zle(x):
            if not isinstance(x, dict) or not isinstance(x.get("prior"), (int, float)) or not 0.01 <= x["prior"] <= 0.99:
                return "prior musi być liczbą 0.01–0.99"
            return "priorConfidence spoza listy" if x.get("priorConfidence") not in PEWNOSC else "" if x.get("priorContext") else "brak priorContext"
        r, _ = zlec(PROMPT.read_text(encoding="utf-8"), {"porcja.txt": "\n\n".join(f"### {n}\n{blok(tz[i], st)}" for n, i in mapa.items())}, "wynik.json",
                    lambda r: [f"{n}: {zle(r.get(n))}" for n in mapa if zle(r.get(n))])
        with lock:
            for n, i in mapa.items():
                x = (r or {}).get(n)
                if zle(x):
                    continue
                f = stan[plik(tz[i])]
                w = f.get(i) if f.get(i, {}).get("thesis") == tz[i]["thesis"] else {"thesis": tz[i]["thesis"], "rundy": []}
                w["rundy"] = (w["rundy"] + [{k: x[k] for k in ("prior", "priorConfidence", "priorContext")}])[:RUNDY]
                f[i] = w
            for n, f in stan.items():
                (DIR / f"{n}.json").write_text(json.dumps(dict(sorted(f.items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"  runda {runda + 1}: {sum(len(jest(i)) > runda for i in tz)}/{len(tz)}", flush=True)
    with cf.ThreadPoolExecutor(rownolegle) as ex:
        fut = [ex.submit(jedna, *p) for p in porcje]
        try:
            for x in cf.as_completed(fut):
                x.result()
        except ai.LimitSubskrypcji:
            for x in fut:
                x.cancel()
            raise


def wynik(w):
    """Średnia rund; opis z tej rundy, która jest jej bliższa, pewność ostrożniejsza."""
    r = w["rundy"]
    prior = round(sum(x["prior"] for x in r) / len(r), 3)
    blizej = min(r, key=lambda x: abs(x["prior"] - prior))
    rozstep = max(x["prior"] for x in r) - min(x["prior"] for x in r)
    pewnosc = "niska" if rozstep > 0.25 else min((x["priorConfidence"] for x in r), key=PEWNOSC.index)
    return {"prior": min(max(prior, 0.01), 0.99), "priorConfidence": pewnosc, "priorContext": blizej["priorContext"].strip()}


def wszystkie():
    """{id predykcji: (teza, którą szacowano, wynik)}; po zmianie tezy szansa przestaje obowiązywać."""
    return {i: (w["thesis"], wynik(w)) for f in sorted(DIR.glob("*.json")) for i, w in load(f).items() if w["rundy"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--porcji", type=int, default=0, help="ile porcji w każdej rundzie (0 = wszystkie)")
    ap.add_argument("--rund", type=int, default=RUNDY, help="1 = tylko pierwsze oszacowanie (tańsza połowa)")
    ap.add_argument("--mocne", action="store_true", help="tylko tezy sprawdzone i chybione, które ważą w wyniku najwięcej")
    ap.add_argument("--osoba", help="tylko tezy tego analityka (id)")
    ap.add_argument("--rownolegle", type=int, default=6)
    ap.add_argument("--porownaj", action="store_true")
    ap.add_argument("--silnik", choices=("codex", "kolejka"), default="codex")
    ap.add_argument("--model", default="gpt-6.2-astra")
    ap.add_argument("--effort", default="medium")
    a = ap.parse_args()
    dane = load(ROOT / "lib/dane/predyktor.json")
    tz = {i: p for i, p in tezy(dane, a.osoba).items() if not a.mocne or p["outcome"] in ("sprawdzona", "chybiona")}
    if a.porownaj:
        return porownaj(tz)
    try:
        oszacuj(tz, dane["statements"], lambda *x: ai.zadanie(a.silnik, *x, model=a.model, effort=a.effort), a.rownolegle, a.porcji, a.rund)
    except ai.LimitSubskrypcji as e:
        print(f"Limit subskrypcji: gotowe szanse są zapisane, uruchom ponownie później.\n({e})")
        raise SystemExit(3)


def porownaj(tz):
    stare = {i: r for f in [ROOT / "lib/analiza/predykcje/slepa-ocena.json", *(ROOT / "lib/analiza/predykcje/slepe").glob("*.json")]
             for i, r in (load(f).get("oceny") or load(f)).items() if isinstance(r, dict)}
    now = {i: w for f in DIR.glob("*.json") for i, w in load(f).items()}
    grupy = {}
    for i, p in tz.items():
        if i in now and p["outcome"] in ("sprawdzona", "chybiona") and stare.get(i, {}).get("prior"):
            for g in (plik(p), "RAZEM"):
                grupy.setdefault(g, []).append((stare[i]["prior"], wynik(now[i])["prior"], p["outcome"] == "sprawdzona"))
    for g, l in sorted(grupy.items()):
        for nazwa, k in (("dotąd", 0), ("nowe", 1)):
            br = sum((x[k] - x[2]) ** 2 for x in l) / len(l)
            koszyki = " ".join(f"{lo:.2f}–{min(hi, 1):.2f}: {sum(x[2] for x in l if lo <= x[k] < hi)}/{sum(lo <= x[k] < hi for x in l)}" for lo, hi in ((0, .2), (.2, .35), (.35, .65), (.65, .8), (.8, 1.01)))
            print(f"{g:24} {nazwa:6} n={len(l):3} trafność {sum(x[2] for x in l) / len(l):.2f} oczekiwana {sum(x[k] for x in l) / len(l):.2f} Brier {br:.3f} | {koszyki}")
    r = [abs(w["rundy"][0]["prior"] - w["rundy"][1]["prior"]) for w in now.values() if len(w["rundy"]) > 1]
    if r:
        print(f"dwie rundy: {len(r)} tez, średnia różnica {sum(r) / len(r):.3f}")


if __name__ == "__main__":
    main()
