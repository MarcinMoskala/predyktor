#!/usr/bin/env python3
"""Scala źródła z czasu wypowiedzi (lib/analiza/zrodla-tla/wynik-NN.json) w lib/analiza/predykcje/slepa-ocena.json.

Użycie: python3 scripts/scal_zrodla.py [--odrzuc lib/analiza/zrodla-tla/odrzucone.json]

Wyniki mają anonimowe klucze Z0001…; lib/analiza/zrodla-tla/mapa.json zamienia je na id predykcji.
Nadpisywane są wyłącznie pola prior, priorConfidence, priorContext, priorReference (+ "priorSource": "codex");
rozstrzygnięcie ślepej oceny (outcome, outcomeNote, evidence…) zostaje nietknięte.

Źródło przechodzi, gdy ma tytuł, URL http(s) i datę RRRR-MM(-DD) nie późniejszą niż ~4 tygodnie po dacie
pierwszej wypowiedzi. Wpis jest scalany tylko wtedy, gdy zostało w nim co najmniej jedno źródło.
Plik odrzucone.json (opcjonalny) to lista URL-i lub par {"id", "url"} odrzuconych przy ręcznej kontroli.
"""
import argparse
import datetime as dt
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "lib/analiza/zrodla-tla"
SLEPA = ROOT / "lib/analiza/predykcje/slepa-ocena.json"
DANE = ROOT / "lib/dane/predyktor.json"
CONF = {"wysoka", "srednia", "niska"}
GRACE = dt.timedelta(days=31)


def parse_date(s):
    m = re.match(r"^(\d{4})-(\d{2})(?:-(\d{2}))?", str(s or ""))
    if not m:
        return None
    try:
        return dt.date(int(m[1]), int(m[2]), int(m[3] or 1))
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--odrzuc", default=str(D / "odrzucone.json"))
    a = ap.parse_args()
    mapa = json.loads((D / "mapa.json").read_text(encoding="utf-8"))
    slepa = json.loads(SLEPA.read_text(encoding="utf-8"))
    first = {p["id"]: p.get("firstDate") for p in json.loads(DANE.read_text(encoding="utf-8"))["predictions"]}
    rej = json.loads(Path(a.odrzuc).read_text(encoding="utf-8")) if Path(a.odrzuc).exists() else []
    rej_urls = {r if isinstance(r, str) else (r["id"], r["url"]) for r in rej}
    stats = {"wpisy": 0, "scalone": 0, "bez_zrodla": 0, "zrodla_ok": 0, "zrodla_odrzucone": 0, "zmiana_prior": 0}
    for f in sorted(D.glob("wynik-*.json")):
        res = json.loads(f.read_text(encoding="utf-8"))
        for zid, r in res.items():
            stats["wpisy"] += 1
            pid = mapa.get(zid)
            if not pid or pid not in slepa:
                print("nieznany klucz", f.name, zid)
                continue
            fd = parse_date(first.get(pid))
            refs = []
            for ref in r.get("priorReference") or []:
                url, d = (ref.get("url") or "").strip(), parse_date(ref.get("date"))
                ok = (url.startswith("http") and ref.get("title") and d and fd and d <= fd + GRACE
                      and url not in rej_urls and (pid, url) not in rej_urls)
                stats["zrodla_ok" if ok else "zrodla_odrzucone"] += 1
                if ok:
                    refs.append({"title": ref["title"].strip(), "url": url, "date": ref["date"]})
            if not refs:
                stats["bez_zrodla"] += 1
                continue
            try:
                prior = min(max(float(r["prior"]), 0.01), 0.99)
            except (KeyError, TypeError, ValueError):
                continue
            e = slepa[pid]
            if e.get("prior") is not None and abs(e["prior"] - prior) >= 0.005:
                stats["zmiana_prior"] += 1
            e.update(prior=prior, priorConfidence=r.get("priorConfidence") if r.get("priorConfidence") in CONF else "srednia",
                     priorContext=(r.get("priorContext") or e.get("priorContext") or "").strip(),
                     priorReference=refs[:2], priorSource="codex")
            stats["scalone"] += 1
    SLEPA.write_text(json.dumps(dict(sorted(slepa.items())), ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False))
    print("Predykcji ze źródłem tła:", sum(1 for v in slepa.values() if v.get("priorReference")))


if __name__ == "__main__":
    main()
