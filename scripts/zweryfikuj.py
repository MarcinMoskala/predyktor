#!/usr/bin/env python3
"""Sprawdza, czy analiza jednego analityka została dobrze zrobiona, poprawia błędy i pogłębia wnioski.

  python3 scripts/zweryfikuj.py "Jan Kowalski" --raport        # stan analizy, bez zużywania subskrypcji
  python3 scripts/zweryfikuj.py "Jan Kowalski" --probka 30     # próba na 30 losowych prognozach: ile błędów, niczego nie zmienia
  python3 scripts/zweryfikuj.py "Jan Kowalski"                 # pełne sprawdzenie; pomija to, co już sprawdzono
  python3 scripts/zweryfikuj.py "Jan Kowalski" --zrodlo https://jego-blog.pl   # tylko prognozy z jednego źródła
  python3 scripts/zweryfikuj.py "Jan Kowalski" --krok wnioski  # tylko jeden krok

Kroki: wiernosc (czy teza mówi to samo co cytat) → ocena (druga ślepa ocena i rozjemca) → spory (zarzut, obrona, odpowiedź)
→ wnioski (w czym autor trafia i gdzie powtarza błąd). Nikt nie wie, czyje prognozy sprawdza. Ocenę zmienia dopiero zgoda
drugiej, niezależnej osoby sprawdzającej. Przerwaną pracę podejmuje to samo polecenie. Wynik wyślesz przez: badaj.py "Jan Kowalski" --wyslij
"""
import argparse
import collections
import concurrent.futures as cf
import random
import re
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import badaj  # noqa: E402
import kontrola  # noqa: E402
import ksiazka as q  # noqa: E402
import nowy_analityk as n  # noqa: E402
import rejestr  # noqa: E402

AN, ROOT, DZIS, load, save, z_pliku = n.AN, n.ROOT, n.DZIS, n.load, n.save, n.prompt
PRED = AN / "predykcje"
KROKI = ("wiernosc", "ocena", "spory", "wnioski")
OCENY = ("sprawdzona", "chybiona", "kierunek-zgodny", "kierunek-niezgodny", "otwarta", "nierozstrzygalna")
TRAFIENIA, PUDLA = kontrola.TRAFIENIA, kontrola.PUDLA
WERDYKTY = ("wierna", "inna", "nie-prognoza", "niejasna")
PACZKA_WIERNOSC, PACZKA_SPOR, PACZKA_ROZJEMCA = 25, 10, 6
SLOW_SPORU = (20, 130)  # długość każdego z trzech tekstów sporu
MIN_ZA, PRZECIW_NA_ZA, MAX_WNIOSKOW, MIN_DO_WNIOSKOW = n.z().MIN_PRZYKLADOW_WNIOSKU, n.z().PRZECIW_NA_ZA, 6, 25  # wniosek potrzebuje tylu przykładów; przy mniejszej liczbie ocen wniosków nie szukamy
lock = threading.Lock()


class Stan:
    """Dane strony, ograniczone do jednej osoby (i jednego źródła), odczytane na nowo po każdej zmianie."""

    def __init__(self, w, a):
        self.w, self.a = w, a
        self.d = load(ROOT / "lib/dane/predyktor.json")
        self.st, self.zr = self.d["statements"], self.d["sources"]
        self.P = {p["id"]: p for p in self.d["predictions"] if p["person"] == w.id and p.get("thesis") and not p.get("unreviewed") and self.ze_zrodla(p)}
        self.rej = rejestr.load(rejestr.KONTROLE, {})
        self.maska = re.compile("|".join(badaj.maski(w)), re.I)

    def ze_zrodla(self, p):
        x = self.a.zrodlo
        if not x:
            return True
        zr = [self.zr[self.st[s]["sourceId"]] for s in p["statementIds"]]
        adres = re.sub(r"^https?://(www\.)?|/$", "", x.lower())
        return any(adres in (r.get("url") or "").lower() or x.lower() in f"{r.get('publisher')} {r.get('title')}".lower() for r in zr)

    def nie_bylo(self, rodzaj):
        return [i for i, p in self.P.items() if not rejestr.sprawdzona(self.rej, rodzaj, p, self.st)]

    def czysty(self, t):
        return self.maska.sub("[autor]", q.czysty(t))

    def wypowiedzi(self, p, przed=700, po=450):
        ids = sorted(p["statementIds"], key=lambda s: self.st[s]["date"] or "9")
        out = []
        for i in ids if len(ids) <= 3 else [ids[0], ids[1], ids[-1]]:
            s, c = self.st[i], self.st[i].get("context") or {}
            rodzaj = {"video": "nagranie, automatyczne napisy", "book": "książka"}.get(self.zr[s["sourceId"]]["kind"], "artykuł")
            frag = " ".join(((c.get("before") or "")[-przed:], c.get("paragraph") or s["quote"], (c.get("after") or "")[:po]))
            out.append(f"- {s['date']} | {rodzaj}\n  CYTAT: „{self.czysty(s['quote'])[:900]}”\n  FRAGMENT: {self.czysty(frag)[:2400]}")
        return "\n".join(out)

    def opis(self, p):
        fakty = [f"  · {f['fact']} ({f.get('date') or 'bez daty'}) <{f['url']}>" for f in (p.get("audit") or {}).get("facts") or []] \
            or [f"  · {e['title']} <{e['url']}>" for e in p.get("evidence") or []]
        return (f"TEZA: {self.czysty(p['thesis'])}\nTERMIN: {self.czysty(p.get('horizon') or 'brak')}\nWYPOWIEDZI:\n{self.wypowiedzi(p, 400, 250)}\n"
                f"OCENA: {p['outcome']}\nUZASADNIENIE: {self.czysty(p.get('outcomeNote'))}\nDATA ROZSTRZYGNIĘCIA: {p.get('outcomeDate') or 'brak'}\nFAKTY:\n" + ("\n".join(self.czysty(f) for f in fakty) or "  brak"))


def paczki(w, klucze, rozmiar, tresc, polecenie, zle, gotowe, siec=False, pliki=None, extra=lambda x: ""):
    """Rozsyła tezy po kilka, pod kodami T01…; poprawne wyniki zapisuje od razu, więc przerwana praca nie przepada."""
    klucze = list(klucze)
    random.Random(len(klucze)).shuffle(klucze)

    def jedna(cz):
        mapa = {f"T{i + 1:02d}": x for i, x in enumerate(cz)}
        r, _ = w.zadanie(polecenie, {"tezy.txt": "\n\n".join(f"### {t}\n{tresc(x)}{extra(x)}" for t, x in mapa.items()), **(pliki or {})}, "wynik.json",
                         lambda r: [f"{t}: {e}" for t in mapa for e in (zle(r[t]) if isinstance(r.get(t), dict) else ["brak wpisu"])], siec=siec, timeout=7200)
        with lock:
            gotowe({x: r[t] for t, x in mapa.items() if isinstance((r or {}).get(t), dict) and not zle(r[t])})
    with cf.ThreadPoolExecutor(w.a.rownolegle) as ex:
        fut = [ex.submit(jedna, klucze[i:i + rozmiar]) for i in range(0, len(klucze), rozmiar)]
        try:
            for f in cf.as_completed(fut):
                f.result()
        except n.ai.LimitSubskrypcji:
            for f in fut:
                f.cancel()
            raise


def kto(w):
    return "codex" if w.a.silnik == "codex" else w.a.model or "claude"


def adresy(x):
    return [y for y in x.get("zrodla") or [] if str(y.get("url", "")).startswith("http")]


# ---------- 1. wierność ----------
def sprawdz_wiernosc(s, ids, plik):
    """Dwie niezależne osoby czytają to samo. Zwraca {id: (pierwszy werdykt, drugi)}."""
    w, stan = s.w, load(plik, {})
    aktualne = lambda i: [r for r in stan.get(i, {}).get("proby", []) if stan[i]["teza"] == s.P[i]["thesis"]]

    def zle(x):
        if x.get("werdykt") not in WERDYKTY:
            return ["werdykt spoza listy"]
        return [] if x["werdykt"] == "wierna" else (["brak powodu"] if not x.get("powod") else []) + (["przy „inna” podaj „wierne”"] if x["werdykt"] == "inna" and not x.get("wierne") else [])
    for runda in (1, 2):
        def gotowe(r):
            for i, x in r.items():
                stan[i] = {"teza": s.P[i]["thesis"], "proby": aktualne(i) + [{k: x.get(k) for k in ("werdykt", "powod", "wierne")}]}
            save(plik, stan)
        do = [i for i in ids if len(aktualne(i)) < runda]
        print(f"  czytanie {runda} z 2: {len(do)} tez", flush=True)
        paczki(w, do, PACZKA_WIERNOSC, lambda i: f"TEZA: {s.czysty(s.P[i]['thesis'])}\nWYPOWIEDZI:\n{s.wypowiedzi(s.P[i])}", z_pliku("wiernosc"), zle, gotowe)
    return {i: aktualne(i) for i in ids if len(aktualne(i)) == 2}


def krok_wiernosc(s):
    """Zgodny werdykt „nie prognoza” wycofuje tezę, „niejasna” daje nierozstrzygalną, a „inna” poprawia brzmienie i zleca nową ślepą ocenę."""
    ids = s.nie_bylo("wiernosc")
    print(f"Do porównania z wypowiedzią: {len(ids)} z {len(s.P)} tez", flush=True)
    r = sprawdz_wiernosc(s, ids, s.kat / "wiernosc.json")
    stare, kor, nie, ponownie = load(PRED / "korekty.json", {}), {}, {}, {}
    wyniki, spornych = {}, 0
    for i, (x, y) in r.items():
        a, b_ = x["werdykt"], y["werdykt"]
        if a == b_ == "nie-prognoza":
            nie.update({sid: {"predykcja": i, "date": DZIS, "powod": x["powod"]} for sid in s.P[i]["statementIds"]})
        elif a == b_ == "niejasna":
            kor[i] = {**(stare.get(i) or {}), "date": DZIS, "zrodlo": "kontrola", "outcome": "nierozstrzygalna", "outcomeDate": None,
                      "outcomeNote": "Sens wypowiedzi zależy od słowa, którego automatyczne napisy nie oddają pewnie, więc tej prognozy nie rozliczamy.", "reason": x["powod"]}
        elif "wierna" not in (a, b_):
            ponownie[i] = s.P[i]
        else:
            spornych += a != b_
        wyniki[i] = a if a == b_ else "sporne" if "wierna" in (a, b_) else "inna"
    if ponownie:  # nową tezę zapisuje dopiero oceniający, bo zna pełny fragment, a nie zna poprzedniego brzmienia
        print(f"  brzmienie do poprawy: {len(ponownie)}", flush=True)
        plik = s.kat / "poprawione.json"
        q.ocen(silnik(s.w), list(ponownie), plik, 5, {i: kontrola.blok({**p, "question": "Co autor zapowiada?", "title": ""}, s.st) for i, p in ponownie.items()}, kontrola.NIE_DOPISUJ, kontrola=False)
        for i, o in load(plik, {"oceny": {}})["oceny"].items():
            if i in ponownie:
                zmiana = o["outcome"] != s.P[i]["outcome"]
                kor[i] = {**(stare.get(i) or {}), "date": DZIS, "zrodlo": "kontrola", "thesis": o["thesis"].strip(), "outcome": o["outcome"], "outcomeNote": o["outcomeNote"].strip(),
                          "outcomeDate": o.get("outcomeDate") if o["outcome"] in ("sprawdzona", "chybiona") else None, **({"fakty": o["fakty"]} if o.get("fakty") else {}),
                          "reason": "Wcześniej oceniono zdanie, które nie całkiem zgadzało się z wypowiedzią. " + ("Wierne brzmienie dostało inną ocenę." if zmiana else "Ocena się nie zmieniła.")}
        wyniki = {i: x for i, x in wyniki.items() if i not in ponownie or i in load(plik, {"oceny": {}})["oceny"]}
    for nazwa, zmiany in (("korekty", kor), ("nie-prognoza", nie)):  # plik jest wspólny dla wszystkich osób, więc dopisujemy do jego obecnej treści
        if zmiany:
            save(PRED / f"{nazwa}.json", {**load(PRED / f"{nazwa}.json", {}), **zmiany})
    rejestr.dopisz("wiernosc", wyniki, s.d, kto(s.w))
    print("  " + ", ".join(f"{k}: {v}" for k, v in collections.Counter(wyniki.values()).items()) + (f"; {spornych} tez zostaje bez zmian, bo druga osoba uznała je za wierne" if spornych else ""))
    return bool(ponownie) or any(x in ("nie-prognoza", "niejasna") for x in wyniki.values())


# ---------- 2. druga ślepa ocena ----------
def silnik(w):
    a = argparse.Namespace(silnik=w.a.silnik, model=w.a.model or "", effort=w.a.effort or "", rownolegle=w.a.rownolegle, kontrolne=0, porcji=0, osoba=[w.id], zakres="wszystkie")

    class K:
        zadanie, rownolegle = q.Ksiazka.zadanie, q.Ksiazka.rownolegle
    k = K()
    k.a = a
    return k


def zapisz_ocene(kor, i, o, powod):
    kor[i] = {**(kor.get(i) or {}), "date": DZIS, "zrodlo": "kontrola", "outcome": o["outcome"], "outcomeNote": o["outcomeNote"].strip(),
              "outcomeDate": o.get("outcomeDate") if o["outcome"] in ("sprawdzona", "chybiona") else None, "reason": powod, **({"fakty": o["fakty"]} if o.get("fakty") else {})}


def krok_ocena(s):
    k = silnik(s.w)
    rozliczone = [i for i in s.nie_bylo("ponowna-ocena") if s.P[i]["outcome"] in TRAFIENIA + PUDLA]
    print(f"Do ponownej ślepej oceny: {len(rozliczone)}", flush=True)
    blok = {i: kontrola.blok(s.P[i], s.st) for i in rozliczone}
    q.ocen(k, rozliczone, s.kat / "oceny.json", 5, blok, kontrola.NIE_DOPISUJ, kontrola=False)
    O = {i: o for i, o in load(s.kat / "oceny.json", {"oceny": {}})["oceny"].items() if i in blok}
    sporne = {}
    for i, o in O.items():
        if o["outcome"] != s.P[i]["outcome"]:
            p = s.P[i]
            stara = {"outcome": p["outcome"], "outcomeNote": p["outcomeNote"], "fakty": [{"fakt": f["fact"], "url": f["url"]} for f in (p.get("audit") or {}).get("facts") or []]
                     or [{"fakt": e["title"], "url": e["url"]} for e in p.get("evidence") or []]}
            op = [stara, o]
            random.Random(i).shuffle(op)
            sporne[i] = blok[i] + "\n" + "\n".join(q.opinia(l, x) for l, x in zip("AB", op))
    print(f"  ta sama ocena: {len(O) - len(sporne)} z {len(O)}; do rozjemcy: {len(sporne)}", flush=True)
    q.ocen(k, list(sporne), s.kat / "arbitraz.json", 5, sporne, kontrola.NIE_DOPISUJ + kontrola.ROZSTRZYGNIJ, kontrola=False)
    A, kor, zmian = load(s.kat / "arbitraz.json", {"oceny": {}})["oceny"], load(PRED / "korekty.json", {}), 0
    for i in sporne:
        if i in A and A[i]["outcome"] != s.P[i]["outcome"]:
            zapisz_ocene(kor, i, A[i], "Dwie niezależne ponowne oceny, bez wiedzy o autorze, nie potwierdziły poprzedniej.")
            zmian += 1
    save(PRED / "korekty.json", kor)
    rejestr.dopisz("ponowna-ocena", {i: o["outcome"] for i, o in O.items() if i not in sporne or i in A}, s.d, kto(s.w))
    print(f"  zmienionych ocen: {zmian}")
    return bool(zmian)


# ---------- 3. spory ----------
def teksty_zle(x):
    e = []
    for f in ("atak", "obrona", "odpowiedz"):
        t = str(x.get(f) or "")
        if not SLOW_SPORU[0] <= len(t.split()) <= SLOW_SPORU[1] or len(re.findall(r"[.!?…]”?(?:\s|$)", t)) < 2:
            e.append(f"„{f}” ma mieć 3–5 pełnych zdań, 30–100 słów")
    return e


def krok_spory(s):
    jest = {i for f in (PRED / "spory").glob("*.json") for i, x in load(f).items() if i in s.P and (x["teza"], x["ocena"]) == (s.P[i]["thesis"], s.P[i]["outcome"])}
    ids = [i for i in s.P if i not in jest]
    print(f"Rozstrzygnięć bez sporu: {len(ids)} z {len(s.P)}", flush=True)
    zasady = {"zasady.md": "# Zasady oceny" + (ROOT / "docs/spor-o-ocene.md").read_text(encoding="utf-8").split("## Zasady oceny", 1)[1].split("\n## ", 1)[0]}
    plik = s.kat / "spory.json"
    stan = load(plik, {"spory": {}, "rozjemca": {}})
    swiezy = lambda i, r: r.get(i) and (r[i]["teza"], r[i]["bylo"]) == (s.P[i]["thesis"], s.P[i]["outcome"])

    def zapisz(gdzie):
        def f(r):
            stan[gdzie].update({i: {**x, "teza": s.P[i]["thesis"], "bylo": s.P[i]["outcome"]} for i, x in r.items()})
            save(plik, stan)
            print(f"  {gdzie}: {len(stan[gdzie])}", flush=True)
        return f

    def zly_spor(x):
        return teksty_zle(x) + ([] if x.get("decyzja") in ("utrzymana", "zmiana") else ["decyzja: utrzymana albo zmiana"]) \
            + (["przy zmianie podaj nowa_ocena z listy"] if x.get("decyzja") == "zmiana" and x.get("nowa_ocena") not in OCENY else [])

    def zly_rozjemca(x):
        return teksty_zle(x) + ([] if x.get("ocena") in OCENY else ["ocena spoza listy"]) + [f"brak {f}" for f in ("uzasadnienie", "powod") if not x.get(f)]
    paczki(s.w, [i for i in ids if not swiezy(i, stan["spory"])], PACZKA_SPOR, lambda i: s.opis(s.P[i]), z_pliku("spor", DZIS=DZIS), zly_spor, zapisz("spory"), siec=True, pliki=zasady)
    podwazone = [i for i in ids if swiezy(i, stan["spory"]) and (stan["spory"][i]["decyzja"] == "zmiana" or stan["spory"][i].get("blad_uzasadnienia"))]
    print(f"  do rozjemcy: {len(podwazone)}", flush=True)

    def zarzut(i):
        x = stan["spory"][i]
        return (f"\nZARZUT: {x['atak']}\nPROPONOWANA OCENA: {x.get('nowa_ocena') if x['decyzja'] == 'zmiana' else 'bez zmiany'}\nBŁĄD W UZASADNIENIU: {x.get('blad_uzasadnienia') or 'nie wskazano'}"
                + "".join(f"\n  · {f.get('fakt') or f.get('title')} <{f['url']}>" for f in adresy(x)))
    paczki(s.w, [i for i in podwazone if not swiezy(i, stan["rozjemca"])], PACZKA_ROZJEMCA, lambda i: s.opis(s.P[i]), z_pliku("spor-rozjemca", DZIS=DZIS), zly_rozjemca, zapisz("rozjemca"), siec=True, pliki=zasady, extra=zarzut)
    kor, nowe, zmian = load(PRED / "korekty.json", {}), collections.defaultdict(dict), 0
    for i in ids:
        x, p = stan["spory"].get(i), s.P[i]
        if not swiezy(i, stan["spory"]) or (i in podwazone and not swiezy(i, stan["rozjemca"])):
            continue
        ocena = p["outcome"]
        if i in podwazone:
            x = stan["rozjemca"][i]
            ocena, nota = x["ocena"], x["uzasadnienie"].strip()
            if ocena != p["outcome"] or nota != (p.get("outcomeNote") or "").strip():
                e = {**(kor.get(i) or {}), "date": DZIS, "zrodlo": "kontrola", "outcomeNote": nota,
                     "reason": "Zarzut wobec poprzedniej oceny okazał się trafny. " + x["powod"].strip() if ocena != p["outcome"] else "Poprawione uzasadnienie. Ocena się nie zmieniła."}
                if ocena != p["outcome"]:
                    e.update(outcome=ocena, outcomeDate=x.get("data_rozstrzygniecia") if ocena in ("sprawdzona", "chybiona") else None)
                    e.pop("przyczyny", None)
                    zmian += 1
                if adresy(x):
                    e["evidence"] = [{"title": y.get("title") or y["url"], "url": y["url"]} for y in adresy(x)]
                kor[i] = e
        plik_sporu = f"ksiazka-{p['bookIds'][0]}" if p.get("bookIds") else p["person"]
        nowe[plik_sporu][i] = {"teza": p["thesis"], "ocena": ocena, **({"przedtem": p["outcome"]} if ocena != p["outcome"] else {}), **{f: x[f].strip() for f in ("obrona", "atak", "odpowiedz")},
                               "data": DZIS, "zrodla": [{"title": y.get("title") or y["url"], "url": y["url"]} for y in adresy(x)]}
    for f, x in nowe.items():
        save(PRED / "spory" / f"{f}.json", dict(sorted({**load(PRED / "spory" / f"{f}.json", {}), **x}.items())))
    save(PRED / "korekty.json", kor)
    print(f"  zapisanych sporów: {sum(map(len, nowe.values()))}, zmienionych ocen: {zmian}")
    return bool(nowe)


# ---------- 4. wnioski ----------
def krok_wnioski(s):
    """Dwie osoby szukają wzorców osobno na tych samych danych; zostają wnioski, które druga osoba uzna za prawdziwe po sprawdzeniu każdego przykładu."""
    oc = [p for p in sorted(s.P.values(), key=lambda p: (p["firstDate"], p["id"])) if p["outcome"] != "nierozstrzygalna"]
    if sum(p["outcome"] in TRAFIENIA + PUDLA for p in oc) < MIN_DO_WNIOSKOW:
        print(f"Za mało rozliczonych prognoz na wnioski (potrzeba {MIN_DO_WNIOSKOW}).")
        return False
    kod = {f"P{i + 1:03d}": p for i, p in enumerate(oc)}
    tresc = "\n".join(" | ".join([k, p["firstDate"], p.get("domain") or "inne", p["outcome"], str(p.get("prior") if p.get("prior") is not None else "?"), s.czysty(p["thesis"]), s.czysty(p.get("outcomeNote"))[:260]]) for k, p in kod.items())
    rozliczone = {k for k, p in kod.items() if p["outcome"] in TRAFIENIA + PUDLA}

    def zle(r):
        w = r.get("wnioski")
        if not isinstance(w, list) or len(w) > MAX_WNIOSKOW:
            return [f"„wnioski” to lista, najwyżej {MAX_WNIOSKOW}"]
        e = []
        for j, x in enumerate(w, 1):
            e += [f"wniosek {j}: brak {f}" for f in ("tytul", "opis") if not x.get(f)]
            zlych = [k for k in (x.get("za") or []) + (x.get("przeciw") or []) if k not in rozliczone]
            e += [f"wniosek {j}: tych kodów nie ma albo nie są rozliczone: {', '.join(zlych[:8])}"] if zlych else []
            e += [f"wniosek {j}: „za” musi mieć co najmniej {MIN_ZA} kody"] if len(set(x.get("za") or [])) < MIN_ZA else []
            e += [f"wniosek {j}: rodzaj spoza listy"] if x.get("rodzaj") not in ("mocna-strona", "powtarzany-blad", "warunek") else []
        return e
    r, bledy = s.w.zadanie(z_pliku("wnioski", DZIS=DZIS), {"prognozy.txt": tresc}, "wynik.json", zle)
    if bledy or not r:
        sys.exit("Nie udało się wyciągnąć wniosków:\n- " + "\n- ".join((bledy or ["brak wyniku"])[:8]))
    propozycje = {f"W{j}": x for j, x in enumerate(r["wnioski"], 1)}
    opis = "\n\n".join(f"### {j}\n{x['tytul']}\n{x['opis']}\nRODZAJ: {x['rodzaj']}\nZA: {', '.join(x['za'])}\nPRZECIW: {', '.join(x.get('przeciw') or []) or 'nic nie wskazano'}" for j, x in propozycje.items())
    spr, _ = s.w.zadanie(z_pliku("wnioski-kontrola", DZIS=DZIS), {"prognozy.txt": tresc, "wnioski.txt": opis}, "wynik.json",
                         lambda r: [f"{j}: podaj zostaje (true/false), powod, za i przeciw z kodów rozliczonych prognoz" for j in propozycje
                                    if not isinstance(r.get(j), dict) or not isinstance(r[j].get("zostaje"), bool) or not r[j].get("powod") or [k for k in (r[j].get("za") or []) + (r[j].get("przeciw") or []) if k not in rozliczone]]) if propozycje else ({}, [])
    ident = lambda ks: [kod[k]["id"] for k in dict.fromkeys(ks)]
    out = []
    for j, x in propozycje.items():
        v = (spr or {}).get(j) or {}
        za, przeciw = v.get("za") or [], v.get("przeciw") or []
        if v.get("zostaje") and len(set(za)) >= MIN_ZA and len(set(przeciw)) <= PRZECIW_NA_ZA[x['rodzaj']] * len(set(za)):
            out.append({"tytul": (v.get("tytul") or x["tytul"]).strip().rstrip("."), "opis": (v.get("opis") or x["opis"]).strip(), "rodzaj": x["rodzaj"], "za": ident(za), "przeciw": ident(k for k in przeciw if k not in za)})
        else:
            print(f"  odrzucony wniosek: {x['tytul']} – {v.get('powod', 'nie przeszedł kontroli')}")
    save(AN / "wnioski" / f"{s.w.id}.json", {"person": s.w.id, "data": DZIS, "oceny": {i: s.P[i]["outcome"] for x in out for i in x["za"] + x["przeciw"]}, "wnioski": out})
    print(f"  wniosków: {len(out)}")
    for x in out:
        print(f"  – {x['tytul']} (za {len(x['za'])}, przeciw {len(x['przeciw'])})")
    return True


# ---------- raport ----------
def raport(s):
    P, st = s.P, s.st
    okresy, mat = collections.Counter(), {st[x]["sourceId"] for p in P.values() for x in p["statementIds"]}
    for m in mat:
        r = int((s.zr[m]["date"] or "0")[:4])
        okresy["do 2018" if r < 2019 else "2019–2021" if r < 2022 else "2022–2023" if r < 2024 else "od 2024"] += 1
    oc = collections.Counter(p["outcome"] for p in P.values())
    jest = {i for f in (PRED / "spory").glob("*.json") for i, x in load(f).items() if i in P and (x["teza"], x["ocena"]) == (P[i]["thesis"], P[i]["outcome"])}
    bez_faktu = [i for i, p in P.items() if p["outcome"] in TRAFIENIA + PUDLA and not p.get("evidence") and not (p.get("audit") or {}).get("facts")]
    ile = lambda rodzaj, z=P: f"{sum(rejestr.sprawdzona(s.rej, rodzaj, P[i], st) for i in z)} z {len(z)}"
    rozl = [i for i, p in P.items() if p["outcome"] in TRAFIENIA + PUDLA]
    wn = load(AN / "wnioski" / f"{s.w.id}.json", {"wnioski": []})["wnioski"]
    print(f"\n{s.w.nazwa}{f', źródło: {s.a.zrodlo}' if s.a.zrodlo else ''}")
    print(f"  Materiały z ocenionymi prognozami   {len(mat)}  ({', '.join(f'{k}: {okresy[k]}' for k in ('do 2018', '2019–2021', '2022–2023', 'od 2024') if okresy[k])})")
    print(f"  Prognozy                            {len(P)}  ({', '.join(f'{k}: {oc[k]}' for k in OCENY if oc[k])})")
    print(f"  Teza porównana z wypowiedzią        {ile('wiernosc')}")
    print(f"  Rozliczone ocenione drugi raz       {ile('ponowna-ocena', rozl)}")
    print(f"  Opisany spór o ocenę                {len(jest)} z {len(P)}")
    print(f"  Rozliczone bez faktu ze źródłem     {len(bez_faktu)}{'  ← błąd: ' + ', '.join(bez_faktu[:5]) if bez_faktu else ''}")
    print(f"  Szansa podana razem z wynikiem      {sum(p['outcome'] != 'nierozstrzygalna' and not p.get('priorBlind') for p in P.values())}  (powinno być 0)")
    print(f"  Wnioski                             {len(wn)}")


def probka(s):
    """Szybka odpowiedź na pytanie „czy to jest dobrze zrobione”: losowe tezy, dwie osoby sprawdzające wierność i jedna nowa ślepa ocena. Nic nie zmienia na stronie."""
    los = random.Random(f"{s.w.id}-{s.a.probka}")
    rozl = sorted(i for i, p in s.P.items() if p["outcome"] in TRAFIENIA + PUDLA)
    ids = los.sample(rozl, min(s.a.probka, len(rozl)))
    print(f"Losowa próba: {len(ids)} z {len(rozl)} rozliczonych prognoz", flush=True)
    r = sprawdz_wiernosc(s, ids, s.kat / "probka-wiernosc.json")
    q.ocen(silnik(s.w), ids, s.kat / "probka-oceny.json", 5, {i: kontrola.blok(s.P[i], s.st) for i in ids}, kontrola.NIE_DOPISUJ, kontrola=False)
    O = load(s.kat / "probka-oceny.json", {"oceny": {}})["oceny"]
    strona = lambda o: "+" if o in TRAFIENIA else "-" if o in PUDLA else "0"
    niewierne = [i for i, (x, y) in r.items() if "wierna" not in (x["werdykt"], y["werdykt"])]
    inne = [i for i in ids if i in O and O[i]["outcome"] != s.P[i]["outcome"]]
    odwrotne = [i for i in inne if {strona(O[i]["outcome"]), strona(s.P[i]["outcome"])} == {"+", "-"}]
    print(f"\nTeza niezgodna z wypowiedzią (obie osoby):   {len(niewierne)} z {len(r)}")
    print(f"Ta sama ocena za drugim razem:               {sum(i in O for i in ids) - len(inne)} z {sum(i in O for i in ids)}")
    print(f"Ocena przeciwna (trafienie zamiast pudła):   {len(odwrotne)}")
    for i in niewierne:
        print(f"  brzmienie  {i}: {r[i][0]['powod']}")
    for i in inne:
        print(f"  ocena      {i}: na stronie {s.P[i]['outcome']}, teraz {O[i]['outcome']}: {O[i]['outcomeNote']}")
    print("\nNiczego nie zmieniono. Błędy poprawia pełne sprawdzenie (to samo polecenie bez --probka)." if niewierne or inne else "\nW próbie nie ma błędów.")


def main():
    ap = badaj.argumenty(__doc__)
    ap.add_argument("--krok", choices=KROKI, help="tylko ten krok")
    ap.add_argument("--zrodlo", help="tylko prognozy z tego źródła: adres albo fragment nazwy kanału, portalu lub tytułu")
    ap.add_argument("--probka", type=int, help="sprawdź tyle losowych prognoz i niczego nie zmieniaj")
    ap.add_argument("--raport", action="store_true", help="pokaż stan analizy i zakończ")

    def praca(w, a):
        if not badaj.znana(w):
            sys.exit(f"Nie ma jeszcze analizy tej osoby. Zacznij od: python3 scripts/badaj.py \"{w.nazwa}\"")
        if not a.raport:
            n.z().build()

        def stan():
            s = Stan(w, a)
            s.kat = AN / "kontrole" / w.id
            return s
        s = stan()
        if not s.P:
            sys.exit("Nie ma tu ocenionych prognoz.")
        if a.raport:
            return raport(s)
        if a.probka:
            return probka(s)
        for krok in [a.krok] if a.krok else KROKI:
            print(f"\n== {krok} ==", flush=True)
            if globals()[f"krok_{krok}"](s) and krok != "wnioski":
                badaj.szanse_i_dane(w)  # poprawione tezy i nowe rozstrzygnięcia potrzebują szansy oszacowanej bez znajomości wyniku
                s = stan()
        n.z().build()
        raport(stan())
    badaj.uruchom(ap, praca, bez_silnika="--raport")


if __name__ == "__main__":
    main()
