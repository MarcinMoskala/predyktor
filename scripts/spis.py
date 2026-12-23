#!/usr/bin/env python3
"""Ile materiałów analityka jest w ogóle na jego kanale lub blogu: liczba „M” w zapisie „N z M” na stronie („Co analizujemy”).

  python3 scripts/spis.py    # odśwież lib/analiza/spis.json i pokaż liczby (zbuduj.py robi to samo)

Spisy leżą w korpus/. Bez nich (np. w cudzej kopii repozytorium) zostają liczby zapisane ostatnio. W pliku wynikowym jest
tylko to, czego jeszcze nie przeczytano: M liczy zbuduj.py jako przeczytane + nieprzeczytane.

Nowy spis kanału YouTube (osobno zakładki /videos i /streams, wynik do korpus/spisy/<id źródła>.txt, potem wpis w KANALY):
  yt-dlp --flat-playlist --extractor-args "youtubetab:approximate_date" --print "%(id)s|%(duration)s|%(upload_date)s|%(title)s" <adres>/videos
YouTube podaje wtedy wiek nagrania w pełnych latach, więc rok jest pewny tylko w spisie zrobionym pod koniec grudnia.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rejestr  # noqa: E402
import standard  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
AN, KORPUS = ROOT / "lib/analiza", ROOT / "korpus"
SPISY, WYNIK = KORPUS / "spisy", AN / "spis.json"
MIN_SEKUND = 180  # krótsze nagrania to zapowiedzi i reklamy, nie materiał do czytania
MIN_SLOW = 300    # krótsze wpisy to zapowiedzi nagrań i notki

# zrodlo: identyfikator z zrodla-glowne.json; plik: korpus/spisy/<zrodlo>.txt z liniami „id|sekundy|rrrrmmdd|tytuł”
KANALY = [
    {"osoba": "krzysztof-wojczal", "zrodlo": "nastepna-dekada", "data": "2026-12-23"},
    {"osoba": "jacek-bartosiak", "zrodlo": "strategy-future-youtube", "data": "2026-12-22", "wybor": "youtube/jacek-bartosiak/wybor-strategy-future.json",
     "nazwisko": "Bartosiak", "uwaga": "Na kanale Strategy&Future liczymy tylko nagrania, w których według tytułu lub opisu występuje Jacek Bartosiak."},
    {"osoba": "pawel-jezowski", "zrodlo": "kremlinka-show", "data": "2026-12-23", "uwaga": "Liczba obejmuje cały kanał, także programy innych osób."},
    {"osoba": "jaroslaw-wolski", "zrodlo": "wolski-o-wojnie", "data": "2026-12-22"},
    {"osoba": "wojciech-szewko", "zrodlo": "na-wschod-od-bliskiego-wschodu", "data": "2026-12-22"},
    {"osoba": "leszek-sykulski", "zrodlo": "leszek-sykulski", "data": "2026-12-23"},
]
# teksty z korpus/indeks.jsonl; stany: public_text – cały tekst, partial – fragment, metadata – tylko tytuł i opis
CALY_TEKST, NIEPELNE = "public_text", {"partial", "metadata"}
ARCHIWA = [
    {"osoba": "krzysztof-wojczal", "zrodlo": "blog-krzysztofa-wojczala", "nazwa": "Blog Krzysztofa Wojczala", "data": "2026-12-01", "stany": {CALY_TEKST, "partial"}},
    {"osoba": "jacek-bartosiak", "zrodlo": "strategy-future", "nazwa": "Strategy&Future / Patronite", "data": "2026-12-01", "stany": {CALY_TEKST} | NIEPELNE},
    {"osoba": "jacek-bartosiak", "zrodlo": "blog-jacka-bartosiaka", "nazwa": "Blog Jacka Bartosiaka", "data": "2026-12-01", "stany": {CALY_TEKST}},
    {"osoba": "jakub-dymek", "zrodlo": "substack-jakuba-dymka", "nazwa": "Substack — Jakub Dymek", "data": "2026-12-01", "stany": {CALY_TEKST} | NIEPELNE},
]
# spisy tekstów autora z serwisu: korpus/spisy/<zrodlo>.jsonl (date, url, slow, film)
SERWISY = [
    {"osoba": "bartlomiej-radziejewski", "zrodlo": "nowa-konfederacja", "data": "2026-12-23"},
]


def load(p, default=None):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def linie(p):
    return [l for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def wpis(s, daty, niepelne=0):
    """daty: data każdego nieprzeczytanego materiału (None, gdy nieznana)."""
    okresy = [n for n, _, _ in standard.OKRESY]
    o = [standard.okres(d) for d in daty]
    return {"osoba": s["osoba"], "zrodlo": s["zrodlo"], "data": s["data"], "nieprzeczytane": len(daty), "okresy": [o.count(n) for n in okresy],
            **({"niepelne": niepelne} if niepelne else {}), **({"uwaga": s["uwaga"]} if s.get("uwaga") else {})}


def kanal(s, czytane):
    plik = SPISY / f"{s['zrodlo']}.txt"
    wybor = load(KORPUS / s["wybor"]) if s.get("wybor") else []
    if not plik.exists() or wybor is None:
        return None
    pewnosc, daty = {x["id"]: x["pewnosc"] for x in wybor}, {}
    for i, sek, d, tytul in (l.split("|", 3) for l in linie(plik)):
        if i in czytane or (sek not in ("NA", "") and float(sek) < MIN_SEKUND):
            continue
        if s.get("wybor") and pewnosc.get(i, "wysoka" if s["nazwisko"] in tytul else "niska") != "wysoka":
            continue
        daty[i] = f"{d[:4]}-07-01" if d[:4].isdigit() else None  # pewny jest tylko rok
    return wpis(s, list(daty.values()))


def archiwum(s, czytane, indeks):
    zostalo = [r for r in indeks if r.get("source") == s["nazwa"] and r["status"] in s["stany"] and r["id"] not in czytane]
    return wpis(s, [r.get("date") for r in zostalo], sum(r["status"] in NIEPELNE for r in zostalo))


def serwis(s, adresy):
    plik = SPISY / f"{s['zrodlo']}.jsonl"
    if not plik.exists():
        return None
    return wpis(s, [r["date"] for r in map(json.loads, linie(plik)) if r["slow"] >= MIN_SLOW and not r["film"] and rejestr._adres(r["url"]) not in adresy])


def odswiez(materialy=None):
    if materialy is None:  # kilka artykułów z pierwszego etapu ma prognozy na stronie, ale nie ma ich w rejestrze
        materialy = [*rejestr.materialy().values(), *(load(ROOT / "lib/dane/predyktor.json") or {}).get("sources", {}).values()]
    czytane = {m["id"] for m in materialy}
    adresy = {rejestr._adres(m.get("adres")) for m in materialy}
    stare = {(x["osoba"], x["zrodlo"]): x for x in load(WYNIK, [])}
    plik = KORPUS / "indeks.jsonl"
    indeks = [json.loads(l) for l in linie(plik)] if plik.exists() else None
    nowe = [(s, kanal(s, czytane)) for s in KANALY] + [(s, archiwum(s, czytane, indeks) if indeks else None) for s in ARCHIWA] + [(s, serwis(s, adresy)) for s in SERWISY]
    wynik = [x for x in (n or stare.get((s["osoba"], s["zrodlo"])) for s, n in nowe) if x]
    tekst = "[\n" + ",\n".join(" " + json.dumps(x, ensure_ascii=False) for x in wynik) + "\n]\n"
    if not WYNIK.exists() or WYNIK.read_text(encoding="utf-8") != tekst:
        WYNIK.write_text(tekst, encoding="utf-8")
    return wynik


if __name__ == "__main__":
    for x in odswiez():
        print(f"{x['osoba']}: {x['zrodlo']} – nieprzeczytane {x['nieprzeczytane']} {x['okresy']}" + (f", w tym tylko fragment {x['niepelne']}" if x.get("niepelne") else ""))
