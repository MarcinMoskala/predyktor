#!/usr/bin/env python3
"""Dodaje do Predyktora nowego analityka na Twojej subskrypcji Claude albo ChatGPT.

  python3 scripts/nowy_analityk.py "Jan Kowalski"                   # cały potok, można przerwać i wznowić
  python3 scripts/nowy_analityk.py "Jan Kowalski" --silnik codex    # ChatGPT przez Codex CLI
  python3 scripts/nowy_analityk.py "Jan Kowalski" --lista linki.txt # własna lista adresów zamiast wyszukanej
  python3 scripts/nowy_analityk.py "Jan Kowalski" --krok pr         # wyślij gotową analizę jako pull request
  python3 scripts/nowy_analityk.py --sprawdz                        # kontrola wkładów (to samo robi CI)

Kroki: materialy → pobierz → wypowiedzi → grupy → ocena → szanse → dane → pr. Skrypt pomija to, co już zrobione.

Co wchodzi do repozytorium: metadane materiałów, cytaty z krótkim kontekstem, predykcje i ślepe oceny.
Pełne teksty zostają tylko u Ciebie (korpus/), bo to cudze utwory.
"""
import argparse
import concurrent.futures as cf
import datetime
import hashlib
import html.parser
import ipaddress
import json
import random
import re
import socket
import subprocess
import sys
import threading
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import rejestr  # noqa: E402
import silnik as ai  # noqa: E402
import szanse  # noqa: E402
import rangi  # noqa: E402
import wyjasnienia  # noqa: E402

AN, KORPUS = ROOT / "lib/analiza", ROOT / "korpus"
PROMPTY = ROOT / "scripts/prompty"
KROKI = ["materialy", "pobierz", "wypowiedzi", "grupy", "ocena", "szanse", "dane", "pr"]
ROZSTRZYGNIETE = {"sprawdzona", "chybiona", "kierunek-zgodny", "kierunek-niezgodny"}
REPO = "MarcinMoskala/predyktor"
UA = f"Predyktor/1.0 (+https://github.com/{REPO})"
MIN_MATERIALOW = 10  # mniej nie daje obrazu analityka
KONTROLNE = 2  # tyle już ocenionych tez dokładamy do każdej porcji: sprawdzają oceniającego i mieszają autorów
DZIS = datetime.date.today().isoformat()


def z():
    """zbuduj.py wczytany na nowo (lista osób zależy od plików w lib/analiza/osoby)."""
    sys.modules.pop("zbuduj", None)
    import zbuduj
    return zbuduj


def load(p, default=None):
    return json.loads(Path(p).read_text(encoding="utf-8")) if Path(p).exists() else default


def save(p, x):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def ascii_(t):
    t = t.lower().translate(str.maketrans("ł", "l"))
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def prompt(nazwa, **pola):
    t = (PROMPTY / f"{nazwa}.txt").read_text(encoding="utf-8")
    for k, v in pola.items():
        t = t.replace("{" + k + "}", str(v))
    return t


class Wklad:
    """Wszystkie pliki jednego analityka – żaden nie jest wspólny, więc wkłady nie kolidują."""

    def __init__(self, nazwa, a):
        self.nazwa, self.id, self.a = " ".join(nazwa.split()), ascii_(nazwa), a
        self.profil = AN / "osoby" / f"{self.id}.json"
        self.zrodla = AN / "zrodla" / f"{self.id}.jsonl"
        self.wyp = AN / "wypowiedzi" / self.id
        self.pred = AN / "predykcje" / f"{self.id}.json"
        self.scen = AN / "predykcje" / f"scenariusze-{self.id}.json"
        self.slepe = AN / "predykcje/slepe" / f"{self.id}.json"
        self.szanse = AN / "predykcje/szanse" / f"{self.id}.json"
        self.rangi = AN / "predykcje/rangi" / f"{self.id}.json"
        self.wyjasnienia = AN / "wyjasnienia" / f"{self.id}.json"
        self.kont = AN / "konteksty" / f"{self.id}.json"
        self.korpus = KORPUS / self.id
        self.lista = self.korpus / "materialy.json"

    def pliki(self):
        return [p for p in (self.profil, self.zrodla, self.wyp, self.pred, self.scen, self.slepe, self.szanse, self.rangi, self.wyjasnienia, self.kont) if p.exists()]

    def zadanie(self, *args, **kw):
        a = self.a
        return ai.zadanie(a.silnik, *args, model=a.model, effort=a.effort, **kw)

    def indeks(self):
        return [json.loads(l) for l in self.zrodla.read_text(encoding="utf-8").splitlines() if l.strip()] if self.zrodla.exists() else []

    def maska(self):
        """Wyrażenie usuwające nazwisko (z odmianą) i nazwy zdradzające autora."""
        czesci = self.nazwa.split()
        wz = [rf"\b{re.escape(c[:-1] if len(c) > 4 else c)}\w{{0,5}}\b" for c in czesci[1:] or czesci]
        wz = [rf"(?:\b{re.escape(czesci[0][:-1])}\w{{0,4}}\s+)?{w}" for w in wz]
        wz += [re.escape(m) for m in (load(self.profil, {}).get("maskuj") or []) if len(m) > 3]
        return re.compile("|".join(wz), re.I)


# ---------- 1. materiały ----------
def krok_materialy(w):
    if w.lista.exists():
        return
    def sprawdz(r):
        if r.get("publiczny") is False:
            return []
        b = [f"brak pola {k}" for k in ("bio", "materialy") if not r.get(k)]
        for i, m in enumerate(r.get("materialy") or []):
            if not str(m.get("url", "")).startswith("http") or m.get("kind") not in ("article", "video"):
                b.append(f"materiał {i}: zły url lub kind")
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(m.get("date"))):
                b.append(f"materiał {i}: data musi mieć format YYYY-MM-DD")
        return b
    ile = w.a.materialow
    p = prompt("materialy", NAZWA=w.nazwa, DZIS=DZIS, ILE=ile)
    if w.a.lista:
        adresy = re.findall(r"https?://\S+", Path(w.a.lista).read_text(encoding="utf-8"))
        p += "\n\nLISTA JEST JUŻ WYBRANA. Nie szukaj innych materiałów, uzupełnij tylko dane dla tych adresów:\n" + "\n".join(adresy)
    print(f"Szukam materiałów ({w.a.silnik}); to potrwa kilka minut…")
    r, bledy = w.zadanie(p, {}, "materialy.json", sprawdz, siec=True)
    if bledy:
        sys.exit("Nie udało się przygotować listy materiałów:\n- " + "\n- ".join(bledy[:10]))
    if r.get("publiczny") is False:
        sys.exit(f"{w.nazwa}: nie znaleziono publicznych prognoz. Predyktor ocenia tylko osoby, które stawiają je publicznie pod nazwiskiem.")
    widz, mat = set(), []
    for m in r["materialy"]:
        if m["url"] not in widz:
            widz.add(m["url"])
            mat.append(m)
    save(w.profil, {"id": w.id, "name": w.nazwa, "bio": r["bio"], "maskuj": r.get("maskuj") or []})
    save(w.lista, mat)
    print(f"\n{w.nazwa}: {r['bio']}")
    for m in mat:
        print(f"  {m['date']}  {m['kind']:7}  {m.get('title', '')[:70]}  {m['url']}")
    print(f"\nSprawdź, czy to właściwa osoba i jej własne teksty. Listę możesz poprawić w {w.lista.relative_to(ROOT)}.")
    if not zgoda(w, "Pobrać te materiały?"):
        sys.exit("Przerwano. Popraw listę i uruchom to samo polecenie, żeby kontynuować.")


def zgoda(w, pytanie):
    if w.a.tak:
        return True
    try:
        return input(pytanie + " [t/N] ").strip().lower() in ("t", "tak", "y", "yes")
    except EOFError:
        return False


# ---------- 2. pobieranie ----------
class Tekst(html.parser.HTMLParser):
    """Akapity ze strony: z <article>, w razie braku z <main>, na końcu z całego dokumentu."""
    POMIN = {"script", "style", "nav", "aside", "footer", "header", "form", "button", "noscript", "svg", "figcaption", "iframe"}
    BLOK = {"p", "h1", "h2", "h3", "h4", "li", "blockquote", "div", "br"}
    SMIECI = re.compile(r"cookie|consent|gdpr|rodo|cmplz|newsletter|related|comment|komentarz|share|social|menu|sidebar|breadcrumb|popup|modal|banner|advert|promo", re.I)
    PUSTE = {"br", "img", "hr", "input", "meta", "link", "source", "wbr", "area", "base", "col", "embed", "track", "param"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stos, self.akapity, self.buf = [], {"article": [], "main": [], "": []}, []

    def _koniec(self):
        t = " ".join("".join(self.buf).split())
        self.buf = []
        if len(t.split()) >= 4 and not self._smiec():
            for k in ("article", "main"):
                if any(x == k for x, _ in self.stos):
                    self.akapity[k].append(t)
            self.akapity[""].append(t)

    def _smiec(self):
        return any(zly for _, zly in self.stos)

    def handle_starttag(self, tag, attrs):
        if tag in self.BLOK or tag in self.POMIN:
            self._koniec()
        if tag not in self.PUSTE:
            opis = " ".join(v or "" for k, v in attrs if k in ("class", "id", "role"))
            self.stos.append((tag, tag in self.POMIN or (tag not in ("html", "body", "article", "main") and bool(self.SMIECI.search(opis)))))

    def handle_endtag(self, tag):
        if tag in self.BLOK or tag in self.POMIN or tag in ("article", "main", "body"):
            self._koniec()
        if any(x == tag for x, _ in self.stos):
            while self.stos.pop()[0] != tag:
                pass

    def handle_data(self, d):
        if not self._smiec():
            self.buf.append(d)

    def tekst(self):
        self._koniec()
        for k in ("article", "main", ""):
            if sum(len(x.split()) for x in self.akapity[k]) >= 250:
                return "\n\n".join(self.akapity[k])
        return ""


def publiczny_adres(url):
    u = urllib.parse.urlparse(url)
    if u.scheme not in ("http", "https") or not u.hostname:
        return False
    try:
        return all(ipaddress.ip_address(i[4][0]).is_global for i in socket.getaddrinfo(u.hostname, None))
    except (socket.gaierror, ValueError):
        return False


class TylkoPubliczne(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not publiczny_adres(newurl):
            raise urllib.error.URLError("przekierowanie pod niepubliczny adres")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def pobierz_artykul(url):
    if not publiczny_adres(url):
        raise ValueError("adres nie jest publiczną stroną")
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    with urllib.request.build_opener(TylkoPubliczne).open(req, timeout=40) as r:
        if "html" not in (r.headers.get("Content-Type") or ""):
            raise ValueError("to nie jest strona HTML")
        surowe, kod = r.read(8_000_000), r.headers.get_content_charset()
    kod = kod or (re.search(rb'charset=["\']?([\w-]+)', surowe[:4000]) or [None, b"utf-8"])[1].decode()
    p = Tekst()
    p.feed(surowe.decode(kod, errors="replace"))
    return p.tekst()


def krok_pobierz(w):
    juz = {r["url"] for r in w.indeks()}
    wpisy, odmowa, pominiete = w.indeks(), set(), []
    yt_stop = False
    for m in load(w.lista, []):
        url = m["url"]
        host = urllib.parse.urlparse(url).hostname or ""
        vid = re.search(r"(?:v=|youtu\.be/|/live/|/shorts/)([\w-]{11})", url) if m["kind"] == "video" else None
        if m["kind"] == "video":
            if not vid:
                pominiete.append((url, "nie rozpoznano filmu YouTube"))
                continue
            if (KORPUS / "youtube" / w.id / f"{vid[1]}.json").exists() or yt_stop:
                continue
            r = subprocess.run([sys.executable, str(ROOT / "scripts/yt_pobierz.py"), w.id, vid[1]], capture_output=True, text=True)
            if r.returncode == 2:
                yt_stop = True
                print("  YouTube ogranicza pobieranie. Nie obchodzimy blokad: uruchom skrypt ponownie za kilka godzin albo jutro.")
            elif not (KORPUS / "youtube" / w.id / f"{vid[1]}.json").exists():
                pominiete.append((url, (r.stdout + r.stderr).strip()[-120:] or "brak polskich napisów"))
            time.sleep(20)
            continue
        if url in juz or host in odmowa:
            continue
        try:
            t = pobierz_artykul(url)
        except urllib.error.HTTPError as e:
            pominiete.append((url, f"HTTP {e.code}"))
            if e.code in (401, 403, 429):
                odmowa.add(host)  # serwis nie życzy sobie automatów – nie ponawiamy
            continue
        except Exception as e:  # sieć bywa różna; jeden zły adres nie przerywa pracy
            pominiete.append((url, str(e)[:120]))
            continue
        if not t:
            pominiete.append((url, "za mało tekstu (paywall albo strona bez treści)"))
            continue
        aid = hashlib.sha1(url.encode()).hexdigest()[:20]
        w.korpus.mkdir(parents=True, exist_ok=True)
        (w.korpus / f"{aid}.txt").write_text(t, encoding="utf-8")
        wpisy.append({"id": aid, "person": w.nazwa, "title": m.get("title") or url, "url": url, "date": m["date"],
                      "source": m.get("publisher") or host, "status": "public_text", "file": f"{w.id}/{aid}.txt"})
        w.zrodla.parent.mkdir(parents=True, exist_ok=True)
        w.zrodla.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in wpisy), encoding="utf-8")
        print(f"  pobrano: {m.get('title', url)[:80]} ({len(t.split())} słów)")
        time.sleep(2)
    if (KORPUS / "youtube" / w.id).exists():
        subprocess.run([sys.executable, str(ROOT / "scripts/yt_tekst.py"), w.id], capture_output=True)
    for u, d in pominiete:
        print(f"  pominięto: {u} – {d}")


# ---------- 3. wypowiedzi ----------
def materialy_do_lektury(w):
    rejestr.powtorki()
    out, zrobione = [], rejestr.przeczytane()  # także to samo nagranie pod innym adresem
    for r in w.indeks():
        f = KORPUS / r["file"]
        if f.exists() and r["id"] not in zrobione:
            out.append((r["id"], "article", r["date"], r["title"], f.read_text(encoding="utf-8")))
    for f in sorted((KORPUS / "youtube" / w.id / "txt").glob("*.txt")):
        if f.stem not in zrobione:
            m = load(KORPUS / "youtube" / w.id / f"{f.stem}.json")
            out.append((f.stem, "video", m["date"], m["title"], f.read_text(encoding="utf-8")))
    return out


def krok_wypowiedzi(w):
    b = z()
    indeks = b.load_index()
    lock = threading.Lock()

    def bledy_rekordu(sid, kind, s):
        e = [f"brak pola {k}" for k in ("quote", "claim", "topic") if not s.get(k)]
        if s.get("type") not in ("prognoza", "warunkowa", "scenariusz", "ostrzezenie"):
            e.append("zły type")
        if s.get("certainty") not in ("wysoka", "srednia", "niska", "brak"):
            e.append("zła certainty")
        q = str(s.get("quote") or "")
        if len(q.split()) < 4:  # sama litera „x” też jest gdzieś w tekście, więc porównanie z plikiem jej nie wyłapie
            e.append("cytat za krótki: skopiuj pełne zdanie; jeśli tekst jest pomieszany (kolumny z PDF), nie zapisuj wypowiedzi")
        if len(q) > 900 and q.find(q[:28], 28) > 0:  # to samo zdanie w zajawce i w tekście skleja się w jeden cytat na pół artykułu
            e.append("cytat zaczyna się w zajawce, a kończy w tekście: podaj tylko fragment z jednego miejsca")
        cl = s.get("clarity") or {}
        e += [f"clarity.{k} musi być [true/false, uzasadnienie]" for k in b.CRITERIA
              if not (isinstance(cl.get(k), list) and len(cl[k]) == 2 and isinstance(cl[k][0], bool))]
        if not e:
            with lock:
                ctx = b.video_context(w.id, sid, s["quote"], None) if kind == "video" else b.article_context(indeks[sid]["file"], s["quote"])
            if not ctx or ctx.get("exact") is False:
                e.append("cytat nie jest dosłownym fragmentem tekstu")
        return e

    porcje, cur, n = [], [], 0
    for m in materialy_do_lektury(w):
        ile = len(m[4].split())
        if cur and (n + ile > 14000 or len(cur) >= 6):
            porcje.append(cur)
            cur, n = [], 0
        cur.append(m)
        n += ile
    if cur:
        porcje.append(cur)
    if not porcje:
        return
    print(f"Lektura: {sum(map(len, porcje))} materiałów w {len(porcje)} zleceniach")

    def jedna(porcja):
        pliki = {"instrukcja.md": (ROOT / "docs/instrukcja-ekstrakcji.md").read_text(encoding="utf-8"),
                 "lista.txt": "\n".join(f"sourceId: {s} | plik: {s}.txt | rodzaj: {k} | data: {d} | tytuł: {t}" for s, k, d, t, _ in porcja)}
        pliki.update({f"{s}.txt": tx for s, _, _, _, tx in porcja})
        rodzaj = {s: k for s, k, *_ in porcja}

        def sprawdz(r):
            e = [f"brak materiału {s}" for s in rodzaj if not isinstance((r.get(s) or {}).get("statements"), list)]
            for s in rodzaj:
                for i, x in enumerate((r.get(s) or {}).get("statements") or []):
                    e += [f"{s} #{i}: {p} („{str(x.get('quote'))[:60]}”)" for p in bledy_rekordu(s, rodzaj[s], x)]
            return e
        r, _ = w.zadanie(prompt("wypowiedzi", NAZWA=w.nazwa), pliki, "wynik.json", sprawdz)
        zap = odrz = 0
        for s in rodzaj:
            rec = (r or {}).get(s)
            if not isinstance((rec or {}).get("statements"), list):
                print(f"  {s}: brak wyniku, spróbuję przy następnym uruchomieniu")
                continue
            dobre = [x for x in rec["statements"] if not bledy_rekordu(s, rodzaj[s], x)]
            odrz += len(rec["statements"]) - len(dobre)
            zap += len(dobre)
            if rodzaj[s] == "article":
                dobre = [dict(x, time=None) for x in dobre]
            try:
                udzial = min(max(float(rec.get("speakerShare") or 1), 0.01), 1)
            except (TypeError, ValueError):
                udzial = 1
            save(w.wyp / f"{s}.json", {"sourceId": s, "kind": rodzaj[s], "person": w.id, "speakerShare": udzial,
                                       "notes": rec.get("notes") or "", "statements": dobre, "model": ("claude" if w.a.silnik == "kolejka" else w.a.silnik) + (":" + w.a.model if w.a.model else "")})
        print(f"  {len(porcja)} materiałów: {zap} wypowiedzi, odrzucono {odrz}", flush=True)
    rownolegle(w, jedna, porcje)


def rownolegle(w, f, porcje):
    with cf.ThreadPoolExecutor(w.a.rownolegle) as ex:
        fut = [ex.submit(f, p) for p in porcje]
        try:
            for x in cf.as_completed(fut):
                x.result()
        except ai.LimitSubskrypcji:
            for x in fut:
                x.cancel()
            raise


def wypowiedzi(w):
    daty = {r["id"]: r["date"] for r in w.indeks()}
    out = {}
    for f in sorted(w.wyp.glob("*.json")):
        r = load(f)
        data = daty.get(r["sourceId"]) or (load(KORPUS / "youtube" / w.id / f"{f.stem}.json") or {}).get("date")
        for i, s in enumerate(r["statements"]):
            out[f"{r['sourceId']}--{i}"] = {**s, "date": data}
    return out


# ---------- 4. predykcje i scenariusze ----------
def krok_grupy(w):
    if w.pred.exists():
        return
    st = wypowiedzi(w)
    if not st:
        sys.exit("Brak wypowiedzi prognostycznych – nie ma czego oceniać.")
    wej = "\n".join(" | ".join(str(x or "").replace("\n", " ") for x in (i, s["date"], s["topic"], s["type"], s["certainty"], s["claim"], s.get("horizon"), s["quote"]))
                    for i, s in sorted(st.items(), key=lambda x: x[1]["date"] or ""))

    def sprawdz(r):
        e, uzyte, ids = [], [], []
        for g in r.get("predykcje") or []:
            ids.append(g.get("id"))
            uzyte += g.get("statementIds") or []
            if not (g.get("title") and g.get("claim") and g.get("statementIds")):
                e.append(f"predykcja {g.get('id')}: brak title, claim albo statementIds")
        e += [f"nieznana wypowiedź {i}" for i in uzyte if i not in st]
        e += [f"wypowiedź {i} bez predykcji" for i in st if i not in uzyte]
        e += [f"wypowiedź {i} w kilku predykcjach" for i in {i for i in uzyte if uzyte.count(i) > 1}]
        e += [f"powtórzone id {i}" for i in {i for i in ids if ids.count(i) > 1}]
        return e
    print(f"Grupuję {len(st)} wypowiedzi w predykcje…")
    r, bledy = w.zadanie(prompt("grupy"), {"wypowiedzi.txt": wej}, "wynik.json", sprawdz)
    if bledy:
        sys.exit("Grupowanie nie przeszło kontroli (uruchom ponownie):\n- " + "\n- ".join(bledy[:10]))
    pelne = lambda i: f"{w.id}-{ascii_(i)}"[:90]
    out = [{"id": pelne(g["id"]), "title": g["title"], "claim": g["claim"], "topic": g.get("topic"), "horizon": g.get("horizon"),
            "statementIds": g["statementIds"], "statementNotes": g.get("stances") or {}, "outcome": "otwarta",
            "outcomeNote": "Czeka na ślepą ocenę.", "evidence": [], "outcomeDate": None, "unreviewed": True} for g in r["predykcje"]]
    znane = {p["id"] for p in out}
    wziete, sc = set(), []
    for s in r.get("scenariusze") or []:
        ids = [i for i in dict.fromkeys(pelne(p) for p in s.get("predykcje") or []) if i in znane and i not in wziete]
        if len(ids) > 1:
            wziete |= set(ids)
            sc.append({"id": ascii_(s["id"]), "opis": s.get("opis") or "", "predykcje": ids})
    save(w.pred, {"person": w.id, "predictions": out})
    save(w.scen, {"scenariusze": sc})
    print(f"  {len(out)} predykcji, {len(sc)} scenariuszy")


# ---------- 5. ślepa ocena ----------
def bledy_oceny(r, b):
    e = []
    oc = r.get("outcome")
    if oc not in b.OUTCOMES:
        return ["outcome spoza listy"]
    if not r.get("thesis") or not r.get("outcomeNote"):
        e.append("brak thesis albo outcomeNote")
    if oc in ROZSTRZYGNIETE and not any(str(x.get("url", "")).startswith("http") for x in r.get("evidence") or []):
        e.append(f"{oc} wymaga źródła faktu w evidence")
    if oc != "nierozstrzygalna" and not (isinstance(r.get("prior"), (int, float)) and 0.01 <= r["prior"] <= 0.99):
        e.append("prior musi być liczbą 0.01–0.99")
    if r.get("domain") not in b.DOMAINS:
        e.append("domain spoza listy")
    return e


def krok_ocena(w):
    b, st, maska = z(), wypowiedzi(w), w.maska()
    stan = load(w.slepe, {"oceniajacy": w.a.silnik, "data": DZIS, "kontrola": [], "oceny": {}})
    do = [p for p in load(w.pred)["predictions"] if p["id"] not in stan["oceny"]]
    if not do:
        return
    dane = load(ROOT / "lib/dane/predyktor.json")
    wzor = [p for p in dane["predictions"] if p["person"] != w.id and p["outcome"] in ROZSTRZYGNIETE and p.get("thesis") and p.get("evidence")]
    rnd = random.Random()
    rnd.shuffle(do)
    zatarte = lambda t: maska.sub("[analityk]", str(t or "").replace("\n", " "))
    wspolna = re.compile(r"\b(Bartosia|Wojczal|Dymk|Dymek|Jeżowsk|Budzisz|Sykulsk|Szewk|Radziejewsk|Jurasz|Koziej)\w*")

    def blok(nr, p, cyt):
        return (f"### {nr}\nPYTANIE: {wspolna.sub('[analityk]', zatarte(p.get('question') or p['title']))}\nHORYZONT: {zatarte(p.get('horizon')) or 'brak'}\n" +
                "\n".join(f"- {s['date']} | pewność: {s.get('certainty') or 'brak'} | typ: {s['type']} | teza: {wspolna.sub('[analityk]', zatarte(s['claim']))} | "
                          f"cytat: „{wspolna.sub('[analityk]', zatarte(s['quote']))}”" for s in cyt) + "\n")
    porcje = []
    for i in range(0, len(do), 8):
        mapa = [("nowa", p, [st[s] for s in p["statementIds"] if s in st]) for p in do[i:i + 8]]
        mapa += [("kontrolna", p, [dane["statements"][s] for s in p["statementIds"]]) for p in rnd.sample(wzor, min(KONTROLNE, len(wzor)))]
        rnd.shuffle(mapa)
        porcje.append({f"P{j + 1:02d}": m for j, m in enumerate(mapa)})
    wzorzec = (AN / "slepa/prompt.txt").read_text(encoding="utf-8")
    wzorzec = re.sub(r"NARZĘDZIA: WebSearch jest odroczony[^\n]*? potem używaj WebSearch\.", "NARZĘDZIA: masz wyszukiwarkę; otwieraj źródła.", wzorzec)
    wzorzec = re.sub(r"Walidacja Pythonem na koniec:", "Na koniec sprawdź:", wzorzec)
    pol = (wzorzec + (PROMPTY / "ocena-dodatek.txt").read_text(encoding="utf-8")).replace("{PORCJA}", "porcja.txt").replace("{WYJSCIE}", "wynik.json").replace("{DZIS}", DZIS)
    print(f"Ślepa ocena: {len(do)} predykcji w {len(porcje)} porcjach (oceniający nie zna autora; to najdłuższy krok)")
    lock = threading.Lock()

    def jedna(porcja):
        def sprawdz(r):
            e = [f"brak {n}" for n in porcja if n not in r]
            for n in porcja:
                e += [f"{n}: {x}" for x in (bledy_oceny(r[n], b) if isinstance(r.get(n), dict) else [])]
            return e
        tresc = "\n".join(blok(n, p, c) for n, (_, p, c) in porcja.items())
        r, _ = w.zadanie(pol, {"porcja.txt": tresc}, "wynik.json", sprawdz, siec=True)
        dobre = 0
        with lock:
            for n, (rodzaj, p, _) in porcja.items():
                o = (r or {}).get(n)
                if not isinstance(o, dict) or bledy_oceny(o, b):
                    continue
                if rodzaj == "kontrolna":
                    stan["kontrola"].append({"id": p["id"], "wzorzec": p["outcome"], "ocena": o["outcome"]})
                    continue
                dobre += 1
                stan["oceny"][p["id"]] = {
                    "person": w.id, "thesis": o["thesis"].strip(), "outcome": o["outcome"], "outcomeNote": o["outcomeNote"].strip(),
                    "outcomeDate": o.get("outcomeDate"), "domain": o["domain"],
                    "evidence": [{"title": e.get("title") or e["url"], "url": e["url"]} for e in o.get("evidence") or [] if str(e.get("url", "")).startswith("http")],
                    "prior": None if o["outcome"] == "nierozstrzygalna" else o["prior"], "priorConfidence": o.get("priorConfidence"),
                    "priorContext": o.get("priorContext") or "",
                    "priorReference": [e for e in o.get("priorReference") or [] if str(e.get("url", "")).startswith("http")], "searched": True}
            save(w.slepe, stan)
        print(f"  oceniono {dobre} predykcji (razem {len(stan['oceny'])})", flush=True)
    rownolegle(w, jedna, porcje)
    zostalo = len(load(w.pred)["predictions"]) - len(stan["oceny"])
    if zostalo:
        sys.exit(f"Bez poprawnej oceny zostało {zostalo} predykcji. Uruchom to samo polecenie jeszcze raz.")


def tezy_do_szans(w):
    """Tezy z rozstrzygalnym wynikiem w postaci, jakiej potrzebuje szanse.py (nazwisko zatarte, wyniku szacujący nie dostaje)."""
    st, maska, oc = wypowiedzi(w), w.maska(), load(w.slepe, {"oceny": {}})["oceny"]
    st = {i: {**s, "quote": maska.sub("[autor]", s["quote"])} for i, s in st.items()}
    out = {}
    for p in load(w.pred)["predictions"]:
        o, daty = oc.get(p["id"]), sorted(st[s]["date"] for s in p["statementIds"] if s in st and st[s]["date"])
        if o and o["outcome"] != "nierozstrzygalna" and daty:
            out[p["id"]] = {"id": p["id"], "person": w.id, "thesis": o["thesis"], "horizon": p.get("horizon"), "firstDate": daty[0],
                            "statementIds": sorted((s for s in p["statementIds"] if s in st), key=lambda s: st[s]["date"] or "9999")}
    return out, st


def krok_szanse(w):
    tz, st = tezy_do_szans(w)
    print(f"Szanse w dniu wypowiedzi: {len(tz)} tez, szacujący nie zna wyniku ani autora")
    szanse.oszacuj(tz, st, w.zadanie, w.a.rownolegle)


def zgodnosc(stan):
    k = stan.get("kontrola") or []
    if not k:
        return None
    strona = {"sprawdzona": 1, "kierunek-zgodny": 1, "chybiona": -1, "kierunek-niezgodny": -1}
    return {"n": len(k), "ta_sama": sum(x["wzorzec"] == x["ocena"] for x in k),
            "odwrotna": sum(strona[x["wzorzec"]] == -strona.get(x["ocena"], 0) for x in k)}


# ---------- 6. dane strony i kontrola ----------
def dodaj_rangi(w):
    """Które z rozliczonych prognoz były główną tezą materiału, a które padły mimochodem. Wymaga zbudowanych danych i zmienia wagi, więc potem dane buduje się jeszcze raz."""
    d = load(ROOT / "lib/dane/predyktor.json")
    rangi.ocen(rangi.tezy(d, w.id), d, w.zadanie, w.a.rownolegle)


def dodaj_wyjasnienia(w):
    """Jak autor uzasadnia główne tezy w każdym przeczytanym materiale."""
    wyjasnienia.ocen(load(ROOT / "lib/dane/predyktor.json"), [w.id], wyjasnienia.Teksty(KORPUS), w.zadanie, w.a.rownolegle)


def krok_dane(w):
    b = z()
    for d in (w.pred, w.slepe):
        if not d.exists():
            sys.exit(f"Brakuje {d.relative_to(ROOT)} – wykonaj najpierw wcześniejsze kroki.")
    b.build()
    dodaj_rangi(w)
    dodaj_wyjasnienia(w)
    b.build()
    bledy = sprawdz_osobe(w.id)
    if bledy:
        sys.exit("Kontrola wkładu znalazła błędy:\n- " + "\n- ".join(bledy[:20]))
    print("\nKontrola przeszła.", raport(w))
    print(f"Obejrzyj wynik: npm ci && npm run dev, potem http://localhost:3000/analitycy/{w.id}")
    print(f'Gdy wszystko się zgadza: python3 scripts/nowy_analityk.py "{w.nazwa}" --krok pr')


def raport(w):
    b = z()
    b.build()
    oc = [p["outcome"] for p in load(ROOT / "lib/dane/predyktor.json")["predictions"] if p["person"] == w.id]
    k = zgodnosc({"kontrola": [x for f in w.slepe.parent.glob(f"{w.id}*.json") for x in load(f).get("kontrola") or []]})
    t = f"{w.nazwa}: {len(list(w.wyp.glob('*.json')))} materiałów, {len(oc)} predykcji (" + ", ".join(f"{o}: {oc.count(o)}" for o in dict.fromkeys(sorted(oc))) + ")."
    if k:
        t += f" Tezy kontrolne: ten sam wynik {k['ta_sama']}/{k['n']}, przeciwny {k['odwrotna']}/{k['n']}."
    return t


def sprawdz_osobe(oid):
    """Kontrola wkładu bez dostępu do pełnych tekstów – uruchamia ją też CI w każdym pull requeście."""
    b, e = z(), []
    prof = load(AN / "osoby" / f"{oid}.json", {})
    if prof.get("id") != oid or not prof.get("name") or not prof.get("bio"):
        e.append(f"osoby/{oid}.json: wymagane id (jak nazwa pliku), name i bio")
    kon = load(AN / "konteksty" / f"{oid}.json", {"contexts": {}, "sources": {}})
    zrodla = b.load_index()
    st = {}
    st_pliki = sorted((AN / "wypowiedzi" / oid).glob("*.json"))
    pr = (load(AN / "predykcje" / f"{oid}.json") or {"predictions": []})["predictions"]
    uz = [s for p in pr for s in p["statementIds"]]
    wycofane = {**load(AN / "predykcje/nie-prognoza.json", {}), **load(AN / "predykcje/nie-ten-mowca.json", {})}
    na_stronie = set(uz) - set(wycofane)  # reszta wypowiedzi czeka na ocenę i nie jest publikowana
    for f in st_pliki:
        r = load(f)
        if r.get("person") != oid or r.get("sourceId") != f.stem:
            e.append(f"{f.name}: zła osoba albo sourceId")
        if r.get("kind") == "article" and zrodla.get(f.stem, {}).get("person") != prof.get("name"):
            e.append(f"{f.name}: brak metadanych materiału w zrodla/{oid}.jsonl")
        if not 0 < float(r.get("speakerShare") or 0) <= 1:
            e.append(f"{f.name}: speakerShare poza (0, 1]")
        for i, s in enumerate(r["statements"]):
            sid = f"{f.stem}--{i}"
            st[sid] = s
            if sid not in na_stronie:
                continue
            c = kon["contexts"].get(sid)
            if not c:
                e.append(f"{sid}: brak kontekstu cytatu (uruchom krok dane)")
            elif b.norm(s["quote"]) not in b.norm(" ".join(c[k] for k in ("before", "paragraph", "after"))):
                e.append(f"{sid}: cytatu nie ma w zapisanym kontekście")
            elif sum(len(c[k].split()) for k in ("before", "paragraph", "after")) > 1200:
                e.append(f"{sid}: kontekst dłuższy niż 1200 słów (nie publikujemy całych tekstów)")
    e += [f"predykcja odwołuje się do nieznanej wypowiedzi {s}" for s in uz if s not in st]
    e += [f"wypowiedź {s} należy do {n} predykcji naraz" for s, n in Counter(uz).items() if n > 1]
    if not pr:
        e.append("brak predykcji")
    if len(st_pliki) < MIN_MATERIALOW:
        e.append(f"za mało materiałów: {len(st_pliki)}, potrzeba co najmniej {MIN_MATERIALOW} (uruchom z większym --materialow albo dopisz adresy w korpus/{oid}/materialy.json)")
    slepe = {"oceny": {}, "kontrola": []}  # każde pogłębienie ma własny plik ślepych ocen
    for f in sorted((AN / "predykcje/slepe").glob("*.json")):
        x = load(f)
        moje = {i: o for i, o in x["oceny"].items() if o.get("person") == oid or f.stem == oid}
        if moje and not f.stem.startswith("ksiazka-"):
            slepe["oceny"].update(moje)
            slepe["kontrola"] += x.get("kontrola") or []
    ocs = slepe["oceny"]
    cudze = {p["id"] for f in (AN / "predykcje").glob("*.json") if f.stem != oid and f.stem in {o["id"] for o in b.PEOPLE} for p in load(f)["predictions"]}
    for p in pr:
        if p["id"] in cudze:
            e.append(f"{p['id']}: to id ma już prognoza innej osoby")
        o = ocs.get(p["id"])
        e += [f"{p['id']}: {x}" for x in (bledy_oceny(o, b) if o else ["brak ślepej oceny"])]
    e += [f"ocena nieistniejącej predykcji {i}" for i in ocs if i not in {p["id"] for p in pr}]
    sz = load(AN / "predykcje/szanse" / f"{oid}.json", {})
    liczone = {p["id"] for p in pr if na_stronie & set(p["statementIds"])}  # tezy wycofane przez kontrolę wierności nie potrzebują szansy
    e += [f"{i}: brak szansy oszacowanej bez znajomości wyniku (krok szanse)" for i, o in ocs.items()
          if i in liczone and o.get("outcome") != "nierozstrzygalna" and len(sz.get(i, {}).get("rundy", [])) < szanse.RUNDY]
    k = zgodnosc(slepe)
    if not k or k["n"] < 4:
        e.append("za mało tez kontrolnych w ślepej ocenie (co najmniej 4)")
    elif k["odwrotna"] > 0.2 * k["n"]:
        e.append(f"oceniający rozminął się z wzorcem: {k['odwrotna']} z {k['n']} tez kontrolnych ma wynik przeciwny")
    return e


def sprawdz_wszystkich():
    osoby = sorted(f.stem for f in (AN / "osoby").glob("*.json"))
    zle = 0
    for o in osoby:
        e = sprawdz_osobe(o)
        print(f"{o}: " + ("OK" if not e else f"{len(e)} błędów"))
        for x in e[:40]:
            print("   -", x)
        zle += bool(e)
    teksty = [f for f in subprocess.run(["git", "ls-files", "korpus"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
              if subprocess.run(["git", "check-ignore", "--no-index", "-q", f], cwd=ROOT).returncode == 0]
    if teksty:
        print(f"W repozytorium są pełne teksty materiałów, usuń je: {teksty[:5]}")
        zle += 1
    print(f"Sprawdzono wkładów: {len(osoby)}")
    sys.exit(1 if zle else 0)


# ---------- 7. pull request ----------
def krok_pr(w):
    # czworo pierwszych analityków ma starszy układ danych (bez profilu w osoby/), którego ta kontrola nie obejmuje, także w CI
    bledy = sprawdz_osobe(w.id) if w.profil.exists() else []
    if bledy:
        sys.exit("Najpierw popraw błędy:\n- " + "\n- ".join(bledy[:20]))
    def git(*a, **k):
        return subprocess.run(["git", *a], cwd=ROOT, check=True, text=True, **k)
    if not ai.dostepny("gh"):
        sys.exit("Do wysłania pull requesta potrzebny jest GitHub CLI: https://cli.github.com (potem `gh auth login`).")
    galaz = f"analityk/{w.id}"
    zmienione = git("-c", "core.quotepath=false", "status", "--porcelain", "-uall", "--", "lib/analiza", capture_output=True).stdout.splitlines()
    pliki = [l[3:].split(" -> ")[-1].strip('"') for l in zmienione]
    if not pliki:
        sys.exit("Nie ma nowych wyników do wysłania.")
    nowy = subprocess.run(["git", "cat-file", "-e", f"HEAD:lib/analiza/predykcje/{w.id}.json"], cwd=ROOT, capture_output=True).returncode != 0
    tytul = f"{'Nowy analityk' if nowy else 'Dalsza analiza'}: {w.nazwa}"
    print(raport(w), "\nDo pull requesta trafią tylko:", *(f"  {p}" for p in pliki), sep="\n")
    if not zgoda(w, f"Utworzyć gałąź {galaz} i publiczny pull request do {REPO}?"):
        sys.exit("Nic nie wysłano.")
    git("switch", "-C", galaz)
    git("add", "--", *pliki)
    git("commit", "-m", tytul, "--", *pliki)
    prawo = subprocess.run(["gh", "repo", "view", REPO, "--json", "viewerPermission", "-q", ".viewerPermission"], capture_output=True, text=True).stdout.strip()
    zdalne, glowa = "origin", galaz
    if prawo not in ("ADMIN", "MAINTAIN", "WRITE"):
        if "fork" not in subprocess.run(["git", "remote"], cwd=ROOT, capture_output=True, text=True).stdout.split():
            subprocess.run(["gh", "repo", "fork", "--remote", "--remote-name", "fork"], cwd=ROOT, check=True)
        login = subprocess.run(["gh", "api", "user", "-q", ".login"], capture_output=True, text=True, check=True).stdout.strip()
        zdalne, glowa = "fork", f"{login}:{galaz}"
    git("push", "-u", zdalne, galaz)
    tresc = (f"{tytul}\n\n{raport(w)}\n\n"
             f"- Silnik: {w.a.silnik}\n- Dobór materiałów: {'własna lista' if w.a.lista else 'wyszukane automatycznie, niezależnie od trafności'}\n"
             "- [ ] Sprawdziłem(-am), że to właściwa osoba i jej własne wypowiedzi\n- [ ] Przejrzałem(-am) kilka losowych ocen i ich źródła\n")
    subprocess.run(["gh", "pr", "create", "--repo", REPO, "--base", "main", "--head", glowa, "--title", tytul, "--body", tresc], cwd=ROOT, check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("nazwa", nargs="?", help="imię i nazwisko analityka")
    ap.add_argument("--silnik", choices=["claude", "codex", "kolejka"], help="domyślnie: ten, który masz zainstalowany (najpierw claude); kolejka: zlecenia wykonuje ktoś inny (silnik.py)")
    ap.add_argument("--krok", choices=KROKI, help="wykonaj tylko ten krok")
    ap.add_argument("--materialow", type=int, default=25, help="ile materiałów wyszukać (domyślnie 25)")
    ap.add_argument("--lista", help="plik z własną listą adresów")
    ap.add_argument("--rownolegle", type=int, default=2, help="ile zleceń naraz (więcej = szybciej, ale szybciej zużywa limit)")
    ap.add_argument("--model")
    ap.add_argument("--effort")
    ap.add_argument("--tak", action="store_true", help="nie pytaj o zgodę")
    ap.add_argument("--sprawdz", action="store_true", help="sprawdź wszystkie wkłady i zakończ")
    a = ap.parse_args()
    if a.sprawdz:
        sprawdz_wszystkich()
    if not a.nazwa or len(a.nazwa.split()) < 2:
        ap.error("podaj imię i nazwisko analityka")
    a.silnik = a.silnik or next((s for s in ("claude", "codex") if ai.dostepny(s)), None)
    if not a.silnik or not ai.dostepny(a.silnik):
        sys.exit("Potrzebujesz Claude Code (https://claude.com/claude-code) albo Codex CLI (npm i -g @openai/codex) i zalogowanej subskrypcji.")
    w = Wklad(a.nazwa, a)
    if any(p["id"] == w.id for p in z().PEOPLE) and not w.profil.exists():
        sys.exit(f"{w.nazwa} jest już w Predyktorze.")
    kroki = {"materialy": krok_materialy, "pobierz": krok_pobierz, "wypowiedzi": krok_wypowiedzi, "grupy": krok_grupy,
             "ocena": krok_ocena, "szanse": krok_szanse, "dane": krok_dane, "pr": krok_pr}
    try:
        for k in ([a.krok] if a.krok else KROKI[:-1]):
            print(f"\n== {k} ==", flush=True)
            kroki[k](w)
    except ai.LimitSubskrypcji as e:
        sys.exit(f"\nLimit subskrypcji {a.silnik} chwilowo się wyczerpał. Wszystko, co gotowe, jest zapisane.\n"
                 f"Uruchom to samo polecenie później, żeby kontynuować.\n({e})")
    except KeyboardInterrupt:
        sys.exit("\nPrzerwano. Uruchom to samo polecenie, żeby kontynuować.")


if __name__ == "__main__":
    main()
