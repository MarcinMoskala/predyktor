#!/usr/bin/env python3
"""Cykl nagrań jednego analityka: ten sam potok co dla książki (powiązania, selekcja, ślepa ocena), tylko podstawą są fragmenty napisów.

  python3 scripts/cykl.py <cykl> grupy|selekcja|ocena|druga|arbitraz|linki|scal   (każdy krok pomija to, co gotowe)

Lista filmów: lib/analiza/cykle/<cykl>.json. Napisy pobiera yt_pobierz.py, wypowiedzi wyciąga codex_ekstrakcja.py.
Zamiast „filmy” plik może mieć „materialy” {id: [wybrane wypowiedzi]} (też artykuły; tworzy go standard.py) i „dopisz”: wtedy scal
dokłada tezy do już opublikowanych tez analityka, a wypowiedzi powtarzające wcześniejszą tezę podpina pod nią bez drugiej oceny.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ksiazka as q  # noqa: E402

AN, load, save = q.AN, q.load, q.save


class Cykl(q.Ksiazka):
    wstep = ("UWAGA O MATERIALE: zamiast książki masz cykl nagrań jednego autora z różnych dni; „rozdział” to data i tytuł nagrania, a „akapity” to fragmenty automatycznych napisów "
             "(bez interpunkcji, z błędami rozpoznania mowy; w rozmowach słychać też innych). Ta sama teza często wraca w kolejnych nagraniach: łącz ją tylko wtedy, gdy termin i sens są zgodne. "
             "Plik dotychczasowe.txt może być pusty.\n\n")

    def __init__(self, kid, a):
        self.id, self.a = kid, a
        self.meta = load(AN / "cykle" / f"{kid}.json") or sys.exit(f"Brak lib/analiza/cykle/{kid}.json")
        self.meta.setdefault("ramaRozdzialy", "(?!)")  # nagrania nie mają wspólnej ramy czasowej
        self.osoba, self.sid = self.meta["person"], kid
        self.d = AN / "cykle" / kid
        self._st = None
        if self.meta.get("materialy"):
            self.wstep = self.wstep_mieszany
        if self.meta.get("dopisz"):
            self.powtorki = {x["id"]: x["taSama"] for x in (load(self.d / "grupy.json") or {"predykcje": []})["predykcje"] if x.get("taSama")}
            self.meta["pomin"] = [*self.meta.get("pomin", []), *self.powtorki]

    wstep_mieszany = ("UWAGA O MATERIALE: zamiast książki masz różne teksty i nagrania jednego autora z różnych dni; „rozdział” to data i tytuł, a „akapity” to fragmenty artykułów "
                      "albo automatycznych napisów (napisy są bez interpunkcji, z błędami rozpoznania mowy; w rozmowach słychać też innych). Łącz tezy tylko wtedy, gdy termin i sens są zgodne. "
                      "Plik dotychczasowe.txt może być pusty.\n\n")

    def wypowiedzi(self):
        if self._st is None:
            self._st, wybrane = {}, self.meta.get("materialy")
            for v in wybrane or self.meta["filmy"]:
                rec = load(AN / "wypowiedzi" / self.osoba / f"{v}.json") or sys.exit(f"Materiał {v} nie ma jeszcze wypowiedzi (codex_ekstrakcja.py)")
                film = q.b.video(self.osoba, v) if rec.get("kind") == "video" else None
                zr = film or q.b.load_index()[v]
                for i, s in enumerate(rec["statements"]):
                    sid = f"{rec['sourceId']}--{i}"
                    if wybrane and sid not in wybrane[v]:
                        continue
                    c = q.b.video_context(self.osoba, v, s["quote"], s.get("time")) if film else q.b.article_context(zr["file"], s["quote"])
                    if not c:
                        print(f"  bez cytatu w tekście: {sid}")
                        continue
                    self._st[sid] = {**s, "date": zr["date"], "rozdzial": f"{zr['date']} {zr['title']}", "sekcja": "", "paragraphs": [sid],
                                     "tekst": " ".join(str(c.get(x) or "") for x in ("before", "paragraph", "after"))}
        return self._st

    def akapity(self):
        return [{"id": i, "tekst": s["tekst"], "rozdzial": s["rozdzial"], "sekcja": ""} for i, s in self.wypowiedzi().items()]


def krok_scal(k):
    g, p = load(k.d / "grupy.json"), k.meta["prefiks"]
    o, d, arb = (load(k.d / f"{x}.json", {"oceny": {}})["oceny"] for x in ("ocena", "druga", "arbitraz"))
    pomin, sel = set(k.meta.get("pomin", [])), load(k.d / "selekcja.json", {})
    czeka = sum(x["id"] not in o and x["id"] not in pomin and sel.get(x["id"], {}).get("decyzja", "ocen") == "ocen" for x in g["predykcje"])
    if not czeka:  # w wyniku częściowym byłyby same niesprawdzalne, bo te odsiewa się od razu, a reszta dopiero czeka na ocenę
        o = {**{i: {**r, "outcome": "nierozstrzygalna"} for i, r in sel.items() if r["decyzja"] != "ocen"}, **o}
    martwe = set(load(k.d / "odrzucone-linki.json", []))
    preds, oceny, brak, pid = [], {}, 0, lambda x: f"{p}-{x}"[:90]
    for x in g["predykcje"]:
        if x["id"] in pomin:
            continue
        r = o.get(x["id"])
        if r and x["id"] in d and d[x["id"]]["outcome"] != r["outcome"]:
            r = arb.get(x["id"]) or r
        fakty = [f for f in (r or {}).get("fakty") or [] if str(f.get("url", "")).startswith("http") and f["url"] not in martwe]
        if not r or (r["outcome"] in q.ROZSTRZYGNIETE and not fakty):
            brak += 1
            continue
        i, pr = pid(x["id"]), r.get("przyczyny") or {}
        preds.append({"id": i, "title": x["title"], "claim": x["claim"], "topic": x.get("topic"), "horizon": x.get("horizon"), "statementIds": x["statementIds"],
                      "statementNotes": {s: v for s, v in (x.get("stances") or {}).items() if s in x["statementIds"]},
                      "outcome": "otwarta", "outcomeNote": "Czeka na ślepą ocenę.", "evidence": [], "outcomeDate": None, "unreviewed": True})
        oceny[i] = {
            "person": k.osoba, "thesis": r["thesis"].strip(), "outcome": r["outcome"], "outcomeNote": r["outcomeNote"].strip(), "outcomeDate": r.get("outcomeDate"),
            "domain": r["domain"], "evidence": [{"title": f.get("title") or f["fakt"][:120], "url": f["url"]} for f in fakty],
            "prior": None if r["outcome"] == "nierozstrzygalna" else min(max(float(r["prior"]), 0.01), 0.99), "priorConfidence": r.get("priorConfidence"),
            "priorContext": r.get("priorContext") or "", "priorReference": [], "searched": True,
            "audyt": {"data": q.DZIS, "poprzednio": None, "fakty": [{y: f.get(y) for y in ("fakt", "data", "url", "title")} for f in fakty], "kontekst": True,
                      **({"przyczyny": {"ocena": pr["ocena"], "opis": pr["opis"].strip()}} if pr.get("ocena") in ("trafne", "czesciowo", "bledne") and pr.get("opis") else {})}}
    sc = [{"id": s["id"], "opis": s["opis"], "predykcje": [pid(x) for x in s["predykcje"] if pid(x) in oceny]} for s in g.get("scenariusze") or []]
    kontrola = load(k.d / "ocena.json")["kontrola"]
    if k.meta.get("dopisz"):
        return dopisz(k, preds, oceny, sc, kontrola, brak, czeka)
    save(AN / "predykcje" / f"{k.osoba}.json", {"person": k.osoba, "czeka": czeka, "predictions": preds})
    save(AN / "predykcje" / f"scenariusze-{k.osoba}.json", {"scenariusze": [s for s in sc if len(s["predykcje"]) > 1]})
    save(AN / "predykcje/slepe" / f"{k.osoba}.json", {"oceniajacy": "codex i claude" if any(x.get("oceniajacy") == "claude" for x in o.values()) else "codex", "data": q.DZIS, "kontrola": kontrola, "oceny": oceny})
    print(f"{len(preds)} predykcji, bez oceny: {brak}, w tym czeka: {czeka}")


def dopisz(k, preds, oceny, sc, kontrola, brak, czeka):
    """Dokłada tezy do pliku analityka. Ponowne uruchomienie zastępuje tylko to, co wcześniej dołożył ten sam cykl."""
    pl = AN / "predykcje" / f"{k.osoba}.json"
    stare, znak = load(pl, {"person": k.osoba, "czeka": 0, "predictions": []}), k.meta["prefiks"] + "-"
    moje = lambda i: i.startswith(znak)
    inne = [f.stem for f in (AN / "cykle").glob("*.json") if f.stem != k.id and (load(f) or {}).get("person") == k.osoba and (load(f) or {}).get("prefiks") == k.meta["prefiks"]]
    if inne:
        raise SystemExit(f"Przedrostek „{k.meta['prefiks']}” ma już cykl {', '.join(inne)}: scalenie usunęłoby jego tezy. Daj temu cyklowi inny.")
    lista = [x for x in stare["predictions"] if not moje(x["id"])]
    wg = {x["id"]: x for x in lista}
    gdzie = {x["id"]: x["statementIds"] for x in load(k.d / "grupy.json")["predykcje"]}
    podpiete = 0
    for nowa, dawna in k.powtorki.items():
        if dawna in wg:
            nowe = [s for s in gdzie[nowa] if s not in wg[dawna]["statementIds"]]
            wg[dawna]["statementIds"] += nowe
            podpiete += len(nowe)
    save(pl, {**stare, "czeka": stare.get("czeka", 0), "predictions": lista + preds})
    psc = AN / "predykcje" / f"scenariusze-{k.osoba}.json"
    dawne = [s for s in load(psc, {"scenariusze": []})["scenariusze"] if not moje(s["id"])]
    save(psc, {"scenariusze": dawne + [{**s, "id": znak + s["id"]} for s in sc if len(s["predykcje"]) > 1]})
    save(AN / "predykcje/slepe" / f"{k.id}.json", {"oceniajacy": "claude", "data": q.DZIS, "kontrola": kontrola, "oceny": oceny})
    print(f"dołożono {len(preds)} predykcji, podpięto {podpiete} wypowiedzi pod wcześniejsze tezy, bez oceny: {brak}, w tym czeka: {czeka}")


if __name__ == "__main__":
    q.Ksiazka = Cykl
    q.KROKI = {**{n: q.KROKI[n] for n in ("grupy", "selekcja", "ocena", "druga", "arbitraz", "linki")}, "scal": krok_scal}
    q.main()
