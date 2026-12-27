#!/usr/bin/env python3
"""Jakość wyjaśnień: ile odbiorca może się nauczyć z tego, jak autor uzasadnia główne tezy materiału.

  python3 scripts/wyjasnienia.py                     # brakujące oceny wszystkich materiałów
  python3 scripts/wyjasnienia.py --osoba <id>        # tylko jeden analityk
  python3 scripts/wyjasnienia.py --korpus KATALOG    # pełne teksty leżą poza korpus/
  python3 scripts/wyjasnienia.py --stan              # ile materiałów oceniono

Oceniamy wszystkie materiały z prognozami oprócz tekstów, w których autor ma mniej niż 500 słów. Książkę oceniamy po rozdziałach
(bardzo długie dzielimy na części po około 12 tys. słów).
Po 20 losowych materiałów na osobę przechodzi dwa niezależne przebiegi, żeby było wiadomo, na ile ocena jest powtarzalna;
pozostałe jeden. W przebiegu jedno zlecenie wybiera do 4 głównych tez i wypisuje, jak autor
je wyjaśnia, razem z wadami tego wyjaśnienia (błąd faktyczny, sprzeczność, błąd logiczny, chaos), a drugie punktuje same listy: bez autora,
tytułu i wyniku. Potwierdza też albo odrzuca każdą wadę. Trafność tez nie ma tu znaczenia.
Wyniki: lib/analiza/wyjasnienia/<analityk>.json. Są w nich streszczenia i początki cytatów, bo pełne teksty to cudze utwory.
"""
import argparse
import concurrent.futures as cf
import hashlib
import json
import math
import random
import re
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import silnik as ai  # noqa: E402
from szanse import load  # noqa: E402

DIR = ROOT / "lib/analiza/wyjasnienia"
PROMPTY = ROOT / "scripts/prompty"
MIN_SLOW = 500
PODWOJNIE = 20  # tyle losowych materiałów na osobę ocenia się dwa razy
ROZDZIAL = 12000  # najwięcej słów książki w jednym zleceniu
CZESC, PORCJA = 2500, 20  # słów w jednym pliku dla czytającego, tez w jednym zleceniu dla oceniającego
SLOW_CYTATU = 12
RODZAJE = {"fakt", "twierdzenie", "mechanizm", "wiedza", "inna-mozliwosc", "sygnal"}
WADY = {"blad-faktyczny", "sprzecznosc", "blad-logiczny", "chaos"}
KARA = 10  # punktów za stopień wady: 10 za osłabiającą wyjaśnienie, 20 za poważną
KRYTERIA = ("fakty", "mechanizm", "wiedza", "inne", "sygnaly")

norm = lambda t: re.sub(r"\W+", " ", t.lower()).strip()


def slowa_autora(z, slow):
    return round(slow * (z.get("speakerShare") or (0.6 if z["kind"] == "video" else 1)))


def punkty(teza):
    """0–100: pięć kryteriów po 0–2, minus potwierdzone wady."""
    return max(0, 10 * sum(teza["punkty"][k] for k in KRYTERIA) - KARA * sum(w["waga"] for w in teza["wady"]))


def wynik_materialu(m):
    """Średnia z tez w przebiegu, a potem z przebiegów, żeby liczba tez nie zmieniała wagi. None, gdy nie ma jeszcze żadnej oceny."""
    p = [tezy for tezy in m["przebiegi"] if all("punkty" in t for t in tezy)]
    return None if not p else sum(sum(map(punkty, tezy)) / len(tezy) for tezy in p) / len(p)


class Teksty:
    def __init__(self, korpus):
        self.korpus = korpus
        self.pliki = {f.stem: f for f in sorted(korpus.rglob("*.txt"))}
        indeks = ROOT / "korpus/indeks.jsonl"
        for r in map(json.loads, indeks.read_text(encoding="utf-8").splitlines()) if indeks.exists() else ():
            if r.get("file") and (korpus / r["file"]).exists():
                self.pliki[r["id"]] = korpus / r["file"]

    def __call__(self, i):
        if i not in self.pliki:
            return None
        t = re.sub(r"\[\d+:\d\d(:\d\d)?\]", " ", self.pliki[i].read_text(encoding="utf-8"))
        return re.sub(r"\s+", " ", t).strip()


def rozdzialy(plik):
    """Rozdziały książki → [(nazwa, tekst)]. Zbyt długie dzielimy między akapitami na równe części."""
    grupy = {}
    for a in load(plik, []):
        grupy.setdefault(a["rozdzial"], []).append(a["tekst"])
    for nazwa, akapity in grupy.items():
        slow = sum(len(a.split()) for a in akapity)
        czesci, bylo = [[] for _ in range(math.ceil(slow / ROZDZIAL))], 0
        for a in akapity:
            czesci[min(len(czesci) - 1, bylo * len(czesci) // slow)].append(a)
            bylo += len(a.split())
        for n, c in enumerate(czesci):
            yield nazwa + (f", część {n + 1}" if len(czesci) > 1 else ""), re.sub(r"\s+", " ", " ".join(c)).strip()


def dobierz(dane, osoba, teksty):
    """Materiały w stałej losowej kolejności, a po nich rozdziały książek → {id: (źródło, tekst, słowa autora, ile przebiegów)}."""
    cyt = {s["sourceId"] for s in dane["statements"].values() if s["person"] == osoba}
    out, brak = {}, 0
    for z in sorted((z for z in dane["sources"].values() if z["person"] == osoba and z["kind"] != "book" and z["id"] in cyt),
                    key=lambda z: hashlib.sha256(("wyjasnienia" + z["id"]).encode()).hexdigest()):
        t = teksty(z["id"])
        if t is None:
            brak += 1
        elif (n := slowa_autora(z, len(t.split()))) >= MIN_SLOW:
            out[z["id"]] = (z, t, n, 2 if len(out) < PODWOJNIE else 1)
    if brak:
        print(f"  {osoba}: pominięto {brak} materiałów bez pełnego tekstu", flush=True)
    for z in dane["sources"].values():
        if z["person"] == osoba and z.get("bookId"):
            for n, (nazwa, t) in enumerate(rozdzialy(teksty.korpus / "ksiazki" / f"{z['bookId']}.json")):
                if len(t.split()) >= MIN_SLOW:
                    out[f"{z['id']}/{n + 1}"] = ({**z, "title": f"{z['title']}. {nazwa}", "rozdzial": nazwa, "speakerShare": 1, "analysisNotes": "Fragment książki jednego autora."}, t, len(t.split()), 1)
    return out


def zlecenie_wypisz(z, tekst, cytaty):
    from audyt import scrub
    w = scrub(tekst).split(" ")
    opis = {"tytul": scrub(z["title"]), "data_publikacji": z["date"], "rodzaj": {"video": "nagranie", "book": "rozdział książki"}.get(z["kind"], "tekst"), "udzial_slow_autora": z.get("speakerShare"),
            "uwagi_o_mowcach": scrub(z.get("analysisNotes") or ""), "cytaty_autora": [scrub(c) for c in cytaty[:3]]}
    pliki = {"opis.json": json.dumps(opis, ensure_ascii=False, indent=1),
             **{f"czesc-{n // CZESC + 1:02d}.txt": " ".join(w[n:n + CZESC]) for n in range(0, len(w), CZESC)}}
    caly = norm(" ".join(w))

    def sprawdz(r):
        tezy = r.get("tezy") or []
        e = [] if 1 <= len(tezy) <= 4 else ["ma być od 1 do 4 tez"]
        for t in tezy:
            if not t.get("teza"):
                e.append("brak pola teza")
            if len(t.get("wady", [])) > 3:
                e.append("najwyżej 3 wady jednej tezy")
            for x, rodzaje in [(x, RODZAJE) for x in t.get("wyjasnienie", [])] + [(x, WADY) for x in t.get("wady", [])]:
                if x.get("rodzaj") not in rodzaje:
                    e.append(f"zły rodzaj: {x.get('rodzaj')}")
                if x.get("mowca") not in ("pewne", "niepewne"):
                    e.append("mowca: „pewne” albo „niepewne”")
                if not x.get("sens"):
                    e.append("brak pola sens")
                if not x.get("cytat") or norm(x["cytat"]) not in caly:
                    e.append(f"cytat nie jest dosłowny: {x.get('cytat', '')[:80]}")
        return e
    return pliki, sprawdz


def skroc(tezy):
    """To, co wolno opublikować: streszczenia i początek cytatu. Słowa niepewnego mówcy odpadają."""
    return [{"teza": t["teza"], **{k: [
        {"rodzaj": x["rodzaj"], "sens": x["sens"], "cytat": " ".join(x["cytat"].split()[:SLOW_CYTATU])}
        for x in t.get(k, []) if x["mowca"] == "pewne"] for k in ("wyjasnienie", "wady")}} for t in tezy]


def ocen(dane, osoby, teksty, zlec, rownolegle=6, na_osobe=None):
    """zlec(prompt, pliki, wynik, sprawdz) → (wynik, błędy). Zapisuje po każdym zleceniu, więc po limicie wystarczy uruchomić ponownie."""
    DIR.mkdir(parents=True, exist_ok=True)
    stan, lock = {o: load(DIR / f"{o}.json", {}) for o in osoby}, threading.Lock()
    cytaty = {}
    for s in dane["statements"].values():
        cytaty.setdefault(s["sourceId"], []).append(s["quote"])
    dobor = {(o, i): x for o in osoby for i, x in list(dobierz(dane, o, teksty).items())[:na_osobe]}
    zapisz = lambda o: (DIR / f"{o}.json").write_text(json.dumps(dict(sorted(stan[o].items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    def wypisz(o, i):
        z, tekst, slow, _ = dobor[o, i]
        pliki, sprawdz = zlecenie_wypisz(z, tekst, cytaty.get(i, []))
        r, bledy = zlec((PROMPTY / "wyjasnienia-wypisz.txt").read_text(encoding="utf-8"), pliki, "wynik.json", sprawdz)
        if bledy:
            print(f"  {i}: {'; '.join(bledy[:2])}", flush=True)
            return
        with lock:
            stan[o].setdefault(i, {**({"rozdzial": z["rozdzial"]} if z.get("rozdzial") else {}), "slowa": slow, "przebiegi": []})["przebiegi"].append(skroc(r["tezy"]))
            zapisz(o)
            print(f"  wypisane: {sum(len(stan[a].get(b, {'przebiegi': []})['przebiegi']) for a, b in dobor)}/{sum(x[3] for x in dobor.values())}", flush=True)

    def punktuj(porcja):
        lista = [{"nr": n, "teza": t["teza"], "wyjasnienie": [{"rodzaj": x["rodzaj"], "sens": x["sens"]} for x in t["wyjasnienie"]],
                  "rok": rok, "wady": t["wady"]} for n, (_, rok, t) in porcja.items()]

        def sprawdz(r):
            return [f"{n}: każde kryterium musi mieć 0, 1 albo 2" for n in porcja if any((r.get(n) or {}).get(k) not in (0, 1, 2) for k in KRYTERIA)] + [
                f"{n}: wady muszą mieć {len(t['wady'])} ocen 0, 1 albo 2" for n, (_, _, t) in porcja.items()
                if len(w := (r.get(n) or {}).get("wady") or []) != len(t["wady"]) or any(x not in (0, 1, 2) for x in w)]

        r, bledy = zlec((PROMPTY / "wyjasnienia-ocen.txt").read_text(encoding="utf-8"), {"listy.json": json.dumps(lista, ensure_ascii=False, indent=1)}, "wynik.json", sprawdz)
        if bledy:
            print("  błędy: " + "; ".join(bledy[:2]), flush=True)
            return
        with lock:
            for n, (_, _, t) in porcja.items():
                t["punkty"], t["powod"] = {k: r[n][k] for k in KRYTERIA}, r[n].get("powod") or ""
                for x, waga in zip(t["wady"], r[n].get("wady") or []):
                    x["waga"] = waga
            for o in {o for o, _, _ in porcja.values()}:
                zapisz(o)
            print(f"  punkty: +{len(porcja)} tez", flush=True)

    def wykonaj(f, zadania):
        with cf.ThreadPoolExecutor(rownolegle) as ex:
            fut = [ex.submit(f, *x) for x in zadania]
            try:
                for x in cf.as_completed(fut):
                    x.result()
            except ai.LimitSubskrypcji:
                for x in fut:
                    x.cancel()
                raise

    # najdłuższe najpierw, żeby na końcu nie czekać na jedno zlecenie
    wykonaj(wypisz, [k for k in sorted(dobor, key=lambda k: -len(dobor[k][1])) for _ in range(dobor[k][3] - len(stan[k[0]].get(k[1], {"przebiegi": []})["przebiegi"]))])
    tezy = [(o, (dane["sources"][i.split("/")[0]]["date"] or "")[:4], t) for o in osoby for i, m in stan[o].items() for p in m["przebiegi"] for t in p if "punkty" not in t]
    random.Random("wyjasnienia").shuffle(tezy)  # różne osoby i oba przebiegi przemieszane
    wykonaj(punktuj, [({str(n + 1): x for n, x in enumerate(tezy[k:k + PORCJA])},) for k in range(0, len(tezy), PORCJA)])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--osoba", help="tylko ten analityk (id)")
    ap.add_argument("--korpus", type=Path, default=ROOT / "korpus", help="katalog z pełnymi tekstami")
    ap.add_argument("--na-osobe", type=int, help="tylko tyle pierwszych materiałów każdej osoby, np. na próbę")
    ap.add_argument("--rownolegle", type=int, default=6)
    ap.add_argument("--stan", action="store_true")
    ap.add_argument("--silnik", choices=("claude", "codex", "kolejka"), default="claude")
    ap.add_argument("--model", default="sonnet")
    a = ap.parse_args()
    dane = load(ROOT / "lib/dane/predyktor.json")
    osoby = [a.osoba] if a.osoba else [x["id"] for x in dane["analysts"]]
    if not a.stan:
        try:
            ocen(dane, osoby, Teksty(a.korpus), lambda *x: ai.zadanie(a.silnik, *x, model=a.model, proby=3), a.rownolegle, a.na_osobe)
        except ai.LimitSubskrypcji as e:
            print(f"Limit subskrypcji: gotowe oceny są zapisane, uruchom ponownie później.\n({e})")
            raise SystemExit(3)
    for o in osoby:
        m = load(DIR / f"{o}.json", {})
        print(f"{o}: {sum(wynik_materialu(x) is not None for x in m.values())} ocenionych materiałów")


if __name__ == "__main__":
    main()
