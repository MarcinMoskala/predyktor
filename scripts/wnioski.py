#!/usr/bin/env python3
"""Czy autor książki nie podważa ocenionej tezy we wnioskach tej samej książki. Ocena jest ślepa: bez nazwiska, tytułu i wyniku.

  wnioski.py szukaj --runda 1|2   dwa niezależne przeszukania całej książki (druga runda w innym podziale na porcje)
  wnioski.py sprawdz              głos doradczy o tezach, które wskazało choć jedno przeszukanie: sam nie rozstrzyga, bo obu tez kontrolnych nie wykrył
  wnioski.py pokaz                tezy wskazane w obu przeszukaniach, do przeglądu; decyzje: nie-prognoza.json albo wnioski/zostaje.json
Pełne teksty książek są tylko lokalnie (--teksty). Zbiory artykułów pomijamy: późniejszy tekst to tam zmiana zdania, a nie wniosek.
Głosy: lib/analiza/predykcje/wnioski/. Przerwaną pracę wznawia to samo polecenie."""
import argparse, json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import silnik
from rodzaje import PRED, ROOT, load, teza

KAT, PORCJA, SASIEDZI = PRED / "wnioski", 8, 1
ZBIORY_ARTYKULOW = {"koniec-konca-historii"}
WERDYKTY = ("podtrzymuje", "podwaza")
# Tezy, o których wiemy od autora, że w dalszej części książki je odrzuca: pokazują, czy przeszukanie działa.
KONTROLNE = ("kw-td-popyt-wewnetrzny-a-wzrost-chin", "kw-td-potega-chin-a-potega-usa")


def zapisz(f, x): f.write_text(json.dumps(x, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("krok", choices=("szukaj", "sprawdz", "pokaz")); ap.add_argument("--runda", type=int, choices=(1, 2), default=1)
    ap.add_argument("--teksty", type=Path, default=ROOT / "korpus/ksiazki"); ap.add_argument("--limit", type=int, default=0, help="tylko tyle porcji (pilotaż)")
    ap.add_argument("--tylko", nargs="*", help="tylko te tezy (id)")
    ap.add_argument("--silnik", choices=("codex", "claude"), default="codex"); ap.add_argument("--model", default="gpt-6-luna")
    ap.add_argument("--effort", default="medium"); ap.add_argument("--rownolegle", type=int, default=4)
    a = ap.parse_args(); KAT.mkdir(exist_ok=True)
    d = json.loads((ROOT / "lib/dane/predyktor.json").read_text(encoding="utf-8")); st = d["statements"]
    ks = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in sorted(a.teksty.glob("*.json")) if f.stem not in ZBIORY_ARTYKULOW}
    tezy = {}
    for p in d["predictions"]:
        if p["outcome"] in ("nierozstrzygalna", "otwarta") and p["id"] not in KONTROLNE: continue
        s = next((st[i] for i in p["statementIds"] if st[i]["sourceId"].removeprefix("ksiazka-") in ks and i.startswith("ksiazka-")), None)
        if s: tezy[p["id"]] = (p, s, s["sourceId"].removeprefix("ksiazka-"))
    akapit = lambda k: ks[tezy[k][2]][tezy[k][1]["context"]["index"]]
    glosy = lambda n: {k: v for k, v in load(KAT / f"{n}.json").items() if k in tezy and v["teza"] == teza(tezy[k][0])}
    stop = []

    def zlec(prompt, pliki, kody, sprawdz):
        if stop: return None
        try:
            w, bledy = silnik.zadanie(a.silnik, (ROOT / f"scripts/prompty/{prompt}.txt").read_text(encoding="utf-8"), pliki, "wynik.json", sprawdz, model=a.model, effort=a.effort)
        except silnik.LimitSubskrypcji as e:
            stop.append(str(e)); return None
        if bledy: print("BŁĄD", bledy[:2], flush=True); return None
        return kody, w

    def zbierz(nazwa, mam, prace):
        with ThreadPoolExecutor(a.rownolegle) as ex:
            for r in ex.map(lambda f: f(), prace):
                if not r: continue
                for c, k in r[0].items():
                    x = r[1][c]; mam[k] = {"teza": teza(tezy[k][0]), "model": a.model, "werdykt": x["werdykt"], "akapity": x.get("akapity") or [], "powod": x.get("powod") or ""}
                zapisz(KAT / f"{nazwa}.json", mam)
        print(nazwa, "ocenione", len(mam), "podważone", sum(v["werdykt"] == "podwaza" for v in mam.values()), flush=True)

    if a.krok == "szukaj":
        nazwa = f"szukaj-{a.runda}"; mam = glosy(nazwa); prace = []
        for b, ak in ks.items():
            znane = {x["id"] for x in ak}; tekst = "\n".join(f"[{x['id']}] ({x['rozdzial']}{' / ' + x['sekcja'] if x['sekcja'] else ''}) " + " ".join(x["tekst"].split()) for x in ak)
            ids = sorted((k for k in tezy if tezy[k][2] == b), key=lambda k: tezy[k][1]["context"]["index"]) # sąsiednie tezy mają wspólny temat
            if a.runda == 2: ids = ids[PORCJA // 2:] + ids[:PORCJA // 2]
            for i in range(0, len(ids), PORCJA):
                por = [k for k in ids[i:i + PORCJA] if k not in mam and (not a.tylko or k in a.tylko)]
                if not por: continue
                kody = {f"T{n:02}": k for n, k in enumerate(por, 1)}
                def sprawdz(w, kody=kody, znane=znane):
                    z = [c for c in kody if (w.get(c) or {}).get("werdykt") not in WERDYKTY]
                    return [f"{c}: brak werdyktu" for c in z] + [f"{c}: podaj powód i istniejące kody akapitów" for c in kody if c not in z and not (w[c].get("powod") and set(w[c].get("akapity") or []) <= znane and (w[c].get("akapity") or w[c]["werdykt"] == "podtrzymuje"))]
                txt = "\n\n".join(f"### {c}\nAKAPIT: {akapit(k)['id']} ({akapit(k)['rozdzial']})\nTEZA: {tezy[k][0].get('claim') or tezy[k][0]['title']}\nCYTAT: {tezy[k][1]['quote']}" for c, k in kody.items())
                prace.append(lambda kody=kody, txt=txt, tekst=tekst, sprawdz=sprawdz: zlec("wnioski-szukaj", {"tezy.txt": txt, "ksiazka.txt": tekst}, kody, sprawdz))
        zbierz(nazwa, mam, prace[::max(1, len(prace) // a.limit)][:a.limit] if a.limit else prace)
    else:
        g = [glosy(f"szukaj-{r}") for r in (1, 2)]; mam = glosy("kontrola"); dowody = {}
        for x in g:
            for k, v in x.items():
                if v["werdykt"] == "podwaza": dowody.setdefault(k, []).extend(i for i in v["akapity"] if i not in dowody.get(k, []))

        def para(c, k):
            ak = ks[tezy[k][2]]; nr = {x["id"]: n for n, x in enumerate(ak)}
            okno = lambda n: "\n".join(f"[{x['id']}] ({x['rozdzial']} / {x['sekcja']}) {x['tekst']}" for x in ak[max(0, n - SASIEDZI):n + SASIEDZI + 1])
            return f"### {c}\nTEZA: {tezy[k][0].get('claim') or tezy[k][0]['title']}\nCYTAT: {tezy[k][1]['quote']}\n\nMIEJSCE TEZY:\n{okno(tezy[k][1]['context']['index'])}\n\nMA JEJ PRZECZYĆ ({', '.join(dowody[k])}):\n" + "\n…\n".join(okno(nr[i]) for i in dowody[k])
        if a.krok == "pokaz":
            for k in sorted(k for k in dowody if all(k in x and x[k]["werdykt"] == "podwaza" for x in g)):
                print(para(k, k), "\nSZUKANIE:", [x[k]["powod"] for x in g if k in x and x[k]["powod"]], "\nKONTROLA:", mam.get(k, {}).get("powod"), "\n")
            return
        ids = sorted(k for k in dowody if k not in mam); prace = []
        for i in range(0, len(ids), PORCJA):
            kody = {f"T{n:02}": k for n, k in enumerate(ids[i:i + PORCJA], 1)}
            spr = lambda w, kody=kody: [f"{c}: brak werdyktu albo powodu" for c in kody if (w.get(c) or {}).get("werdykt") not in WERDYKTY or not w[c].get("powod")]
            prace.append(lambda kody=kody, spr=spr: zlec("wnioski-sprawdz", {"pary.txt": "\n\n".join(para(c, k) for c, k in kody.items())}, kody, spr))
        zbierz("kontrola", mam, prace)
    if stop: print("LIMIT subskrypcji:", stop[0][:200]); sys.exit(2)


if __name__ == "__main__":
    main()
