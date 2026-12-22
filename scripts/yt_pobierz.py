#!/usr/bin/env python3
"""Pobiera napisy (PL, automatyczne lub ręczne) z YouTube i zapisuje znormalizowaną transkrypcję.

Użycie:
  python3 scripts/yt_pobierz.py <osoba-id> <video_id> [<video_id> ...]

Wynik: korpus/youtube/<osoba-id>/<video_id>.json z polami:
  id, url, title, channel, date (YYYY-MM-DD), duration, subtitleKind, words, segments[[start_s, text], ...]
Po każdym pobraniu odświeża korpus/youtube/<osoba-id>/index.json.
"""
import glob
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def segments_from_json3(path):
    data = json.load(open(path, encoding="utf-8"))
    out = []
    for ev in data.get("events", []):
        segs = ev.get("segs")
        if not segs:
            continue
        text = "".join(s.get("utf8", "") for s in segs).replace("\n", " ").strip()
        if not text:
            continue
        out.append([round(ev.get("tStartMs", 0) / 1000, 1), text])
    return out


def fetch(person, vid):
    dest_dir = os.path.join(ROOT, "korpus", "youtube", person)
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, vid + ".json")
    if os.path.exists(dest):
        print(f"{vid}: już jest")
        return True
    with tempfile.TemporaryDirectory() as tmp:
        cmd = [
            "yt-dlp", "--js-runtimes", "node", "--extractor-args", "youtube:lang=pl", "--skip-download", "--write-subs", "--write-auto-subs",
            "--sub-langs", "pl-orig,pl", "--sub-format", "json3",
            "--write-info-json", "-o", os.path.join(tmp, "%(id)s.%(ext)s"),
            "--no-warnings", "-q", "https://www.youtube.com/watch?v=" + vid,
        ]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        err = (r.stderr or "").lower()
        if any(k in err for k in ("not a bot", "sign in to confirm", "http error 429", "too many requests")):
            print(f"{vid}: BLOKADA YouTube – {r.stderr.strip()[-300:]}")
            raise SystemExit(2)  # nie obchodzimy blokad: przerwij całe pobieranie
        info_p = os.path.join(tmp, vid + ".info.json")
        if not os.path.exists(info_p):
            print(f"{vid}: BŁĄD – brak metadanych ({r.stderr.strip()[-160:]})")
            return False
        info = json.load(open(info_p, encoding="utf-8"))
        # Preferuj ręczne napisy PL, potem automatyczne (pl-orig).
        manual = os.path.join(tmp, vid + ".pl.json3")
        auto = os.path.join(tmp, vid + ".pl-orig.json3")
        kind = None
        if "pl" in (info.get("subtitles") or {}) and os.path.exists(manual):
            src, kind = manual, "ręczne"
        elif os.path.exists(auto):
            src, kind = auto, "automatyczne"
        elif os.path.exists(manual):
            src, kind = manual, "automatyczne"
        else:
            print(f"{vid}: BŁĄD – brak polskich napisów")
            return False
        segs = segments_from_json3(src)
        words = sum(len(t.split()) for _, t in segs)
        d = info.get("upload_date") or ""
        rec = {
            "id": vid,
            "url": "https://www.youtube.com/watch?v=" + vid,
            "title": info.get("title"),
            "channel": info.get("channel") or info.get("uploader"),
            "date": f"{d[:4]}-{d[4:6]}-{d[6:]}" if len(d) == 8 else None,
            "duration": info.get("duration"),
            "description": (info.get("description") or "")[:1500],
            "subtitleKind": kind,
            "words": words,
            "segments": segs,
        }
        json.dump(rec, open(dest, "w", encoding="utf-8"), ensure_ascii=False)
        print(f"{vid}: OK {rec['date']} {words} słów – {rec['title']}")
        return True


def reindex(person):
    d = os.path.join(ROOT, "korpus", "youtube", person)
    rows = []
    for p in sorted(glob.glob(os.path.join(d, "*.json"))):
        if p.endswith("index.json"):
            continue
        r = json.load(open(p, encoding="utf-8"))
        if not isinstance(r, dict) or "segments" not in r:
            continue  # np. wybor.json
        rows.append({k: r[k] for k in ("id", "url", "title", "channel", "date", "duration", "subtitleKind", "words")})
    rows.sort(key=lambda r: r["date"] or "")
    json.dump(rows, open(os.path.join(d, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Indeks {person}: {len(rows)} filmów, {sum(r['words'] for r in rows)} słów")


if __name__ == "__main__":
    import time
    person, vids = sys.argv[1], sys.argv[2:]
    pause = float(os.environ.get("YT_PRZERWA", "0"))  # sekundy między filmami
    for i, v in enumerate(vids):
        if i and pause:
            time.sleep(pause)
        try:
            fetch(person, v)
        except Exception as e:  # noqa: BLE001
            print(f"{v}: BŁĄD – {e}")
    reindex(person)
