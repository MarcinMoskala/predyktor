#!/usr/bin/env python3
"""Ekstrakcja wypowiedzi prognostycznych z artykułów i transkrypcji przez Codex CLI (subskrypcja ChatGPT).

Użycie:
  python3 scripts/codex_ekstrakcja.py [--osoba krzysztof-wojczal ...] [--rodzaj article video]
        [--workers 6] [--limit N] [--slow 14000] [--model gpt-6.2-astra] [--effort high] [--dry-run]

Bierze materiały, których nie ma jeszcze w lib/analiza/wypowiedzi/<osoba>/:
  - artykuły public_text z korpus/indeks.jsonl (bez przedruków z korpus/podobne-teksty.jsonl),
  - transkrypcje korpus/youtube/<osoba>/<id>.json (tekst z korpus/youtube/<osoba>/txt/, zob. yt_tekst.py).
Grupuje je w zlecenia (jedna osoba, do --slow słów). Codex czyta docs/instrukcja-ekstrakcji.md
i całe teksty, zapisuje lib/analiza/wypowiedzi/<osoba>/<id>.json, sam uruchamia
scripts/sprawdz_wypowiedzi.py i raz poprawia błędy. Potem ten skrypt waliduje jeszcze raz
i odrzuca rekordy nadal błędne (niedosłowne cytaty itp.). Log: lib/analiza/codex-ekstrakcja.log.jsonl.
"""
import argparse
import concurrent.futures as cf
import json
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KORPUS = ROOT / "korpus"
OUT = ROOT / "lib" / "analiza" / "wypowiedzi"
TASKS = ROOT / "lib" / "analiza" / "codex-zlecenia"
LOG = ROOT / "lib" / "analiza" / "codex-ekstrakcja.log.jsonl"
sys.path.insert(0, str(ROOT / "scripts"))
import rejestr  # noqa: E402
import zbuduj as z  # noqa: E402

PEOPLE = {p["name"]: p["id"] for p in z.PEOPLE}
NAMES = {v: k for k, v in PEOPLE.items()}
ORDER = ["krzysztof-wojczal", "jacek-bartosiak", "pawel-jezowski", "jakub-dymek"]
lock = threading.Lock()
LIMIT = threading.Event()

PROMPT = """Wykonujesz zadanie w Codex CLI w repozytorium projektu Predyktor. Nie commituj. Nie modyfikuj innych plików niż wskazane pliki wyjściowe.

Zadanie: wyłowić WSZYSTKIE wypowiedzi prognostyczne analityka {NAME} z materiałów wymienionych w pliku {TASK}.
1. Przeczytaj w całości docs/instrukcja-ekstrakcji.md – to wiążąca instrukcja (pola, typy, kryteria jasności, format pliku).
2. Dla KAŻDEGO materiału z listy przeczytaj CAŁY tekst (wszystkie linie – czytaj w kawałkach, jeśli jest długi) i zapisz plik wyjściowy wskazany przy materiale: JSON {{"sourceId", "kind", "person", "speakerShare", "notes", "statements": [...]}}.
   - person = "{PERSON}", sourceId i kind dokładnie jak na liście.
   - Prognoza to teza o przyszłości względem daty materiału.
   - quote: znak w znak z pliku (8–60 słów), kopiuj programistycznie lub bardzo starannie; w transkrypcjach bez znaczników [mm:ss].
   - artykuł: "time": null; wideo: "time" = znacznik bloku, w którym zaczyna się cytat; ustal z kontekstu, kto mówi (tylko słowa {NAME}, nie prowadzącego ani innych gości).
   - claim: neutralna parafraza samej tezy o świecie („Rosja zbankrutuje do końca 2017 r.”), BEZ nazwiska i bez „autor/analityk spodziewa się” – parafrazy trafiają potem do ślepej oceny.
   - Jedna teza = jeden rekord na materiał: gdy ta sama prognoza wraca kilka razy w tym samym materiale, zapisz tylko najmocniej i najjaśniej sformułowane miejsce (ew. drugie, jeśli zmienia termin lub pewność).
   - Nie zapisuj: ogólnych mechanizmów i prawidłowości bez konkretnego podmiotu i zdarzenia („wolny rynek zmniejsza posłuszeństwo”), streszczeń cudzych planów lub zapowiedzi, jeśli analityk sam nie przewiduje ich realizacji, ani opisów stanu obecnego.
   - Zapisuj natomiast każdą konkretną, sprawdzalną lub kierunkową tezę o przyszłości – także mglistą i warunkową.
   - Brak prognoz → pusta lista statements (to też wynik).
3. Po zapisaniu każdego pliku uruchom: python3 scripts/sprawdz_wypowiedzi.py <plik>. Jeśli są błędy, popraw te rekordy RAZ (ponownie skopiuj cytat z tekstu); rekordów, których nie umiesz poprawić, nie zostawiaj.
Na koniec zwróć jedną linię: ile materiałów, ile wypowiedzi.
"""


def validate(path):
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "sprawdz_wypowiedzi.py"), str(path)],
                       capture_output=True, text=True, cwd=ROOT)
    lines = r.stdout.strip().splitlines()
    if not lines:
        return ["walidator nie zwrócił wyniku: " + r.stderr[-300:]]
    return [l.strip() for l in lines[1:]] if "OK" not in lines[0] else []


def todo_list(osoby, rodzaje):
    rejestr.powtorki()
    out, zrobione = [], rejestr.przeczytane()  # także to samo nagranie pod innym adresem
    if "article" in rodzaje:
        dup = set()
        for line in (KORPUS / "podobne-teksty.jsonl").read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if "identyczna" in r.get("relation", "") or float(r.get("overlap") or 0) >= 0.95:
                dup.add(r["id_b"])
        for line in (KORPUS / "indeks.jsonl").read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            p = PEOPLE.get(r.get("person"))
            if not p or p not in osoby or r.get("status") != "public_text" or not r.get("file") or r["id"] in dup:
                continue
            if r["id"] in zrobione:
                continue
            words = len((KORPUS / r["file"]).read_text(encoding="utf-8").split())
            out.append({"person": p, "kind": "article", "id": r["id"], "file": f"korpus/{r['file']}",
                        "date": r.get("date"), "title": r.get("title"), "source": r.get("source"),
                        "note": r.get("attribution") or r.get("kind") or "", "words": words})
    if "video" in rodzaje:
        for p in osoby:
            base = KORPUS / "youtube" / p
            for f in sorted(base.glob("*.json")):
                if f.name == "index.json" or f.stem in zrobione:
                    continue
                txt = base / "txt" / f"{f.stem}.txt"
                if not txt.exists():
                    subprocess.run([sys.executable, str(ROOT / "scripts/yt_tekst.py"), p], capture_output=True)
                if not txt.exists():
                    continue
                r = json.loads(f.read_text(encoding="utf-8"))
                out.append({"person": p, "kind": "video", "id": f.stem, "file": str(txt.relative_to(ROOT)),
                            "date": r.get("date"), "title": r.get("title"), "source": r.get("channel"),
                            "note": "", "words": r.get("words") or len(txt.read_text(encoding="utf-8").split())})
    out.sort(key=lambda x: (ORDER.index(x["person"]) if x["person"] in ORDER else 9, x["kind"] != "article"))
    return out


def batches(items, max_words, max_items=8):
    cur, words = [], 0
    for it in items:
        if cur and (cur[0]["person"] != it["person"] or words + it["words"] > max_words or len(cur) >= max_items):
            yield cur
            cur, words = [], 0
        cur.append(it)
        words += it["words"]
    if cur:
        yield cur


RUN = time.strftime("%m%d%H%M%S")  # równoległe przebiegi nie nadpisują sobie plików zleceń


def run_batch(nr, items, model, effort):
    if LIMIT.is_set():
        return nr, items, "limit"
    person = items[0]["person"]
    TASKS.mkdir(parents=True, exist_ok=True)
    task = TASKS / f"ekstrakcja-{RUN}-{nr:04d}.txt"
    lines = [f"ANALITYK: {NAMES[person]} ({person})", ""]
    for it in items:
        lines += [f"- sourceId: {it['id']}", f"  kind: {it['kind']}", f"  plik z tekstem: {it['file']}",
                  f"  data: {it['date']}", f"  tytuł: {it['title']}", f"  źródło: {it['source']}",
                  f"  uwagi: {it['note']}", f"  słów: {it['words']}",
                  f"  PLIK WYJŚCIOWY: lib/analiza/wypowiedzi/{person}/{it['id']}.json", ""]
    task.write_text("\n".join(lines), encoding="utf-8")
    prompt = PROMPT.format(NAME=NAMES[person], PERSON=person, TASK=task.relative_to(ROOT))
    cmd = ["codex", "exec", "-s", "workspace-write", "-c", 'approval_policy="never"', "--skip-git-repo-check",
           "-m", model, "-c", f"model_reasoning_effort={effort}", "-C", str(ROOT), prompt]
    t = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    tail = r.stdout[-3000:] + r.stderr[-3000:]
    if any(k in tail.lower() for k in ("usage limit", "rate limit", "limit reached", "quota")) and r.returncode:
        LIMIT.set()
    res = []
    for it in items:
        dest = OUT / person / f"{it['id']}.json"
        if not dest.exists():
            res.append((it["id"], None, 0))
            continue
        try:
            rec = json.loads(dest.read_text(encoding="utf-8"))
        except ValueError:
            dest.unlink()
            res.append((it["id"], None, 0))
            continue
        rec.update(sourceId=it["id"], kind=it["kind"], person=person, model=f"codex:{model}")
        try:
            rec["speakerShare"] = min(max(float(rec.get("speakerShare") or 1), 0.01), 1)
        except (TypeError, ValueError):
            rec["speakerShare"] = 1
        if it["kind"] == "article":
            rec["statements"] = [dict(s, time=None) for s in rec.get("statements", [])]
        dest.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
        errs, dropped = validate(dest), 0
        if errs:
            bad = {int(e.split(":")[0].lstrip("#")) for e in errs if e.startswith("#")}
            if any(not e.startswith("#") for e in errs):
                dest.unlink()  # błąd całego pliku – materiał wróci do kolejki
                res.append((it["id"], None, 0))
                continue
            rec["statements"] = [s for i, s in enumerate(rec["statements"]) if i not in bad]
            rec["notes"] = (rec.get("notes") or "") + f" [Odrzucono {len(bad)} rekordów niezgodnych z walidatorem.]"
            dest.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
            dropped = len(bad)
        res.append((it["id"], len(rec["statements"]), dropped))
    with lock, LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"batch": nr, "person": person, "model": model, "rc": r.returncode,
                            "s": round(time.time() - t), "items": res, "tail": tail[-500:]}, ensure_ascii=False) + "\n")
    return nr, res, r.returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--osoba", nargs="*", default=ORDER)
    ap.add_argument("--rodzaj", nargs="*", default=["article", "video"])
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--limit", type=int, help="najwyżej tyle materiałów")
    ap.add_argument("--slow", type=int, default=14000, help="maks. słów w jednym zleceniu")
    ap.add_argument("--model", default="gpt-6.2-astra")
    ap.add_argument("--effort", default="high")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    items = todo_list([p for p in a.osoba if p in NAMES], a.rodzaj)
    items = items[: a.limit] if a.limit else items
    bs = list(batches(items, a.slow))
    print(f"Do przetworzenia: {len(items)} materiałów, {sum(i['words'] for i in items)} słów, {len(bs)} zleceń")
    for p in a.osoba:
        n = [i for i in items if i["person"] == p]
        if n:
            print(f"  {p}: {sum(i['kind'] == 'article' for i in n)} art., {sum(i['kind'] == 'video' for i in n)} wideo")
    if a.dry_run:
        return
    start = 1
    tot = 0
    with cf.ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(run_batch, start + i, b, a.model, a.effort) for i, b in enumerate(bs)]
        for i, fu in enumerate(cf.as_completed(futs), 1):
            nr, res, rc = fu.result()
            if rc == "limit":
                continue
            ok = [x for x in res if x[1] is not None]
            tot += sum(x[1] for x in ok)
            print(f"[{i}/{len(bs)}] zlecenie {nr}: {len(ok)}/{len(res)} materiałów, "
                  f"{sum(x[1] for x in ok)} wypowiedzi, odrzucono {sum(x[2] for x in ok)} (rc={rc}); razem {tot}",
                  flush=True)
    if LIMIT.is_set():
        sys.exit("UWAGA: Codex zgłosił limit subskrypcji – przerwano.")


if __name__ == "__main__":
    main()
