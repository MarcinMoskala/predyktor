#!/usr/bin/env python3
"""Uruchamia agenta na subskrypcji użytkownika: Claude Code (`claude`) albo Codex CLI (`codex`).

Każde zadanie działa w pustym katalogu tymczasowym. Agent dostaje pliki wejściowe, zapisuje JSON,
a my go odbieramy i sprawdzamy. Czyta cudze teksty z sieci, więc nie dostaje powłoki ani dostępu do
repozytorium. Trzeci silnik, `kolejka`, niczego nie uruchamia: odkłada zlecenia do katalogu KOLEJKA i czeka, aż wykona je ktoś
inny (np. subagenci otwartej sesji Claude Code). Klucze API są usuwane ze środowiska: praca idzie z subskrypcji, nie z płatnego API.
"""
import json
import os
import shutil
import subprocess
import tempfile
import time
import uuid
from pathlib import Path

LIMIT = ("usage limit", "rate limit", "limit reached", "hit your limit", "quota exceeded", "out of extra usage")
KOLEJKA = Path(tempfile.gettempdir()) / "zlecenia"
KOLEJKA_CZEKA_S = 12 * 3600
KLUCZE = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "OPENAI_API_KEY", "CODEX_API_KEY", "CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT")


class LimitSubskrypcji(Exception):
    """Subskrypcja chwilowo wyczerpana – przerwij i wznów później tym samym poleceniem."""


def dostepny(silnik):
    return silnik == "kolejka" or shutil.which(silnik) is not None


def polecenie(silnik, kat, siec, model, effort):
    if silnik == "claude":
        narz = ["Read", "Write", "Edit", "Glob", "Grep"] + (["WebSearch", "WebFetch"] if siec else [])
        cmd = ["claude", "-p", "--restricted", "--safe-mode", "--strict-mcp-config", "--permission-mode", "acceptEdits",
               "--tools", ",".join(narz), "--allowedTools", ",".join(["WebSearch", "WebFetch"] if siec else ["Read"])]
        return cmd + (["--model", model] if model else []) + (["--effort", effort] if effort else [])
    cmd = ["codex", "exec", "-s", "workspace-write", "-c", 'approval_policy="never"', "--skip-git-repo-check",
           "-c", f'web_search="{"live" if siec else "disabled"}"', "-C", str(kat)]
    return cmd + (["-m", model] if model else []) + (["-c", f"model_reasoning_effort={effort}"] if effort else []) + ["-"]


def z_kolejki(prompt, pliki, wyjscie, sprawdz, model=None):
    """Zlecenie w KOLEJKA/<id>, a dla wskazanego modelu Claude w KOLEJKA/<model>/<id>: polecenie.md i pliki wejściowe. Wykonawca zapisuje wynik i czeka na stan.txt („OK” albo lista błędów do poprawy)."""
    kat = (KOLEJKA / model if (model or "").startswith("claude-") else KOLEJKA) / uuid.uuid4().hex[:6]
    kat.mkdir(parents=True)
    for n, t in {**pliki, "polecenie.md": prompt}.items():
        (kat / n).write_text(t, encoding="utf-8")
    (kat / "gotowe-do-pracy").touch()
    f, stan, widziany, koniec = kat / wyjscie, kat / "stan.txt", None, time.time() + KOLEJKA_CZEKA_S
    while time.time() < koniec:
        time.sleep(2)
        if not f.exists() or f.stat().st_mtime_ns == widziany:
            continue
        widziany = f.stat().st_mtime_ns
        try:
            wynik = json.loads(f.read_text(encoding="utf-8"))
            bledy = sprawdz(wynik)
        except (ValueError, AttributeError, TypeError) as e:
            wynik, bledy = None, [f"{wyjscie} nie ma wymaganej postaci: {e}"]
        stan.write_text("OK\n" if not bledy else "POPRAW:\n- " + "\n- ".join(bledy[:40]) + "\n", encoding="utf-8")
        if not bledy:
            return wynik, []
    return None, ["nikt nie wykonał zlecenia"]


def zadanie(silnik, prompt, pliki, wyjscie, sprawdz, siec=False, model=None, effort=None, proby=2, timeout=3600):
    """Zleca zadanie i zwraca wynik (JSON z pliku `wyjscie`).

    pliki   – {nazwa: treść} zapisane w katalogu roboczym;
    sprawdz – funkcja(wynik) → lista błędów; gdy niepusta, agent dostaje ją i poprawia plik.
    """
    if silnik == "kolejka":
        return z_kolejki(prompt, pliki, wyjscie, sprawdz, model)
    kat = Path(tempfile.mkdtemp(prefix="predyktor-"))
    env = {k: v for k, v in os.environ.items() if k not in KLUCZE}
    wynik = None
    try:
        for n, t in pliki.items():
            (kat / n).write_text(t, encoding="utf-8")
        tresc, bledy = prompt, ["agent nie zapisał pliku " + wyjscie]
        for _ in range(proby):
            try:
                r = subprocess.run(polecenie(silnik, kat, siec, model, effort), input=tresc, text=True, capture_output=True,
                                   cwd=kat, env=env, timeout=timeout)
            except subprocess.TimeoutExpired:  # przyjmij to, co agent zdążył zapisać
                r = subprocess.CompletedProcess([], 124, "", f"przekroczono {timeout} s")
            ogon = (r.stdout[-2500:] + r.stderr[-2500:])
            f, wynik = kat / wyjscie, None
            if f.exists():
                try:
                    wynik = json.loads(f.read_text(encoding="utf-8"))
                    bledy = sprawdz(wynik)
                except ValueError as e:
                    bledy = [f"{wyjscie} nie jest poprawnym JSON-em: {e}"]
                if not bledy:
                    return wynik, []
            if r.returncode and any(k in ogon.lower() for k in LIMIT):
                raise LimitSubskrypcji(ogon.strip()[-400:])
            if r.returncode and wynik is None:
                bledy = [f"{silnik} zakończył się kodem {r.returncode}: {ogon.strip()[-600:]}"]
            tresc = (f"{prompt}\n\nPOPRAWKA: plik {wyjscie} z poprzedniej próby ma błędy. Popraw tylko je, resztę zostaw:\n- "
                     + "\n- ".join(bledy[:40]))
        return wynik, bledy
    finally:
        shutil.rmtree(kat, ignore_errors=True)
