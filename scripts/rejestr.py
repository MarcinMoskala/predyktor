#!/usr/bin/env python3
"""Rejestr zrobionej pracy: co już przeczytano i które tezy już sprawdzano. Dzięki niemu nic nie jest analizowane dwa razy.

  python3 scripts/rejestr.py                      # odśwież spis materiałów i pokaż podsumowanie (zbuduj.py robi to samo)
  python3 scripts/rejestr.py czy ADRES|ID|TYTUŁ…  # czy ten materiał był już analizowany
  python3 scripts/rejestr.py teza ID…             # jakie kontrole przeszła teza
  python3 scripts/rejestr.py powtorki             # znajdź to samo nagranie wrzucone pod kilkoma adresami (wymaga tekstów w korpus/)

lib/analiza/rejestr/materialy.jsonl  spis przeczytanych materiałów, tworzony z lib/analiza/wypowiedzi/ (nie edytuj ręcznie)
lib/analiza/rejestr/powtorki.json    materiał → wcześniej przeczytany materiał z tą samą treścią; skrypty go nie czytają
lib/analiza/rejestr/kontrole.json    teza → wykonane kontrole; „odcisk” to skrót cytatów, więc gdy tezie przybędzie
                                     wypowiedzi, stara kontrola przestaje się liczyć i tezę można sprawdzić znowu
"""
import datetime
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AN, KORPUS = ROOT / "lib/analiza", ROOT / "korpus"
KAT = AN / "rejestr"
MATERIALY, POWTORKI, KONTROLE = KAT / "materialy.jsonl", KAT / "powtorki.json", KAT / "kontrole.json"
RODZAJE = {"fakty": "kontrola, czy ocena opiera się na faktach", "kontekst": "ocena z pełnym kontekstem wypowiedzi",
           "ponowna-ocena": "druga ślepa ocena", "rozstrzygniecie": "rozstrzygnięcie rozbieżnych ocen", "mowca": "kontrola, kto mówi",
           "wiernosc": "porównanie tezy z wypowiedzią"}
PROG_POWTORKI = 0.5  # taka część trójek słów krótszego nagrania musi się powtórzyć w dłuższym


def load(p, default=None):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def linie(p):
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def zapisz(p, tekst):
    if not p.exists() or p.read_text(encoding="utf-8") != tekst:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(tekst, encoding="utf-8")


def materialy():
    return {m["id"]: m for m in linie(MATERIALY)}


# ---------- materiały ----------
def odswiez(dane):
    """Spis materiałów z plików lektury; tytuły i adresy z danych strony, korpusu albo poprzedniego spisu (w CI korpusu nie ma)."""
    stare, opis = materialy(), {}
    for r in [*linie(KORPUS / "indeks.jsonl"), *(r for f in sorted((AN / "zrodla").glob("*.jsonl")) for r in linie(f))]:
        opis[r["id"]] = (r.get("title"), r.get("url"), r.get("date"), r.get("source"))
    for f in KORPUS.glob("youtube/*/index.json"):
        for r in load(f):
            opis[r["id"]] = (r.get("title"), r.get("url"), r.get("date"), r.get("channel"))
    na_stronie = Counter(s["sourceId"] for s in dane["statements"].values())
    zrodla = dane["sources"].values() if isinstance(dane["sources"], dict) else dane["sources"]
    opis.update({s["id"]: (s["title"], s["url"], s["date"], s["publisher"]) for s in zrodla})
    out = []
    for f in sorted((AN / "wypowiedzi").glob("*/*.json")):
        r = load(f)
        i, st = r["sourceId"], stare.get(r["sourceId"], {})
        t, u, d, w = opis.get(i) or (st.get("tytul"), st.get("adres"), st.get("data"), st.get("wydawca"))
        out.append({"id": i, "osoba": f.parent.name, "rodzaj": r.get("kind"), "tytul": t, "data": d, "adres": u, "wydawca": (w or "").strip() or None,
                    "przeczytano": st.get("przeczytano") or datetime.date.today().isoformat(),
                    "czytal": (r.get("model") or "claude").split(":")[0], "wypowiedzi": len(r.get("statements", [])), "na_stronie": na_stronie[i]})
    zapisz(MATERIALY, "".join(json.dumps(m, ensure_ascii=False) + "\n" for m in out))
    return out


def przeczytane():
    """Identyfikatory, których nie trzeba czytać: mają plik lektury albo powtarzają przeczytany materiał."""
    return {f.stem for f in (AN / "wypowiedzi").glob("*/*.json")} | set(load(POWTORKI, {}))


def _adres(u):
    u = re.sub(r"^https?://(www\.|m\.)?|[#].*$|/$", "", (u or "").strip().lower())
    return re.sub(r"[?&](utm_\w+|fbclid|si|t|feature)=[^&]*", "", u)


def _yt(u):
    m = re.search(r"(?:v=|youtu\.be/|/shorts/|/live/|/embed/)([\w-]{11})", u or "")
    return m and m[1]


def znajdz(co):
    pow_, x = load(POWTORKI, {}), _yt(co) or co
    for m in materialy().values():
        if x in (m["id"], m["tytul"]) or ("/" in co and _adres(co) == _adres(m["adres"])):
            return m, None
    return (materialy().get(pow_[x]["wzor"]), x) if x in pow_ else (None, None)


# ---------- te same nagrania pod różnymi adresami ----------
def powtorki():
    out = {}
    for kat in sorted((KORPUS / "youtube").glob("*/txt")):
        teksty = {}
        for f in kat.glob("*.txt"):
            w = re.findall(r"[^\W\d_]+", re.sub(r"\[\d+:\d+(?::\d+)?\]", " ", f.read_text(encoding="utf-8")).lower())
            teksty[f.stem] = {hash(tuple(w[i:i + 3])) for i in range(len(w) - 2)}
        ids = sorted((i for i in teksty if len(teksty[i]) >= 200), key=lambda i: -len(teksty[i]))
        for n, a in enumerate(ids):
            for b in ids[n + 1:]:
                if b not in out and a not in out and (z := len(teksty[a] & teksty[b]) / len(teksty[b])) >= PROG_POWTORKI:
                    out[b] = {"wzor": a, "zgodnosc": round(z, 2)}
    czytane = {f.stem for f in (AN / "wypowiedzi").glob("*/*.json")}
    for b in [b for b, v in out.items() if b in czytane and v["wzor"] not in czytane]:  # wzorem jest nagranie już przeczytane
        out[out[b]["wzor"]] = {"wzor": b, "zgodnosc": out.pop(b)["zgodnosc"]}
    lokalne = {f.stem for f in (KORPUS / "youtube").glob("*/txt/*.txt")}
    out |= {b: v for b, v in load(POWTORKI, {}).items() if b not in lokalne}  # nagrań, których tu nie ma, nie da się porównać, więc zostaje wcześniejszy zapis
    zapisz(POWTORKI, json.dumps(dict(sorted(out.items())), ensure_ascii=False, indent=1) + "\n")
    return out


# ---------- kontrole tez ----------
def odcisk(p, wyp):
    return hashlib.sha1("\n".join(sorted(f"{s} {wyp[s]['quote']}" for s in p["statementIds"])).encode()).hexdigest()[:12]


def sprawdzona(rejestr, rodzaj, p, wyp):
    return any(k["rodzaj"] == rodzaj and k["odcisk"] == odcisk(p, wyp) for k in rejestr.get(p["id"], []))


def dopisz(rodzaj, wyniki, dane, kto, data=None):
    """wyniki: {id tezy: wynik albo None}. Ta sama kontrola tej samej treści nie zapisuje się drugi raz."""
    assert rodzaj in RODZAJE
    r, P = load(KONTROLE, {}), {p["id"]: p for p in dane["predictions"]}
    for i, w in wyniki.items():
        if i in P and not sprawdzona(r, rodzaj, P[i], dane["statements"]):
            r.setdefault(i, []).append({"rodzaj": rodzaj, "data": data or datetime.date.today().isoformat(), "kto": kto,
                                        **({"wynik": w} if w else {}), "odcisk": odcisk(P[i], dane["statements"])})
    wiersze = ",\n".join(f" {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}" for k, v in sorted(r.items()))
    zapisz(KONTROLE, "{\n" + wiersze + "\n}\n")


def main():
    dane, (krok, *arg) = load(ROOT / "lib/dane/predyktor.json"), sys.argv[1:] or ["stan"]
    if krok == "czy":
        for co in arg:
            m, kopia = znajdz(co)
            print(f"NIE  {co}" if not m else f"TAK  {m['tytul']} ({m['osoba']}, przeczytano {m['przeczytano']}, wypowiedzi {m['wypowiedzi']}, na stronie {m['na_stronie']})"
                  + (" – to samo nagranie pod innym adresem" if kopia else ""))
    elif krok == "teza":
        r, P = load(KONTROLE, {}), {p["id"]: p for p in dane["predictions"]}
        for i in arg:
            print(i, "" if i in P else "(nie ma takiej tezy na stronie)")
            for k in r.get(i, []):
                stara = i in P and k["odcisk"] != odcisk(P[i], dane["statements"])
                print(f"  {k['data']}  {RODZAJE[k['rodzaj']]}  ({k['kto']}) {k.get('wynik', '')}{'  – nieaktualna, teza ma nowe wypowiedzi' if stara else ''}")
    elif krok == "powtorki":
        for b, v in powtorki().items():
            print(b, "=", v["wzor"], v["zgodnosc"])
    elif krok == "stan":
        m = odswiez(dane)
        for o in sorted({x["osoba"] for x in m}):
            y = [x for x in m if x["osoba"] == o]
            print(f"{o}: przeczytane materiały {len(y)}, w tym czekające na ocenę {sum(x['wypowiedzi'] > 0 and not x['na_stronie'] for x in y)}; wypowiedzi {sum(x['wypowiedzi'] for x in y)}, na stronie {sum(x['na_stronie'] for x in y)}")
        c = Counter(k["rodzaj"] for v in load(KONTROLE, {}).values() for k in v)
        print("kontrole tez:", ", ".join(f"{RODZAJE[k]} {n}" for k, n in c.most_common()) or "brak")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
