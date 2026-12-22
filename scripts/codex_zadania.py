#!/usr/bin/env python3
"""Zleca porcje analiz do ChatGPT przez Codex CLI (subskrypcja zalogowana lokalnie: `codex login`).

Użycie (w katalogu repozytorium, na komputerze z zalogowanym Codexem):
  python3 scripts/codex_zadania.py slepa  [--porcje 14 18 ...] [--workers 4] [--model gpt-6.2-astra]
  python3 scripts/codex_zadania.py zrodla [--porcje 1 2 ...]

slepa  – ślepa ocena prognoz: lib/analiza/slepa/porcja-NN.txt  → lib/analiza/slepa/wynik-NN.json
zrodla – źródła z czasu wypowiedzi: lib/analiza/zrodla-tla/porcja-NN.txt → lib/analiza/zrodla-tla/wynik-NN.json

Każda porcja to osobne `codex exec` z włączonym wyszukiwaniem w sieci. Porcje z istniejącym
plikiem wynikowym są pomijane (chyba że --nadpisz). Log: lib/analiza/codex.log.jsonl.
"""
import argparse
import concurrent.futures as cf
import json
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIRS = {"slepa": ROOT / "lib/analiza/slepa", "zrodla": ROOT / "lib/analiza/zrodla-tla",
        "dziedziny": ROOT / "lib/analiza/dziedziny", "glos": ROOT / "lib/analiza/audyt-glos", "audyt": ROOT / "lib/analiza/audyt",
        "druga": ROOT / "lib/analiza/audyt-druga", "arbitraz": ROOT / "lib/analiza/audyt-arbitraz",
        "kontekst": ROOT / "lib/analiza/audyt-kontekst"}
IZOLOWANE = {"audyt", "druga", "arbitraz", "kontekst"}  # ślepa ocena: Codex pracuje w pustym katalogu z samą porcją, bez dostępu do mapy autorów pod ręką
LIMIT = threading.Event()  # Codex zgłosił limit subskrypcji → nie zlecamy kolejnych porcji
LOG = ROOT / "lib/analiza/codex.log.jsonl"
PREAMBLE = (
    "Wykonujesz zadanie w Codex CLI. Masz wbudowane wyszukiwanie w sieci – używaj go intensywnie, "
    "bez limitu liczby zapytań; zignoruj w instrukcji uwagi o ToolSearch, WebSearch i budżecie wyszukiwań. "
    "Ścieżki plików są względne wobec katalogu repozytorium. Nie modyfikuj innych plików niż plik wyjściowy. "
    "Nie commituj.\n\n"
)


def run(task, nr, model, effort, outdir=None):
    if LIMIT.is_set():
        return nr, False, "limit"
    d = DIRS[task]
    porcja, wynik = d / f"porcja-{nr:02d}.txt", (outdir or d) / f"wynik-{nr:02d}.json"
    kat, we, wy = ROOT, str(porcja.relative_to(ROOT)), str(wynik.relative_to(ROOT))
    if task in IZOLOWANE:
        kat, we, wy = Path(tempfile.mkdtemp(prefix="predyktor-")), porcja.name, wynik.name
        shutil.copy(porcja, kat / we)
    prompt = PREAMBLE + (DIRS["audyt" if task == "druga" else task] / "prompt.txt").read_text(encoding="utf-8").replace("{PORCJA}", we).replace("{WYJSCIE}", wy).replace("{DZIS}", time.strftime("%Y-%m-%d"))
    cmd = ["codex", "exec", "-s", "workspace-write", "-c", 'approval_policy="never"', "--skip-git-repo-check",
           "-m", model, "-c", f"model_reasoning_effort={effort}", "-c", 'web_search="live"', "-C", str(kat), prompt]
    t = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if kat != ROOT:
        if (kat / wy).exists():
            shutil.copy(kat / wy, wynik)
        shutil.rmtree(kat, ignore_errors=True)
    ok = wynik.exists()
    if ok:
        try:
            json.loads(wynik.read_text(encoding="utf-8"))
        except ValueError:
            ok = False
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"task": task, "porcja": nr, "model": model, "ok": ok, "rc": r.returncode,
                            "s": round(time.time() - t), "tail": r.stdout[-600:] + r.stderr[-400:]}, ensure_ascii=False) + "\n")
    limit = any(k in (r.stdout[-3000:] + r.stderr[-3000:]).lower()
                for k in ("usage limit", "rate limit", "limit reached", "quota"))
    if limit:
        LIMIT.set()
    return nr, ok, r.returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("zadanie", choices=DIRS)
    ap.add_argument("--porcje", nargs="*", type=int)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--model", default="gpt-6.2-astra")
    ap.add_argument("--effort", default="high")
    ap.add_argument("--nadpisz", action="store_true")
    ap.add_argument("--katalog-wyniku", help="zapisuj wyniki tu zamiast obok porcji (np. kontrola zgodności)")
    a = ap.parse_args()
    d = DIRS[a.zadanie]
    od = (ROOT / a.katalog_wyniku) if a.katalog_wyniku else d
    od.mkdir(parents=True, exist_ok=True)
    nrs = a.porcje or sorted(int(p.stem.split("-")[1]) for p in d.glob("porcja-*.txt"))
    nrs = [n for n in nrs if a.nadpisz or not (od / f"wynik-{n:02d}.json").exists()]
    print(f"{a.zadanie}: {len(nrs)} porcji → Codex ({a.model}, {a.effort}), równolegle {a.workers}")
    with cf.ThreadPoolExecutor(a.workers) as ex:
        for nr, ok, rc in ex.map(lambda n: run(a.zadanie, n, a.model, a.effort, od), nrs):
            print(f"  porcja {nr:02d}: {'OK' if ok else 'BŁĄD (rc=%s, zob. log)' % rc}", flush=True)
    if LIMIT.is_set():
        print("UWAGA: Codex zgłosił limit subskrypcji – przerwano zlecanie kolejnych porcji.")
        raise SystemExit(3)


if __name__ == "__main__":
    main()
