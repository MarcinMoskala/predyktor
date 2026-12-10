#!/usr/bin/env python3
"""Powolne pobieranie transkrypcji z kolejki, z poszanowaniem limitów YouTube.

Użycie: python3 scripts/yt_kolejka.py KOLEJKA.txt [--przerwa 60] [--czekaj 3600] [--start-za 0]

KOLEJKA.txt: linie „<osoba-id> <video_id>”. Pobrane już filmy są pomijane. Między filmami przerwa
(--przerwa s, z losowym rozrzutem ±20%). Gdy yt_pobierz.py zgłosi blokadę (HTTP 429, „not a bot”;
kod wyjścia 2), kolejka czeka --czekaj sekund i próbuje tego samego filmu ponownie; po 3 blokadach
z rzędu kończy pracę (kod 2). Nie używamy cookies, proxy ani zmiany tożsamości – tylko wolniejsze tempo.
Postęp: korpus/youtube/kolejka.log.
"""
import argparse
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "korpus" / "youtube" / "kolejka.log"


def log(msg):
    line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kolejka")
    ap.add_argument("--przerwa", type=float, default=60)
    ap.add_argument("--czekaj", type=float, default=3600)
    ap.add_argument("--start-za", type=float, default=0)
    a = ap.parse_args()
    items = [l.split() for l in Path(a.kolejka).read_text(encoding="utf-8").splitlines() if l.strip()]
    todo = [(p, v) for p, v in items if not (ROOT / "korpus" / "youtube" / p / f"{v}.json").exists()]
    log(f"kolejka: {len(todo)} filmów do pobrania (z {len(items)})")
    if a.start_za:
        log(f"czekam {a.start_za:.0f} s przed startem")
        time.sleep(a.start_za)
    blocks, done, persons = 0, 0, set()
    i = 0
    while i < len(todo):
        p, v = todo[i]
        r = subprocess.run([sys.executable, str(ROOT / "scripts/yt_pobierz.py"), p, v], capture_output=True, text=True)
        out = (r.stdout.strip().splitlines() or ["?"])[0]
        if r.returncode == 2:
            blocks += 1
            log(f"BLOKADA ({blocks}/3) przy {p}/{v}: {out[-200:]}")
            if blocks >= 3:
                log("3 blokady z rzędu – przerywam kolejkę")
                sys.exit(2)
            time.sleep(a.czekaj)
            continue
        blocks = 0
        done += out.endswith("OK") or ": OK" in out
        persons.add(p)
        log(f"[{i + 1}/{len(todo)}] {p}: {out[:160]}")
        i += 1
        time.sleep(a.przerwa * random.uniform(0.8, 1.2))
    for p in persons:
        subprocess.run([sys.executable, str(ROOT / "scripts/yt_tekst.py"), p], capture_output=True)
    log(f"koniec kolejki: pobrano {done}")


if __name__ == "__main__":
    main()
