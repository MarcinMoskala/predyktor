#!/usr/bin/env python3
"""Audyt ocen: rozstrzygnięcia wyłącznie na podstawie faktów i twardych danych, nie opinii.

Dwa przebiegi, żeby uwzględnić stanowisko analityka i zachować ślepą ocenę:
  1. glos  (zna autora)  – co analityk mówił na ten temat później i jaki argument oparty na faktach
     mógłby dziś podnieść w obronie tezy: lib/analiza/audyt-glos/
  2. audyt (ślepy)       – oceniający nie zna autora; dostaje tezę, obecną ocenę i anonimowy argument,
     sprawdza go w danych i rozlicza tezę faktami: lib/analiza/audyt/

Użycie:
  PREDYKTOR_WSZYSTKIE=1 python3 scripts/zbuduj.py; cp lib/dane/predyktor.json /tmp/wszystkie.json
  git checkout lib/dane/predyktor.json
  python3 scripts/audyt.py glos --wszystkie /tmp/wszystkie.json   # porcje kroku 1
  python3 scripts/codex_zadania.py glos
  python3 scripts/audyt.py audyt                                  # porcje kroku 2
  python3 scripts/codex_zadania.py audyt
  python3 scripts/sprawdz_linki_zrodel.py --audyt                 # martwe linki nie mogą rozliczać tezy
  python3 scripts/audyt.py druga                                  # zmiany na stronę przeciwną i nowe twarde wyniki
  python3 scripts/codex_zadania.py druga                          #   → druga, niezależna ślepa opinia
  python3 scripts/audyt.py arbitraz                               # wszystko, co w którejkolwiek ocenie było twarde
  python3 scripts/codex_zadania.py arbitraz                       #   → trzecia ślepa opinia, rozstrzygająca
  python3 scripts/sprawdz_linki_zrodel.py --audyt
  python3 scripts/audyt.py scal --wszystkie /tmp/wszystkie.json [--na-sucho]                      # → slepa-ocena.json i glos-autora.json

Ponowna ocena z kontekstem (po scaleniu; reguły „zwykłego czytelnika”, te same dla wszystkich analityków):
  python3 scripts/audyt.py kontekst && python3 scripts/codex_zadania.py kontekst
  python3 scripts/sprawdz_linki_zrodel.py --audyt
  python3 scripts/audyt.py scal-kontekst [--na-sucho] [--lista]
"""
import argparse
import collections
import datetime
import json
import math
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AN = ROOT / "lib/analiza"
GLOS, AUDYT, DRUGA, ARBITRAZ = AN / "audyt-glos", AN / "audyt", AN / "audyt-druga", AN / "audyt-arbitraz"
SLEPA = AN / "predykcje/slepa-ocena.json"
GLOS_OUT = AN / "predykcje/glos-autora.json"
DANE = ROOT / "lib/dane/predyktor.json"
TWARDE = {"sprawdzona", "chybiona"}
ROZSTRZYGNIETE = TWARDE | {"kierunek-zgodny", "kierunek-niezgodny"}
OUTCOMES = ROZSTRZYGNIETE | {"otwarta", "nierozstrzygalna"}
KOLEJNOSC = ["sprawdzona", "chybiona", "kierunek-zgodny", "kierunek-niezgodny", "otwarta", "nierozstrzygalna"]
NAZWISKA = re.compile(r"\b(?:Jac(?:ek|ka|kiem|kowi|ku)\s+)?Bartosia(?:k|ka|kowi|kiem|ku)\b|"
                      r"\b(?:Krzysztof(?:a|em|owi)?\s+)?Wojczal(?:a|em|owi|u|owa|owi)?\b|"
                      r"\b(?:Jakub(?:a|em|owi)?\s+)?Dym(?:ek|ka|kiem|kowi|ku)\b|"
                      r"\b(?:Pawe?ł(?:a|em|owi)?\s+)?Jeżowsk(?:i|iego|iemu|im)\b|Strategy\s*&\s*Future", re.I)


def load(p, default=None):
    return json.loads(Path(p).read_text(encoding="utf-8")) if Path(p).exists() else default


def save(p, x):
    Path(p).write_text(json.dumps(x, ensure_ascii=False, indent=1), encoding="utf-8")


def scrub(t):
    return NAZWISKA.sub("[autor]", t or "").replace("\n", " ").strip()


def krotko(t, n):
    t = (t or "").replace("\n", " ").strip()
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…"


OGONKI = str.maketrans("ąćęłńóśźż", "acelnoszz")


def tokeny(t):
    """Czwórki liter od początku słów i wewnątrz nich: znoszą polską odmianę (Chiny / chińskie)."""
    out = set()
    for w in re.findall(r"[a-z0-9]{3,}", (t or "").lower().translate(OGONKI)):
        w = "_" + w
        out.update(w[i:i + 4] for i in range(max(1, min(len(w) - 3, 6))))
    return out


def norm_claim(w):
    return (w.get("claim") or w["quote"]).lower().strip()


def porcje_glos(a):
    """Dla każdej predykcji: najbliższe tematycznie późniejsze wypowiedzi tego samego analityka."""
    pelne, slepa = load(a.wszystkie), load(SLEPA)
    st = pelne["statements"]
    preds = {p["id"]: p for p in load(DANE)["predictions"]}
    mapa, nr = {}, 0
    for os_ in sorted({v["person"] for v in slepa.values()}):
        wyp = {s: x for s, x in st.items() if x["person"] == os_ and x.get("date")}
        wek, df = {}, collections.Counter()
        for s, x in wyp.items():
            wek[s] = collections.Counter(tokeny(f"{x.get('claim')} {x.get('topic')} {x['quote']}"))
            df.update(wek[s].keys())
        idf = {t: math.log(len(wyp) / n) for t, n in df.items()}
        norm = {s: math.sqrt(sum((c * idf[t]) ** 2 for t, c in v.items())) or 1 for s, v in wek.items()}
        ids = sorted((i for i, v in slepa.items() if v["person"] == os_ and i in preds),
                     key=lambda i: (KOLEJNOSC.index(slepa[i]["outcome"]) if slepa[i].get("outcome") in KOLEJNOSC else 9, i))
        nazwa = next(x["name"] for x in pelne["analysts"] if x["id"] == os_)
        for k in range(0, len(ids), a.rozmiar):
            nr += 1
            out = [f"ANALITYK: {nazwa}\n"]
            for pid in ids[k:k + a.rozmiar]:
                gid = f"G{len(mapa) + 1:04d}"
                p, b = preds[pid], slepa[pid]
                wlasne = [st[s] for s in p["statementIds"] if s in st]
                q = collections.Counter(tokeny(b["thesis"] + " " + " ".join((w.get("claim") or "") for w in wlasne)))
                od = p.get("firstDate") or "0000"
                sc = []
                for s, v in wek.items():
                    if wyp[s]["date"] <= od:
                        continue
                    ile = sum(q[t] * v[t] * idf.get(t, 0) ** 2 for t in q if t in v) / norm[s]
                    if ile > 0:
                        sc.append((ile, s))
                wl = [s for s in sorted(p["statementIds"], key=lambda s: st.get(s, {}).get("date") or "", reverse=True)
                      if s in wyp and wyp[s]["date"] > od][:4]
                top, widziane = wl[:], {norm_claim(wyp[s]) for s in wl}
                for _, s in sorted(sc, reverse=True):
                    if len(top) >= 12:
                        break
                    if s not in top and norm_claim(wyp[s]) not in widziane:
                        widziane.add(norm_claim(wyp[s]))
                        top.append(s)
                mapa[gid] = {"id": pid, "kandydaci": top}
                cyt = wlasne[0]["quote"] if wlasne else ""
                out.append(f"### {gid}\nTEZA ({od}): {b['thesis']}\nCYTAT: {krotko(cyt, 350)}\n"
                           f"OBECNA OCENA: {b.get('outcome')} – {krotko(b.get('outcomeNote'), 400)}\nPÓŹNIEJSZE WYPOWIEDZI:")
                for s in sorted(top, key=lambda s: wyp[s]["date"], reverse=True):
                    out.append(f"- [{s}] {wyp[s]['date']} | {krotko(wyp[s].get('claim'), 220)} | „{krotko(wyp[s]['quote'], 260)}”")
                out.append("- (brak)\n" if not top else "")
            (GLOS / f"porcja-{nr:02d}.txt").write_text("\n".join(out), encoding="utf-8")
    save(GLOS / "mapa.json", mapa)
    print(f"głos autora: {len(mapa)} predykcji w {nr} porcjach; bez późniejszych wypowiedzi: {sum(not m['kandydaci'] for m in mapa.values())}")


def wyniki(d):
    out = {}
    for f in sorted(d.glob("wynik-*.json")):
        out.update(json.loads(f.read_text(encoding="utf-8")))
    return out


def argumenty():
    mapa = load(GLOS / "mapa.json", {})
    return {mapa[g]["id"]: r for g, r in wyniki(GLOS).items() if g in mapa}


def porcje_audyt(a):
    slepa, arg = load(SLEPA), argumenty()
    pmap = {v["id"]: k for k, v in load(AN / "slepa/mapa.json").items()}
    bloki = {}
    for f in (AN / "slepa").glob("porcja-*.txt"):
        for b in re.split(r"^(?=### )", f.read_text(encoding="utf-8"), flags=re.M):
            if b.startswith("### "):
                bloki[b.split()[1]] = b.split("\n", 1)[1].strip()
    mapa = load(AUDYT / "mapa.json", {})
    ids = [i for i in slepa if i not in {v for v in mapa.values()}]
    random.Random(1210).shuffle(ids)  # miesza analityków
    ids.sort(key=lambda i: KOLEJNOSC.index(slepa[i]["outcome"]) if slepa[i].get("outcome") in KOLEJNOSC else 9)
    nr = max([int(f.stem.split("-")[1]) for f in AUDYT.glob("porcja-*.txt")] or [0])
    for k in range(0, len(ids), a.rozmiar):
        nr += 1
        out = []
        for pid in ids[k:k + a.rozmiar]:
            aid, b = f"A{len(mapa) + 1:04d}", slepa[pid]
            mapa[aid] = pid
            ev = "; ".join(f"{e.get('title')} <{e.get('url')}>" for e in b.get("evidence") or []) or "brak"
            ar = arg.get(pid, {})
            out.append(f"### {aid}\n{scrub_blok(bloki.get(pmap.get(pid), ''))}\nTEZA: {scrub(b['thesis'])}\n"
                       f"OBECNA OCENA: {b.get('outcome')} ({b.get('outcomeDate') or 'bez daty'}) – {scrub(b.get('outcomeNote'))}\n"
                       f"OBECNE ŹRÓDŁA: {ev}\n"
                       f"ARGUMENT NA RZECZ TEZY (niesprawdzony): {scrub(ar.get('argument')) or 'brak'}\n")
        (AUDYT / f"porcja-{nr:02d}.txt").write_text("\n".join(out), encoding="utf-8")
    save(AUDYT / "mapa.json", mapa)
    print(f"audyt: {len(mapa)} predykcji, ostatnia porcja {nr}; z argumentem autora: {sum(1 for i in ids if arg.get(i, {}).get('argument'))}")


def scrub_blok(b):
    return "\n".join(scrub(l) for l in b.splitlines())


def zle(r, stara, martwe=frozenset()):
    """Powód odrzucenia wyniku audytu albo None."""
    oc = r.get("outcome")
    if oc not in OUTCOMES:
        return "zły wynik"
    if not (r.get("outcomeNote") or "").strip():
        return "brak uzasadnienia"
    fakty = r["fakty"] = [f for f in r.get("fakty") or [] if str(f.get("url", "")).startswith("http") and f.get("fakt") and f["url"] not in martwe]
    if oc in ROZSTRZYGNIETE and not fakty:
        return "rozstrzygnięcie bez faktu ze źródłem"
    if oc != "nierozstrzygalna" and stara.get("prior") is None and not isinstance(r.get("prior"), (int, float)):
        return "brak szansy dla nowo rozliczalnej tezy"
    return None


STRONA = {"sprawdzona": 1, "kierunek-zgodny": 1, "chybiona": -1, "kierunek-niezgodny": -1}
MOC = {"sprawdzona": 3, "chybiona": 3, "kierunek-zgodny": 2, "kierunek-niezgodny": 2, "otwarta": 1, "nierozstrzygalna": 0}


def porcje_druga(a):
    """Druga opinia dla zmian najcięższych w skutkach: na stronę przeciwną albo na nowe twarde rozstrzygnięcie."""
    slepa, mapa, wyn = load(SLEPA), load(AUDYT / "mapa.json"), wyniki(AUDYT)
    bloki = {}
    for f in AUDYT.glob("porcja-*.txt"):
        for b in re.split(r"^(?=### )", f.read_text(encoding="utf-8"), flags=re.M):
            if b.startswith("### "):
                bloki[b.split()[1]] = b
    wyb = [x for x, r in wyn.items() if x in mapa and r.get("outcome") in OUTCOMES and (
        STRONA.get(slepa[mapa[x]]["outcome"], 0) * STRONA.get(r["outcome"], 0) < 0
        or (r["outcome"] in TWARDE and slepa[mapa[x]]["outcome"] != r["outcome"]))]
    random.Random(77).shuffle(wyb)
    DRUGA.mkdir(exist_ok=True)
    ukryte = "OBECNA OCENA: (ukryta – oceń tezę niezależnie; podstawa: brak-danych, powodZmiany: null)\n"
    for k in range(0, len(wyb), 12):
        t = "\n".join(re.sub(r"^OBECNE ŹRÓDŁA:.*\n", "", re.sub(r"^OBECNA OCENA:.*\n", ukryte, bloki[x], flags=re.M), flags=re.M) for x in wyb[k:k + 12])
        (DRUGA / f"porcja-{k // 12 + 1:02d}.txt").write_text(t, encoding="utf-8")
    print(f"druga opinia: {len(wyb)} tez")


def porcje_arbitraz(a):
    """Arbitraż: tezy, które dotychczas, w audycie albo w drugiej opinii miały twardy wynik lub zmieniły stronę.

    Tylko twarde wyniki liczą się do przewagi, więc sprawdzamy wszystkie – i te, które do nich weszły, i te, które wypadły.
    Arbiter widzi opinie w losowej kolejności i nie wie, która jest obecną oceną.
    """
    slepa, mapa, wyn, dr = load(SLEPA), load(AUDYT / "mapa.json"), wyniki(AUDYT), wyniki(DRUGA)
    bloki = {}
    for f in AUDYT.glob("porcja-*.txt"):
        for b in re.split(r"^(?=### )", f.read_text(encoding="utf-8"), flags=re.M):
            if b.startswith("### "):
                bloki[b.split()[1]] = b
    los = random.Random(313)
    wyb = []
    for x, pid in mapa.items():
        b = slepa[pid]
        op = [(b["outcome"], b.get("outcomeNote"), [{"fakt": e.get("title"), "url": e.get("url")} for e in b.get("evidence") or []])]
        op += [(r["outcome"], r.get("outcomeNote"), r.get("fakty") or []) for r in (wyn.get(x), dr.get(x)) if r]
        strony = {STRONA.get(o[0], 0) for o in op}
        if any(o[0] in TWARDE for o in op) or strony >= {1, -1}:
            wyb.append((x, op))
    los.shuffle(wyb)
    ARBITRAZ.mkdir(exist_ok=True)
    for k in range(0, len(wyb), a.rozmiar):
        out = []
        for x, op in wyb[k:k + a.rozmiar]:
            glowa = bloki[x].split("\nOBECNA OCENA:")[0].rstrip()
            los.shuffle(op)
            linie = [f"OPINIA {'ABC'[i]}: {o} – {scrub(n)}" + "".join(f"\n    fakt: {scrub(f.get('fakt'))} <{f.get('url')}>" for f in fk)
                     for i, (o, n, fk) in enumerate(op)]
            out.append(glowa + "\n" + "\n".join(linie) + ("\nPRIOR: podaj" if slepa[mapa[x]].get("prior") is None else "") + "\n")
        (ARBITRAZ / f"porcja-{k // a.rozmiar + 1:02d}.txt").write_text("\n".join(out), encoding="utf-8")
    print(f"arbitraż: {len(wyb)} tez")


def rozstrzygnij(r, d, arb, stary):
    """Wynik arbitrażu zastępuje wcześniejsze opinie; bez arbitrażu działa uzgodnij()."""
    if not arb or arb.get("outcome") not in OUTCOMES:
        return uzgodnij(r, d, stary)
    prior = next((x for x in (arb, r, d or {}) if isinstance(x.get("prior"), (int, float))), {})
    return {**arb, "podstawa": r.get("podstawa"), "powodZmiany": arb.get("uzasadnienieWyboru") if arb["outcome"] != stary else None,
            **{k: prior[k] for k in ("prior", "priorConfidence", "priorContext") if k in prior}}


def uzgodnij(r, d, stary):
    """Zgodne opinie wchodzą wprost; przy rozbieżności zostaje wynik słabszy (mniej przesądzający)."""
    if not d or d.get("outcome") not in OUTCOMES or d["outcome"] == r["outcome"]:
        return r
    if STRONA.get(d["outcome"], 0) * STRONA.get(r["outcome"], 0) < 0:
        return None  # sprzeczne strony: bez rozstrzygnięcia, do ręcznego przejrzenia
    s = min((r, d), key=lambda x: MOC[x["outcome"]])
    return {**s, "podstawa": r.get("podstawa"),
            "powodZmiany": r.get("powodZmiany") or "Druga, niezależna ślepa opinia wskazała słabszą kategorię." if s["outcome"] != stary else None,
            **({k: r[k] for k in ("prior", "priorConfidence", "priorContext") if k in r})}


def scal(a):
    slepa, mapa = load(SLEPA), load(AUDYT / "mapa.json", {})
    martwe = set(load(AUDYT / "odrzucone.json", []))
    dzis = datetime.date.today().isoformat()
    zm, odrz, podst = collections.Counter(), [], collections.Counter()
    lista = []
    druga, arb, sporne = wyniki(DRUGA), wyniki(ARBITRAZ), []
    for aid, r in wyniki(AUDYT).items():
        pid = mapa.get(aid)
        if not pid:
            continue
        b = slepa[pid]
        r = rozstrzygnij(r, druga.get(aid), arb.get(aid), b.get("outcome"))
        if r is None:
            sporne.append(pid)
            continue
        if b.get("audyt"):
            continue  # już scalone
        powod = zle(r, b, martwe)
        if powod:
            odrz.append((aid, pid, powod))
            continue
        podst[r.get("podstawa")] += 1
        stary = b.get("outcome")
        ev, seen = [], set()
        for f in r.get("fakty") or []:
            if str(f.get("url", "")).startswith("http") and f["url"] not in seen:
                seen.add(f["url"])
                ev.append({"title": f.get("title") or f["fakt"][:120], "url": f["url"]})
        b.update(outcome=r["outcome"], outcomeNote=r["outcomeNote"].strip(), outcomeDate=r.get("outcomeDate"), evidence=ev, searched=True)
        if b.get("prior") is None and r["outcome"] != "nierozstrzygalna":
            b.update(prior=min(max(float(r["prior"]), 0.01), 0.99), priorConfidence=r.get("priorConfidence") or "niska",
                     priorContext=r.get("priorContext") or "", priorReference=[])
        b["audyt"] = {"data": dzis, "podstawa": r.get("podstawa"), "poprzednio": stary,
                      "fakty": [{k: f.get(k) for k in ("fakt", "data", "url", "title")} for f in r.get("fakty") or []]}
        if stary != r["outcome"]:
            b["audyt"]["powod"] = r.get("powodZmiany") or ""
            zm[(stary, r["outcome"])] += 1
            lista.append((pid, stary, r["outcome"], r.get("powodZmiany")))
    print("podstawa dotychczasowych ocen:", dict(podst))
    print(f"zmian wyniku: {sum(zm.values())} z {sum(podst.values())}; odrzucone wpisy: {len(odrz)}")
    for (x, y), n in zm.most_common():
        print(f"  {x} → {y}: {n}")
    print("sporne (dwie ślepe opinie po przeciwnych stronach, zostaje dotychczasowa ocena):", sporne)
    for o in odrz[:20]:
        print("  odrzucone:", *o)
    if a.lista:
        for l in lista:
            print(" |", *l)
    if not a.wszystkie:
        raise SystemExit("scal wymaga --wszystkie (cytaty z materiałów, których jeszcze nie ma na stronie)")
    pelne = load(a.wszystkie)
    st, zr = pelne["statements"], pelne["sources"]
    gl = {}
    gm = load(GLOS / "mapa.json", {})
    for gid, r in wyniki(GLOS).items():
        if gid not in gm:
            continue
        d = r.get("dzis") or {}
        ids = [s for s in d.get("wypowiedzi") or [] if s in gm[gid]["kandydaci"]]
        if d.get("stan") in STANY and ids:
            cyt = []
            for s in ids[:3]:
                w = st[s]
                src = zr[w["sourceId"]]
                url = src["url"] + (f"&t={int(w['time'])}s" if src["kind"] == "video" and w.get("time") is not None else "")
                cyt.append({"data": w["date"], "cytat": w["quote"], "zrodlo": src["title"], "url": url})
            gl[gm[gid]["id"]] = {"stan": d["stan"], "opis": (d.get("opis") or "").strip(), "wypowiedzi": cyt}
    print(f"późniejsze stanowisko analityka: {len(gl)} predykcji;", dict(collections.Counter(g["stan"] for g in gl.values())))
    if not a.na_sucho:
        save(SLEPA, dict(sorted(slepa.items())))
        save(GLOS_OUT, dict(sorted(gl.items())))


KONTEKST = AN / "audyt-kontekst"
PSEUDONIMY = re.compile(r"Wojtcza(?:k|ka|kiem|kowi)|Następn(?:a|ej|ą) Dekad(?:a|y|ę|zie)|Trzeci(?:a|ej|ą) Dekad(?:a|y|ę|zie)|krzysztofwojczal\S*|(?:krzysztof|jacek|jakub|paweł)\s+\w+\.(?:pl|com|eu)|"
                        r"Strategy\s*(?:and|&|i)\s*Future|(?:z tej strony|nazywam się|bloga?)\s+(?:jacek|krzysztof|jakub|paweł)(?:\s+(?:barto|woj|dym|je[żrz])\w*(?:\s+kro\w*)?)?|Dwie Lewe Ręce|Dwóch Lewych Rąk|strategyandfuture\S*", re.I)


def czysty(t):
    return re.sub(r"\s+", " ", PSEUDONIMY.sub("[autor]", scrub(t)))


def fragment(w, n):
    """Cytat z otoczeniem: do n znaków przed i po, z nazwiskami zastąpionymi przez [autor]."""
    k = w.get("context") or {}
    akapit = k.get("paragraph") or ""
    przed, po = (k.get("before") or "").strip(), (k.get("after") or "").strip()
    c = akapit if len(akapit) >= len(w["quote"]) else w["quote"]
    p = ("…" + przed[-n:].split(" ", 1)[-1]) if len(przed) > n else przed
    return czysty(p), czysty(c), czysty(krotko(po, n))


def porcje_kontekst(a):
    """Tezy, które kiedykolwiek miały twardy wynik albo mają dziś kierunek – z szerszym fragmentem wypowiedzi.

    Oceniający dostaje zebrane fakty, ale nie dostaje żadnych wcześniejszych wyników.
    """
    slepa, mapa = load(SLEPA), load(AUDYT / "mapa.json")
    dane = load(DANE)
    st, preds = dane["statements"], {p["id"]: p for p in dane["predictions"]}
    pule = [wyniki(AUDYT), wyniki(DRUGA), wyniki(ARBITRAZ)]
    los, wyb = random.Random(2022), []
    for x, pid in mapa.items():
        b = slepa[pid]
        byly = {b["outcome"], (b.get("audyt") or {}).get("poprzednio")} | {r[x]["outcome"] for r in pule if x in r}
        if pid in preds and (byly & TWARDE or b["outcome"] in ROZSTRZYGNIETE):
            wyb.append(x)
    los.shuffle(wyb)
    KONTEKST.mkdir(exist_ok=True)
    for k in range(0, len(wyb), a.rozmiar):
        out = []
        for x in wyb[k:k + a.rozmiar]:
            pid = mapa[x]
            b, p = slepa[pid], preds[pid]
            ws = sorted((st[s] for s in p["statementIds"] if s in st), key=lambda w: w.get("date") or "")
            n = 1400 if len(ws) == 1 else 800 if len(ws) <= 4 else 350
            fakty, seen = [], set()
            for f in [{"fakt": e.get("title"), "url": e.get("url")} for e in b.get("evidence") or []] + [f for r in pule for f in (r.get(x) or {}).get("fakty") or []]:
                if f.get("url") and f["url"] not in seen:
                    seen.add(f["url"])
                    fakty.append(f"- {scrub(f.get('fakt'))} <{f['url']}>")
            los.shuffle(fakty)
            linie = [f"### {x}", f"PYTANIE: {czysty(p.get('question'))}", f"HORYZONT: {czysty(p.get('horizon')) or 'nie podano'}", f"TEZA: {czysty(b['thesis'])}", "WYPOWIEDZI:"]
            for w in ws:
                przed, c, po = fragment(w, n)
                linie.append(f"- {w.get('date')} | {w.get('type')} | CYTAT: „{czysty(w['quote'])}”\n  KONTEKST: {przed} >>> {c} <<< {po}")
            linie += ["ZEBRANE FAKTY:", *(fakty[:9] or ["- brak"])] + (["PRIOR: podaj"] if b.get("prior") is None else [])
            out.append("\n".join(linie) + "\n")
        (KONTEKST / f"porcja-{k // a.rozmiar + 1:02d}.txt").write_text("\n".join(out), encoding="utf-8")
    print(f"kontekst: {len(wyb)} tez")


def scal_kontekst(a):
    slepa, mapa = load(SLEPA), load(AUDYT / "mapa.json")
    martwe = set(load(AUDYT / "odrzucone.json", []))
    dzis = datetime.date.today().isoformat()
    zm, odrz, lista, tezy = collections.Counter(), [], [], 0
    for x, r in wyniki(KONTEKST).items():
        b = slepa[mapa[x]]
        powod = zle(r, b, martwe)
        if powod:
            odrz.append((x, mapa[x], powod))
            continue
        stary, pierwotny = b["outcome"], b["audyt"]["poprzednio"]
        ev, seen = [], set()
        for f in r["fakty"]:
            if f["url"] not in seen:
                seen.add(f["url"])
                ev.append({"title": f.get("title") or f["fakt"][:120], "url": f["url"]})
        b.update(outcome=r["outcome"], outcomeNote=r["outcomeNote"].strip(), outcomeDate=r.get("outcomeDate"), evidence=ev)
        teza = (r.get("teza") or "").strip()
        if teza and teza != b["thesis"]:
            b["audyt"].setdefault("tezaPrzed", b["thesis"])
            b["thesis"] = teza
            tezy += 1
        if r["outcome"] != "nierozstrzygalna" and isinstance(r.get("prior"), (int, float)):
            b["audyt"].setdefault("priorPrzed", b.get("prior"))
            b.update(prior=min(max(float(r["prior"]), 0.01), 0.99), priorConfidence=r.get("priorConfidence") or "niska", priorContext=r.get("priorContext") or b.get("priorContext") or "")
            b.setdefault("priorReference", [])
        b["audyt"].update(data=dzis, fakty=[{k: f.get(k) for k in ("fakt", "data", "url", "title")} for f in r["fakty"]], kontekst=True)
        b["audyt"].pop("powod", None)
        if r["outcome"] != pierwotny:
            b["audyt"]["powod"] = r.get("uzasadnienieWyboru") or ""
        pr = r.get("przyczyny") or {}
        if pr.get("ocena") in {"trafne", "czesciowo", "bledne"} and pr.get("opis"):
            b["audyt"]["przyczyny"] = {"ocena": pr["ocena"], "opis": pr["opis"].strip()}
        if stary != r["outcome"]:
            zm[(stary, r["outcome"])] += 1
            lista.append((mapa[x], stary, r["outcome"], r.get("uzasadnienieWyboru")))
    print(f"zmian wyniku: {sum(zm.values())}; poprawionych tez: {tezy}; odrzucone: {odrz}")
    for (s, n), ile in zm.most_common():
        print(f"  {s} → {n}: {ile}")
    if a.lista:
        for l in lista:
            print(" |", *l)
    if not a.na_sucho:
        save(SLEPA, dict(sorted(slepa.items())))


STANY = {"podtrzymuje", "precyzuje", "zmienil", "przyznaje-blad"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("krok", choices=["glos", "audyt", "druga", "arbitraz", "scal", "kontekst", "scal-kontekst"])
    ap.add_argument("--wszystkie", help="dane z PREDYKTOR_WSZYSTKIE=1 (krok glos)")
    ap.add_argument("--rozmiar", type=int, default=0)
    ap.add_argument("--na-sucho", action="store_true")
    ap.add_argument("--lista", action="store_true", help="wypisz wszystkie zmiany wyniku")
    a = ap.parse_args()
    a.rozmiar = a.rozmiar or {"glos": 20, "audyt": 12, "druga": 12, "arbitraz": 12, "scal": 0, "kontekst": 10, "scal-kontekst": 0}[a.krok]
    {"glos": porcje_glos, "audyt": porcje_audyt, "druga": porcje_druga, "arbitraz": porcje_arbitraz, "scal": scal, "kontekst": porcje_kontekst, "scal-kontekst": scal_kontekst}[a.krok](a)


if __name__ == "__main__":
    main()
