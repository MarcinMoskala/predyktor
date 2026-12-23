#!/usr/bin/env python3
"""Ile materiałów znamy ze spisów (kanały YouTube, archiwa tekstów), a ile z nich już przeczytano.

  python3 scripts/spis.py    # odśwież lib/analiza/spis.json i pokaż liczby (zbuduj.py robi to samo)

Spisy leżą w korpus/. Bez nich (np. w cudzej kopii repozytorium) zostają liczby zapisane ostatnio.
W pliku wynikowym są same liczby, nazwy i daty spisów. Nowy spis: dopisz go do NAGRANIA i podaj datę, z której pochodzi.
"""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AN, KORPUS = ROOT / "lib/analiza", ROOT / "korpus"
WYNIK = AN / "spis.json"
MIN_SEKUND = 180  # krótsze nagrania to zapowiedzi i reklamy, nie materiał do czytania

# lista: linie „id|sekundy|tytuł” z całego kanału; wybor: nagrania z tej listy, w których według tytułu i opisu występuje analityk
NAGRANIA = [
    {"osoba": "krzysztof-wojczal", "zrodlo": "nastepna-dekada", "nazwa": "Krzysztof Wojczal – Następna Dekada", "data": "2026-12-07",
     "lista": "krzysztof-wojczal/kanal-lista.txt"},
    {"osoba": "jacek-bartosiak", "zrodlo": "strategy-future-youtube", "nazwa": "Strategy&Future", "data": "2026-12-07",
     "lista": "jacek-bartosiak/strategy-future-lista.txt", "wybor": "jacek-bartosiak/wybor-strategy-future.json",
     "uwaga": "Liczymy tylko nagrania, w których według tytułu lub opisu występuje Jacek Bartosiak."},
    {"osoba": "pawel-jezowski", "zrodlo": "kremlinka-show", "nazwa": "KREMLINKA SHOW", "data": "2026-12-07",
     "lista": "pawel-jezowski/kremlinka-lista.txt", "uwaga": "Spis obejmuje cały kanał, także programy innych osób."},
]
PEWNE = {"wysoka"}  # wybór kanału: bierzemy tylko nagrania, w których udział analityka jest pewny
TEKSTY = {"plik": "indeks.jsonl", "data": "2026-12-01"}  # spis artykułów trzech pierwszych analityków
CALY_TEKST, NIEPELNE = "public_text", {"partial", "metadata"}


NA_STRONIE = {}  # osoba → identyfikatory źródeł ze strony; ustawia odswiez()


def load(p, default=None):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def przeczytane(osoba):
    """Materiały z plikiem lektury i te, z których prognozy są już na stronie (kilka artykułów z pierwszego etapu nie ma takiego pliku)."""
    return {f.stem for f in (AN / "wypowiedzi" / osoba).glob("*.json")} | NA_STRONIE.get(osoba, set())


def nagrania(s):
    plik = KORPUS / "youtube" / s["lista"]
    if not plik.exists():
        return None
    czyt = przeczytane(s["osoba"])
    wiersze = [l.split("|", 2) for l in plik.read_text(encoding="utf-8").splitlines() if l.strip()]
    znane = {i for i, sek, _ in wiersze if float(sek or 0) >= MIN_SEKUND or i in czyt}
    if s.get("wybor"):
        wybor = load(KORPUS / "youtube" / s["wybor"])
        if wybor is None:
            return None
        znane &= {x["id"] for x in wybor if x["pewnosc"] in PEWNE} | czyt
    return {"osoba": s["osoba"], "co": "nagrania", "nazwa": s["nazwa"], "zrodlo": s["zrodlo"], "data": s["data"],
            "znane": len(znane), "przeczytane": len(znane & czyt), **({"uwaga": s["uwaga"]} if s.get("uwaga") else {})}


def teksty():
    plik = KORPUS / TEKSTY["plik"]
    if not plik.exists():
        return None
    osoby = {}
    for l in plik.read_text(encoding="utf-8").splitlines():
        if l.strip():
            r = json.loads(l)
            osoby.setdefault(r["person"], []).append(r)
    ids = {n: "-".join(n.lower().split()) for n in osoby}
    out = []
    for nazwisko, rs in osoby.items():
        czyt = przeczytane(ids[nazwisko])
        c = Counter((r["status"] == CALY_TEKST or r["id"] in czyt, r["id"] in czyt) for r in rs if r["status"] in NIEPELNE | {CALY_TEKST})
        out.append({"osoba": ids[nazwisko], "co": "teksty", "nazwa": "Artykuły", "data": TEKSTY["data"], "znane": c[True, True] + c[True, False],
                    "przeczytane": c[True, True], "fragmenty": c[False, False]})
    return out


def odswiez(zrodla=None):
    """zrodla: „sources” budowanych danych; bez nich bierzemy ostatnio zbudowane."""
    NA_STRONIE.clear()
    for s in (zrodla if zrodla is not None else (load(ROOT / "lib/dane/predyktor.json") or {}).get("sources", {})).values():
        NA_STRONIE.setdefault(s["person"], set()).add(s["id"])
    stare = load(WYNIK, [])
    zapisany = lambda osoba, co: [x for x in stare if x["co"] == co and x["osoba"] == osoba]
    nowe = []
    for s in NAGRANIA:
        n = nagrania(s)
        nowe += [n] if n else zapisany(s["osoba"], "nagrania")
    t = teksty()
    nowe += [x for x in stare if x["co"] == "teksty"] if t is None else t
    tekst = "[\n" + ",\n".join(" " + json.dumps(x, ensure_ascii=False) for x in nowe) + "\n]\n"
    if not WYNIK.exists() or WYNIK.read_text(encoding="utf-8") != tekst:
        WYNIK.write_text(tekst, encoding="utf-8")
    return nowe


if __name__ == "__main__":
    for x in odswiez():
        print(f"{x['osoba']}: {x['nazwa']} – {x['co']}: znane {x['znane']}, przeczytane {x['przeczytane']}, nieprzeczytane {x['znane'] - x['przeczytane']}"
              + (f", tylko fragment {x['fragmenty']}" if x.get("fragmenty") else ""))
