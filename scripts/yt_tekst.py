#!/usr/bin/env python3
"""Zamienia transkrypcje JSON z korpus/youtube/<osoba>/ na czytelny tekst z znacznikami czasu.

Użycie: python3 scripts/yt_tekst.py [<osoba-id> ...]
Wynik: korpus/youtube/<osoba>/txt/<video_id>.txt – nagłówek z metadanymi, potem linie
"[mm:ss] tekst" zgrupowane w ~30-sekundowe bloki. Cytaty w analizie muszą być dosłownymi
fragmentami tekstu (bez znaczników czasu).
"""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ts(sec):
    sec = int(sec)
    h, m, s = sec // 3600, sec % 3600 // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def convert(person):
    base = os.path.join(ROOT, "korpus", "youtube", person)
    out_dir = os.path.join(base, "txt")
    os.makedirs(out_dir, exist_ok=True)
    n = 0
    for p in sorted(glob.glob(os.path.join(base, "*.json"))):
        if p.endswith("index.json"):
            continue
        r = json.load(open(p, encoding="utf-8"))
        if not isinstance(r, dict) or "segments" not in r:
            continue  # np. wybor.json
        lines = [
            f"TYTUŁ: {r['title']}",
            f"KANAŁ: {r['channel']}",
            f"DATA: {r['date']}",
            f"URL: {r['url']}",
            f"NAPISY: {r['subtitleKind']} (bez podziału na mówców)",
            "OPIS: " + (r.get("description") or "").replace("\n", " ")[:600],
            "",
        ]
        block_start, block = None, []
        for start, text in r["segments"]:
            if block_start is None:
                block_start = start
            block.append(text)
            if start - block_start >= 30:
                lines.append(f"[{ts(block_start)}] " + " ".join(block))
                block_start, block = None, []
        if block:
            lines.append(f"[{ts(block_start)}] " + " ".join(block))
        open(os.path.join(out_dir, r["id"] + ".txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
        n += 1
    print(f"{person}: {n} plików tekstowych")


if __name__ == "__main__":
    people = sys.argv[1:] or [os.path.basename(d) for d in glob.glob(os.path.join(ROOT, "korpus", "youtube", "*")) if os.path.isdir(d)]
    for person in people:
        convert(person)
