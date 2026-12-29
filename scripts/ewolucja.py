#!/usr/bin/env python3
"""Jak zmieniało się zdanie analityków w wybranych sprawach (lib/analiza/ewolucja/sprawy.json).

  ewolucja.py glos --runda 1|2    które wypowiedzi odpowiadają na pytanie i jakie stanowisko wyrażają (druga runda: tylko przyjęte)
  ewolucja.py etapy               etapy z wypowiedzi przyjętych w obu rundach
  ewolucja.py zbuduj              lib/dane/ewolucja.json dla strony
Wypowiedź wchodzi, gdy obie rundy ją przyjęły i różnią się najwyżej o jedną pozycję skali; wtedy liczy się pozycja bliższa środka.
Przerwaną pracę wznawia to samo polecenie."""
import argparse, hashlib, json, re, sys
from concurrent.futures import ThreadPoolExecutor
import silnik
from rodzaje import PRED, ROOT, load

KAT, PORCJA, MIN_WYPOWIEDZI = ROOT / "lib/analiza/ewolucja", 50, 4  # przy mniejszej liczbie nie widać zmiany zdania
MIN_MATERIALOW, POCZATEK = 2, 60  # tyle pierwszych znaków cytatu musi się zgadzać, żeby uznać go za powtórzony


def zapisz(f, x): f.write_text(json.dumps(x, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def wypowiedzi(sprawa, zrodla, obce):
    out = {}
    for f in sorted((ROOT / "lib/analiza/wypowiedzi").glob("*/*.json")):
        j = load(f); z = zrodla.get(j.get("sourceId")) if isinstance(j, dict) else None
        if not z or not z.get("date") or z["date"] < sprawa["od"] or (sprawa["do"] and z["date"] > sprawa["do"]): continue
        for i, x in enumerate(j.get("statements") or []):
            sid = f"{j['sourceId']}--{i}"
            if x.get("claim") and x.get("quote") and sid not in obce and x.get("speaker") in (None, "pewne") and re.search(sprawa["wzor"], x["claim"] + x["quote"], re.I):
                out[sid] = {"osoba": z["person"], "data": z["date"], "zrodlo": z["id"], "czas": x.get("time"), "teza": x["claim"], "cytat": x["quote"]}
    return out


def przyjete(sprawa, w):
    g1, g2 = (load(KAT / f"{sprawa['id']}-glos-{r}.json") for r in (1, 2)); out = {}
    for k, x in w.items():
        a, b = g1.get(k), g2.get(k)
        if a and b and a["dotyczy"] and b["dotyczy"] and a["teza"] == b["teza"] == x["teza"] and abs(a["stan"] - b["stan"]) <= 1:
            out[k] = {**x, "stan": min(a["stan"], b["stan"], key=lambda s: abs(s - 2)), "skrot": a["skrot"]}
    return out


def osoby(p):
    o, byly = {}, set()
    for k in sorted(p, key=lambda k: (p[k]["data"], k)):
        slowa = (p[k]["osoba"], re.sub(r"\W+", " ", p[k]["cytat"].lower())[:POCZATEK])
        if slowa in byly: continue  # przedruk albo dwie tezy z jednego zdania: zostaje najwcześniejsza
        byly.add(slowa); o.setdefault(p[k]["osoba"], []).append(k)
    return {i: ks for i, ks in o.items() if len(ks) >= MIN_WYPOWIEDZI and len({p[k]["zrodlo"] for k in ks}) >= MIN_MATERIALOW}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("krok", choices=("glos", "etapy", "zbuduj")); ap.add_argument("--runda", type=int, choices=(1, 2), default=1)
    ap.add_argument("--silnik", choices=("codex", "claude"), default="codex"); ap.add_argument("--model", default="gpt-6-luna")
    ap.add_argument("--effort", default="medium"); ap.add_argument("--rownolegle", type=int, default=4)
    a = ap.parse_args(); dane = json.loads((ROOT / "lib/dane/predyktor.json").read_text(encoding="utf-8"))
    zrodla = dane["sources"] if isinstance(dane["sources"], dict) else {s["id"]: s for s in dane["sources"]}
    obce = load(PRED / "nie-ten-mowca.json"); sprawy = json.loads((KAT / "sprawy.json").read_text(encoding="utf-8")); stop = []

    def zadanie(prompt, sprawa, tekst, sprawdz):
        if stop: return None
        try:
            w, bledy = silnik.zadanie(a.silnik, (ROOT / f"scripts/prompty/{prompt}.txt").read_text(encoding="utf-8"),
                                      {"wypowiedzi.txt": tekst, "sprawa.json": json.dumps({x: sprawa[x] for x in ("pytanie", "skala")}, ensure_ascii=False)}, "wynik.json", sprawdz, model=a.model, effort=a.effort)
        except silnik.LimitSubskrypcji as e:
            stop.append(str(e)); return None
        if bledy: print("BŁĄD", bledy[:2], flush=True); return None
        return w

    wynik = []
    for s in sprawy:
        w = wypowiedzi(s, zrodla, obce)
        if a.krok == "glos":
            plik = KAT / f"{s['id']}-glos-{a.runda}.json"; mam = {k: v for k, v in load(plik).items() if k in w and v["teza"] == w[k]["teza"]}
            g1 = load(KAT / f"{s['id']}-glos-1.json")
            ids = [k for k in sorted(w, key=lambda k: hashlib.md5(k.encode()).hexdigest()) if k not in mam and (a.runda == 1 or g1.get(k, {}).get("dotyczy"))]
            def zlec(porcja):
                kody = {f"T{i:02}": k for i, k in enumerate(porcja, 1)}
                def sprawdz(r):
                    return [f"{c}: brak albo zły zapis" for c in kody if not isinstance(r.get(c), dict) or not isinstance(r[c].get("dotyczy"), bool) or (r[c]["dotyczy"] and (r[c].get("stan") not in range(5) or not r[c].get("skrot")))]
                return kody, zadanie("ewolucja-glos", s, "\n\n".join(f"### {c}\nDATA: {w[k]['data']}\nTEZA: {w[k]['teza']}\nCYTAT: {w[k]['cytat']}" for c, k in kody.items()), sprawdz)
            with ThreadPoolExecutor(a.rownolegle) as ex:
                for kody, r in ex.map(zlec, [ids[i:i + PORCJA] for i in range(0, len(ids), PORCJA)]):
                    for c, k in kody.items() if r else ():
                        mam[k] = {"teza": w[k]["teza"], "dotyczy": r[c]["dotyczy"], "stan": r[c].get("stan"), "skrot": r[c].get("skrot") or ""}
                    zapisz(plik, mam)
            print(s["id"], "kandydaci", len(w), "ocenione", len(mam), "dotyczy", sum(v["dotyczy"] for v in mam.values()), flush=True); continue
        p = przyjete(s, w); o = osoby(p); plik = KAT / f"{s['id']}-etapy.json"; et = load(plik)
        odcisk = lambda ks: hashlib.sha1("|".join(f"{k}:{p[k]['stan']}" for k in ks).encode()).hexdigest()[:12]
        if a.krok == "etapy":
            def zlec(i):
                ks = o[i]; kody = {f"T{n:02}": k for n, k in enumerate(ks, 1)}; nr = {c: n for n, c in enumerate(kody)}
                def sprawdz(r):
                    e = r.get("etapy") or []; b = [] if r.get("podsumowanie") and 1 <= len(e) <= 5 else ["brak podsumowania albo zła liczba etapów"]; ost = -1
                    for n, x in enumerate(e, 1):
                        if any(c not in nr for c in [x.get("od"), x.get("do"), *(x.get("wypowiedzi") or ["-"])]): b.append(f"etap {n}: nieznany kod"); continue
                        if not (ost < nr[x["od"]] <= nr[x["do"]]) or any(not nr[x["od"]] <= nr[c] <= nr[x["do"]] for c in x["wypowiedzi"]) or len(x["wypowiedzi"]) > 3: b.append(f"etap {n}: etapy nachodzą na siebie albo wypowiedź jest spoza etapu")
                        if not x.get("tytul") or not x.get("opis"): b.append(f"etap {n}: brak tytułu lub opisu")
                        ost = nr[x["do"]]
                    return b
                r = zadanie("ewolucja-etapy", s, "\n\n".join(f"### {c}\nDATA: {p[k]['data']}\nSTANOWISKO: {s['skala'][p[k]['stan']]}\nTEZA: {p[k]['teza']}\nCYTAT: {p[k]['cytat']}" for c, k in kody.items()), sprawdz)
                return i, r and {"odcisk": odcisk(ks), "podsumowanie": r["podsumowanie"], "etapy": [{"od": kody[x["od"]], "do": kody[x["do"]], "tytul": x["tytul"], "opis": x["opis"], "wypowiedzi": [kody[c] for c in x["wypowiedzi"]]} for x in r["etapy"]]}
            with ThreadPoolExecutor(a.rownolegle) as ex:
                for i, r in ex.map(zlec, [i for i in o if et.get(i, {}).get("odcisk") != odcisk(o[i])]):
                    if r: et[i] = r; zapisz(plik, et)
            print(s["id"], "przyjęte", len(p), {i: (len(ks), len(et.get(i, {}).get("etapy", []))) for i, ks in o.items()}, flush=True); continue
        def pokaz(k):
            x = p[k]; z = zrodla[x["zrodlo"]]; url = z["url"]
            if x["czas"] and "youtube.com" in (url or ""):
                sek = 0
                for c in str(x["czas"]).split(":"): sek = sek * 60 + int(c)
                url += f"&t={sek}s"
            return {"id": k, "date": x["data"], "stance": x["stan"], "gist": x["skrot"], "quote": x["cytat"], "title": z["title"], "url": url, "time": x["czas"], "page": k in dane["statements"]}
        zla = [i for i in o if et.get(i, {}).get("odcisk") != odcisk(o[i])]
        if zla: sys.exit(f"{s['id']}: nieaktualne etapy, uruchom krok etapy: {zla}")
        wynik.append({"id": s["id"], "title": s["tytul"], "lead": s["opis"], "scale": s["skala"], "events": [{"date": d, "label": t} for d, t in s["zdarzenia"]],
                      "people": [{"person": i, "summary": et[i]["podsumowanie"], "materials": len({p[k]["zrodlo"] for k in ks}), "statements": [pokaz(k) for k in ks],
                                  "stages": [{"from": p[x["od"]]["data"], "to": p[x["do"]]["data"], "title": x["tytul"], "text": x["opis"], "statementIds": x["wypowiedzi"]} for x in et[i]["etapy"]]} for i, ks in sorted(o.items(), key=lambda q: -len(q[1]))]})
    if a.krok == "zbuduj":
        (ROOT / "lib/dane/ewolucja.json").write_text(json.dumps(wynik, ensure_ascii=False) + "\n", encoding="utf-8")
        print("zapisano", [(x["id"], len(x["people"])) for x in wynik])
    if stop: print("LIMIT subskrypcji:", stop[0][:200]); sys.exit(2)


if __name__ == "__main__":
    main()
