#!/usr/bin/env python3
"""Standard materiałów (docs/standard-materialow.md): liczy braki i losuje, co jeszcze ocenić.

  python3 scripts/standard.py stan               ile materiałów brakuje w każdym okresie
  python3 scripts/standard.py typy [osoba] [--krotkie]   lista materiałów bez określonego typu (do lib/analiza/standard/do-okreslenia.txt)
  python3 scripts/standard.py dobor <osoba>      losuje brakujące i zapisuje lib/analiza/cykle/standard-<osoba>.json

Typ (lib/analiza/standard/typy.json) określa się po tytule i tematach prognoz, bez wiedzy o wynikach.
"""
import hashlib
import json
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AN = ROOT / "lib/analiza"
MATERIALOW, PROGNOZ_MIN, PROGNOZ_MIN_KROTKIE, PROGNOZ_MAX, WIEK_DNI = 40, 5, 3, 10, 182
OKRESY = [("do 2018", "0000", "2018"), ("2019–2021", "2019", "2021"), ("2022–2023", "2022", "2023"), ("od 2024", "2024", "9999")]
PREFIKS = {"krzysztof-wojczal": "kws", "jacek-bartosiak": "jbs", "jakub-dymek": "jds", "pawel-jezowski": "pjs", "jaroslaw-wolski": "jws", "wojciech-szewko": "wss"}


def load(p, default=None):
    return json.loads(Path(p).read_text(encoding="utf-8")) if Path(p).exists() else default


def save(p, x):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def los(x):
    return hashlib.sha256(x.encode()).hexdigest()


def okres(d):
    return next((n for n, a, b in OKRESY if a <= (d or "")[:4] <= b), None) if (d or "")[:4].isdigit() else None


def rozliczalne(osoba, mid):
    """Numery prognoz, które da się sprawdzić, w stałej losowej kolejności."""
    obce = load(AN / "predykcje/nie-ten-mowca.json", {})
    rec = load(AN / "wypowiedzi" / osoba / f"{mid}.json") or {"statements": [], "sourceId": mid}
    ids = [f"{rec['sourceId']}--{i}" for i, s in enumerate(rec["statements"])
           if s.get("type") != "scenariusz" and s.get("certainty") not in ("niska", "brak") and (s.get("clarity") or {}).get("rozstrzygalnosc", [False])[0]
           and s.get("speaker", "pewne") == "pewne"]
    return sorted((i for i in ids if i not in obce), key=los)


def materialy():
    lin = (AN / "rejestr/materialy.jsonl").read_text(encoding="utf-8").splitlines()
    return [m for m in map(json.loads, lin) if m["rodzaj"] != "book" and okres(m["data"])]


def przydzial(osoba, mat, typy):
    """Kwota na okres: po równo na okresy, w których analityk publikował."""
    sa = [n for n, _, _ in OKRESY if any(m["osoba"] == osoba and okres(m["data"]) == n and typy.get(m["id"], {}).get("pasuje", True) for m in mat)]
    return {n: MATERIALOW // len(sa) + (k < MATERIALOW % len(sa)) for k, n in enumerate(sa)} if sa else {}


def plan(osoba, mat, typy, granica):
    out = {}
    for n, ile in przydzial(osoba, mat, typy).items():
        moje = [m for m in mat if m["osoba"] == osoba and okres(m["data"]) == n and typy.get(m["id"], {}).get("pasuje")]
        ile_r = {m["id"]: len(rozliczalne(osoba, m["id"])) for m in moje}
        # krótki materiał też jest gotowy, gdy oceniono z niego wszystko, co się dało
        gotowe = [m for m in moje if m["na_stronie"] >= PROGNOZ_MIN or PROGNOZ_MIN_KROTKIE <= ile_r[m["id"]] <= m["na_stronie"]]
        zrobione = {m["id"] for m in gotowe}
        # najpierw materiały z co najmniej 5 prognozami, krótsze tylko na uzupełnienie
        nowe = sorted((m for m in moje if m["id"] not in zrobione and m["data"] <= granica and ile_r[m["id"]] >= PROGNOZ_MIN_KROTKIE),
                      key=lambda m: (ile_r[m["id"]] < PROGNOZ_MIN, los(m["id"])))
        out[n] = (ile, gotowe, nowe[:max(0, ile - len(gotowe))], len(nowe))
    return out


def main():
    krok, mat, typy = (sys.argv[1:] or ["stan"])[0], materialy(), load(AN / "standard/typy.json", {})
    granica = str(date.today() - timedelta(days=WIEK_DNI))
    osoby = [o for o in PREFIKS if any(m["osoba"] == o for m in mat)]
    if krok == "typy":
        prog = PROGNOZ_MIN_KROTKIE if "--krotkie" in sys.argv else PROGNOZ_MIN  # krótkie dopiero, gdy brakuje dłuższych
        lin = []
        for m in sorted(mat, key=lambda m: los(m["id"])):
            if m["id"] in typy or (len(sys.argv) > 2 and sys.argv[2] in PREFIKS and m["osoba"] != sys.argv[2]) or (m["na_stronie"] < PROGNOZ_MIN and (m["data"] > granica or len(rozliczalne(m["osoba"], m["id"])) < prog)):
                continue
            rec = load(AN / "wypowiedzi" / m["osoba"] / f"{m['id']}.json")
            lin.append(f"### {m['id']} | {m['osoba']} | {m['rodzaj']} | {m['tytul']}\nudział mówiącego: {rec.get('speakerShare')} | {(rec.get('notes') or '')[:260]}\n"
                       + "\n".join("- " + (s.get("claim") or "")[:140] for s in sorted(rec["statements"], key=lambda s: los(s["quote"]))[:7]))
        plik = AN / "standard/do-okreslenia.txt"
        plik.parent.mkdir(exist_ok=True)
        plik.write_text("\n\n".join(lin) + "\n", encoding="utf-8")
        print(f"{len(lin)} materiałów do określenia typu: {plik.relative_to(ROOT)}")
    elif krok == "stan":
        for o in osoby:
            for n, (ile, gotowe, nowe, dost) in plan(o, mat, typy, granica).items():
                brak = max(0, ile - len(gotowe) - len(nowe))
                print(f"{o:18} {n:10} cel {ile:2} | ocenione {len(gotowe):2} | do oceny {len(nowe):2} z {dost:3} przeczytanych" + (f" | trzeba przeczytać nowych: {brak}" if brak else ""))
    elif krok == "dobor":
        o = sys.argv[2]
        nowe = [m for _, _, xs, _ in plan(o, mat, typy, granica).values() for m in xs]
        wybrane = {m["id"]: sorted(rozliczalne(o, m["id"])[:PROGNOZ_MAX], key=lambda s: int(s.rsplit("--", 1)[1])) for m in nowe}
        plik = AN / "cykle" / f"standard-{o}.json"
        stare = load(plik, {})
        save(plik, {"title": "Materiały według standardu", "person": o, "prefiks": PREFIKS[o], "dopisz": True, "uwagi": stare.get("uwagi") or "Materiały wylosowane według docs/standard-materialow.md.", "maskuj": load(AN / "standard/maski.json")[o],
                    "materialy": {**stare.get("materialy", {}), **wybrane}})
        print(f"{o}: {len(wybrane)} materiałów, {sum(map(len, wybrane.values()))} prognoz; okresy {dict(Counter(okres(m['data']) for m in nowe))}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
