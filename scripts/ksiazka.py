#!/usr/bin/env python3
"""Analiza całej książki: prognozy z pełnymi akapitami jako podstawą, przypisane i do autora, i do książki.

  python3 scripts/ksiazka.py trzecia-dekada tekst --epub ~/Documents/ksiazka.epub   # akapity → korpus/ksiazki/ (tylko lokalnie)
  python3 scripts/ksiazka.py trzecia-dekada wypowiedzi   # lektura całości, prognozy z identyfikatorami akapitów
  python3 scripts/ksiazka.py trzecia-dekada weryfikacja  # niezależna kontrola: czy akapity potwierdzają, że autor postawił prognozę
  python3 scripts/ksiazka.py trzecia-dekada grupy        # predykcje, scenariusze, powiązania z wcześniejszymi tezami autora
  python3 scripts/ksiazka.py trzecia-dekada selekcja     # które tezy ostrożne i warunkowe w ogóle da się rozliczyć
  python3 scripts/ksiazka.py trzecia-dekada ocena        # ślepa ocena (bez nazwiska i tytułu, z tezami kontrolnymi innych autorów)
  python3 scripts/ksiazka.py trzecia-dekada druga        # druga, niezależna ślepa opinia o każdym rozstrzygnięciu
  python3 scripts/ksiazka.py trzecia-dekada arbitraz     # rozbieżne opinie rozstrzyga trzeci ślepy oceniający
  python3 scripts/ksiazka.py trzecia-dekada linki        # odrzuca źródła, których nie ma pod podanym adresem
  python3 scripts/ksiazka.py trzecia-dekada scal         # → pliki, z których korzysta zbuduj.py
  python3 scripts/ksiazka.py trzecia-dekada fragmenty    # które zdania strona pokaże pod prognozą zamiast całych akapitów (z kontrolą drugiej osoby)
  python3 scripts/wnioski.py szukaj --runda 1            # potem --runda 2 i sprawdz: czy autor nie podważa tezy we wnioskach książki

Każdy krok pomija to, co już zrobione, więc po limicie subskrypcji wystarczy uruchomić go ponownie.
Metadane książki: lib/analiza/ksiazki/<id>.json. Pełny tekst zostaje na dysku, bo to cudzy utwór;
do repozytorium trafiają tylko akapity będące podstawą ocenianych prognoz, a po kroku „fragmenty” same zdania
potrzebne do ich zrozumienia. Uruchom go, gdy akapity to ponad jedna czwarta książki (scal podaje, ile).
"""
import argparse
import concurrent.futures as cf
import datetime
import html
import json
import random
import re
import sys
import threading
import urllib.parse
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import silnik as ai  # noqa: E402
import zbuduj as b  # noqa: E402
from audyt import czysty, scrub  # noqa: E402

AN, PROMPTY = ROOT / "lib/analiza", ROOT / "scripts/prompty"
DZIS = datetime.date.today().isoformat()
TYPY, PEWN = {"prognoza", "warunkowa", "scenariusz", "ostrzezenie"}, {"wysoka", "srednia", "niska", "brak"}
ROZSTRZYGNIETE = {"sprawdzona", "chybiona", "kierunek-zgodny", "kierunek-niezgodny"}
lock = threading.Lock()


def load(p, default=None):
    return json.loads(Path(p).read_text(encoding="utf-8")) if Path(p).exists() else default


def save(p, x):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def ile_slow(t):
    return len(t.split())


class Ksiazka:
    wstep = ""  # dopisek na początku poleceń; książka go nie potrzebuje

    def __init__(self, kid, a):
        self.id, self.a = kid, a
        self.meta = load(AN / "ksiazki" / f"{kid}.json") or sys.exit(f"Brak metadanych lib/analiza/ksiazki/{kid}.json")
        self.osoba, self.sid = self.meta["person"], f"ksiazka-{kid}"
        self.d = AN / "ksiazki" / kid
        self.korpus = ROOT / "korpus/ksiazki" / f"{kid}.json"

    def akapity(self):
        return load(self.korpus) or sys.exit("Najpierw krok tekst.")

    def zadanie(self, *args, **kw):
        return ai.zadanie(self.a.silnik, *args, model=self.a.model, effort=self.a.effort, **kw)

    def rownolegle(self, f, porcje):
        with cf.ThreadPoolExecutor(self.a.rownolegle) as ex:
            fut = [ex.submit(f, *p) for p in porcje]
            try:
                for x in cf.as_completed(fut):
                    x.result()
            except ai.LimitSubskrypcji:
                for x in fut:
                    x.cancel()
                raise


def prompt(n):
    return (PROMPTY / f"ksiazka-{n}.txt").read_text(encoding="utf-8")


def o_ksiazce(k, t):
    """Wstawia do polecenia to, co różni książki: kiedy powstała i jak czytać jej części."""
    return t.replace("{CZAS}", k.meta.get("czas") or f"Książkę wydano {k.meta['date']}.").replace("{RAMA}", k.meta.get("ramaLektury") or "")


# ---------- tekst ----------
def krok_tekst(k):
    if not k.a.epub:
        sys.exit("Podaj --epub")
    zf = zipfile.ZipFile(Path(k.a.epub).expanduser())
    opf = next(n for n in zf.namelist() if n.endswith(".opf"))
    o = zf.read(opf).decode("utf-8")
    pliki = {}
    for t in re.findall(r"<item\b[^>]*>", o):
        pliki[re.search(r'\bid="([^"]+)"', t)[1]] = re.search(r'\bhref="([^"]+)"', t)[1]
    baza = opf.rsplit("/", 1)[0] + "/" if "/" in opf else ""
    czysc = lambda t: " ".join(html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", " ", t))).replace("\xad", "").split())
    out, wzor, klasy = [], k.meta.get("rozdzialy"), k.meta.get("klasy")
    roz = sek = pod = ""
    for nr_pliku, rid in enumerate(re.findall(r'<itemref\b[^>]*idref="([^"]+)"', o), 1):
        m = re.search(wzor, pliki[rid]) if wzor else None
        if wzor and not m:
            continue
        nr, n = (m[1] if wzor and not klasy else f"{nr_pliku:02d}"), 0
        if not klasy:
            roz = sek = pod = ""
        t = zf.read(baza + urllib.parse.unquote(pliki[rid])).decode("utf-8").split("<body", 1)[-1]
        t = re.sub(r'<div\b[^>]*class="_idFootnote".*?</div>', "", t, flags=re.S)  # przypisy pod tekstem
        t = re.sub(r'<a\b[^>]*(?:_idEndnoteLink|_id[Ff]ootnote[Ll]ink|_idfootnotelink)[^>]*>.*?</a>', "", t, flags=re.S)  # odsyłacze do przypisów
        t = re.sub(r"<sup\b[^>]*>(?:(?!</sup>).)*<a\b.*?</sup>", "", t, flags=re.S)
        for tag, atr, tresc in re.findall(r"<(h[1-6]|p|li)\b([^>]*)>(.*?)</\1>", t, flags=re.S):
            x = czysc(tresc)
            if not x:
                continue
            if klasy:  # nagłówki są zwykłymi akapitami, rozróżnia je klasa stylu
                kl = (re.search(r'class="([^"]*)"', atr) or ["", ""])[1]
                rola = next((r for r, w in klasy.items() if re.search(w, kl)), "")
                if rola == "rozdzial" or (rola == "sekcja" and not roz):  # wstęp bywa złożony stylem podrozdziału
                    roz, sek, pod = x, "", ""
                elif rola == "sekcja":
                    sek, pod = x, ""
                elif rola == "podsekcja" and ile_slow(x) <= 25:
                    pod = x
                elif rola != "pomin" and roz and not re.search(k.meta.get("pominRozdzialy", "(?!)"), roz):
                    n += 1
                    out.append({"id": f"r{nr}-{n:03d}", "rozdzial": roz, "sekcja": sek, "podsekcja": pod, "tekst": x})
            elif tag == "h3" or (not wzor and tag[0] == "h" and not roz):  # bez wzorca rozdziałem jest pierwszy nagłówek pliku
                roz = x
            elif tag == "h4":
                sek, pod = x, ""
            elif tag[0] == "h":
                pod = x
            else:
                n += 1
                out.append({"id": f"r{nr}-{n:03d}", "rozdzial": roz, "sekcja": sek, "podsekcja": pod, "tekst": x})
    save(k.korpus, out)
    print(f"{len(out)} akapitów, {sum(ile_slow(p['tekst']) for p in out)} słów")


# ---------- wypowiedzi ----------
def data_tekstu(k, p):
    """Zbiór artykułów ma osobną datę dla każdego tekstu, zwykła książka jedną dla całości."""
    return (k.meta.get("datyRozdzialow") or {}).get(p["rozdzial"], k.meta["date"])


def bloki(ak, limit):
    """Kolejne podrozdziały sklejone do ~limit słów; długi podrozdział dzielimy na granicy akapitu."""
    cur, n, poprz = [], 0, None
    for p in ak:
        klucz = (p["rozdzial"], p["sekcja"])
        w = ile_slow(p["tekst"])
        if cur and (cur[0]["rozdzial"] != p["rozdzial"] or n + w > limit or (klucz != poprz and n > 0.6 * limit)):
            yield cur
            cur, n = [], 0
        cur.append(p)
        n += w
        poprz = klucz
    if cur:
        yield cur


def krok_wypowiedzi(k):
    ak = k.akapity()
    poz = {p["id"]: i for i, p in enumerate(ak)}
    instr = (ROOT / "docs/instrukcja-ekstrakcji.md").read_text(encoding="utf-8")

    def bledy(s, blok):
        e = [f"brak pola {x}" for x in ("quote", "claim", "topic") if not s.get(x)]
        if s.get("type") not in TYPY:
            e.append("zły type")
        if s.get("certainty") not in PEWN:
            e.append("zła certainty")
        c = s.get("clarity") or {}
        e += [f"clarity.{x} musi być [true/false, uzasadnienie]" for x in b.CRITERIA
              if not (isinstance(c.get(x), list) and len(c[x]) == 2 and isinstance(c[x][0], bool))]
        ps = s.get("paragraphs") or []
        if not 1 <= len(ps) <= 3 or any(p not in blok for p in ps):
            e.append("paragraphs: 1–3 identyfikatory z fragmentu")
        elif s.get("quote") and not any(s["quote"] in ak[poz[p]]["tekst"] for p in ps):
            e.append("quote nie jest dosłownym fragmentem wskazanych akapitów")
        return e

    def jedna(nr, blok):
        wy = k.d / "lektura" / f"{nr:02d}.json"
        if wy.exists():
            return
        od = poz[blok[0]["id"]]
        przed = [p for p in ak[max(0, od - 2):od] if p["rozdzial"] == blok[0]["rozdzial"]]
        linie, glowa = [], None
        for p in przed + blok:
            g = " / ".join(x for x in (p["rozdzial"], p["sekcja"], p["podsekcja"]) if x) + (f" | tekst z {data_tekstu(k, p)}" if k.meta.get("datyRozdzialow") else "")
            if g != glowa:
                linie.append("## " + g)
                glowa = g
            linie.append(f"[{p['id']}]{' (tylko kontekst)' if p in przed else ''} {p['tekst']}")
        ids, dozw = {p["id"] for p in blok}, {p["id"] for p in przed + blok}

        def sprawdz(r):
            a = r.get("akapity") or {}
            e = [f"akapity: brak {i}" for i in ids if i not in a]
            for i, s in enumerate(r.get("statements") or []):
                e += [f"#{i} („{str(s.get('claim'))[:50]}”): {x}" for x in bledy(s, dozw)]
            return e
        r, zle = k.zadanie(o_ksiazce(k, prompt("wypowiedzi")), {"fragment.txt": "\n\n".join(linie), "instrukcja.md": instr}, "wynik.json", sprawdz)
        if not isinstance((r or {}).get("statements"), list):
            print(f"  blok {nr}: brak wyniku {zle[:2]}", flush=True)
            return
        dobre = [s for s in r["statements"] if not bledy(s, dozw)]
        save(wy, {"od": blok[0]["id"], "do": blok[-1]["id"], "akapity": r.get("akapity"), "statements": dobre})
        print(f"  blok {nr} ({blok[0]['id']}–{blok[-1]['id']}): {len(dobre)} prognoz, odrzucono {len(r['statements']) - len(dobre)}", flush=True)
    bl = list(enumerate(bloki(ak, k.a.slow), 1))
    print(f"Lektura: {len(ak)} akapitów w {len(bl)} blokach")
    k.rownolegle(jedna, bl)


def surowe(k):
    out = {}
    for f in sorted((k.d / "lektura").glob("*.json")):
        for i, s in enumerate(load(f)["statements"]):
            out[f"K{f.stem}-{i:03d}"] = s
    return out


# ---------- weryfikacja ----------
def krok_weryfikacja(k):
    ak = k.akapity()
    poz, st = {p["id"]: i for i, p in enumerate(ak)}, surowe(k)
    plik = k.d / "weryfikacja.json"
    stan = load(plik, {})
    do = [i for i in st if i not in stan]

    def jedna(ids):
        bl = []
        for i in ids:
            s = st[i]
            od, do_ = poz[s["paragraphs"][0]], poz[s["paragraphs"][-1]]
            ot = [p for p in (ak[od - 1] if od else None, ak[do_ + 1] if do_ + 1 < len(ak) else None) if p and p["rozdzial"] == ak[od]["rozdzial"]]
            bl.append(f"### {i}\nROZDZIAŁ: {ak[od]['rozdzial']} / {ak[od]['sekcja']}\nTEZA: {s['claim']}\nTERMIN: {s.get('horizon')} | PEWNOŚĆ: {s['certainty']} | TYP: {s['type']}\nPODSTAWA:\n"
                      + "\n".join(f"[{p}] {ak[poz[p]]['tekst']}" for p in s["paragraphs"]) + "\nOTOCZENIE:\n" + "\n".join(f"[{p['id']}] {p['tekst']}" for p in ot) + "\n")

        def bledy(r):
            e = []
            if r.get("werdykt") not in ("tak", "popraw", "nie", "powtorzenie"):
                e.append("zły werdykt")
            if r.get("werdykt") == "powtorzenie" and r.get("zachowaj") not in ids:
                e.append("zachowaj: id innego rekordu z tego pliku")
            if r.get("werdykt") in ("tak", "popraw"):
                if not 1 <= len(r.get("paragraphs") or []) <= 3 or any(p not in poz for p in r["paragraphs"]):
                    e.append("paragraphs: 1–3 istniejące identyfikatory")
                if not r.get("claim") or r.get("type") not in TYPY or r.get("certainty") not in PEWN:
                    e.append("brak claim albo zły type/certainty")
            return e

        def sprawdz(r):
            return ([f"brak {i}" for i in ids if i not in r] + [f"{i}: {x}" for i in ids if isinstance(r.get(i), dict) for x in bledy(r[i])]
                    + [f"{i}: zachowany rekord {r[i]['zachowaj']} sam jest odrzucony" for i in ids if (r.get(i) or {}).get("werdykt") == "powtorzenie"
                       and (r.get(r[i].get("zachowaj")) or {}).get("werdykt") not in ("tak", "popraw")])
        r, _ = k.zadanie(o_ksiazce(k, prompt("weryfikacja")), {"rekordy.txt": "\n".join(bl)}, "wynik.json", sprawdz)
        with lock:
            stan.update({i: r[i] for i in ids if isinstance((r or {}).get(i), dict) and not bledy(r[i])})
            save(plik, dict(sorted(stan.items())))
        print(f"  zweryfikowano {len(stan)}/{len(st)}", flush=True)
    print(f"Weryfikacja: {len(do)} prognoz")
    k.rownolegle(jedna, [(do[i:i + 25],) for i in range(0, len(do), 25)])


def wypowiedzi(k):
    """Prognozy po weryfikacji, w kolejności książki; pomija odrzucone."""
    if hasattr(k, "wypowiedzi"):  # cykl nagrań (cykl.py) ma własne wypowiedzi, a resztę potoku wspólną
        return k.wypowiedzi()
    ak = k.akapity()
    poz, wer = {p["id"]: i for i, p in enumerate(ak)}, load(k.d / "weryfikacja.json", {})
    out = []
    for i, s in surowe(k).items():
        w = wer.get(i)
        if not w or w["werdykt"] not in ("tak", "popraw"):
            continue
        s = {**s, **{x: w.get(x) for x in ("paragraphs", "claim", "horizon", "certainty", "type")}, "rid": i}
        s["paragraphs"] = sorted(set(s["paragraphs"]), key=poz.get)
        if not any(s["quote"] in ak[poz[p]]["tekst"] for p in s["paragraphs"]):
            s["quote"] = ak[poz[s["paragraphs"][0]]]["tekst"]  # po zmianie podstawy wyróżniamy cały akapit
        s["rozdzial"], s["sekcja"] = ak[poz[s["paragraphs"][0]]]["rozdzial"], ak[poz[s["paragraphs"][0]]]["sekcja"]
        if k.meta.get("datyRozdzialow"):
            s["date"] = data_tekstu(k, ak[poz[s["paragraphs"][0]]])
        out.append(s)
    out.sort(key=lambda s: (poz[s["paragraphs"][0]], s["rid"]))
    return {s["rid"]: s for s in out}


def przedruki(k):
    """Prognozy z akapitów, które autor ogłosił też osobno i które są już na stronie: {id w książce: id istniejącej predykcji}.
    Nie oceniamy ich drugi raz, tylko dopisujemy książkę do istniejącej predykcji."""
    if not hasattr(k, "korpus"):
        return {}
    osiem = lambda t: {tuple(w[i:i + 8]) for w in [re.findall(r"\w+", t.lower())] for i in range(len(w) - 7)}
    dane, st, ak = load(ROOT / "lib/dane/predyktor.json"), wypowiedzi(k), {p["id"]: p for p in k.akapity()}
    znane = {p["id"]: set().union(*(osiem(f"{(w.get('context') or {}).get('paragraph') or ''}\n{w['quote']}") for w in map(dane["statements"].get, p["statementIds"])))
             for p in dane["predictions"] if p["person"] == k.osoba and k.id not in (p.get("bookIds") or [])}
    out = {}
    for g in load(k.d / "grupy.json")["predykcje"]:
        cel = osiem(" \n ".join(st[s]["quote"] for s in g["statementIds"] if s in st))
        if g.get("taSama") in znane and cel and len(cel & znane[g["taSama"]]) >= len(cel) / 2:
            out[g["id"]] = g["taSama"]
    return out


# ---------- grupowanie ----------
def krok_grupy(k):
    """Najpierw powiązania na całej liście (łączenia, scenariusze, powtórzenia wcześniejszych tez), potem tytuły w porcjach."""
    if (k.d / "grupy.json").exists():
        return
    st = wypowiedzi(k)
    dane = load(ROOT / "lib/dane/predyktor.json")
    wcz = {p["id"]: p for p in dane["predictions"] if p["person"] == k.osoba and not p.get("bookIds")}
    pole = lambda *x: " | ".join(str(y or "") for y in x)
    plik = k.d / "powiazania.json"
    if not plik.exists():
        def sprawdz(r):
            e = [f"brak pola {x}" for x in ("laczenia", "scenariusze", "taSama") if x not in r]
            for n in ("laczenia", "scenariusze"):
                uz = [i for g in r.get(n) or [] for i in g.get("ids") or []]
                e += [f"{n}: nieznane id {i}" for i in uz if i not in st] + [f"{n}: {i} w kilku grupach" for i in set(uz) if uz.count(i) > 1]
            return e + [f"taSama: {i} → {x} nie istnieje" for i, x in (r.get("taSama") or {}).items() if i not in st or x not in wcz]
        print(f"Wiążę {len(st)} wypowiedzi…", flush=True)
        r, zle = k.zadanie(k.wstep + prompt("grupy"), {
            "wypowiedzi.txt": "\n".join(pole(i, s["rozdzial"] + " / " + s["sekcja"], s["topic"], s["type"], s["certainty"], s["claim"], s.get("horizon")) for i, s in st.items()),
            "dotychczasowe.txt": "\n".join(pole(i, p["firstDate"], p.get("thesis") or p["title"]) for i, p in wcz.items())}, "wynik.json", sprawdz, proby=4)
        if zle or not r:
            sys.exit("Powiązania nie przeszły kontroli:\n- " + "\n- ".join((zle or ["brak wyniku"])[:15]))
        save(plik, r)
    pow_ = load(plik)
    grupa = {i: n for n, g in enumerate(pow_["laczenia"]) for i in g["ids"]}
    gr, bylo = [], {}
    for i in st:  # kolejność książki
        if i in grupa:
            if grupa[i] not in bylo:
                bylo[grupa[i]] = []
                gr.append(bylo[grupa[i]])
            bylo[grupa[i]].append(i)
        else:
            gr.append([i])
    tyt, tp = load(k.d / "tytuly.json", {}), k.d / "tytuly.json"
    klucz = "+".join
    do = [g for g in gr if klucz(g) not in tyt]

    def jedna(cz):
        ids = {str(n + 1): g for n, g in enumerate(cz)}

        def sprawdz(r):
            e = [f"brak {n}" for n in ids if not isinstance(r.get(n), dict)]
            for n in ids:
                x = r.get(n) or {}
                e += [f"{n}: brak {f}" for f in ("id", "title", "claim") if not x.get(f)]
                e += [f"{n}: stances ma nieznane id {y}" for y in x.get("stances") or {} if y not in ids[n]]
            return e
        r, zle = k.zadanie(k.wstep + prompt("tytuly"), {"predykcje.txt": "\n\n".join(f"### {n}\n" + "\n".join(
            pole(i, st[i]["rozdzial"], st[i]["type"], st[i]["certainty"], st[i]["claim"], st[i].get("horizon")) for i in g) for n, g in ids.items())}, "wynik.json", sprawdz)
        if not zle and r:
            with lock:
                tyt.update({klucz(g): r[n] for n, g in ids.items()})
                save(tp, tyt)
        print(f"  tytuły {len(tyt)}/{len(gr)}", flush=True)
    print(f"Tytuły: {len(do)} predykcji", flush=True)
    k.rownolegle(jedna, [(do[i:i + 40],) for i in range(0, len(do), 40)])
    if any(klucz(g) not in tyt for g in gr):
        sys.exit("Nie wszystkie predykcje mają tytuły – uruchom krok ponownie.")
    preds, gdzie, zajete = [], {}, set()
    for g in gr:
        t, n = tyt[klucz(g)], 2
        pid = baza = re.sub(r"[^a-z0-9]+", "-", t["id"].lower()).strip("-")[:80]
        while pid in zajete:
            pid, n = f"{baza}-{n}", n + 1
        zajete.add(pid)
        gdzie.update({i: pid for i in g})
        preds.append({**t, "id": pid, "statementIds": g, "taSama": next((pow_["taSama"][i] for i in g if i in pow_["taSama"]), None)})
    sc = [{"id": s["id"], "opis": s["opis"], "predykcje": list(dict.fromkeys(gdzie[i] for i in s["ids"]))} for s in pow_["scenariusze"]]
    save(k.d / "grupy.json", {"predykcje": preds, "scenariusze": [s for s in sc if len(s["predykcje"]) > 1]})
    print(f"  {len(preds)} predykcji, {len(sc)} scenariuszy, {sum(bool(p['taSama']) for p in preds)} powtórzeń wcześniejszych tez")


# ---------- ślepa ocena ----------
def bledy_oceny(r):
    oc, e = r.get("outcome"), []
    if oc not in b.OUTCOMES:
        return ["outcome spoza listy"]
    if not r.get("thesis") or not r.get("outcomeNote"):
        e.append("brak thesis albo outcomeNote")
    if oc in ROZSTRZYGNIETE and not any(str(f.get("url", "")).startswith("http") and f.get("fakt") for f in r.get("fakty") or []):
        e.append(f"{oc} wymaga faktu ze źródłem")
    if oc != "nierozstrzygalna" and not (isinstance(r.get("prior"), (int, float)) and 0.01 <= r["prior"] <= 0.99):
        e.append("prior musi być liczbą 0.01–0.99")
    if r.get("domain") not in b.DOMAINS:
        e.append("domain spoza listy")
    return e


def wzorzec(extra=""):
    w = (AN / "slepa/prompt.txt").read_text(encoding="utf-8")
    w = re.sub(r"NARZĘDZIA: WebSearch jest odroczony[^\n]*? potem używaj WebSearch\.", "NARZĘDZIA: masz wyszukiwarkę; używaj jej intensywnie i otwieraj źródła.", w)
    w = re.sub(r"WYJŚCIE: zapisz \{WYJSCIE\}.*", "", w, flags=re.S)
    return (w + prompt("ocena") + extra).replace("{PORCJA}", "porcja.txt").replace("{WYJSCIE}", "wynik.json").replace("{DZIS}", DZIS)


def predykcje(k):
    st, ak = wypowiedzi(k), {p["id"]: p for p in k.akapity()}
    maska = re.compile("|".join(k.meta["maskuj"]), re.I)
    zatrzyj = lambda t: maska.sub("[autor]", czysty(t))
    out, stare = {}, przedruki(k)
    for g in load(k.d / "grupy.json")["predykcje"]:
        if g["id"] in k.meta.get("pomin", []) or g["id"] in stare:
            continue
        ws = [st[s] for s in g["statementIds"] if s in st]
        linie = [f"PYTANIE: {zatrzyj(g['title'])}", f"HORYZONT: {zatrzyj(g.get('horizon')) or 'brak'}"]
        if any(re.search(k.meta["ramaRozdzialy"], w["rozdzial"]) for w in ws):
            linie.append("RAMA: autor opisuje tu jedną konkretną wizję przyszłości, na lata 2021–2030, więc czas przyszły w trybie oznajmującym to przewidywanie, a gdy nie podał innego terminu, teza ma czas do końca 2030 r.; „może”, „niewykluczone” zachowują słabszą siłę")
        for w in ws:
            linie.append(f"- {w.get('date') or k.meta['date']} | pewność: {w['certainty']} | typ: {w['type']} | TEZA: {zatrzyj(w['claim'])}\n  AKAPITY:\n" + "\n".join("  " + zatrzyj(ak[p]["tekst"]) for p in w["paragraphs"]))
        out[g["id"]] = "\n".join(linie)
    return out


def kontrolne(k):
    """Tezy innych analityków z podobnego okresu: mieszają autorów i sprawdzają oceniającego."""
    dane = load(ROOT / "lib/dane/predyktor.json")
    out = {}
    for p in dane["predictions"]:
        if p["person"] != k.osoba and p["outcome"] in ROZSTRZYGNIETE and "2019" <= (p.get("firstDate") or "") < "2023" and p.get("evidence"):
            linie = [f"PYTANIE: {czysty(p.get('question') or p['title'])}", f"HORYZONT: {czysty(p.get('horizon') or 'brak')}"]
            for s in p["statementIds"][:3]:
                w = dane["statements"][s]
                c = w.get("context") or {}
                linie.append(f"- {w['date']} | pewność: {w.get('certainty') or 'brak'} | typ: {w['type']} | TEZA: {czysty(w['claim'])}\n  AKAPITY:\n  {czysty((c.get('before') or '')[-500:])} {czysty(c.get('paragraph') or w['quote'])} {czysty((c.get('after') or '')[:500])}")
            out[p["id"]] = ("\n".join(linie), p["outcome"])
    return out


def ocen(k, ids, plik, rozmiar, blok, extra="", kontrola=True):
    stan = load(plik, {"kontrola": [], "oceny": {}})
    do = [i for i in ids if i not in stan["oceny"]]
    rnd = random.Random(len(do))
    rnd.shuffle(do)
    kon = kontrolne(k) if kontrola else {}

    def jedna(cz):
        rnd2 = random.Random("".join(cz))
        poz = [("nowa", i, blok[i]) for i in cz] + [("kontrolna", i, kon[i][0]) for i in rnd2.sample(sorted(kon), min(k.a.kontrolne, len(kon)) if rnd2.random() < rozmiar / 15 else 0)]
        rnd2.shuffle(poz)
        mapa = {f"P{j + 1:02d}": x for j, x in enumerate(poz)}

        def sprawdz(r):
            return [f"brak {n}" for n in mapa if n not in r] + [f"{n}: {x}" for n in mapa if isinstance(r.get(n), dict) for x in bledy_oceny(r[n])]
        tresc = "\n\n".join(f"### {n}\n{t}" for n, (_, _, t) in mapa.items())
        r, _ = k.zadanie(wzorzec(extra), {"porcja.txt": tresc}, "wynik.json", sprawdz, siec=True, timeout=7200)
        with lock:
            for n, (rodz, i, _) in mapa.items():
                o = (r or {}).get(n)
                if not isinstance(o, dict) or bledy_oceny(o):
                    continue
                if rodz == "kontrolna":
                    stan["kontrola"].append({"id": i, "wzorzec": kon[i][1], "ocena": o["outcome"], **({} if k.a.silnik == "codex" else {"oceniajacy": "claude"})})
                else:
                    stan["oceny"][i] = o if k.a.silnik == "codex" else {**o, "oceniajacy": "claude"}
            save(plik, stan)
        print(f"  oceniono {sum(i in stan['oceny'] for i in ids)}/{len(ids)}", flush=True)
    print(f"{plik.stem}: {len(do)} predykcji do oceny")
    k.rownolegle(jedna, [(do[i:i + rozmiar],) for i in range(0, len(do), rozmiar)][:k.a.porcji or None])


def mocne(k):
    """Predykcje, w których autor choć raz zapowiada coś bezwarunkowo i nie tylko jako możliwość."""
    st = wypowiedzi(k)
    return {g["id"] for g in load(k.d / "grupy.json")["predykcje"]
            if any(st[s]["type"] == "prognoza" and st[s]["certainty"] in ("wysoka", "srednia") for s in g["statementIds"] if s in st)}


def krok_selekcja(k):
    """Tezy ostrożne i warunkowe: oddziela te, których nie da się rozliczyć (sama możliwość, niespełniony warunek), od tych do pełnej oceny."""
    st, ak, sil = wypowiedzi(k), {p["id"]: p for p in k.akapity()}, mocne(k)
    maska = re.compile("|".join(k.meta["maskuj"]), re.I)
    zatrzyj = lambda t: maska.sub("[autor]", czysty(t))
    plik = k.d / "selekcja.json"
    stan, stare = load(plik, {}), przedruki(k)
    do = [g for g in load(k.d / "grupy.json")["predykcje"] if g["id"] not in sil and g["id"] not in stan and g["id"] not in stare]

    def jedna(cz):
        mapa = {f"P{n + 1:02d}": g for n, g in enumerate(cz)}
        uz = list(dict.fromkeys(p for g in cz for s in g["statementIds"] for p in st[s]["paragraphs"]))
        rama = lambda p: " RAMA" if re.search(k.meta["ramaRozdzialy"], ak[p]["rozdzial"]) else ""
        tresc = "# AKAPITY\n" + "\n\n".join(f"[{p}]{rama(p)} {zatrzyj(ak[p]['tekst'])}" for p in uz) + "\n\n# PROGNOZY\n" + "\n\n".join(
            f"### {n}\nPYTANIE: {zatrzyj(g['title'])}\nTERMIN: {zatrzyj(g.get('horizon')) or 'brak'}\n" + "\n".join(
                f"- {st[s].get('date') or k.meta['date']} | pewność: {st[s]['certainty']} | typ: {st[s]['type']} | TEZA: {zatrzyj(st[s]['claim'])} | akapity: {', '.join(st[s]['paragraphs'])}" for s in g["statementIds"])
            for n, g in mapa.items())

        def zle(x):
            if x.get("decyzja") not in ("mozliwosc", "warunek", "mgliste", "ocen"):
                return ["decyzja spoza listy"]
            if x["decyzja"] == "ocen":
                return []
            e = [f"brak {f}" for f in ("thesis", "outcomeNote") if not x.get(f)] + ([] if x.get("domain") in b.DOMAINS else ["domain spoza listy"])
            return e + (["warunek wymaga faktu ze źródłem"] if x["decyzja"] == "warunek" and not any(str(f.get("url", "")).startswith("http") for f in x.get("fakty") or []) else [])

        def sprawdz(r):
            return [f"brak {n}" for n in mapa if not isinstance(r.get(n), dict)] + [f"{n}: {x}" for n in mapa if isinstance(r.get(n), dict) for x in zle(r[n])]
        r, _ = k.zadanie((k.wstep + prompt("selekcja")).replace("{DZIS}", DZIS), {"porcja.txt": tresc}, "wynik.json", sprawdz, siec=True)
        with lock:
            stan.update({g["id"]: r[n] for n, g in mapa.items() if isinstance((r or {}).get(n), dict) and not zle(r[n])})
            save(plik, stan)
        print(f"  selekcja: {len(stan)}", flush=True)
    print(f"Selekcja: {len(do)} predykcji", flush=True)
    k.rownolegle(jedna, [(do[i:i + 30],) for i in range(0, len(do), 30)][:k.a.porcji or None])


def krok_ocena(k):
    """Najpierw stanowcze zapowiedzi, potem te warunkowe i ostrożne, które po selekcji da się rozliczyć.
    Porcje są małe, bo długa sesja z wyszukiwaniem zużywa limit szybciej niż kilka krótkich."""
    bl, sil, sel = predykcje(k), mocne(k), load(k.d / "selekcja.json", {})
    if k.a.etap in ("", "mocne"):
        ocen(k, [i for i in bl if i in sil], k.d / "ocena.json", 5, bl)
    if k.a.etap in ("", "slabe"):
        ocen(k, [i for i in bl if i not in sil and sel.get(i, {}).get("decyzja") == "ocen"], k.d / "ocena.json", 5, bl)


def krok_druga(k):
    """Najpierw twarde rozstrzygnięcia, bo tylko one wchodzą do głównej miary; --etap mocne ogranicza się do nich, --porcji bierze losową część."""
    bl, o = predykcje(k), load(k.d / "ocena.json")["oceny"]
    for wyniki in [{"sprawdzona", "chybiona"}] + ([] if k.a.etap == "mocne" else [ROZSTRZYGNIETE]):
        ocen(k, [i for i, r in o.items() if r["outcome"] in wyniki and i in bl], k.d / "druga.json", 5, bl, kontrola=False)
    if k.meta.get("drugaTakze"):  # nierozstrzygalne lub otwarte, które oceniający sam wskazał do sprawdzenia
        ocen(k, [i for i in k.meta["drugaTakze"] if i in bl and i in o], k.d / "druga.json", 5, bl, kontrola=False)


def opinia(l, r):
    return f"OPINIA {l}: {r['outcome']} – {scrub(r['outcomeNote'])}" + "".join(f"\n    fakt: {scrub(f.get('fakt'))} <{f.get('url')}>" for f in r.get("fakty") or [])


def krok_arbitraz(k):
    bl, o, d = predykcje(k), load(k.d / "ocena.json")["oceny"], load(k.d / "druga.json")["oceny"]
    sporne = {}
    for i in d:
        if i in bl and d[i]["outcome"] != o[i]["outcome"]:
            op = [o[i], d[i]]
            random.Random(i).shuffle(op)
            sporne[i] = bl[i] + "\n" + "\n".join(opinia(l, r) for l, r in zip("AB", op))
    extra = ("\nDwie niezależne ślepe OPINIE o każdej prognozie są rozbieżne (kolejność losowa). Rozstrzygnij sam na podstawie AKAPITÓW i faktów: sprawdź źródła obu stron, "
             "poszukaj brakujących faktów, wybierz kategorię najlepiej pasującą według powyższych reguł (możesz wybrać inną niż obie). Nie wspominaj o opiniach w outcomeNote.\n")
    ocen(k, list(sporne), k.d / "arbitraz.json", 5, sporne, extra, kontrola=False)


# ---------- linki ----------
def krok_linki(k):
    """Strony, których nie ma (404, brak domeny), nie mogą być dowodem: odpadają przy scalaniu."""
    import sprawdz_linki_zrodel as l
    znane = load(k.d / "linki.json", {})
    urls = {f["url"] for r in [x for n in ("ocena", "druga", "arbitraz") for x in load(k.d / f"{n}.json", {"oceny": {}})["oceny"].values()] + list(load(k.d / "selekcja.json", {}).values())
            for pole in ("fakty", "priorReference") for f in r.get(pole) or [] if str(f.get("url", "")).startswith("http")}
    with cf.ThreadPoolExecutor(24) as ex:
        znane.update(ex.map(l.code, sorted(urls - set(znane))))
    save(k.d / "linki.json", dict(sorted(znane.items())))
    martwe = sorted(u for u in urls if znane[u] in l.DEAD)
    save(k.d / "odrzucone-linki.json", martwe)
    print(f"{len(urls)} adresów, martwych {len(martwe)}")


# ---------- scalenie ----------
def krok_scal(k):
    st, g = wypowiedzi(k), load(k.d / "grupy.json")
    ak = {p["id"]: p for p in k.akapity()}
    o, d, arb = (load(k.d / f"{x}.json", {"oceny": {}})["oceny"] for x in ("ocena", "druga", "arbitraz"))
    o = {**{i: {**r, "outcome": "nierozstrzygalna"} for i, r in load(k.d / "selekcja.json", {}).items() if r["decyzja"] != "ocen"}, **o}
    martwe = set(load(k.d / "odrzucone-linki.json", []))
    nr = {rid: i for i, rid in enumerate(st)}
    sid = lambda rid: f"{k.sid}--{nr[rid]}"
    pid = lambda x: f"{k.meta['prefiks']}-{re.sub(r'[^a-z0-9]+', '-', x.lower()).strip('-')}"[:90]
    preds, oceny, brak, stare = [], {}, [], przedruki(k)
    for p in g["predykcje"]:
        i = p["id"]
        if i in stare:
            continue
        r = o.get(i)
        if not r:
            brak.append(i)
            continue
        if i in d and d[i]["outcome"] != r["outcome"]:
            r = arb.get(i) or r
        fakty = [f for f in r.get("fakty") or [] if str(f.get("url", "")).startswith("http") and f["url"] not in martwe]
        if r["outcome"] in ROZSTRZYGNIETE and not fakty:
            brak.append(i + " (martwe źródła)")
            continue
        preds.append({"id": pid(i), "title": p["title"], "claim": p["claim"], "topic": p.get("topic"), "horizon": p.get("horizon"), "bookIds": [k.id],
                      "sameAs": p.get("taSama"), "statementIds": [sid(s) for s in p["statementIds"]],
                      "statementNotes": {sid(s): v for s, v in (p.get("stances") or {}).items() if s in nr},
                      "outcome": "otwarta", "outcomeNote": "Czeka na ślepą ocenę.", "evidence": [], "outcomeDate": None, "unreviewed": True})
        pr = r.get("przyczyny") or {}
        oceny[pid(i)] = {
            "person": k.osoba, "thesis": r["thesis"].strip(), "outcome": r["outcome"], "outcomeNote": r["outcomeNote"].strip(), "outcomeDate": r.get("outcomeDate"),
            "domain": r["domain"], "evidence": [{"title": f.get("title") or f["fakt"][:120], "url": f["url"]} for f in fakty],
            "prior": None if r["outcome"] == "nierozstrzygalna" else min(max(float(r["prior"]), 0.01), 0.99),
            "priorConfidence": r.get("priorConfidence"), "priorContext": r.get("priorContext") or "",
            "priorReference": [e for e in r.get("priorReference") or [] if str(e.get("url", "")).startswith("http") and e["url"] not in martwe], "searched": True,
            "audyt": {"data": DZIS, "poprzednio": None, "fakty": [{x: f.get(x) for x in ("fakt", "data", "url", "title")} for f in fakty], "kontekst": True,
                      **({"przyczyny": {"ocena": pr["ocena"], "opis": pr["opis"].strip()}} if pr.get("ocena") in ("trafne", "czesciowo", "bledne") and pr.get("opis") else {})}}
    znane, wziete, sc = {p["id"] for p in preds}, set(), []
    for s in g.get("scenariusze") or []:
        ids = [x for x in dict.fromkeys(pid(p) for p in s["predykcje"]) if x in znane and x not in wziete]
        if len(ids) > 1:
            wziete |= set(ids)
            sc.append({"id": s["id"], "opis": s["opis"], "predykcje": ids})
    gotowe = {s for p in g["predykcje"] if pid(p["id"]) in znane for s in p["statementIds"]}  # reszta zostaje pustym miejscem, by numery się nie zmieniły
    save(AN / "wypowiedzi" / k.osoba / f"{k.sid}.json", {
        "sourceId": k.sid, "kind": "book", "person": k.osoba, "speakerShare": 1, "notes": k.meta.get("uwagi", ""), "model": ("codex" if k.a.silnik == "codex" else "claude") + ":" + (k.a.model or ""),
        "statements": [{**{x: s.get(x) for x in ("quote", "claim", "topic", "type", "horizon", "certainty", "certaintyWords", "clarity", "paragraphs")}, "time": None,
                        "chapter": s["rozdzial"], "section": s["sekcja"], **({"date": s["date"]} if s.get("date") else {})} if rid in gotowe else {"czeka": True} for rid, s in st.items()]})
    save(AN / "predykcje/ksiazki" / f"{k.id}.json", {"person": k.osoba, "book": k.id, "predictions": preds, "scenariusze": sc,
                                                          **({"przedruki": sorted(set(stare.values()))} if stare else {})})
    save(AN / "predykcje/slepe" / f"ksiazka-{k.id}.json", {"oceniajacy": "codex" if k.a.silnik == "codex" else "claude", "data": DZIS, "kontrola": load(k.d / "ocena.json")["kontrola"], "oceny": oceny})
    uz = {p for i in gotowe for p in st[i]["paragraphs"]}
    slow = sum(ile_slow(p["tekst"]) for p in ak.values())
    save(AN / "ksiazki" / f"{k.id}.json", {**k.meta, "akapitow": len(ak), "slow": slow, "czeka": len(brak)})
    print(f"{len(preds)} predykcji, {len(gotowe)} wypowiedzi, {len(sc)} scenariuszy; bez oceny: {len(brak)}", *[x for x in brak if "martwe" in x])
    print(f"akapity-podstawy: {len(uz)} z {len(ak)}, {sum(ile_slow(ak[p]['tekst']) for p in uz) / slow:.0%} słów książki")


# ---------- fragmenty na stronę ----------
def krok_fragmenty(k):
    """Wybór zdań, które strona pokazuje pod prognozą zamiast całych akapitów, i kontrola drugiej osoby. Uruchom po „scal”."""
    plik = AN / "fragmenty" / f"{k.id}.json"
    stan, rek = load(plik, {}), {}
    for i, s in enumerate(load(AN / "wypowiedzi" / k.osoba / f"{k.sid}.json")["statements"]):
        c = None if s.get("czeka") else b.book_context(k.id, s["paragraphs"], s["quote"])
        if c:
            t = c["paragraph"]
            rek[f"{k.sid}--{i}"] = {"tekst": t, "teza": s["claim"], "zd": [t[x:y].strip() for x, y in b.zdania(t)], "cytat": b.zdania_cytatu(t, s["quote"])}
    stan = {i: v for i, v in stan.items() if i in rek and v["zdan"] == len(rek[i]["zd"])}

    def zapisz(nowe):
        with lock:
            stan.update(nowe)
            save(plik, {i: stan[i] for i in rek if i in stan})

    def porcje(ids, limit=4500):
        """Prognozy z tego samego akapitu idą razem."""
        ak = {}
        for i in ids:
            ak.setdefault(rek[i]["tekst"], []).append(i)
        cur, n = [], 0
        for t, x in ak.items():
            w = ile_slow(t) + 25 * len(x)
            if cur and n + w > limit:
                yield (cur,)
                cur, n = [], 0
            cur.append(x)
            n += w
        if cur:
            yield (cur,)

    def wybierz(grupy):
        ids, bl = [i for g in grupy for i in g], []
        for g in grupy:
            bl.append("## AKAPIT\n" + "\n".join(f"[{n}] {z}" for n, z in enumerate(rek[g[0]]["zd"], 1)) + "\nPROGNOZY:\n"
                      + "\n".join(f"- {i} | TEZA: {rek[i]['teza']} | CYTAT: {', '.join(map(str, rek[i]['cytat']))}" for i in g))

        def zle(i, v):
            if not isinstance(v, list) or any(not isinstance(n, int) or not 1 <= n <= len(rek[i]["zd"]) for n in v):
                return "lista numerów zdań z tego akapitu"
            return "brakuje zdań z cytatu" if set(rek[i]["cytat"]) - set(v) else None
        r, _ = k.zadanie(prompt("fragmenty"), {"akapity.txt": "\n\n".join(bl)}, "wynik.json",
                         lambda r: [f"brak {i}" for i in ids if i not in r] + [f"{i}: {zle(i, r[i])}" for i in ids if i in r and zle(i, r[i])])
        zapisz({i: {"zdan": len(rek[i]["zd"]), "pokaz": sorted(set(r[i]))} for i in ids if i in (r or {}) and not zle(i, r[i])})
        print(f"  wybrano {len(stan)}/{len(rek)}", flush=True)

    def sprawdz_wybor(grupy):
        ids, bl = [i for g in grupy for i in g], []
        for i in ids:
            uk = [f"[{n}] {z}" for n, z in enumerate(rek[i]["zd"], 1) if n not in stan[i]["pokaz"]]
            bl.append(f"### {i}\nTEZA: {rek[i]['teza']}\nWIDOCZNE: {b.fragment(rek[i]['tekst'], stan[i]['pokaz'])}\nUKRYTE:\n" + "\n".join(uk))

        def zle(i, v):
            if not isinstance(v, dict) or not isinstance(v.get("przywroc"), list) or any(not isinstance(n, int) or not 1 <= n <= len(rek[i]["zd"]) for n in v["przywroc"]):
                return "przywroc: lista numerów zdań"
            return "brak powodu" if v["przywroc"] and not v.get("powod") else None
        r, _ = k.zadanie(prompt("fragmenty-kontrola"), {"fragmenty.txt": "\n\n".join(bl)}, "wynik.json",
                         lambda r: [f"brak {i}" for i in ids if i not in r] + [f"{i}: {zle(i, r[i])}" for i in ids if i in r and zle(i, r[i])])
        zapisz({i: {**stan[i], "pokaz": sorted({*stan[i]["pokaz"], *r[i]["przywroc"]}), "kontrola": DZIS} for i in ids if i in (r or {}) and not zle(i, r[i])})
        print(f"  sprawdzono {sum('kontrola' in v for v in stan.values())}/{len(rek)}", flush=True)
    k.rownolegle(wybierz, porcje([i for i in rek if i not in stan]))
    for i, v in stan.items():
        if len(v["pokaz"]) == v["zdan"]:
            v["kontrola"] = DZIS  # nic nie ukryto
    k.rownolegle(sprawdz_wybor, porcje([i for i in rek if i in stan and "kontrola" not in stan[i]]))
    zapisz({})
    widac = {}
    for i, v in stan.items():
        widac.setdefault(rek[i]["tekst"], set()).update(v["pokaz"])
    print(f"Fragmenty: {len(stan)}/{len(rek)}, na stronie {sum(ile_slow(rek_zd) for t, ns in widac.items() for n, (x, y) in enumerate(b.zdania(t), 1) if n in ns for rek_zd in [t[x:y]]) / k.meta['slow']:.0%} tekstu książki")


KROKI = {n[5:]: f for n, f in list(globals().items()) if n.startswith("krok_")}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ksiazka")
    ap.add_argument("krok", choices=KROKI)
    ap.add_argument("--epub")
    ap.add_argument("--slow", type=int, default=8000, help="ile słów książki w jednym zleceniu")
    ap.add_argument("--rownolegle", type=int, default=6)
    ap.add_argument("--kontrolne", type=int, default=1, help="tez kontrolnych innych autorów na około 15 ocenianych")
    ap.add_argument("--etap", choices=("", "mocne", "slabe"), default="", help="ocena: tylko stanowcze albo tylko warunkowe i ostrożne tezy")
    ap.add_argument("--porcji", type=int, default=0, help="ile porcji zlecić w tym uruchomieniu (0 = wszystkie)")
    ap.add_argument("--silnik", choices=("codex", "kolejka"), default="codex", help="kolejka: zlecenia czekają w katalogu na innego wykonawcę (silnik.py)")
    ap.add_argument("--model", default="gpt-6.2-astra")
    ap.add_argument("--effort", default="high")
    a = ap.parse_args()
    try:
        KROKI[a.krok](Ksiazka(a.ksiazka, a))
    except ai.LimitSubskrypcji as e:
        print(f"Limit subskrypcji: gotowe wyniki są zapisane, uruchom krok ponownie później.\n({e})")
        raise SystemExit(3)


if __name__ == "__main__":
    main()
