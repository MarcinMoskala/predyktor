#!/usr/bin/env python3
"""Ranga każdej rozliczonej prognozy: czy była główną tezą materiału, czy padła mimochodem. Od niej zależy waga w wyniku.

  python3 scripts/rangi.py               # brakujące rangi wszystkich analityków i książek
  python3 scripts/rangi.py --porcji 8    # tylko tyle porcji, np. żeby pilnować limitu subskrypcji
  python3 scripts/rangi.py --stan        # ile prognoz ma rangę

Oceniający widzi tytuł, tezę, cytat z otoczeniem i inne prognozy z tego samego materiału. Nie zna autora ani wyniku.
Gdy teza padła kilka razy, liczy się najwyższa ranga. Wyniki: lib/analiza/predykcje/rangi/<analityk albo ksiazka-…>.json.
"""
import argparse
import concurrent.futures as cf
import json
import random
import sys
import threading
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import silnik as ai  # noqa: E402
from szanse import load, plik  # noqa: E402

AN = ROOT / "lib/analiza"
DIR = AN / "predykcje/rangi"
PROMPT = ROOT / "scripts/prompty/rangi.txt"
PORCJA, RANGI = 100, (0, 1, 2)
ROZLICZONE = {"sprawdzona", "chybiona", "kierunek-zgodny", "kierunek-niezgodny"}


def tezy(dane, osoba=None):
    """Prognozy, które wchodzą do trafności: mają wynik (choćby kierunek) i szansę."""
    return {p["id"]: p for p in dane["predictions"] if p["outcome"] in ROZLICZONE and p.get("prior") is not None and osoba in (None, p["person"])}


def wszystkie():
    return {i: r for f in sorted(DIR.glob("*.json")) for i, r in load(f).items()}


def blok(p, dane, materialy):
    from audyt import scrub  # tutaj, bo zbuduj.py korzysta z tego modułu
    st, zr = dane["statements"], dane["sources"]
    s = st[p["statementIds"][0]]
    z, c = zr[s["sourceId"]], s["context"] or {}
    k = (p["person"], s["sourceId"])
    if k not in materialy:
        materialy[k] = (load(AN / "wypowiedzi" / k[0] / f"{k[1]}.json") or {"statements": []})["statements"]
    inne = [x for x in materialy[k] if x.get("quote") != s["quote"] and x.get("claim")]
    ten_sam = [x["claim"] for x in inne if x.get("topic") == s.get("topic")][:6]
    reszta = [x["claim"] for x in inne if x.get("topic") != s.get("topic")][:5]
    linie = [f"RODZAJ: {z['kind']} | TYTUŁ: {z['title']}" + (f" | ROZDZIAŁ: {s.get('chapter')} / {s.get('section')}" if z["kind"] == "book" else ""),
             f"TEZA: {p.get('thesis') or p['title']}", f"CYTAT: {s['quote']}",
             "KONTEKST: " + "\n".join(c[x] for x in ("before", "paragraph", "after") if c.get(x))[:2200],
             f"INNE PROGNOZY W MATERIALE ({len(inne)}), na ten sam temat: {' ; '.join(ten_sam) or 'brak'}",
             f"na inne tematy (przykłady): {' ; '.join(reszta) or 'brak'}"]
    for i in p["statementIds"][1:4]:
        x = st[i]
        y, o = zr[x["sourceId"]], x["context"] or {}
        linie.append(f"TA SAMA TEZA PÓŹNIEJ ({y['kind']}, TYTUŁ: {y['title']}): {x['quote']} | OTOCZENIE: {(o.get('paragraph') or o.get('before') or '')[:600]}")
    return scrub("\n".join(linie))


def ocen(tz, dane, zlec, rownolegle=6, porcji=0):
    """zlec(prompt, pliki, wynik, sprawdz) → (wynik, błędy). Zapisuje po każdej porcji, więc po limicie wystarczy uruchomić ponownie."""
    DIR.mkdir(parents=True, exist_ok=True)
    stan, lock, materialy = {n: load(DIR / f"{n}.json", {}) for n in {plik(p) for p in tz.values()}}, threading.Lock(), {}
    do = sorted(i for i, p in tz.items() if i not in stan[plik(p)])
    random.Random("rangi").shuffle(do)  # tezy różnych osób przemieszane
    porcje = [do[n:n + PORCJA] for n in range(0, len(do), PORCJA)][:porcji or None]
    pliki = [{str(n + 1): i for n, i in enumerate(ids)} for ids in porcje]
    teksty = ["\n\n".join(f"### {n}\n{blok(tz[i], dane, materialy)}" for n, i in m.items()) for m in pliki]

    def jedna(mapa, tekst):
        r, bledy = zlec(PROMPT.read_text(encoding="utf-8"), {"porcja.txt": tekst}, "wynik.json",
                        lambda r: [f"{n}: ranga musi być 0, 1 albo 2" for n in mapa if r.get(n) not in RANGI])
        if bledy:
            print("  błędy: " + "; ".join(bledy[:3]), flush=True)
        with lock:
            zmienione = set()
            for n, i in mapa.items():
                if (r or {}).get(n) in RANGI:
                    stan[plik(tz[i])][i] = r[n]
                    zmienione.add(plik(tz[i]))
            for n in zmienione:
                (DIR / f"{n}.json").write_text(json.dumps(dict(sorted(stan[n].items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(f"  rangi: {sum(i in stan[plik(p)] for i, p in tz.items())}/{len(tz)}", flush=True)
    with cf.ThreadPoolExecutor(rownolegle) as ex:
        fut = [ex.submit(jedna, *x) for x in zip(pliki, teksty)]
        try:
            for x in cf.as_completed(fut):
                x.result()
        except ai.LimitSubskrypcji:
            for x in fut:
                x.cancel()
            raise


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--porcji", type=int, default=0, help="najwyżej tyle porcji po 100 prognoz (0 = wszystkie)")
    ap.add_argument("--osoba", help="tylko prognozy tego analityka (id)")
    ap.add_argument("--rownolegle", type=int, default=6)
    ap.add_argument("--stan", action="store_true")
    ap.add_argument("--silnik", choices=("claude", "codex", "kolejka"), default="claude")
    ap.add_argument("--model", default="sonnet")
    a = ap.parse_args()
    dane = load(ROOT / "lib/dane/predyktor.json")
    tz = tezy(dane, a.osoba)
    if a.stan:
        r = wszystkie()
        print(f"{sum(i in r for i in tz)} z {len(tz)} prognoz ma rangę: {dict(sorted(Counter(r[i] for i in tz if i in r).items()))}")
        return
    try:
        ocen(tz, dane, lambda *x: ai.zadanie(a.silnik, *x, model=a.model), a.rownolegle, a.porcji)
    except ai.LimitSubskrypcji as e:
        print(f"Limit subskrypcji: gotowe rangi są zapisane, uruchom ponownie później.\n({e})")
        raise SystemExit(3)


if __name__ == "__main__":
    main()
