#!/usr/bin/env python3
"""Buduje lib/dane/predyktor.json – jeden zbiór danych dla interfejsu.

Źródła:
  lib/analiza/publikacja.json            – karty z artykułów (pierwsza wersja projektu)
  lib/analiza/historia.json              – wcześniejsze/późniejsze wersje tych samych tez
  lib/analiza/wypowiedzi/<osoba>/*.json  – wypowiedzi wyłowione z pełnej lektury (wideo, artykuły z audytu)
  lib/analiza/predykcje/<osoba>.json     – grupowanie wypowiedzi w predykcje i ocena ich spełnienia
  lib/analiza/osoby/<osoba>.json         – profile analityków dodanych przez scripts/nowy_analityk.py
  lib/analiza/zrodla/<osoba>.jsonl       – metadane ich materiałów (adres, tytuł, data; bez treści)
  lib/analiza/predykcje/slepe/<osoba>.json – ich ślepa ocena
  lib/analiza/predykcje/rangi/*.json     – czy teza była główna (2), uzasadniona (1), czy padła mimochodem (0)
  lib/analiza/wyjasnienia/*.json         – jak autor uzasadnia główne tezy materiału (scripts/wyjasnienia.py)
  korpus/…                               – teksty artykułów i transkrypcje wideo (kontekst cytatów); nie ma ich
                                           w publicznym repozytorium, bo to cudze utwory
  lib/analiza/ksiazki/<id>.json          – metadane książek analizowanych w całości (scripts/ksiazka.py)
  lib/analiza/predykcje/ksiazki/<id>.json – ich predykcje; należą i do autora, i do książki (bookIds)
  lib/analiza/predykcje/powtorzenia.json – „lacz”: ta sama prognoza w dwóch materiałach (liczy się raz); „rozdziel”: tezy mylnie uznane za tę samą
  lib/analiza/zrodla-glowne.json         – kanały, blogi i redakcje: nazwa, rodzaj, adres i warianty nazwy wydawcy; `autor` mają
                                           tylko te, które w całości prowadzi jeden analityk, i tylko one trafiają na listę źródeł
  lib/analiza/spis.json                  – ile materiałów z kanałów i blogów jeszcze nie przeczytano (scripts/spis.py)
  lib/analiza/konteksty/<osoba>.json     – zapisany kontekst cytatów; z niego budujemy, gdy brak tekstu

Uruchom: python3 scripts/zbuduj.py
"""
import glob
import json
import math
import os
import random
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rejestr  # noqa: E402
import spis  # noqa: E402
import standard  # noqa: E402
import szanse as szanse_osobno  # noqa: E402
import wyjasnienia  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "korpus"
AN = ROOT / "lib" / "analiza"
OUT = ROOT / "lib" / "dane" / "predyktor.json"
SNAPSHOT = "2026-12-23"

# scope: jak wybrano materiały i na co uważać, bez liczb (te liczy pokrycie()); outside: czego nie oceniamy
# (types) i skąd brak materiałów z danych lat (periods), według docs/standard-materialow.md.
PEOPLE = [
    {"id": "krzysztof-wojczal", "name": "Krzysztof Wojczal", "key": "wojczal",
     "bio": "Analityk geopolityczny, autor bloga krzysztofwojczal.pl i książek „Trzecia dekada”, „Polska pod rządami Trumpa” oraz „Polska do potęgi”.",
     "outside": {"types": "sprawy krajowe, podatki i debaty wielu osób"}},
    {"id": "jacek-bartosiak", "name": "Jacek Bartosiak", "key": "bartosiak",
     "bio": "Analityk geopolityczny i strategiczny, założyciel Strategy&Future, autor m.in. „Rzeczpospolitej między lądem a morzem” i „Pacyfiku i Eurazji”.",
     "scope": "26 nagrań ze stycznia–listopada 2022 r. dobrano celowo, żeby sprawdzić, co padło tuż przed rosyjską inwazją i po niej. Z pierwszych dwóch miesięcy wojny rozliczono wszystkie sprawdzalne prognozy, więc ten okres waży w wyniku więcej niż inne. Z części pozostałych materiałów rozliczono tylko pojedyncze prognozy.",
     "outside": {"types": "zapowiedzi, relacje z wydarzeń i panele wielu osób"}},
    {"id": "jakub-dymek", "name": "Jakub Dymek", "key": "dymek",
     "bio": "Publicysta i komentator polityczny, autor tekstów o polityce krajowej i międzynarodowej.",
     "scope": "Z części materiałów rozliczono tylko pojedyncze prognozy.",
     "outside": {"types": "bieżąca polityka krajowa, kultura, media, recenzje i programy wielu osób"}},
    {"id": "pawel-jezowski", "name": "Paweł Jeżowski", "key": "jezowski",
     "bio": "Analityk gospodarki i polityki Rosji, twórca kanału KREMLINKA SHOW (cykle „Rosja – Dziki Wschód”, „Codzienny Ekonomiczny Przegląd”).",
     "scope": "15 pierwszych odcinków cyklu „Rosja – Dziki Wschód” wzięto w całości, pozostałe wylosowano. Większość tych tez ocenił Claude, a starsze tezy Krzysztofa Wojczala, Jacka Bartosiaka i Jakuba Dymka głównie ChatGPT. Na 44 tezach ocenionych przez oba modele Claude wypadł nieco łagodniej, dlatego kilka punktów różnicy między analitykami niczego nie przesądza.",
     "outside": {"types": "odcinki żartobliwe, przeglądy na luzie i debaty"}},
]
for _f in sorted((AN / "osoby").glob("*.json")):  # analitycy dodani przez współtwórców
    _p = json.loads(_f.read_text(encoding="utf-8"))
    PEOPLE.append({"id": _p["id"], "name": _p["name"], "key": _p["id"], "bio": _p["bio"], **{k: _p[k] for k in ("scope", "outside") if _p.get(k)}})
NAME_TO_ID = {p["name"]: p["id"] for p in PEOPLE}
CRITERIA = ["podmiot", "rozstrzygalnosc", "termin", "kierunek"]
OUTCOMES = ["sprawdzona", "chybiona", "kierunek-zgodny", "kierunek-niezgodny", "otwarta", "nierozstrzygalna"]
WARN = []


def norm(s):
    s = s.lower().replace(" ", " ")
    s = re.sub(r"[„”\"“'’`«»]", "", s)
    s = re.sub(r"[^\w\s]", " ", s)
    return " ".join(s.split())


def load_json(p, default=None):
    return json.loads(Path(p).read_text(encoding="utf-8")) if Path(p).exists() else default


def words(text):
    return len(re.findall(r"[^\W_]+", text))


def ustal_rodzaj(teza, wynik, wypowiedzi):
    warunkowa = re.compile(r"^(?:jeśli|jeżeli|gdyby|gdy|w razie|dopóki)\b", re.I)
    mozliwosc = re.compile(r"\b(?:może|mogą|mógłby|mogłaby|mogłoby|mogliby|mogłyby|niewykluczone|grozi)\b", re.I)
    if wynik == "nierozstrzygalna":
        typy = [s.get("type") for s in wypowiedzi]
        if (typy and all(t == "warunkowa" for t in typy)) or warunkowa.search(teza or ""):
            return "warunkowa"
        if any(t == "scenariusz" for t in typy) or mozliwosc.search(teza or ""):
            return "mozliwosc"
        return "prognoza"
    return "warunkowa" if wypowiedzi and wypowiedzi[0].get("type") == "warunkowa" else "prognoza"


# ---------- kontekst cytatu: artykuł ----------
_text_cache = {}


def article_text(file):
    if file not in _text_cache:
        _text_cache[file] = (CORPUS / file).read_text(encoding="utf-8")
    return _text_cache[file]


def article_context(file, quote):
    text = article_text(file)
    paras = [" ".join(p.split()) for p in re.split(r"\n\s*\n", text) if p.strip()]
    q = norm(quote)
    for i, p in enumerate(paras):
        if q and q in norm(p):
            return {"before": paras[i - 1] if i else "", "paragraph": p, "after": paras[i + 1] if i + 1 < len(paras) else "", "index": i + 1}
    # cytat przechodzący przez akapity
    joined = norm(" ".join(paras))
    if q in joined:
        # najkrótszy ciąg akapitów z całym cytatem (cytat z punktów slajdu może mieć ich kilka)
        n = next(n for n in range(1, len(paras) + 1) if q in norm(" ".join(paras[:n])))
        i = next(i for i in range(n - 1, -1, -1) if q in norm(" ".join(paras[i:n])))
        return {"before": paras[i - 1] if i else "", "paragraph": " ".join(paras[i:n]), "after": paras[n] if n < len(paras) else "", "index": i + 1}
    return None


# ---------- kontekst cytatu: książka ----------
_book_cache = {}


def book_text(bid):
    if bid not in _book_cache:
        _book_cache[bid] = {p["id"]: (i, p["tekst"]) for i, p in enumerate(load_json(CORPUS / "ksiazki" / f"{bid}.json", []), 1)}
    return _book_cache[bid]


def book_context(bid, ids, quote):
    """Podstawą prognozy z książki są całe akapity, bez otoczenia: tylko tyle, ile trzeba do weryfikacji."""
    ak = book_text(bid)
    if any(i not in ak for i in ids):
        return None
    tekst = "\n\n".join(ak[i][1] for i in ids)
    return {"before": "", "paragraph": tekst, "after": "", "index": ak[ids[0]][0], "exact": True} if norm(quote) in norm(tekst) else None


# Z książki publikujemy tylko tyle, ile trzeba do zrozumienia i sprawdzenia prognoz. Które zdania są potrzebne, wybiera krok
# „fragmenty” w ksiazka.py (lib/analiza/fragmenty/<książka>.json). Bez takiego wyboru pokazujemy pełne akapity, dopóki
# nie przekroczą tej części tekstu książki, a potem cytat z sąsiednimi zdaniami.
LIMIT_CYTATU = 0.25
SKROTY = {"gen", "prof", "dr", "św", "im", "np", "tzw", "tj", "por", "ang", "łac", "ros", "niem", "płk", "ppłk", "mjr", "kpt", "adm", "ks", "red", "hab", "inż", "ok", "nt", "ws", "ww", "m.in", "r", "w", "zob", "wyd"}


def zdania(tekst):
    """Granice kolejnych zdań (początek, koniec); zdanie nie przechodzi przez granicę akapitu."""
    out, pocz = [], 0
    for m in re.finditer(r"\n\n+|[.!?…][”)\]\d]*\s+(?=[„(–]?\s?[A-ZĄĆĘŁŃÓŚŹŻ])", tekst):
        slowo = re.search(r"[\w.]*$", tekst[pocz:m.start()])[0]
        if tekst[m.start()] == "." and (slowo.lower() in SKROTY or len(slowo) == 1 and slowo.isupper()):
            continue
        if tekst[pocz:m.end()].strip():
            out.append((pocz, m.end()))
        pocz = m.end()
    return out + ([(pocz, len(tekst))] if tekst[pocz:].strip() else [])


def zdania_cytatu(tekst, cytat):
    """Numery (od 1) zdań, w których leży cytat."""
    m = re.search(r"\s+".join(map(re.escape, cytat.split())), tekst)
    return [i for i, (a, z) in enumerate(zdania(tekst), 1) if a < m.end() and z > m.start()] if m else []


def fragment(tekst, numery):
    """Wybrane zdania w kolejności z książki; „[…]” znaczy miejsca pominięte."""
    zd, out, poprz = zdania(tekst), "", 0
    for n in sorted(numery):
        if n > poprz + 1:
            nowy_akapit = out and "\n\n" in tekst[zd[poprz - 1][0]:zd[n - 1][0]]
            out = (out.rstrip() + (" […]\n\n" if nowy_akapit else " […] ")).lstrip()
        out += tekst[slice(*zd[n - 1])]
        poprz = n
    return out.strip() + (" […]" if poprz < len(zd) else "")


def ogranicz_cytaty(m, wypowiedzi):
    """Skraca akapity książki do zdań potrzebnych do zrozumienia prognozy. Zwraca True, gdy skrócono."""
    ctx = [(s, s["context"]) for s in wypowiedzi if s.get("context")]
    wybor = load_json(AN / "fragmenty" / f"{m['id']}.json", {})
    if not wybor and sum(len(a.split()) for a in {c["paragraph"] for _, c in ctx}) <= LIMIT_CYTATU * m["slow"]:
        return False
    if not book_text(m["id"]):
        return True  # bez pełnego tekstu książki mamy zapisane fragmenty, już skrócone
    for s, c in ctx:
        ile, cyt, w = len(zdania(c["paragraph"])), zdania_cytatu(c["paragraph"], s["quote"]), wybor.get(s["id"])
        if w and w["zdan"] != ile:
            WARN.append(f"nieaktualny wybór zdań: {s['id']}")
            w = None
        numery = set(cyt) | set(w["pokaz"] if w else [n + d for n in cyt for d in (-1, 1) if 1 <= n + d <= ile])
        if cyt:
            c["paragraph"] = fragment(c["paragraph"], numery)
    return True


# ---------- kontekst cytatu: wideo ----------
_video_cache = {}


def video(person, vid):
    key = (person, vid)
    if key not in _video_cache:
        r = load_json(CORPUS / "youtube" / person / f"{vid}.json")
        if r:
            # mapa znak->segment po normalizacji
            parts, owners = [], []
            for i, (_, t) in enumerate(r["segments"]):
                n = norm(t)
                if not n:
                    continue
                parts.append(n)
                owners.extend([i] * (len(n) + 1))
            r["_norm"] = " ".join(parts)
            r["_owner"] = owners
        _video_cache[key] = r
    return _video_cache[key]


def parse_time(t):
    if not t:
        return None
    try:
        nums = [int(x) for x in str(t).strip("[]").split(":")]
    except ValueError:
        return None
    sec = 0
    for n in nums:
        sec = sec * 60 + n
    return sec


def video_context(person, vid, quote, hint):
    r = video(person, vid)
    if not r:
        return None
    q = norm(quote)
    idx = r["_norm"].find(q) if q else -1
    if idx < 0 and len(q.split()) > 6:
        # tolerancja: dopasuj najdłuższy początkowy/końcowy fragment
        ws = q.split()
        for k in range(len(ws) - 1, 5, -1):
            for frag in (" ".join(ws[:k]), " ".join(ws[-k:])):
                idx = r["_norm"].find(frag)
                if idx >= 0:
                    break
            if idx >= 0:
                break
    segs = r["segments"]
    if idx >= 0:
        first = r["_owner"][min(idx, len(r["_owner"]) - 1)]
        last = r["_owner"][min(idx + len(q), len(r["_owner"]) - 1)]
        exact = True
    else:
        sec = parse_time(hint)
        if sec is None:
            return None
        first = next((i for i, s in enumerate(segs) if s[0] >= sec), len(segs) - 1)
        last = first + 3
        exact = False
    start = segs[first][0]
    end = segs[min(last, len(segs) - 1)][0]
    before = " ".join(t for s, t in segs if start - 60 <= s < start)
    span = " ".join(t for s, t in segs[first:last + 1])
    after = " ".join(t for s, t in segs if end < s <= end + 60)
    return {"before": before, "paragraph": span, "after": after, "start": int(start), "exact": exact}


# ---------- źródła ----------
# PREDYKTOR_TYLKO_GIT=1: buduj tylko z plików wypowiedzi już zapisanych w repozytorium (np. w trakcie ekstrakcji)
TRACKED = None
if os.environ.get("PREDYKTOR_TYLKO_GIT"):
    import subprocess
    TRACKED = set(subprocess.run(["git", "ls-files", "lib/analiza/wypowiedzi"], cwd=ROOT, capture_output=True,
                                 text=True).stdout.split())


def load_index():
    """Metadane wszystkich artykułów: wspólny indeks i pliki poszczególnych współtwórców."""
    index = {}
    for f in [CORPUS / "indeks.jsonl", *sorted((AN / "zrodla").glob("*.jsonl"))]:
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                index[r["id"]] = r
    return index


class Konteksty:
    """Kontekst cytatów i dane źródeł: liczone z tekstów, a gdy ich nie ma – brane z lib/analiza/konteksty/."""

    def __init__(self):
        self.stare = {p["id"]: load_json(AN / "konteksty" / f"{p['id']}.json", {"sources": {}, "contexts": {}}) for p in PEOPLE}
        self.nowe = {p["id"]: {"sources": {}, "contexts": {}} for p in PEOPLE}

    def wez(self, person, rodzaj, key, licz, jest_tekst):
        v = licz() if jest_tekst else self.stare[person][rodzaj].get(key)
        if v is not None:
            v = {k: v[k] for k in sorted(v)}  # ta sama kolejność pól z tekstów i z zapisanego kontekstu
            self.nowe[person][rodzaj][key] = v
        return v

    def zapisz(self):
        (AN / "konteksty").mkdir(exist_ok=True)
        for person, d in self.nowe.items():
            if d["contexts"]:
                (AN / "konteksty" / f"{person}.json").write_text(
                    json.dumps(d, ensure_ascii=False, indent=0, sort_keys=True) + "\n", encoding="utf-8")


def jest_artykul(r):
    return bool(r.get("file")) and (CORPUS / r["file"]).exists()


def wnioski(osoba, predictions):
    """Wzorce znalezione przez zweryfikuj.py. Przykład, którego ocena się zmieniła, odpada, a wniosek bez dość przykładów znika."""
    d, P = load_json(AN / "wnioski" / f"{osoba}.json"), {p["id"]: p["outcome"] for p in predictions}
    if not d:
        return []
    out = []
    for w in d["wnioski"]:
        za, przeciw = ([i for i in w[k] if P.get(i) == d["oceny"][i]] for k in ("za", "przeciw"))
        if len(za) >= MIN_PRZYKLADOW_WNIOSKU and len(przeciw) <= PRZECIW_NA_ZA[w["rodzaj"]] * len(za):
            out.append({"title": w["tytul"], "text": w["opis"], "kind": w["rodzaj"], "support": za, "against": przeciw, "date": d["data"]})
    return out


def zapisz_spory(predictions, wykluczone=()):
    """Obrona, zarzut i odpowiedź do każdego rozstrzygnięcia; osobny plik, bo potrzebuje go tylko strona predykcji.
    Spór dotyczy konkretnego brzmienia i oceny: gdy któreś się zmieni, znika, dopóki nie powstanie nowy."""
    spory = {}
    for f in sorted((AN / "predykcje" / "spory").glob("*.json")):
        spory.update(load_json(f))
    razem = {p["id"]: spory[p["id"]] for p in predictions
             if p["id"] not in wykluczone and p["id"] in spory
             and (spory[p["id"]]["teza"], spory[p["id"]]["ocena"]) == (p.get("thesis"), p["outcome"])}
    (OUT.parent / "spory.json").write_text(json.dumps(
        {i: {k: x[k] for k in ("obrona", "atak", "odpowiedz", "data", "zrodla", "przedtem") if x.get(k)} for i, x in razem.items()}, ensure_ascii=False), encoding="utf-8")
    if razem:
        print(f"Spory o rozstrzygnięcia: {len(razem)} z {len(predictions)} predykcji")


def build():
    index = load_index()
    kon = Konteksty()

    def art_ctx(sid, person, key, quote):
        return kon.wez(person, "contexts", key, lambda: article_context(index[sid]["file"], quote), jest_artykul(index[sid]))
    pub = load_json(AN / "publikacja.json")
    histories = load_json(AN / "historia.json", [])
    sources, statements, predictions = {}, {}, []

    def add_article_source(sid, person):
        if sid in sources:
            return sources[sid]
        r = index[sid]
        w = kon.wez(person, "sources", sid, lambda: {"words": words(article_text(r["file"]))}, jest_artykul(r)) or {"words": 0}
        sources[sid] = {
            "id": sid, "kind": "article", "person": person, "title": r["title"], "date": r.get("date"),
            "url": r["url"], "publisher": r.get("source"), "words": w["words"], "fullyRead": False,
        }
        return sources[sid]

    def add_video_source(vid, person):
        if vid in sources:
            return sources[vid]
        pola = ("title", "date", "url", "channel", "words", "duration", "subtitleKind")
        r = kon.wez(person, "sources", vid, lambda: {k: video(person, vid)[k] for k in pola}, bool(video(person, vid)))
        if not r:
            return None
        sources[vid] = {
            "id": vid, "kind": "video", "person": person, "title": r["title"], "date": r["date"], "url": r["url"],
            "publisher": r["channel"], "words": r["words"], "duration": r["duration"], "subtitleKind": r["subtitleKind"],
            "fullyRead": True,
        }
        return sources[vid]

    books = {b["id"]: b for b in (load_json(f) for f in sorted((AN / "ksiazki").glob("*.json")))
             if (AN / "predykcje" / "ksiazki" / f"{b['id']}.json").exists()}
    book_preds = {bid: load_json(AN / "predykcje" / "ksiazki" / f"{bid}.json") for bid in books}

    def add_book_source(sid, person):
        m = books[sid.removeprefix("ksiazka-")]
        sources[sid] = {"id": sid, "kind": "book", "person": person, "title": m["title"], "date": m["date"], "url": m["url"],
                        "publisher": m["publisher"], "words": m["slow"], "fullyRead": True, "bookId": m["id"]}
        return sources[sid]

    # --- 1. karty z pierwszej wersji (artykuły) ---
    legacy_outcome = {}
    for c in pub["cards"]:
        person = c["person"]
        src = add_article_source(c["sourceId"], person)
        ctx = art_ctx(c["sourceId"], person, "card-" + c["id"], c["quote"])
        crit = (c["clarity"] + [None] * 4)[:4]
        sid = "card-" + c["id"]
        statements[sid] = {
            "id": sid, "person": person, "sourceId": c["sourceId"], "date": src["date"], "quote": c["quote"],
            "claim": c["title"], "context": ctx, "time": None, "type": "prognoza",
            "horizon": c.get("horizon"), "certainty": None, "certaintyWords": crit[3],
            "clarity": {k: [v is not None, v or "Nie spełniono"] for k, v in zip(CRITERIA, crit)},
            "interpretation": c["interpretation"], "origin": "artykuly-v1",
        }
        if c["scoreEligible"]:
            oc = "sprawdzona" if c["direction"] == c["verdict"] else "chybiona"
        elif c.get("observation"):
            oc = "kierunek-zgodny" if c["observation"]["direction"] == "aligned" else "kierunek-niezgodny"
        elif c["verdict"] == "otwarta":
            oc = "otwarta"
        else:
            oc = "nierozstrzygalna"
        ev = list(c.get("evidence", []))
        if c.get("observation"):
            ev.append({"title": "Obserwacja kierunku: " + c["observation"]["note"][:120], "url": c["observation"]["url"]})
        legacy_outcome[c["id"]] = {
            "id": c["id"], "person": person, "title": c["title"], "claim": c["interpretation"], "topic": c.get("family"),
            "statementIds": [sid], "outcome": oc, "outcomeNote": c["ruling"] + (" " + c["observation"]["note"] if c.get("observation") else ""),
            "evidence": ev, "horizon": c.get("horizon"), "statementNotes": {sid: {"stance": "pierwsza", "interpretation": c["interpretation"]}},
        }
    for h in histories:
        cid = h.get("cardId") or h.get("relatedCardId")
        pred = legacy_outcome.get(cid)
        if not pred:
            continue
        for i, rev in enumerate(h["revisions"]):
            person = pred["person"]
            src = add_article_source(rev["sourceId"], person)
            sid = f"hist-{cid}-{i}"
            if any(statements[s]["sourceId"] == rev["sourceId"] and norm(statements[s]["quote"]) == norm(rev["quote"]) for s in pred["statementIds"]):
                continue
            statements[sid] = {
                "id": sid, "person": person, "sourceId": rev["sourceId"], "date": rev["date"], "quote": rev["quote"],
                "claim": h["question"], "context": art_ctx(rev["sourceId"], person, sid, rev["quote"]), "time": None,
                "type": "prognoza", "horizon": None, "certainty": None, "certaintyWords": None, "clarity": None,
                "interpretation": rev["interpretation"], "origin": "artykuly-v1",
            }
            pred["statementIds"].append(sid)
            pred["statementNotes"][sid] = {"stance": "aktualizacja", "interpretation": rev["interpretation"]}

    # --- 2. wypowiedzi z pełnej lektury ---
    obce = load_json(AN / "predykcje" / "nie-ten-mowca.json", {})  # słowa kogoś innego albo niepewny mówca: nie należą do analityka
    obce |= load_json(AN / "predykcje" / "nie-prognoza.json", {})  # opis stanu, cudze zamiary albo rada: autor niczego nie zapowiada
    for sid in obce.keys() & statements.keys():  # karty v1 są już wczytane, a wycofanie dotyczy także ich
        del statements[sid]
    grouped = {sid for p in PEOPLE for pr in (load_json(AN / "predykcje" / f"{p['id']}.json") or {"predictions": []})["predictions"]
               for sid in pr["statementIds"]} | {sid for d in book_preds.values() for pr in d["predictions"] for sid in pr["statementIds"]}
    for p in PEOPLE:
        z_losu = materialy_z_losu(p["id"])
        for f in sorted(glob.glob(str(AN / "wypowiedzi" / p["id"] / "*.json"))):
            rec = load_json(f)
            if TRACKED is not None and os.path.relpath(f, ROOT) not in TRACKED:
                continue  # etap pośredni: nowe materiały (jeszcze niepogrupowane i nieocenione) pomijamy
            if rec.get("model") and not os.environ.get("PREDYKTOR_WSZYSTKIE") \
                    and not any(f"{rec['sourceId']}--{i}" in grouped for i in range(len(rec.get("statements", [])))):
                continue  # materiał przeczytany przez Codex, ale jeszcze niepogrupowany w predykcje – nie publikujemy
            sid0 = rec["sourceId"]
            if rec.get("kind") == "video":
                src = add_video_source(sid0, p["id"])
                if not src:
                    WARN.append(f"brak transkrypcji {sid0}")
                    continue
            elif rec.get("kind") == "book":
                src = add_book_source(sid0, p["id"])
            else:
                src = add_article_source(sid0, p["id"])
                src["fullyRead"] = True
            src["speakerShare"] = rec.get("speakerShare")
            src["analysisNotes"] = rec.get("notes")
            src["statementCount"] = 0
            for i, s in enumerate(rec.get("statements", [])):
                if s.get("czeka"):  # książka: predykcja czeka na ocenę, więc nie publikujemy ani jej, ani akapitów
                    continue
                sid = f"{sid0}--{i}"
                if sid in obce:
                    continue
                if rec.get("model") and sid not in grouped and not os.environ.get("PREDYKTOR_WSZYSTKIE"):
                    continue  # reszta materiału czeka na ocenę albo odpadła przy selekcji
                if rec.get("kind") == "video":
                    ctx = kon.wez(p["id"], "contexts", sid, lambda: video_context(p["id"], sid0, s["quote"], s.get("time")), bool(video(p["id"], sid0)))
                elif rec.get("kind") == "book":
                    ctx = kon.wez(p["id"], "contexts", sid, lambda: book_context(src["bookId"], s["paragraphs"], s["quote"]), bool(book_text(src["bookId"])))
                else:
                    ctx = art_ctx(sid0, p["id"], sid, s["quote"])
                if not ctx:
                    WARN.append(f"cytat nieodnaleziony {sid0}#{i}: {s['quote'][:60]}")
                    continue
                cl = s.get("clarity") or {}
                statements[sid] = {
                    "id": sid, "person": p["id"], "sourceId": sid0, "date": s.get("date") or src["date"], "quote": s["quote"],
                    "claim": s.get("claim"), "context": ctx, "time": ctx.get("start"), "type": s.get("type", "prognoza"),
                    "horizon": s.get("horizon"), "certainty": s.get("certainty"), "certaintyWords": s.get("certaintyWords"),
                    "clarity": {k: [bool((cl.get(k) or [False, ""])[0]), (cl.get(k) or [False, ""])[1]] for k in CRITERIA},
                    "interpretation": None, "origin": "pelna-lektura", "speaker": s.get("speaker", "pewne"), "topic": s.get("topic"),
                }
                if rec.get("kind") == "book":
                    statements[sid].update(chapter=s.get("chapter"), section=s.get("section"))
                src["statementCount"] += 1
            if sid0 in z_losu:  # liczbę prognoz liczymy ze wszystkich prognoz materiału, bo losujemy tylko spośród sprawdzalnych
                pula = standard.rozliczalne(p["id"], sid0)
                wszystkie = [s for i, s in enumerate(rec["statements"]) if f"{sid0}--{i}" not in obce]  # bez wycofanych: cudzych słów i nieprognoz
                src["statementCount"] = len(wszystkie)
                src["probka"] = {"udzial": round(sum(i in statements for i in pula) / len(pula), 4) if pula else 1}

    # --- 3. predykcje: redakcja (grupowanie + ocena) albo karty v1 ---
    used = set()
    for p in PEOPLE:
        red = (load_json(AN / "predykcje" / f"{p['id']}.json") or {"predictions": []})["predictions"]
        for pr in red + [pr for d in book_preds.values() if d["person"] == p["id"] for pr in d["predictions"]]:
            ids = [s for s in pr["statementIds"] if s in statements]
            missing = [s for s in pr["statementIds"] if s not in statements and s not in obce]
            if missing:
                WARN.append(f"{pr['id']}: brak wypowiedzi {missing[:3]}")
            if not ids:
                continue
            if pr["outcome"] not in OUTCOMES:
                WARN.append(f"{pr['id']}: zły wynik {pr['outcome']}")
                continue
            pr = {**pr, "person": p["id"], "statementIds": ids}
            predictions.append(pr)
            used.update(ids)
    for pid, pr in legacy_outcome.items():
        pr["statementIds"] = [s for s in pr["statementIds"] if s in statements]
        if pr["statementIds"] and not any(s in used for s in pr["statementIds"]):
            predictions.append(pr)
            used.update(pr["statementIds"])
    # wypowiedzi bez przypisanej predykcji – każda staje się osobną predykcją (wynik nieoceniony)
    for sid, s in statements.items():
        if sid in used:
            continue
        predictions.append({
            "id": "w-" + re.sub(r"[^a-z0-9]+", "-", sid.lower()).strip("-"), "person": s["person"], "title": s["claim"] or s["quote"][:80],
            "claim": s["claim"], "topic": s.get("topic"), "statementIds": [sid], "outcome": "otwarta" if s["type"] != "scenariusz" else "nierozstrzygalna",
            "outcomeNote": "Wypowiedź nie została jeszcze oceniona przez redakcję.", "evidence": [], "horizon": s.get("horizon"),
            "statementNotes": {sid: {"stance": "pierwsza", "interpretation": ""}}, "unreviewed": True,
        })

    # zbiór artykułów: prognozy z tekstów ogłoszonych też osobno są już ocenione, więc tylko przypisujemy je i do książki
    for bid, d in book_preds.items():
        for pr in predictions:
            if pr["id"] in (d.get("przedruki") or []):
                pr["bookIds"] = [*(pr.get("bookIds") or []), bid]

    # --- 4. ślepa ocena (teza, rozstrzygnięcie, tło w dniu wypowiedzi) i scenariusze ---
    blind = load_json(AN / "predykcje" / "slepa-ocena.json", {})
    domains = load_json(AN / "predykcje" / "dziedziny.json", {})
    for f in sorted((AN / "predykcje" / "slepe").glob("*.json")):  # ślepe oceny analityków dodanych przez współtwórców
        wklad = load_json(f)["oceny"]
        blind.update(wklad)
        domains.update({k: v["domain"] for k, v in wklad.items() if v.get("domain") in DOMAINS})
    korekty = load_json(AN / "predykcje" / "korekty.json", {})
    glos = load_json(AN / "predykcje" / "glos-autora.json", {})
    for kid, k in korekty.items():
        if not (k.get("date") and k.get("reason")) or (k.get("outcome") and k["outcome"] not in OUTCOMES):
            sys.exit(f"korekty.json: wpis {kid} wymaga pól date i reason, a outcome musi być jedną z kategorii")
    scen = {}
    for p in PEOPLE:
        for g in load_json(AN / "predykcje" / f"scenariusze-{p['id']}.json", {"scenariusze": []})["scenariusze"]:
            for pid in g["predykcje"]:
                scen[pid] = {"id": p["id"][:2] + "-" + g["id"], "label": g["opis"], "size": len(g["predykcje"])}
    for bid, d in book_preds.items():
        for g in d.get("scenariusze") or []:
            for pid in g["predykcje"]:
                scen[pid] = {"id": f"{books[bid]['prefiks']}-{g['id']}", "label": g["opis"], "size": len(g["predykcje"])}
    szanse, bez_szansy = szanse_osobno.wszystkie(), []
    weryfikacje = {}
    for f in sorted((AN / "predykcje" / "weryfikacje").glob("*.json")):
        weryfikacje.update(load_json(f))
    for pr in predictions:
        pr["question"] = pr["title"]
        b = blind.get(pr["id"])
        if b and (korekty.get(pr["id"]) or {}).get("thesis"):  # korekta brzmienia tezy; szansę trzeba wtedy oszacować od nowa
            b = {**b, "thesis": korekty[pr["id"]]["thesis"]}
        if b:
            pr["thesis"] = b["thesis"]
            pr["title"] = b["thesis"]
            if b.get("outcome") and b["outcome"] in OUTCOMES:
                if b["outcome"] != pr["outcome"] and not pr.get("unreviewed"):  # „otwarta” czekająca na ocenę nie była oceną
                    pr["outcomeV1"] = pr["outcome"]
                pr["outcome"], pr["outcomeNote"] = b["outcome"], b.get("outcomeNote") or pr["outcomeNote"]
                pr["evidence"] = b.get("evidence") or pr.get("evidence", [])
                pr["outcomeDate"] = b.get("outcomeDate")
                pr["blindGraded"] = True
                pr["unreviewed"] = False
                au = b.get("audyt")
                if au:
                    pr["audit"] = {"date": au["data"], "facts": [{"fact": f["fakt"], "date": f.get("data"), "title": f.get("title"), "url": f["url"]}
                                                                for f in au.get("fakty", []) if f.get("url")]}
                    if au.get("poprzednio") and au["poprzednio"] != b["outcome"]:
                        pr["audit"].update(before=au["poprzednio"], reason=au.get("powod") or "")
                    if au.get("kontekst"):
                        pr["audit"]["context"] = True
                    if au.get("przyczyny"):
                        pr["audit"]["causes"] = {"verdict": au["przyczyny"]["ocena"], "note": au["przyczyny"]["opis"]}
            else:
                pr["blindGraded"] = False
                if b.get("blindOutcome") and b["blindOutcome"] != pr["outcome"]:
                    pr["blindOutcomeUnverified"] = b["blindOutcome"]
            wynik = (korekty.get(pr["id"]) or {}).get("outcome") or pr["outcome"]  # ocena po korekcie decyduje, czy szansa jest potrzebna
            osobna = szanse.get(pr["id"], ("",))[0] == b["thesis"]
            if wynik != "nierozstrzygalna" and wynik in OUTCOMES and b.get("prior") is None and not osobna and not pr.get("unreviewed"):
                bez_szansy.append(pr["id"])  # po korekcie teza dostała wynik, a jej szansy nikt jeszcze nie szacował
            elif wynik != "nierozstrzygalna" and (osobna or b.get("prior") is not None):
                pr["prior"] = b.get("prior")
                pr["priorConfidence"] = b.get("priorConfidence")
                pr["priorContext"] = b.get("priorContext")
                pr["priorReference"] = b.get("priorReference") or []
                if osobna:  # szacowana osobno, bez znajomości wyniku
                    pr.update(szanse[pr["id"]][1], priorBlind=True)
                else:
                    bez_szansy.append(pr["id"])
        if pr["id"] in scen:
            pr["scenario"] = scen[pr["id"]]
        if pr["id"] in domains:
            pr["domain"] = domains[pr["id"]]
        # Co analityk mówił o tezie później (krok audytu znający autora; nie wpływa na wynik).
        if pr["id"] in glos:
            g = glos[pr["id"]]
            pr["later"] = {"stance": g["stan"], "summary": g["opis"],
                           "quotes": [{"date": w["data"], "quote": w["cytat"], "source": w["zrodlo"], "url": w["url"]} for w in g["wypowiedzi"]]}
        # Korekty po zgłoszeniach czytelników (Signals) i po ponownej ślepej ocenie (zrodlo: kontrola): nakładane na ślepą ocenę, jawnie opisane na stronie predykcji.
        k = korekty.get(pr["id"])
        if k:
            if k.get("outcome") in OUTCOMES and k["outcome"] != pr["outcome"]:
                pr["outcomeBeforeCorrection"] = pr["outcome"]
                pr["outcome"] = k["outcome"]
            for f in ("outcomeNote", "outcomeDate", "prior", "priorContext"):
                if k.get(f) is not None or (f == "outcomeDate" and f in k):  # null usuwa datę, gdy poprawiona ocena nie jest ostatecznym rozstrzygnięciem
                    pr[f] = k[f]
            if k.get("evidence"):
                pr["evidence"] = k["evidence"] + [e for e in pr.get("evidence", []) if e.get("url") not in {x.get("url") for x in k["evidence"]}]
            if k.get("fakty"):  # korekta oparta na nowych faktach zastępuje te, na których stała poprzednia ocena
                pr["evidence"] = [{"title": f.get("title") or f["fakt"][:120], "url": f["url"]} for f in k["fakty"]]
                pr["audit"] = {"date": k["date"], "context": True, "facts": [{"fact": f["fakt"], "date": f.get("data"), "title": f.get("title"), "url": f["url"]} for f in k["fakty"]]}
                if (k.get("przyczyny") or {}).get("ocena") in ("trafne", "czesciowo", "bledne"):
                    pr["audit"]["causes"] = {"verdict": k["przyczyny"]["ocena"], "note": k["przyczyny"]["opis"]}
            pr["correction"] = {"date": k["date"], "reason": k["reason"], **({"recheck": True} if k.get("zrodlo") == "kontrola" else {})}
        # Weryfikacja: osoba, która nie zna autora, otworzyła źródła oceny i dołożyła niezależne. Obowiązuje, dopóki teza i ocena się nie zmienią.
        v = weryfikacje.get(pr["id"])
        if v and (v["teza"], v["ocena"]) == (pr.get("thesis"), pr["outcome"]):
            fakty = pr.setdefault("audit", {"date": v["data"], "facts": []})["facts"]
            if not fakty:  # inaczej nowe fakty zasłoniłyby na stronie dotychczasowe źródła
                fakty += [{"fact": e["title"], "date": None, "title": "źródło", "url": e["url"]} for e in pr.get("evidence", [])]
            znane = {f["url"] for f in fakty}
            fakty += [{"fact": f["fakt"], "date": f.get("data"), "title": f.get("title"), "url": f["url"]} for f in v["fakty"] if f["url"] not in znane]
            znane = {e.get("url") for e in pr.get("evidence", [])}
            pr["evidence"] = pr.get("evidence", []) + [{"title": f["title"], "url": f["url"]} for f in v["fakty"] if f["url"] not in znane]
            pr["verified"] = v["data"]
    # Rodzaj ustalamy przed korektą szans, rangami, powtórzeniami i miarami.
    rodzaje = load_json(AN / "predykcje" / "rodzaje.json", {})
    zastosowane = set()
    for pr in predictions:
        wpis = rodzaje.get(pr["id"])
        teza = pr.get("thesis") or pr.get("title")
        if wpis and wpis.get("teza") == teza:
            if wpis.get("rodzaj") not in ("mozliwosc", "opis"):
                raise ValueError(f"rodzaje.json: {pr['id']} ma nieprawidłowy rodzaj")
            pr["kind"] = wpis["rodzaj"]
            pr["outcome"] = "nierozstrzygalna"
            pr["outcomeNote"] = wpis.get("powod", "")
            for pole in ("prior", "priorRaw", "rank", "audit", "dispute", "spór"):
                pr.pop(pole, None)
            zastosowane.add(pr["id"])
            continue
        wypowiedzi = [statements[i] for i in pr["statementIds"] if i in statements]
        pr["kind"] = ustal_rodzaj(teza, pr["outcome"], wypowiedzi)
    nieaktualne = sorted(set(rodzaje) - zastosowane)
    print(f"Rodzaje: zastosowano {len(zastosowane)}, nieaktualnych {len(nieaktualne)}")
    for pr in predictions:
        if pr.get("prior") is not None:
            pr["priorRaw"], pr["prior"] = pr["prior"], popraw_szanse(pr["prior"])
    rangi = {i: x for f in sorted((AN / "predykcje" / "rangi").glob("*.json")) for i, x in load_json(f).items()}
    for pr in predictions:
        if pr["id"] in rangi and liczy_sie(pr):
            pr["rank"] = rangi[pr["id"]]
    bez_rangi = [pr["id"] for pr in predictions if liczy_sie(pr) and "rank" not in pr]
    if bez_rangi:
        WARN.append(f"{len(bez_rangi)} predykcji nie ma rangi i waży 1 (uruchom rangi.py): {bez_rangi[:3]}")
    k = dopasuj_korekte(predictions)
    if abs(k - KOREKTA_SZANS) > 0.2:
        WARN.append(f"KOREKTA_SZANS = {KOREKTA_SZANS}, a do obecnych danych najlepiej pasuje {k}")
    if bez_szansy:
        WARN.append(f"{len(bez_szansy)} predykcji ma szansę podaną razem z wynikiem (uruchom szanse.py): {bez_szansy[:3]}")
    scen_counts = {}
    for pr in predictions:
        if pr.get("scenario"):
            scen_counts[pr["scenario"]["id"]] = scen_counts.get(pr["scenario"]["id"], 0) + 1
    for pr in predictions:
        if pr.get("scenario"):
            pr["scenario"]["size"] = scen_counts[pr["scenario"]["id"]]

    # sortowanie wypowiedzi w predykcji wg daty
    for pr in predictions:
        pr["statementIds"].sort(key=lambda s: (statements[s]["date"] or "9999", statements[s].get("time") or 0))
        pr["firstDate"] = statements[pr["statementIds"][0]]["date"]
        pr["lastDate"] = statements[pr["statementIds"][-1]]["date"]
    predictions.sort(key=lambda pr: (pr["person"], pr["firstDate"] or ""))
    polacz_powtorzenia(predictions, load_json(AN / "predykcje" / "powtorzenia.json", {}))

    dodaj_wyjasnienia(sources, statements, predictions)

    analysts = []
    for p in PEOPLE:
        if not any(pr["person"] == p["id"] for pr in predictions):
            continue  # analityk bez żadnej wypowiedzi (np. dopiero dodany) – nie publikujemy pustego profilu
        czeka, m = (load_json(AN / "predykcje" / f"{p['id']}.json") or {}).get("czeka", 0), metrics(p["id"], predictions, statements, sources)
        if czeka:  # ocena w toku: tych dwóch miar nie da się uczciwie policzyć z części tez
            m["frequency"]["score"] = m["frequency"]["per100k"] = m["quality"]["unverifiable"]["share"] = None
        analysts.append({**{k: v for k, v in p.items() if k != "key"}, "pending": czeka, "metrics": m, "timeline": os_czasu(p["id"], predictions, statements, sources)})

    ksiazki = []
    for bid, m in books.items():
        bp = [pr for pr in predictions if bid in (pr.get("bookIds") or [])]
        if not bp:
            continue
        bs = {i: s for i, s in statements.items() if s["sourceId"] == f"ksiazka-{bid}"}
        skrocone = ogranicz_cytaty(m, bs.values())
        ksiazki.append({**({"trimmed": True} if skrocone else {}), **{k: m.get(k) for k in ("id", "person", "title", "subtitle", "author", "publisher", "isbn", "date", "released", "url", "dateNote", "frame")},
                        "words": m["slow"], "paragraphs": m["akapitow"], "pending": m.get("czeka", 0),
                        "metrics": metrics(m["person"], bp, bs, {k: s for k, s in sources.items() if s.get("bookId") == bid}, seed=bid, wszystkie=statements)})

    materialy = rejestr.odswiez({"sources": sources, "statements": statements})
    w_rejestrze = {m["id"] for m in materialy}  # kilka artykułów z pierwszego etapu ma prognozy na stronie, ale nie ma pliku lektury
    materialy += [{"id": s["id"], "osoba": s["person"], "rodzaj": s["kind"], "tytul": s["title"], "data": s["date"], "wydawca": s["publisher"]}
                  for s in sources.values() if s["id"] not in w_rejestrze]
    outlets = glowne_zrodla(predictions, statements, sources, materialy, analysts, ksiazki)
    znane = {(x["osoba"], x["zrodlo"]): x for x in spis.odswiez(materialy)}
    for a in analysts:
        a["insights"] = wnioski(a["id"], predictions)
        a["coverage"] = pokrycie(a["id"], predictions, statements, sources, materialy, znane)

    for src in sources.values():
        src.pop("probka", None)  # potrzebne tylko do liczenia wskaźników
        src.pop("domain", None)
    for s in statements.values():
        s.pop("clarity", None)  # kryteria sprawdzalności służą tylko do obliczeń
    data = {"snapshot": SNAPSHOT, "periods": [n for n, _, _ in standard.OKRESY], "domainKeys": list(DOMAINS), "analysts": analysts, "books": ksiazki, "outlets": outlets,
            "sources": sources, "statements": statements, "predictions": predictions}
    if not os.environ.get("PREDYKTOR_WSZYSTKIE"):
        kon.zapisz()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    zapisz_spory(predictions, zastosowane)
    print(f"Zapisano {OUT.relative_to(ROOT)}: {len(predictions)} predykcji, {len(statements)} wypowiedzi, {len(sources)} źródeł")
    for a in analysts + [{"name": f"„{x['title']}”", **x} for x in ksiazki]:
        m = a["metrics"]
        q, f = m["quality"], m["frequency"]
        sg = lambda v: "–" if v is None else f"{v:+}"
        print(f"  {a['name']}: przewaga {sg(q['score'])} pp [{sg(q['ci'][0])}, {sg(q['ci'][1])}] (trafność {q['hitRate']}% vs oczekiwana {q['expectedRate']}%, n={q['n']}), "
              f"[same rozstrzygnięte {sg(q['hardOnly']['score'])}], niesprawdzalne {q['unverifiable']['share']}%, wyjaśnienia {m['explain']['score']} (n={m['explain']['n']}), śmiałe tezy {f['score']}% (tempo {f['per100k']} pkt/100k, wszystkie prognozy {f['allPer100k']}/100k)")
    if WARN:
        print(f"Ostrzeżenia ({len(WARN)}):")
        for w in WARN[:40]:
            print("  -", w)


# ---------- główne źródła (kanały, blogi, redakcje, książki) i pokrycie materiału ----------
PROG_ZRODLA = 20  # tyle ocenionych prognoz musi mieć źródło, żeby dostać kartę na stronie głównej i własną stronę
MIN_W_MIEJSCU, MAX_MIEJSC = 3, 6  # redakcje i cudze kanały wymieniane z nazwy na stronie analityka: od tylu materiałów i najwyżej tyle
RODZAJ_DOMYSLNY = {"video": "kanał YouTube", "article": "portal"}  # wydawca spoza zrodla-glowne.json (np. u nowego analityka)


def slug(s):
    s = s.lower().translate(str.maketrans("ąćęłńóśźż", "acelnoszz"))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def mapa_zrodel():
    """(forma, wydawca) → opis źródła; warianty nazw tego samego wydawcy prowadzą do jednego wpisu."""
    return {(z["forma"], w): z for z in load_json(AN / "zrodla-glowne.json", []) for w in z["wydawcy"]}


def zrodlo_dla(mapa, forma, wydawca):
    wydawca = (wydawca or "").strip()
    return mapa.get((forma, wydawca)) or {"id": slug(f"{wydawca} {'yt' if forma == 'video' else ''}"), "nazwa": wydawca, "rodzaj": RODZAJ_DOMYSLNY[forma], "forma": forma}


def liczy_sie(p):
    """Predykcja wchodzi do trafności: ma rozstrzygnięcie (choćby kierunek) i szansę z dnia wypowiedzi."""
    return p["outcome"] in OUTCOME_Y and p.get("prior") is not None


def glowne_zrodla(predictions, statements, sources, materialy, analysts, ksiazki):
    """Źródła reprezentatywne: w całości jednego autora (własny kanał, blog, książka) i z co najmniej PROG_ZRODLA ocenionymi
    prognozami. Redakcji i kanałów z wieloma gośćmi nie oceniamy, bo znamy z nich tylko wypowiedzi kilku osób. Predykcja należy do źródła, w którym padła najpierw, bo z tego
    dnia pochodzi jej szansa. Wynik liczy ta sama funkcja co dla analityka i książki."""
    mapa, grupy = mapa_zrodel(), {}
    czeka = {a["id"]: a["pending"] for a in analysts}
    for p in predictions:
        s = sources[statements[p["statementIds"][0]]["sourceId"]]
        if s["kind"] != "book":
            z = zrodlo_dla(mapa, s["kind"], s["publisher"])
            grupy.setdefault(z["id"], (z, []))[1].append(p)
    czytane, out = {}, []
    for m in materialy:
        if m["rodzaj"] != "book":
            czytane.setdefault(zrodlo_dla(mapa, m["rodzaj"], m["wydawca"])["id"], []).append(m)
    for zid, (z, ps) in grupy.items():
        if not z.get("autor") or sum(map(liczy_sie, ps)) < PROG_ZRODLA:
            continue
        ss = {i: s for i, s in sources.items() if s["kind"] != "book" and zrodlo_dla(mapa, s["kind"], s["publisher"])["id"] == zid}
        for s in ss.values():
            s["outlet"] = zid
        st = {i: s for i, s in statements.items() if s["sourceId"] in ss}
        ps = [{**p, "statementIds": [i for i in p["statementIds"] if i in st]} for p in ps]  # powtórki z innych miejsc tu się nie liczą
        osoby = sorted({p["person"] for p in ps}, key=lambda o: -sum(liczy_sie(p) for p in ps if p["person"] == o))
        wg_osob = {o: metrics(o, ps, st, ss) for o in osoby}
        if len(osoby) == 1:
            m = wg_osob[osoby[0]]
        else:  # kilka osób w jednym źródle: liczymy razem, jakby to był jeden autor
            razem = lambda x: {**x, "person": zid}
            m = metrics(zid, [razem(p) for p in ps], {i: razem(s) for i, s in st.items()}, {i: razem(s) for i, s in ss.items()})
        if any(czeka[o] for o in osoby):  # jak u analityka: tych dwóch miar nie da się uczciwie policzyć z części tez
            m["frequency"]["score"] = m["frequency"]["per100k"] = m["quality"]["unverifiable"]["share"] = None
        lata = sorted(x["data"][:4] for x in czytane.get(zid, []) if x["data"])
        out.append({"id": zid, "name": z["nazwa"], "kind": z["rodzaj"], "media": z["forma"], "url": z.get("url"),
                    "from": lata[0] if lata else None, "to": lata[-1] if lata else None, "read": len({x["id"] for x in czytane.get(zid, [])}),
                    "pending": sum(czeka[o] for o in osoby), "metrics": m,
                    "people": [{"person": o, "read": sum(x["osoba"] == o for x in czytane.get(zid, [])), "predictions": wg_osob[o]["predictions"],
                                **{k: wg_osob[o]["quality"][k] for k in ("n", "score", "ci")}} for o in osoby]})
    for b in ksiazki:
        q = b["metrics"]["quality"]
        if q["n"] >= PROG_ZRODLA:
            out.append({"id": b["id"], "name": b["title"], "kind": "książka", "media": "book", "url": b["url"], "bookId": b["id"], "from": b["date"][:4], "to": b["date"][:4],
                        "read": 1, "pending": b["pending"], "metrics": b["metrics"],
                        "people": [{"person": b["person"], "read": 1, "predictions": b["metrics"]["predictions"], **{k: q[k] for k in ("n", "score", "ci")}}]})
    przewaga = lambda q: q["exact"][0] - q["exact"][1] if q.get("exact") else -math.inf  # przed zaokrągleniem, jak w rankingu osób
    return sorted(out, key=lambda z: (-przewaga(z["metrics"]["quality"]), z["id"]))


def pokrycie(osoba, predictions, statements, sources, materialy, znane):
    """Co przeczytano i co z tego weszło do wyniku: typ materiału × okres. Własne kanały i blogi mają osobne wiersze."""
    mapa, typy = mapa_zrodel(), load_json(AN / "standard" / "typy.json", {})
    ocenione = {statements[i]["sourceId"] for p in predictions if p["person"] == osoba and liczy_sie(p) for i in p["statementIds"]}
    wycofane = Counter(i.rsplit("--", 1)[0] for f in ("nie-prognoza", "nie-ten-mowca") for i in load_json(AN / "predykcje" / f"{f}.json", {}))
    okresy = [n for n, _, _ in standard.OKRESY]
    wiersze, wyjatki, inne = {}, 0, {}
    for m in (m for m in materialy if m["osoba"] == osoba):
        if m["rodzaj"] == "book":
            klucz, opis = m["id"], {"label": f"Książka „{m['tytul']}”"}
        else:
            z = zrodlo_dla(mapa, m["rodzaj"], m["wydawca"])
            wlasne = osoba in z.get("wlasne", {})
            klucz, opis = (z["id"], {"label": z["wlasne"][osoba], "outlet": z["id"]}) if wlasne else (m["rodzaj"], {})
            if not wlasne:
                inne[z["nazwa"]] = inne.get(z["nazwa"], 0) + 1
        w = wiersze.setdefault(klucz, {"kind": m["rodzaj"], "own": bool(opis), **opis, "read": 0, "withForecasts": 0, "graded": 0, "undated": 0, "periods": [[0, 0, 0] for _ in okresy]})
        oceniony = m["id"] in ocenione
        z_prognozami = oceniony or m.get("wypowiedzi", 0) > wycofane[m["id"]]
        w["read"] += 1
        w["withForecasts"] += z_prognozami
        w["graded"] += oceniony
        wyjatki += oceniony and typy.get(m["id"], {}).get("pasuje") is False
        o = standard.okres(m["data"])
        if o is None:
            w["undated"] += 1
        else:
            for i, x in enumerate((1, z_prognozami, oceniony)):
                w["periods"][okresy.index(o)][i] += x
    for w in wiersze.values():  # „N z M”: M to przeczytane i te, które wciąż czekają na kanale albo blogu
        if z := znane.get((osoba, w.get("outlet"))):
            w["all"] = {"total": w["read"] + z["nieprzeczytane"], "periods": [p[0] + n for p, n in zip(w["periods"], z["okresy"])], "date": z["data"],
                        **({"partial": z["niepelne"]} if z.get("niepelne") else {}), **({"note": z["uwaga"]} if z.get("uwaga") else {})}
    ma_wlasne = {w["kind"] for w in wiersze.values() if w["own"]}
    for w in wiersze.values():
        if not w["own"]:
            w["label"] = ("Wywiady i rozmowy na innych kanałach" if "video" in ma_wlasne else "Wywiady i komentarze na różnych kanałach") if w["kind"] == "video" \
                else ("Teksty w innych serwisach i redakcjach" if "article" in ma_wlasne else "Teksty w różnych redakcjach")
    return {"places": [{"name": n, "read": i} for n, i in sorted(inne.items(), key=lambda x: (-x[1], x[0])) if n and i >= MIN_W_MIEJSCU][:MAX_MIEJSC],
            "rows": sorted(wiersze.values(), key=lambda w: (w["kind"] == "book", not w["own"], -w["read"])), "exceptions": wyjatki}


def srednia_wazona(pary):
    """[(punkty, słowa)] → średnia ważona liczbą słów."""
    return sum(p * w for p, w in pary) / sum(w for _, w in pary)


def dodaj_wyjasnienia(sources, statements, predictions):
    """Do każdego ocenionego materiału dopisuje jakość wyjaśnień. Książka ma ocenione rozdziały, a jej wynik to ich średnia ważona słowami."""
    dziedziny, rozdzialy = {}, {}
    for p in predictions:
        if p.get("domain"):
            for i in {statements[s]["sourceId"] for s in p["statementIds"]}:
                dziedziny.setdefault(i, []).append(p["domain"])
    for f in sorted((AN / "wyjasnienia").glob("*.json")):
        for i, m in load_json(f).items():
            zid, wynik = i.split("/")[0], wyjasnienia.wynik_materialu(m)
            if zid not in sources or wynik is None:
                continue
            gotowe = [t for t in m["przebiegi"] if all("punkty" in x for x in t)]
            # na stronie pokazujemy przebieg najbliższy średniej, a wynik liczymy ze wszystkich
            tezy = min(gotowe, key=lambda t: abs(sum(map(wyjasnienia.punkty, t)) / len(t) - wynik))
            e = {"score": round(wynik, 1), "words": m["slowa"], "runs": len(gotowe), "theses": [
                {"text": t["teza"], "score": wyjasnienia.punkty(t), "points": [t["punkty"][k] for k in wyjasnienia.KRYTERIA], "why": t["powod"],
                 "items": [{"kind": x["rodzaj"], "text": x["sens"]} for x in t["wyjasnienie"]],
                 "flaws": [{"kind": x["rodzaj"], "text": x["sens"], "quote": x["cytat"], "cost": wyjasnienia.KARA * x["waga"]} for x in t["wady"] if x["waga"]]} for t in tezy]}
            if "/" in i:
                rozdzialy.setdefault(zid, []).append((int(i.split("/")[1]), {"chapter": m["rozdzial"], **e}))
            else:
                sources[zid]["explain"] = e
    for zid, r in rozdzialy.items():
        r = [e for _, e in sorted(r, key=lambda x: x[0])]
        sources[zid]["explain"] = {"score": round(srednia_wazona([(e["score"], e["words"]) for e in r]), 1), "words": sum(e["words"] for e in r), "chapters": r}
    for i, s in sources.items():
        d = dziedziny.get(i)
        s["domain"] = min(set(d), key=lambda k: (-d.count(k), k)) if d else None


def wyjasnienia_razem(zrodla, seed):
    """Średnia z materiałów ważona liczbą słów autora, z 90-procentowym przedziałem (bootstrap; książka losuje się rozdziałami)."""
    materialy = [s["explain"] for s in zrodla if s.get("explain")]
    czesci = [c for e in materialy for c in e.get("chapters", [e])]
    tezy = [(t, c["words"] / len(c["theses"])) for c in czesci for t in c["theses"]]
    razem = sum(w for _, w in tezy)
    out = {"score": None, "ci": [None, None], "n": len(materialy), "words": sum(e["words"] for e in materialy), "theses": len(tezy),
           # odsetek tez (wagi jak w wyniku): [częściowo, w pełni] w każdym kryterium
           "criteria": {k: [round(100 * sum(w for t, w in tezy if t["points"][n] == v) / razem) for v in (1, 2)] if tezy else None for n, k in enumerate(wyjasnienia.KRYTERIA)},
           "flawed": round(100 * sum(w for t, w in tezy if t["flaws"]) / razem) if tezy else None}
    if len(czesci) >= MIN_N:
        pary, rng = [(c["score"], c["words"]) for c in czesci], random.Random(seed)
        boots = sorted(srednia_wazona(rng.choices(pary, k=len(pary))) for _ in range(2000))
        out |= {"score": round(srednia_wazona(pary)), "ci": [round(boots[100]), round(boots[1899])]}
    return out


# waga rozstrzygnięcia: pełne rozstrzygnięcie liczy się w całości, sam kierunek – w połowie
OUTCOME_Y = {"sprawdzona": (1, 1.0), "chybiona": (0, 1.0), "kierunek-zgodny": (1, 0.5), "kierunek-niezgodny": (0, 0.5)}
# Ranga prognozy (scripts/rangi.py): zdanie rzucone przy okazji znaczy mniej niż teza, o której jest cały materiał.
# Wagi ustalono z góry, a nie dobrano do wyników. Bez rangi teza waży 1.
WAGA_RANGI = {0: 0.5, 1: 1.0, 2: 2.0}
BOLD = 0.35     # teza, której w dniu wypowiedzi dawano najwyżej 35% szans, jest „śmiała”
# Szacowane szanse są zbyt ostrożne: tezy z szansą 90% sprawdzają się niemal zawsze, a te z 10% prawie nigdy. Bez korekty
# bezpieczne tezy dostają punkty za darmo, a śmiałe tracą. Wykładnik (na szansach w postaci p/(1-p)) dopasowano do tez
# wszystkich analityków razem (grudzień 2026); jest wspólny, więc nikogo nie wyróżnia, a 50% zostaje 50%.
KOREKTA_SZANS = 1.4
OBVIOUS = 0.8   # teza z szansą co najmniej 80% to „oczywistość”


def popraw_szanse(p, k=KOREKTA_SZANS):
    a, b = p ** k, (1 - p) ** k
    return round(min(max(a / (a + b), 0.01), 0.99), 2)  # pełne procenty, żeby liczby na stronie się zgadzały


def dopasuj_korekte(preds):
    """Wykładnik, przy którym szanse najlepiej opisują to, co się naprawdę wydarzyło (największa wiarygodność; rozstrzygnięcie ma wagę jak w wyniku, a ranga się nie liczy, bo nie mówi nic o szansie)."""
    dane = [(p["priorRaw"], *OUTCOME_Y[p["outcome"]]) for p in preds if p["outcome"] in OUTCOME_Y and p.get("priorRaw") is not None]
    traf = lambda k: sum(w * math.log(popraw_szanse(p, k) if y else 1 - popraw_szanse(p, k)) for p, y, w in dane)
    return max((n / 20 for n in range(10, 61)), key=traf) if dane else KOREKTA_SZANS


def scored_units(preds, hard=False, rowno=False):
    """Jednostki oceny: każda predykcja z rozstrzygnięciem i tłem, z wagą rozstrzygnięcia razy waga rangi (rowno: bez rangi). Scenariusz (kilka predykcji
    będących szczegółami jednej wizji) waży łącznie tyle, co jedna prognoza."""
    units = {}
    for p in preds:
        if p["outcome"] not in OUTCOME_Y or p.get("prior") is None:
            continue
        if hard and OUTCOME_Y[p["outcome"]][1] < 1:
            continue
        y, w = OUTCOME_Y[p["outcome"]]
        w *= 1 if rowno else WAGA_RANGI.get(p.get("rank"), 1)
        key = p["scenario"]["id"] if p.get("scenario") else p["id"]
        units.setdefault(key, []).append((y, p["prior"], w))
    out = []
    for items in units.values():
        k = len(items)
        out.append([(y, pr, w / k) for y, pr, w in items])
    return out


def advantage(units):
    W = sum(w for u in units for _, _, w in u)
    if not W:
        return None, None, None
    hit = sum(y * w for u in units for y, _, w in u) / W
    exp = sum(pr * w for u in units for _, pr, w in u) / W
    return hit - exp, hit, exp


def polacz_powtorzenia(predictions, pary):
    """sameAs każdej powtórzonej tezy wskazuje na najwcześniejszą z tej samej grupy, także gdy połączono je łańcuchem."""
    wg, grupa = {p["id"]: p for p in predictions}, {}

    def korzen(i):
        while grupa.get(i, i) != i:
            i = grupa[i]
        return i

    rozne = {frozenset(x["tezy"]) for x in pary.get("rozdziel", [])}
    for a, b in [*((p["id"], p.get("sameAs")) for p in predictions), *((k, x["taSama"]) for k, x in pary.get("lacz", {}).items())]:
        if a in wg and b in wg and frozenset((a, b)) not in rozne:
            grupa[korzen(a)] = korzen(b)
    czlonkowie = {}
    for p in predictions:
        czlonkowie.setdefault(korzen(p["id"]), []).append(p)
    for g in czlonkowie.values():
        pierwsza = min(g, key=lambda p: p["firstDate"] or "9999")
        for p in g:
            p.pop("sameAs", None)
            if p is not pierwsza:
                p["sameAs"] = pierwsza["id"]


def udzial_niesprawdzalnych(preds, statements, probki):
    """Jaka część ocenionych tez jest niesprawdzalna: {n, of, share}. Jeden mianownik dla analityka i dla każdej dziedziny:
    wszystkie ocenione tezy, także otwarte (da się je sprawdzić, tylko jeszcze nie teraz). Próbki losujemy spośród
    sprawdzalnych prognoz, więc liczymy tylko tezy mające wypowiedź w materiale ocenionym w całości."""
    calosc = [p for p in preds if not p.get("unreviewed") and (p["outcome"] != "nierozstrzygalna" or p.get("kind", "prognoza") == "prognoza")
              and any(statements[i]["sourceId"] not in probki for i in p["statementIds"])]
    niespr = sum(p["outcome"] == "nierozstrzygalna" and p.get("kind", "prognoza") == "prognoza" for p in calosc)
    return {"n": niespr, "of": len(calosc), "share": round(100 * niespr / len(calosc)) if len(calosc) >= MIN_N else None}


def bez_powtorzen(preds):
    """Ta sama teza w książce i w innym materiale autora liczy się raz: z datą i tłem pierwszej wypowiedzi, którą da się rozliczyć."""
    liczone, wynik = set(), []
    for p in sorted(preds, key=lambda p: p["firstDate"] or "9999"):
        if p["outcome"] in OUTCOME_Y and p.get("prior") is not None:
            pierwsza = p.get("sameAs") or p["id"]
            if pierwsza in liczone:
                continue
            liczone.add(pierwsza)
        wynik.append(p)
    return wynik


def punkty_smialosci(preds):
    """Suma punktów (1 − szansa w dniu wypowiedzi) sprawdzalnych tez. Scenariusz waży tyle, co jedna prognoza:
    punkty dzielą między siebie tylko te jego części, które je dostają (niesprawdzalne nie obniżają wagi pozostałych)."""
    spr = [p for p in preds if p["outcome"] != "nierozstrzygalna" and p.get("prior") is not None]
    w_scenariuszu = Counter(p["scenario"]["id"] for p in spr if p.get("scenario"))
    return sum((1 - p["prior"]) / (w_scenariuszu[p["scenario"]["id"]] if p.get("scenario") else 1) for p in spr)


def materialy_z_losu(osoba):
    """Materiały dobrane według standardu, z których oceniamy tylko wylosowane prognozy: {id materiału: numery prognoz}.
    Każdy dobór zapisuje osobny cykl (standard-<osoba>, -2, -3 …), więc czytamy wszystkie."""
    cykle = (load_json(f) or {} for f in sorted((AN / "cykle").glob(f"standard-{osoba}*.json")))
    return {m: v for c in cykle if c.get("person") == osoba for m, v in (c.get("materialy") or {}).items()}


def metrics(person, predictions, statements, sources, seed=None, wszystkie=None):
    """wszystkie: komplet wypowiedzi, gdy liczymy jedną książkę (przedrukowane w niej tezy mają cytat w innym materiale)."""
    wsz = wszystkie or statements
    preds = [p for p in predictions if p["person"] == person]
    seed = seed or person
    count = {k: sum(1 for p in preds if p["outcome"] == k) for k in OUTCOMES}
    H, M, A, O = count["sprawdzona"], count["chybiona"], count["kierunek-zgodny"], count["kierunek-niezgodny"]
    def summary(units, seed):
        adv, hit, exp = advantage(units)
        rng = random.Random(seed)
        boots = sorted(a for a in (advantage([units[rng.randrange(len(units))] for _ in units])[0] for _ in range(4000)) if a is not None) if units else []
        ci = [round(100 * boots[int(0.05 * len(boots))]), round(100 * boots[int(0.95 * len(boots)) - 1])] if boots else [None, None]
        band = pasmo(boots)
        return {"score": round(round(100 * adv, 9)) if adv is not None else None, "ci": ci, "band": band,
                "hitRate": round(100 * hit) if hit is not None else None, "expectedRate": round(100 * exp) if exp is not None else None,
                "exact": [round(100 * hit, 1), round(100 * exp, 1)] if hit is not None else None,  # z ułamkiem, żeby odejmowanie na stronie się zgadzało
                "n": sum(len(u) for u in units), "units": len(units)}
    hard = summary(scored_units(bez_powtorzen(preds), hard=True), seed + "-hard")
    liczone = [p for p in bez_powtorzen(preds) if liczy_sie(p)]
    withdir = summary(scored_units(liczone), seed)
    non_obvious = summary(scored_units([p for p in liczone if p.get("prior") is not None and p["prior"] < OBVIOUS]), seed + "-non-obvious")
    if non_obvious["n"] < MIN_N:
        non_obvious = {**non_obvious, "score": None, "ci": [None, None], "band": [None, None]}
    po_rowno = advantage(scored_units(liczone, rowno=True))[0]  # dla porównania: ten sam wynik, gdyby ranga się nie liczyła
    # główny wynik liczy tezy rozstrzygnięte (waga 1) i kierunkowe (waga ½), razy waga rangi; same rozstrzygnięte są pokazane obok
    withdir, hard = ({**x, "score": None, "ci": [None, None], "band": [None, None]} if x["n"] < MIN_N else x for x in (withdir, hard))  # garstka tez to przypadek, nie wynik
    probki = {k: x for k, x in sources.items() if x["person"] == person and x.get("probka")}
    unverifiable = udzial_niesprawdzalnych(preds, wsz, probki)
    # Brier: analityk (pewność → prawdopodobieństwo) vs. tło
    conf = {"wysoka": 0.9, "srednia": 0.75, "niska": 0.6}
    priors = [p["prior"] for p in preds if p.get("prior") is not None and p["outcome"] in OUTCOME_Y]
    moje = [x for x in sources.values() if x["person"] == person]
    full = [src for src in sources.values() if src["person"] == person and src["fullyRead"]]
    full_ids = {src["id"] for src in full}
    by_kind = {}
    for kind in ("video", "article", "book"):
        ss = [src for src in full if src["kind"] == kind]
        w = sum(src["words"] * (src.get("speakerShare") or (0.6 if kind == "video" else 1)) for src in ss)
        c = sum(src.get("statementCount", 0) for src in ss)
        by_kind[kind] = {"sources": len(ss), "analystWords": round(w), "statements": c,
                         "per100k": round(c * 100000 / w, 1) if w else None}
    W = sum(v["analystWords"] for v in by_kind.values())
    # gdy oceniamy tylko część prognoz materiału, liczymy taką samą część jego słów; inaczej próbka zaniżałaby tempo
    W_ocen = W - round(sum(src["words"] * (src.get("speakerShare") or (0.6 if src["kind"] == "video" else 1)) * (1 - src["probka"]["udzial"]) for src in full if src.get("probka")))
    C = sum(v["statements"] for v in by_kind.values())
    # śmiałość: predykcje z pełnej lektury. Wynik to odsetek tez śmiałych wśród sprawdzalnych; tempo to punkty
    # (1 − szansa w dniu wypowiedzi) na 100 tys. słów. Tempo zależy od formy materiału (krótki wywiad ma więcej prognoz
    # na słowo niż esej, nagranie albo książka), więc nie nadaje się do porównywania analityków i jest tylko informacją.
    classes = {"smiala": 0, "umiarkowana": 0, "oczywista": 0, "nieoceniona": 0, "niesprawdzalna": 0}
    z_lektury = [p for p in preds if (p["outcome"] != "nierozstrzygalna" or p.get("kind") == "prognoza")
                 and (wszystkie or statements[p["statementIds"][0]]["sourceId"] in full_ids)]
    for p in z_lektury:
        classes["niesprawdzalna" if p["outcome"] == "nierozstrzygalna" else "nieoceniona" if p.get("prior") is None
                else "smiala" if p["prior"] <= BOLD else "oczywista" if p["prior"] >= OBVIOUS else "umiarkowana"] += 1
    bold_sum = punkty_smialosci(z_lektury)
    sprawdzalne = classes["smiala"] + classes["umiarkowana"] + classes["oczywista"]
    bold_hits = [p for p in preds if p.get("prior") is not None and p["prior"] <= BOLD and p["outcome"] in OUTCOME_Y]
    return {
        "quality": {
            **withdir, "hardOnly": hard, "nonObvious": non_obvious,
            "causes": causes(preds), "unverifiable": unverifiable, "counts": count,
            "legacy": round(100 * (H + 0.5 * A + 1) / (H + M + 0.5 * (A + O) + 2)) if (H + M + A + O) else None,
            "bold": {"n": len(bold_hits), "hits": sum(1 for p in bold_hits if OUTCOME_Y[p["outcome"]][0] == 1)},
            "ranks": {k: sum(p.get("rank") == r for p in liczone) for r, k in ((2, "glowna"), (1, "uzasadniona"), (0, "mimochodem"))},
            "equalScore": round(100 * po_rowno) if po_rowno is not None and withdir["n"] >= MIN_N else None,
            "meanPrior": round(100 * sum(priors) / len(priors)) if priors else None,
        },
        "explain": wyjasnienia_razem(moje, seed + "-wyjasnienia"),
        "frequency": {"score": round(100 * classes["smiala"] / sprawdzalne) if sprawdzalne >= MIN_N else None,
                      "per100k": round(bold_sum * 100000 / W_ocen, 1) if W_ocen else None, "boldSum": round(bold_sum, 1),
                      "classes": classes, "allPer100k": round(C * 100000 / W, 1) if W else None,
                      "statements": C, "analystWords": W_ocen, "sampled": sum(1 for src in full if src.get("probka")), "byKind": by_kind},
        "predictions": len(preds),
        "kinds": {"ocenione": withdir["n"], "otwarte": sum(p["outcome"] == "otwarta" for p in preds),
                  "warunkowe": sum(p["outcome"] == "nierozstrzygalna" and p.get("kind") == "warunkowa" for p in preds),
                  "mozliwosci": sum(p.get("kind") in ("mozliwosc", "opis") for p in preds),
                  "niesprawdzalne": sum(p["outcome"] == "nierozstrzygalna" and p.get("kind") == "prognoza" for p in preds)},
        "statements": sum(1 for s in statements.values() if s["person"] == person),
        "profile": profile(seed, bez_powtorzen(preds), wsz, moje, probki),
    }


DOMAINS = {
    "rosja-ukraina": "Rosja, Ukraina i Białoruś", "usa": "USA i ich polityka", "chiny-azja": "Chiny, Tajwan i Azja",
    "bliski-wschod": "Bliski Wschód i Afryka", "europa": "Europa, UE i NATO",
    "polska-polityka": "Polska: polityka wewnętrzna", "polska-bezpieczenstwo": "Polska: bezpieczeństwo i sojusze",
    "gospodarka": "Gospodarka, energia i finanse", "inne": "Technologia, społeczeństwo i inne",
}


def causes(preds):
    wyniki = Counter(p["audit"]["causes"]["verdict"] for p in preds if p["outcome"] == "sprawdzona" and (p.get("audit") or {}).get("causes"))
    n = sum(wyniki.values())
    return {"n": n, "trafne": wyniki["trafne"], "czesciowo": wyniki["czesciowo"], "bledne": wyniki["bledne"],
            "share": round(100 * wyniki["trafne"] / n) if n >= 20 else None}
MIN_N = 8  # poniżej tylu ocenionych predykcji nie wyciągamy wniosków o dziedzinie
MIN_PRZYKLADOW_WNIOSKU = 4  # tyle prognoz musi potwierdzać wniosek
# Ile przeczących przykładów wolno na jeden potwierdzający. Trafień jest u wszystkich znacznie więcej niż pudeł, więc mocna strona wymaga więcej.
PRZECIW_NA_ZA = {"mocna-strona": 1 / 3, "warunek": 1 / 3, "powtarzany-blad": 1 / 2}


def os_czasu(osoba, predictions, statements, sources):
    """Zwarte dane do liczenia miar w wybranych latach (lib/okresy.ts). Rok prognozy to rok pierwszej wypowiedzi, rok wyjaśnień to rok materiału; 0 = bez daty.
    theses: [rok, dziedzina, trafiona (−1: bez wyniku), szansa w %, waga, scenariusz, flagi]; explain: [rok, dziedzina, [[punkty, słowa], …]]."""
    preds, moje = [p for p in predictions if p["person"] == osoba], [s for s in sources.values() if s["person"] == osoba]
    pojedyncze = {p["id"] for p in bez_powtorzen(preds)}
    probki = {s["id"] for s in moje if s.get("probka")}
    klucze, scen = list(DOMAINS), {}
    rok = lambda d: int(d[:4]) if d else 0
    dz = lambda k: klucze.index(k) if k in klucze else -1
    tezy = []
    for p in preds:
        y, w = OUTCOME_Y.get(p["outcome"], (-1, 0))
        eligible_unverifiable = p["outcome"] != "nierozstrzygalna" or p.get("kind") == "prognoza"
        flagi = (1 * (p["id"] in pojedyncze) + 2 * (not p.get("unreviewed") and eligible_unverifiable)
                 + 4 * (p["outcome"] == "nierozstrzygalna" and p.get("kind") == "prognoza")
                 + 8 * sources[statements[p["statementIds"][0]]["sourceId"]]["fullyRead"]
                 + 16 * (eligible_unverifiable and any(statements[i]["sourceId"] not in probki for i in p["statementIds"])))
        tezy.append([rok(p["firstDate"]), dz(p.get("domain")), y, None if p.get("prior") is None else round(100 * p["prior"]),
                     w * WAGA_RANGI.get(p.get("rank"), 1), scen.setdefault(p["scenario"]["id"], len(scen) + 1) if p.get("scenario") else 0, flagi])
    wyj = [[rok(s["date"]), dz(s.get("domain")), [[c["score"], c["words"]] for c in s["explain"].get("chapters", [s["explain"]])]] for s in moje if s.get("explain")]
    return {"theses": tezy, "explain": wyj}


def pasmo(boots):
    """10. i 90. centyl przewagi (w pp, z ułamkiem do układania rankingu) z posortowanych losowań."""
    return [round(100 * boots[int(0.1 * len(boots))], 1), round(100 * boots[int(0.9 * len(boots)) - 1], 1)] if boots else [None, None]


def group_summary(preds, seed):
    """Przewaga w podzbiorze predykcji, liczona jak główny wynik: twarde rozstrzygnięcia z wagą 1, kierunki z wagą ½, razy waga rangi."""
    units = scored_units(preds)
    adv, hit, exp = advantage(units)
    twarde = [p for p in preds if p["outcome"] in ("sprawdzona", "chybiona") and p.get("prior") is not None]
    ta, th, te = advantage(scored_units(twarde))
    proc = lambda x: round(100 * x) if x is not None else None
    out = {"n": sum(len(u) for u in units), "hard": len(twarde), "hardScore": proc(ta), "hardHitRate": proc(th), "hardExpectedRate": proc(te),
           "score": round(round(100 * adv, 9)) if adv is not None else None,
           "hitRate": round(100 * hit) if hit is not None else None,
           "expectedRate": round(100 * exp) if exp is not None else None, "ci": [None, None], "band": [None, None],
           "exact": [round(100 * hit, 1), round(100 * exp, 1)] if hit is not None else None}
    if len(units) >= 3:
        rng = random.Random(seed)
        boots = sorted(x for x in (advantage([units[rng.randrange(len(units))] for _ in units])[0] for _ in range(2000)) if x is not None)
        out["band"] = pasmo(boots)
        out["ci"] = [round(100 * boots[int(0.05 * len(boots))]), round(100 * boots[int(0.95 * len(boots)) - 1])]
    return out


def domain_extras(key, sub, zrodla, seed):
    """Jakość wyjaśnień i śmiałość w jednej dziedzinie (do rankingu w kategorii). Materiał należy do dziedziny, z której jest najwięcej jego prognoz."""
    w = wyjasnienia_razem([s for s in zrodla if s.get("domain") == key], f"{seed}-{key}-wyjasnienia")
    szanse = [p["prior"] for p in sub if p.get("prior") is not None and p["outcome"] != "nierozstrzygalna"]
    smiale = sum(x <= BOLD for x in szanse)
    return {"explain": {k: w[k] for k in ("score", "ci", "n")},
            "bold": {"n": smiale, "of": len(szanse), "share": round(100 * smiale / len(szanse)) if len(szanse) >= MIN_N else None}}


def profile(person, preds, statements, zrodla=(), probki=()):
    """Jakie predykcje stawia analityk (dziedziny, typy, pewność, śmiałość) i gdzie się sprawdzają."""
    preds = [p for p in preds if p["outcome"] != "nierozstrzygalna" or p.get("kind") == "prognoza"]
    first = {p["id"]: statements[p["statementIds"][0]] for p in preds}
    graded = [p for p in preds if not p.get("unreviewed")]
    by_domain = []
    for key, label in DOMAINS.items():
        sub = [p for p in graded if p.get("domain") == key]
        if not sub:
            continue
        g = group_summary(sub, f"{person}-{key}")
        by_domain.append({"key": key, "label": label, "predictions": len(sub),
                          "share": round(100 * len(sub) / len(graded)),
                          "unverifiable": udzial_niesprawdzalnych(sub, statements, probki)["share"],
                          **g, "enough": g["n"] >= MIN_N, **domain_extras(key, sub, zrodla, person)})
    by_domain.sort(key=lambda d: -d["predictions"])
    unclassified = sum(1 for p in graded if not p.get("domain"))

    def dist(values, keys):
        return {k: sum(1 for v in values if v == k) for k in keys}

    types = dist([first[p["id"]].get("type") for p in graded], ["prognoza", "warunkowa", "scenariusz", "ostrzezenie"])
    certainty = dist([first[p["id"]].get("certainty") for p in graded], ["wysoka", "srednia", "niska", "brak"])
    buckets = []
    tiers = [("smiala", "Śmiałe (szansa ≤ 35%)", lambda x: x <= BOLD),
             ("umiarkowana", "Umiarkowane (35–80%)", lambda x: BOLD < x < OBVIOUS),
             ("oczywista", "Oczywiste (≥ 80%)", lambda x: x >= OBVIOUS)]
    for key, label, test in tiers:
        sub = [p for p in graded if p.get("prior") is not None and test(p["prior"])]
        g = group_summary(sub, f"{person}-{key}")
        buckets.append({"key": key, "label": label, "predictions": len(sub), **g, "enough": g["n"] >= MIN_N})
    horizon = dist([("termin" if (first[p["id"]].get("clarity") or {}).get("termin", [False])[0] else "bez-terminu") for p in graded],
                   ["termin", "bez-terminu"])
    ok = [d for d in by_domain if d["enough"] and d["score"] is not None]
    razem = group_summary(graded, f"{person}-direction")
    return {"total": {**razem, "predictions": len(graded), "enough": razem["n"] >= MIN_N}, "domains": by_domain, "unclassified": unclassified, "types": types, "certainty": certainty,
            "boldness": buckets, "horizon": horizon, "graded": len(graded),
            "best": max(ok, key=lambda d: d["score"])["key"] if ok else None,
            "worst": min(ok, key=lambda d: d["score"])["key"] if len(ok) > 1 else None}


if __name__ == "__main__":
    build()
    sys.exit(0)
