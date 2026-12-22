#!/usr/bin/env python3
"""Ponowna ślepa ocena tez, które już są na stronie. Tezy z ważną kontrolą w rejestrze pomija, więc niczego nie ocenia dwa razy.

  python3 scripts/kontrola.py ocena     --zakres trafienia        # druga ślepa ocena (pudla, trafienia albo wszystkie)
  python3 scripts/kontrola.py arbitraz                            # tezy, w których nowa ocena różni się od strony, rozstrzyga trzeci oceniający
  python3 scripts/kontrola.py rozbieznosci                        # co po arbitrażu różni się od strony

Niczego nie publikuje: zmianę oceny wpisuje się do lib/analiza/predykcje/korekty.json z uzasadnieniem.
Wyniki robocze: lib/analiza/kontrole/{oceny,arbitraz}.json (tylko lokalnie i w archiwum). Co zrobiono, zapisuje rejestr.
"""
import argparse
import random

import ksiazka as q
import rejestr

KAT = q.AN / "kontrole"
TRAFIENIA, PUDLA = ("sprawdzona", "kierunek-zgodny"), ("chybiona", "kierunek-niezgodny")
NIE_DOPISUJ = ("\nNie dopisuj tezie niczego, czego nie ma w AKAPITACH: terminu, liczby, zakresu ani warunku. Gdy autor nie podał terminu, w „thesis” też go nie podawaj. "
               "Gdy PYTANIE mówi coś innego niż AKAPITY, rozstrzygają AKAPITY.\n")
ROZSTRZYGNIJ = ("\nDwie niezależne ślepe OPINIE o każdej prognozie są rozbieżne (kolejność losowa). Rozstrzygnij sam na podstawie AKAPITÓW i faktów: sprawdź źródła obu stron, "
                "poszukaj brakujących faktów, wybierz kategorię najlepiej pasującą według powyższych reguł (możesz wybrać inną niż obie). Nie wspominaj o opiniach w outcomeNote.\n")


def dane():
    d = q.load(q.ROOT / "lib/dane/predyktor.json")
    return d, {p["id"]: p for p in d["predictions"]}


def blok(p, wyp):
    out = [f"PYTANIE: {q.czysty(p.get('question') or p['title'])}", f"HORYZONT: {q.czysty(p.get('horizon') or 'brak')}"]
    for s in p["statementIds"][:6]:
        w, c = wyp[s], wyp[s].get("context") or {}
        tekst = " ".join(q.czysty(x) for x in ((c.get("before") or "")[-1200:], c.get("paragraph") or w["quote"], (c.get("after") or "")[:1200]))
        out.append(f"- {w['date']} | pewność: {w.get('certainty') or 'brak'} | typ: {w['type']} | TEZA: {q.czysty(w['claim'])}\n  AKAPITY:\n  {tekst}")
    return "\n".join(out)


def krok_ocena(k):
    d, P = dane()
    chce = {"trafienia": TRAFIENIA, "pudla": PUDLA, "wszystkie": TRAFIENIA + PUDLA}[k.a.zakres]
    r = rejestr.load(rejestr.KONTROLE, {})
    kandydaci = [i for i, p in sorted(P.items()) if p["outcome"] in chce and (not k.a.osoba or p["person"] in k.a.osoba)]
    ids = [i for i in kandydaci if not rejestr.sprawdzona(r, "ponowna-ocena", P[i], d["statements"])]
    print(f"{len(kandydaci)} tez, w rejestrze jako sprawdzone {len(kandydaci) - len(ids)}, do oceny {len(ids)}", flush=True)
    q.ocen(k, ids, KAT / "oceny.json", 5, {i: blok(P[i], d["statements"]) for i in ids}, NIE_DOPISUJ, kontrola=False)
    O = q.load(KAT / "oceny.json")["oceny"]
    rejestr.dopisz("ponowna-ocena", {i: O[i]["outcome"] for i in ids if i in O}, d, kto(k))


def rozne(plik):
    _, P = dane()
    return {i: o for i, o in q.load(KAT / plik, {"oceny": {}})["oceny"].items() if i in P and o["outcome"] != P[i]["outcome"]}, P


def krok_arbitraz(k):
    (N, P), (d, _) = rozne("oceny.json"), dane()
    r, bloki = rejestr.load(rejestr.KONTROLE, {}), {}
    for i, nowa in N.items():
        p = P[i]
        if p.get("correction") or rejestr.sprawdzona(r, "rozstrzygniecie", p, d["statements"]):
            continue
        f = (p.get("audit") or {}).get("facts") or []
        stara = {"outcome": p["outcome"], "outcomeNote": p["outcomeNote"],
                 "fakty": [{"fakt": x["fact"], "url": x["url"]} for x in f] or [{"fakt": e["title"], "url": e["url"]} for e in p.get("evidence") or []]}
        op = [stara, nowa]
        random.Random(i).shuffle(op)
        bloki[i] = blok(p, d["statements"]) + "\n" + "\n".join(q.opinia(l, x) for l, x in zip("AB", op))
    q.ocen(k, list(bloki), KAT / "arbitraz.json", 5, bloki, NIE_DOPISUJ + ROZSTRZYGNIJ, kontrola=False)
    O = q.load(KAT / "arbitraz.json", {"oceny": {}})["oceny"]
    rejestr.dopisz("rozstrzygniecie", {i: O[i]["outcome"] for i in bloki if i in O}, d, kto(k))


def krok_rozbieznosci(k):
    A, P = rozne("arbitraz.json")
    for i, o in sorted(A.items()):
        print(f"{i}: {P[i]['outcome']} → {o['outcome']} | {P[i].get('thesis') or P[i]['title']}\n   {o['outcomeNote']}")


def kto(k):
    return "codex" if k.a.silnik == "codex" else k.a.model if (k.a.model or "").startswith("claude-") else "claude"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("krok", choices=("ocena", "arbitraz", "rozbieznosci"))
    ap.add_argument("--zakres", choices=("trafienia", "pudla", "wszystkie"), default="wszystkie")
    ap.add_argument("--osoba", nargs="*", help="identyfikatory analityków; domyślnie wszyscy")
    ap.add_argument("--silnik", choices=("codex", "kolejka"), default="codex")
    ap.add_argument("--rownolegle", type=int, default=6)
    ap.add_argument("--porcji", type=int, default=0)
    ap.add_argument("--model", default="gpt-6.2-astra")
    ap.add_argument("--effort", default="high")
    a = ap.parse_args()
    a.kontrolne = 0

    class K:  # to, czego ksiazka.ocen potrzebuje od „książki”
        zadanie, rownolegle = q.Ksiazka.zadanie, q.Ksiazka.rownolegle
    k = K()
    k.a = a
    try:
        {"ocena": krok_ocena, "arbitraz": krok_arbitraz, "rozbieznosci": krok_rozbieznosci}[a.krok](k)
    except q.ai.LimitSubskrypcji as e:
        raise SystemExit(f"Limit subskrypcji: gotowe wyniki są zapisane, uruchom krok ponownie później.\n({e})")


if __name__ == "__main__":
    main()
