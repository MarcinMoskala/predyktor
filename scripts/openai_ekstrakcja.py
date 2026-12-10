#!/usr/bin/env python3
"""Ekstrakcja wypowiedzi prognostycznych z artykułów korpusu przez API OpenAI.

Użycie:
  OPENAI_API_KEY=... python3 scripts/openai_ekstrakcja.py [--model gpt-5.5] [--effort high]
        [--workers 6] [--limit N] [--osoba jacek-bartosiak ...] [--dry-run]

Bierze artykuły o statusie public_text z korpus/indeks.jsonl, których nie ma jeszcze
w lib/analiza/wypowiedzi/<osoba>/, pomija identyczne przedruki (korpus/podobne-teksty.jsonl),
wysyła instrukcję docs/instrukcja-ekstrakcji.md + pełny tekst i zapisuje wynik
lib/analiza/wypowiedzi/<osoba>/<id>.json. Każdy plik przechodzi walidację
scripts/sprawdz_wypowiedzi.py; przy błędach (np. niedosłowny cytat) model dostaje listę
błędów i jedną szansę poprawki, a rekordy, które nadal są błędne, są odrzucane.
Log: lib/analiza/openai-ekstrakcja.log.jsonl (model, tokeny, liczba wypowiedzi, błędy).
"""
import argparse
import concurrent.futures as cf
import json
import os
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KORPUS = ROOT / "korpus"
OUT = ROOT / "lib" / "analiza" / "wypowiedzi"
LOG = ROOT / "lib" / "analiza" / "openai-ekstrakcja.log.jsonl"
PEOPLE = {"Jacek Bartosiak": "jacek-bartosiak", "Krzysztof Wojczal": "krzysztof-wojczal",
          "Jakub Dymek": "jakub-dymek"}
lock = threading.Lock()

CLAR = {"type": "array", "prefixItems": [{"type": "boolean"}, {"type": "string"}],
        "items": False, "minItems": 2, "maxItems": 2}
SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["speakerShare", "notes", "statements"],
    "properties": {
        "speakerShare": {"type": "number"},
        "notes": {"type": "string"},
        "statements": {"type": "array", "items": {
            "type": "object", "additionalProperties": False,
            "required": ["quote", "speaker", "claim", "topic", "type", "horizon", "certainty",
                         "certaintyWords", "clarity"],
            "properties": {
                "quote": {"type": "string"},
                "speaker": {"type": "string", "enum": ["pewne", "prawdopodobnie"]},
                "claim": {"type": "string"},
                "topic": {"type": "string"},
                "type": {"type": "string", "enum": ["prognoza", "warunkowa", "scenariusz", "ostrzezenie"]},
                "horizon": {"type": ["string", "null"]},
                "certainty": {"type": "string", "enum": ["wysoka", "srednia", "niska", "brak"]},
                "certaintyWords": {"type": "string"},
                "clarity": {"type": "object", "additionalProperties": False,
                            "required": ["podmiot", "rozstrzygalnosc", "termin", "kierunek"],
                            "properties": {k: CLAR for k in ["podmiot", "rozstrzygalnosc", "termin", "kierunek"]}},
            }}},
    },
}


def call(model, effort, messages):
    body = {"model": model, "reasoning": {"effort": effort}, "input": messages,
            "text": {"format": {"type": "json_schema", "name": "wypowiedzi", "schema": SCHEMA, "strict": True}}}
    req = urllib.request.Request("https://api.openai.com/v1/responses", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json",
                                          "Authorization": "Bearer " + os.environ.get("OPENAI_API_KEY", "proxy-injected")})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=900) as r:
                d = json.load(r)
            text = "".join(c.get("text", "") for o in d["output"] if o["type"] == "message" for c in o["content"])
            return json.loads(text), d.get("usage", {})
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:400]
            if e.code in (429, 500, 502, 503, 504) and "insufficient_quota" not in msg:
                time.sleep(20 * (attempt + 1))
                continue
            raise RuntimeError(f"HTTP {e.code}: {msg}")
        except (TimeoutError, urllib.error.URLError):
            time.sleep(20 * (attempt + 1))
    raise RuntimeError("zbyt wiele nieudanych prób")


def validate(path):
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "sprawdz_wypowiedzi.py"), str(path)],
                       capture_output=True, text=True)
    lines = r.stdout.strip().splitlines()
    return [l.strip() for l in lines[1:]] if lines and "OK" not in lines[0] else []


def process(rec, person, model, effort, instr):
    text = (KORPUS / rec["file"]).read_text(encoding="utf-8")
    meta = {k: rec.get(k) for k in ["title", "date", "source", "author", "byline", "coauthors", "kind",
                                    "role", "attribution", "author_role", "url"] if rec.get(k)}
    name = [k for k, v in PEOPLE.items() if v == person][0]
    user = (f"Analityk: {name}. Przeczytaj w całości poniższy artykuł i zapisz KAŻDĄ wypowiedź prognostyczną "
            f"tego analityka zgodnie z instrukcją. Data publikacji: {rec.get('date')} – prognoza to teza o "
            f"przyszłości względem tej daty. W wywiadzie zapisuj tylko odpowiedzi analityka, nie pytania. "
            f"Pole `time` pomiń (artykuł). `quote` kopiuj znak w znak z tekstu (8–60 słów).\n\n"
            f"METADANE: {json.dumps(meta, ensure_ascii=False)}\n\nTEKST:\n{text}")
    msgs = [{"role": "developer", "content": instr}, {"role": "user", "content": user}]
    out, usage = call(model, effort, msgs)
    dest = OUT / person / f"{rec['id']}.json"
    rec_out = {"sourceId": rec["id"], "kind": "article", "person": person,
               "speakerShare": min(max(out.get("speakerShare") or 1, 0.01), 1), "notes": out["notes"],
               "model": model, "statements": [dict(s, time=None) for s in out["statements"]]}
    dest.write_text(json.dumps(rec_out, ensure_ascii=False, indent=1), encoding="utf-8")
    errs, fixed = validate(dest), 0
    if errs:
        msgs += [{"role": "assistant", "content": json.dumps(out, ensure_ascii=False)},
                 {"role": "user", "content": "Walidator odrzucił część rekordów:\n" + "\n".join(errs) +
                  "\nPopraw je: cytaty muszą być dosłownymi podciągami tekstu (skopiuj ponownie z artykułu). "
                  "Zwróć pełną, poprawioną listę."}]
        out2, u2 = call(model, effort, msgs)
        usage = {k: usage.get(k, 0) + u2.get(k, 0) for k in ("input_tokens", "output_tokens", "total_tokens")}
        rec_out["statements"] = [dict(s, time=None) for s in out2["statements"]]
        rec_out["notes"] = out2["notes"]
        dest.write_text(json.dumps(rec_out, ensure_ascii=False, indent=1), encoding="utf-8")
        errs = validate(dest)
        if errs:  # odrzuć pozostałe błędne rekordy
            bad = {int(e.split(":")[0].lstrip("#")) for e in errs if e.startswith("#")}
            rec_out["statements"] = [s for i, s in enumerate(rec_out["statements"]) if i not in bad]
            rec_out["notes"] += f" [Odrzucono {len(bad)} rekordów z niedosłownym cytatem.]"
            dest.write_text(json.dumps(rec_out, ensure_ascii=False, indent=1), encoding="utf-8")
            fixed = len(bad)
            errs = validate(dest)
    with lock:
        with LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"id": rec["id"], "person": person, "model": model, "n": len(rec_out["statements"]),
                                "dropped": fixed, "errors": errs, "usage": usage}, ensure_ascii=False) + "\n")
    return rec["id"], len(rec_out["statements"]), fixed, errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="gpt-5.5")
    ap.add_argument("--effort", default="high")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--osoba", nargs="*")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    instr = (ROOT / "docs" / "instrukcja-ekstrakcji.md").read_text(encoding="utf-8")
    dup = set()
    for line in (KORPUS / "podobne-teksty.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if "identyczna" in r.get("relation", "") or float(r.get("overlap") or 0) >= 0.95:
            dup.add(r["id_b"])  # przedruk – czytamy tylko id_a
    todo = []
    for line in (KORPUS / "indeks.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        p = PEOPLE.get(r.get("person"))
        if not p or r.get("status") != "public_text" or not r.get("file") or r["id"] in dup:
            continue
        if a.osoba and p not in a.osoba:
            continue
        if (OUT / p / f"{r['id']}.json").exists():
            continue
        todo.append((r, p))
    todo = todo[: a.limit] if a.limit else todo
    words = sum(len((KORPUS / r["file"]).read_text(encoding="utf-8").split()) for r, _ in todo)
    print(f"Do przetworzenia: {len(todo)} artykułów, {words} słów (pominięte przedruki: {len(dup)})")
    if a.dry_run:
        return
    with cf.ThreadPoolExecutor(a.workers) as ex:
        futs = {ex.submit(process, r, p, a.model, a.effort, instr): r["id"] for r, p in todo}
        for i, fu in enumerate(cf.as_completed(futs), 1):
            try:
                sid, n, dropped, errs = fu.result()
                print(f"[{i}/{len(todo)}] {sid}: {n} wypowiedzi" + (f", odrzucono {dropped}" if dropped else ""), flush=True)
            except Exception as e:
                print(f"[{i}/{len(todo)}] {futs[fu]}: BŁĄD {e}", flush=True)
                if "insufficient_quota" in str(e):
                    ex.shutdown(cancel_futures=True)
                    sys.exit("Brak środków na koncie OpenAI – przerwano.")


if __name__ == "__main__":
    main()
