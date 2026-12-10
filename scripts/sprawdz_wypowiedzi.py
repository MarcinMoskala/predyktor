#!/usr/bin/env python3
"""Sprawdza pliki lib/analiza/wypowiedzi/<osoba>/<id>.json: format i dosłowność cytatów.

Użycie: python3 scripts/sprawdz_wypowiedzi.py <plik.json> [...]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import zbuduj as z  # noqa: E402

TYPES = {"prognoza", "warunkowa", "scenariusz", "ostrzezenie"}
CERT = {"wysoka", "srednia", "niska", "brak"}


def check(path):
    rec = json.loads(Path(path).read_text(encoding="utf-8"))
    errs = []
    person, sid, kind = rec.get("person"), rec.get("sourceId"), rec.get("kind")
    if kind not in ("video", "article"):
        errs.append("kind musi być video lub article")
    if not isinstance(rec.get("speakerShare"), (int, float)) or not 0 < rec["speakerShare"] <= 1:
        errs.append("speakerShare musi być liczbą z (0,1]")
    index = None
    if kind == "article":
        index = z.load_index().get(sid)
        if not index:
            errs.append(f"nieznany artykuł {sid}")
    for i, s in enumerate(rec.get("statements", [])):
        tag = f"#{i}"
        for k in ("quote", "claim", "topic", "type", "certainty", "clarity"):
            if not s.get(k):
                errs.append(f"{tag}: brak pola {k}")
        if s.get("type") not in TYPES:
            errs.append(f"{tag}: type spoza {TYPES}")
        if s.get("certainty") not in CERT:
            errs.append(f"{tag}: certainty spoza {CERT}")
        cl = s.get("clarity") or {}
        for k in z.CRITERIA:
            v = cl.get(k)
            if not (isinstance(v, list) and len(v) == 2 and isinstance(v[0], bool)):
                errs.append(f"{tag}: clarity.{k} musi być [bool, \"uzasadnienie\"]")
        q = s.get("quote") or ""
        if kind == "video":
            ctx = z.video_context(person, sid, q, None)
            if not ctx or not ctx.get("exact"):
                errs.append(f"{tag}: cytat nie jest dosłownym fragmentem transkrypcji: {q[:70]}")
            if not s.get("time"):
                errs.append(f"{tag}: brak time")
        elif index:
            if not z.article_context(index["file"], q):
                errs.append(f"{tag}: cytat nie jest dosłownym fragmentem artykułu: {q[:70]}")
    n = len(rec.get("statements", []))
    print(f"{path}: {n} wypowiedzi, " + ("OK" if not errs else f"{len(errs)} błędów"))
    for e in errs:
        print("   ", e)
    return not errs


if __name__ == "__main__":
    ok = all([check(p) for p in sys.argv[1:]])
    sys.exit(0 if ok else 1)
