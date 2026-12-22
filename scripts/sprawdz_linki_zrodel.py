#!/usr/bin/env python3
"""Sprawdza, czy URL-e źródeł tła (lib/analiza/zrodla-tla/wynik-*.json) istnieją.

Użycie: python3 scripts/sprawdz_linki_zrodel.py [--audyt] [--workers 12]
--audyt sprawdza źródła faktów z audytu ocen (audyt, audyt-druga, audyt-arbitraz), z własnym linki.json i odrzucone.json.

Kody 404/410/400 i błędy DNS → URL trafia do lib/analiza/zrodla-tla/odrzucone.json (scal_zrodla.py go pominie).
Kody 401/403/429 i przekroczenie czasu traktujemy jako blokadę automatów, nie brak strony – URL zostaje.
Wyniki w lib/analiza/zrodla-tla/linki.json (url → kod), żeby nie sprawdzać drugi raz.
"""
import argparse
import concurrent.futures as cf
import json
import subprocess
from pathlib import Path

AN = Path(__file__).resolve().parents[1] / "lib/analiza"
DEAD = {"400", "404", "410", "000-dns"}


def code(url):
    r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-L", "-m", "25", "-A", "Mozilla/5.0", "-w", "%{http_code}", url],
                       capture_output=True, text=True)
    c = r.stdout.strip() or "000"
    if c == "000" and r.returncode == 6:  # nie rozwiązano nazwy hosta
        c = "000-dns"
    return url, c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--audyt", action="store_true")
    a = ap.parse_args()
    D, pole = (AN / "audyt", "fakty") if a.audyt else (AN / "zrodla-tla", "priorReference")
    kat = [D, AN / "audyt-druga", AN / "audyt-arbitraz", AN / "audyt-kontekst"] if a.audyt else [D]
    CACHE, REJ = D / "linki.json", D / "odrzucone.json"
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    urls = sorted({x["url"] for d in kat for f in d.glob("wynik-*.json") for v in json.loads(f.read_text()).values()
                   for x in v.get(pole) or [] if str(x.get("url")).startswith("http")} - set(cache))
    with cf.ThreadPoolExecutor(a.workers) as ex:
        for u, c in ex.map(code, urls):
            cache[u] = c
    CACHE.write_text(json.dumps(cache, indent=1, ensure_ascii=False))
    rej = json.loads(REJ.read_text()) if REJ.exists() else []
    dead = sorted(u for u, c in cache.items() if c in DEAD and u not in rej)
    REJ.write_text(json.dumps(rej + dead, indent=1, ensure_ascii=False))
    stats = {}
    for c in cache.values():
        stats[c] = stats.get(c, 0) + 1
    print(f"sprawdzono {len(urls)} nowych URL-i; kody: {dict(sorted(stats.items()))}; nowo odrzucone: {len(dead)}")


if __name__ == "__main__":
    main()
