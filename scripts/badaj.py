#!/usr/bin/env python3
"""Zaczyna albo pogłębia analizę jednego analityka. Działa na Twojej subskrypcji Claude albo ChatGPT.

  python3 scripts/badaj.py "Jan Kowalski"                                            # nowa osoba albo kolejne materiały
  python3 scripts/badaj.py "Jan Kowalski" --zrodlo https://www.youtube.com/@kanal    # tylko ten kanał
  python3 scripts/badaj.py "Jan Kowalski" --zrodlo https://jego-blog.pl              # tylko ta strona, blog albo redakcja
  python3 scripts/badaj.py "Jan Kowalski" --zrodlo https://gazeta.pl/wywiad-1        # jeden artykuł albo film
  python3 scripts/badaj.py "Jan Kowalski" --zrodlo linki.txt                         # własna lista adresów, po jednym w wierszu
  python3 scripts/badaj.py "Jan Kowalski" --zrodlo ksiazka.epub --tytul "Tytuł" --data 2021-05-01 --adres https://wydawca.pl/ksiazka
  python3 scripts/badaj.py "Jan Kowalski" --wyslij                                   # wyślij wynik jako pull request

Zawęża też: --od 2022 --do 2023, --temat "wojna w Ukrainie", --materialow 10. Przerwaną pracę podejmuje to samo polecenie.
Potem sprawdź wynik: python3 scripts/zweryfikuj.py "Jan Kowalski"
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cykl  # noqa: E402
import ksiazka as q  # noqa: E402
import nowy_analityk as n  # noqa: E402
import rejestr  # noqa: E402
import standard  # noqa: E402

ai, AN, ROOT, load, save = n.ai, n.AN, n.ROOT, n.load, n.save
KROKI = ("grupy", "selekcja", "ocena", "druga", "arbitraz", "linki", "scal")
KANAL = re.compile(r"youtube\.com/(@|channel/|c/|user/)")
FILM = re.compile(r"(?:v=|youtu\.be/|/live/|/shorts/)([\w-]{11})")


def rodzaj(zrodlo):
    """Czym jest --zrodlo: nic, epub, lista, kanal, film, strona (cały serwis) albo artykul."""
    if not zrodlo:
        return "szukaj"
    if not re.match(r"https?://", zrodlo):
        p = Path(zrodlo).expanduser()
        if not p.exists():
            sys.exit(f"Nie ma pliku {zrodlo}. Adres musi zaczynać się od https://")
        return "epub" if p.suffix.lower() == ".epub" else "lista"
    if KANAL.search(zrodlo):
        return "kanal"
    if FILM.search(zrodlo):
        return "film"
    return "artykul" if urllib.parse.urlparse(zrodlo).path.strip("/") else "strona"


def znane(w):
    """Adresy, których nie szukamy drugi raz."""
    return {m["adres"] for m in rejestr.materialy().values() if m["osoba"] == w.id and m["adres"]} | {r["url"] for r in w.indeks()}


def w_okresie(data, a):
    r = str(data or "")[:4]
    return not r.isdigit() or (a.od or 0) <= int(r) <= (a.do or 9999)


def z_kanalu(w, a):
    """Filmy z kanału w kolejności losowej, ale stałej, żeby nikt nie wybierał ich po tym, czy prognoza się sprawdziła."""
    if not ai.dostepny("yt-dlp"):
        sys.exit("Do kanałów YouTube potrzebny jest yt-dlp: https://github.com/yt-dlp/yt-dlp")
    adres = re.sub(r"/(videos|streams|shorts|featured)?/*$", "", a.zrodlo) + "/videos"
    r = subprocess.run(["yt-dlp", "--flat-playlist", "--extractor-args", "youtubetab:approximate_date", "-J", "--", adres], capture_output=True, text=True, timeout=600)
    if r.returncode or not r.stdout.strip():
        sys.exit("YouTube nie podał listy filmów. Nie obchodzimy blokad: spróbuj później.\n" + r.stderr.strip()[-300:])
    temat = [t.lower() for t in (a.temat or "").split() if len(t) > 3]
    byly, out = {FILM.search(u)[1] for u in znane(w) if FILM.search(u)}, []
    for f in json.loads(r.stdout).get("entries") or []:
        d = f.get("upload_date") or ""
        d = f"{d[:4]}-{d[4:6]}-{d[6:]}" if d else ""
        if f["id"] not in byly and w_okresie(d, a) and (not temat or any(t[:5] in (f.get("title") or "").lower() for t in temat)):
            out.append({"url": "https://www.youtube.com/watch?v=" + f["id"], "kind": "video", "title": f.get("title") or f["id"], "date": d, "publisher": "YouTube"})
    return sorted(out, key=lambda m: hashlib.sha256(m["url"].encode()).hexdigest())[:a.materialow]


def lista_materialow(w, a, co):
    if co == "kanal":
        return z_kanalu(w, a)
    if co == "film":
        return [{"url": a.zrodlo, "kind": "video", "title": a.zrodlo, "date": "", "publisher": "YouTube"}]
    prosba = ["", "TO UZUPEŁNIENIE: tych adresów nie podawaj, bo są już przeanalizowane:", *sorted(znane(w))] if znane(w) else [""]
    if co == "strona":
        prosba.append(f"\nOGRANICZENIE ŹRÓDŁA: bierz wyłącznie materiały opublikowane pod adresem {a.zrodlo} (ten serwis albo blog). Gdy jest ich mniej niż {a.materialow}, podaj mniej.")
    if a.od or a.do:
        prosba.append(f"\nOGRANICZENIE OKRESU: tylko publikacje z lat {a.od or '…'}–{a.do or '…'}. Zasada „70% sprzed ponad roku” wtedy nie obowiązuje.")
    if a.temat:
        prosba.append(f"\nOGRANICZENIE TEMATU: tylko materiały na temat: {a.temat}.")
    if co in ("lista", "artykul"):
        adresy = [a.zrodlo] if co == "artykul" else re.findall(r"https?://\S+", Path(a.zrodlo).expanduser().read_text(encoding="utf-8"))
        prosba.append("\nLISTA JEST JUŻ WYBRANA. Nie szukaj innych materiałów, uzupełnij tylko dane dla tych adresów:\n" + "\n".join(u for u in adresy if u not in znane(w)))

    def sprawdz(r):
        if r.get("publiczny") is False:
            return []
        b = [f"brak pola {k}" for k in ("bio", "materialy") if not r.get(k)]
        for i, m in enumerate(r.get("materialy") or []):
            if not str(m.get("url", "")).startswith("http") or m.get("kind") not in ("article", "video") or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(m.get("date"))):
                b.append(f"materiał {i}: potrzebny url, kind article albo video i data RRRR-MM-DD")
            elif co == "strona" and urllib.parse.urlparse(m["url"]).hostname.removeprefix("www.") != urllib.parse.urlparse(a.zrodlo).hostname.removeprefix("www."):
                b.append(f"materiał {i}: adres spoza {a.zrodlo}")
        return b
    print("Szukam materiałów; to potrwa kilka minut…", flush=True)
    r, bledy = w.zadanie(n.prompt("materialy", NAZWA=w.nazwa, DZIS=n.DZIS, ILE=a.materialow) + "\n".join(prosba), {}, "materialy.json", sprawdz, siec=True)
    if bledy or not r:
        sys.exit("Nie udało się przygotować listy materiałów:\n- " + "\n- ".join((bledy or ["brak wyniku"])[:10]))
    if r.get("publiczny") is False:
        sys.exit(f"{w.nazwa}: nie znaleziono publicznych prognoz. Oceniamy tylko osoby, które stawiają je publicznie pod nazwiskiem.")
    if not znana(w):
        save(w.profil, {"id": w.id, "name": w.nazwa, "bio": r["bio"], "maskuj": r.get("maskuj") or []})
    return [m for m in r["materialy"] if w_okresie(m["date"], a) or co in ("lista", "artykul")]


def znana(w):
    return any(p["id"] == w.id for p in n.z().PEOPLE)


def dobierz(w, a, co):
    """Krok 1–2: lista do akceptacji i pobranie. Lista czeka w korpus/<osoba>/materialy.json, dopóki nie zostanie przeczytana."""
    juz, w_toku = {m["url"] for m in load(w.lista, [])}, w.korpus / "w-toku"
    if w_toku.exists():
        print("Kończę poprzednie zlecenie (nowych materiałów poszukam przy następnym uruchomieniu).")
    elif not a.dalej:
        nowe = [m for m in lista_materialow(w, a, co) if m["url"] not in juz | znane(w)]
        if not nowe:
            print("Nie ma nowych materiałów w tym źródle.")
        else:
            print(f"\n{w.nazwa}, nowe materiały:")
            for m in nowe:
                print(f"  {m['date'] or 'data z filmu':12}  {m['kind']:7}  {m['title'][:70]}  {m['url']}")
            print("\nSprawdź, czy to właściwa osoba i jej własne słowa. Nie usuwaj materiałów dlatego, że prognoza się sprawdziła albo nie.")
            if not n.zgoda(w, "Pobrać te materiały?"):
                sys.exit("Przerwano, niczego nie pobrano.")
            save(w.lista, load(w.lista, []) + nowe)
            w_toku.touch()
    if not znana(w) and not w.profil.exists():
        save(w.profil, {"id": w.id, "name": w.nazwa, "bio": a.bio or sys.exit("Nowa osoba: podaj krótki opis w --bio albo zacznij od polecenia bez --zrodlo."), "maskuj": []})
    n.krok_pobierz(w)


def maski(w):
    dod = (load(AN / "standard/maski.json", {}).get(w.id) or []) + [re.escape(m) for m in load(w.profil, {}).get("maskuj") or [] if len(m) > 3]
    return dod + [w.maska().pattern]


def czekajace(w):
    """Materiały zebrane tym skryptem i przeczytane, z których żadna prognoza nie trafiła jeszcze do oceny. Innych nie bierzemy: nie ma tu ich tekstów."""
    vid = lambda u: re.search(r"(?:v=|youtu\.be/|/live/|/shorts/)([\w-]{11})", u)
    zebrane = {vid(m["url"])[1] if m["kind"] == "video" and vid(m["url"]) else hashlib.sha1(m["url"].encode()).hexdigest()[:20] for m in load(w.lista, [])}
    w_cyklach = {m for f in (AN / "cykle").glob("*.json") for m in (load(f).get("materialy") or {})}
    pred = {s.rsplit("--", 1)[0] for p in (load(w.pred) or {"predictions": []})["predictions"] for s in p["statementIds"]}
    return [i for f in sorted(w.wyp.glob("*.json")) if (i := load(f)["sourceId"]) in zebrane - w_cyklach - pred and standard.rozliczalne(w.id, i)]


def przebieg(w, a):
    """Krok 4: powiązania, selekcja, ślepa ocena, druga opinia, rozjemca. Niedokończony przebieg ma pierwszeństwo przed nowym."""
    moje = sorted((AN / "cykle").glob(f"{w.id}-r*.json"), key=lambda f: int(f.stem.rsplit("-r", 1)[1]))
    otwarte = [f for f in moje if not load(f).get("gotowe")]
    if not otwarte:
        nowe = czekajace(w)
        if not nowe:
            print("Nie ma nowych prognoz do oceny.")
            return
        nr = int(moje[-1].stem.rsplit("-r", 1)[1]) + 1 if moje else 1
        otwarte = [AN / "cykle" / f"{w.id}-r{nr}.json"]
        save(otwarte[0], {"title": f"Przebieg {nr}", "person": w.id, "prefiks": f"{w.id}-r{nr}", "dopisz": w.pred.exists(), "maskuj": maski(w), "zrodlo": a.zrodlo or "",
                          "materialy": {i: sorted(standard.rozliczalne(w.id, i)[:standard.PROGNOZ_MAX], key=lambda s: int(s.rsplit("--", 1)[1])) for i in nowe}})
    for f in otwarte:
        k = cykl.Cykl(f.stem, potok(a))
        for krok in KROKI:
            print(f"\n== {krok} ==", flush=True)
            (cykl.krok_scal if krok == "scal" else q.KROKI[krok])(k)
        brak = [x for x in load(k.d / "grupy.json")["predykcje"] if x["id"] not in {**load(k.d / "ocena.json")["oceny"], **{i: 1 for i, r in load(k.d / "selekcja.json", {}).items() if r["decyzja"] != "ocen"}} and x["id"] not in k.meta.get("pomin", [])]
        if brak:
            sys.exit(f"Bez poprawnej oceny zostało {len(brak)} prognoz. Uruchom to samo polecenie jeszcze raz.")
        save(f, {**load(f), "gotowe": n.DZIS})


def potok(a):
    """Ustawienia, których oczekują ksiazka.py i cykl.py."""
    return argparse.Namespace(silnik=a.silnik, model=a.model or "", effort=a.effort or "", rownolegle=a.rownolegle, kontrolne=1, etap="", porcji=0, slow=8000, epub=a.zrodlo)


def ksiazka(w, a):
    if not znana(w):
        sys.exit("Najpierw dodaj osobę: uruchom to polecenie bez --zrodlo. Książkę dołożysz potem.")
    if not a.tytul or not a.adres or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.data or ""):
        sys.exit("Do książki podaj --tytul, --data pierwszego wydania (RRRR-MM-DD) i --adres strony wydawcy.")
    kid = n.ascii_(a.tytul)[:40].strip("-")
    meta = AN / "ksiazki" / f"{kid}.json"
    if not meta.exists():
        save(meta, {"id": kid, "title": a.tytul, "author": w.nazwa, "person": w.id, "date": a.data, "publisher": a.wydawca or "", "url": a.adres,
                    "prefiks": f"{w.id}-{kid}"[:50], "ramaRozdzialy": "(?!)", "maskuj": maski(w) + [re.escape(a.tytul)]})
    k = q.Ksiazka(kid, potok(a))
    for krok in ("tekst", "wypowiedzi", "weryfikacja", *KROKI):
        if krok == "tekst" and k.korpus.exists():
            continue
        print(f"\n== {krok} ==", flush=True)
        q.KROKI[krok](k)


def wpisz_druga_ocene(osoba, dane):
    """Rejestr: które tezy dostały drugą ślepą ocenę już przy pierwszym rozliczaniu, żeby nie zlecać trzeciej."""
    P, druga = {p["id"]: p for p in dane["predictions"]}, set()
    for f in [*(AN / "cykle").glob("*/druga.json"), *(AN / "ksiazki").glob("*/druga.json")]:
        meta = load(f.parent.with_suffix(".json"), {})
        if meta.get("person") == osoba:
            druga |= {f"{meta['prefiks']}-{re.sub(r'[^a-z0-9]+', '-', i.lower()).strip('-')}"[:90] for i in load(f)["oceny"]}
    rejestr.dopisz("ponowna-ocena", {i: P[i]["outcome"] for i in sorted(druga & set(P))}, dane, "przy pierwszej ocenie")


def szanse_i_dane(w):
    """Szanse szacuje ktoś, kto nie zna wyniku, więc najpierw trzeba zbudować dane, a po szansach zbudować je jeszcze raz."""
    print("\n== szanse ==", flush=True)
    n.z().build()
    d = load(ROOT / "lib/dane/predyktor.json")
    # tezy z książki z choć jedną szansą zostają jak były: dokładanie rund zmieniłoby ich wynik bez nowych materiałów
    tz = {i: p for i, p in n.szanse.tezy(d, w.id).items() if not (p.get("bookIds") and p.get("priorBlind"))}
    n.szanse.oszacuj(tz, d["statements"], w.zadanie, w.a.rownolegle)
    n.z().build()
    n.dodaj_rangi(w)
    n.dodaj_wyjasnienia(w)
    n.z().build()
    wpisz_druga_ocene(w.id, d)
    subprocess.run([sys.executable, str(ROOT / "scripts/rejestr.py")], check=True, stdout=subprocess.DEVNULL)


def argumenty(opis):
    ap = argparse.ArgumentParser(description=opis, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("nazwa", help="imię i nazwisko analityka")
    ap.add_argument("--silnik", choices=["claude", "codex", "kolejka"], help="domyślnie narzędzie, które masz zainstalowane (najpierw claude)")
    ap.add_argument("--rownolegle", type=int, default=2, help="ile zleceń naraz; więcej = szybciej, ale limit też znika szybciej")
    ap.add_argument("--model")
    ap.add_argument("--effort")
    ap.add_argument("--tak", action="store_true", help="nie pytaj o zgodę")
    return ap


def uruchom(ap, praca, bez_silnika=None):
    a = ap.parse_args()
    if len(a.nazwa.split()) < 2:
        ap.error("podaj imię i nazwisko")
    a.silnik = a.silnik or next((s for s in ("claude", "codex") if ai.dostepny(s)), None)
    if bez_silnika not in sys.argv and (not a.silnik or not ai.dostepny(a.silnik)):
        sys.exit("Potrzebujesz Claude Code (https://claude.com/claude-code) albo Codex CLI (npm i -g @openai/codex) i zalogowanej subskrypcji.")
    a.lista, a.krok = None, getattr(a, "krok", None)  # zweryfikuj.py ma własne --krok
    try:
        praca(n.Wklad(a.nazwa, a), a)
    except ai.LimitSubskrypcji as e:
        sys.exit(f"\nLimit subskrypcji {a.silnik} chwilowo się wyczerpał. Wszystko, co gotowe, jest zapisane.\nUruchom to samo polecenie później.\n({e})")
    except KeyboardInterrupt:
        sys.exit("\nPrzerwano. To samo polecenie podejmie pracę.")


def main():
    ap = argumenty(__doc__)
    ap.add_argument("--zrodlo", help="kanał YouTube, strona, jeden adres, plik z listą adresów albo książka .epub")
    ap.add_argument("--materialow", type=int, default=25, help="ile nowych materiałów (domyślnie 25)")
    ap.add_argument("--od", type=int, help="od którego roku")
    ap.add_argument("--do", type=int, help="do którego roku")
    ap.add_argument("--temat", help="tylko materiały na ten temat")
    ap.add_argument("--tytul", help="książka: tytuł")
    ap.add_argument("--data", help="książka: data pierwszego wydania")
    ap.add_argument("--wydawca", help="książka: wydawnictwo")
    ap.add_argument("--adres", help="książka: strona wydawcy")
    ap.add_argument("--bio", help="nowa osoba: jedno zdanie, kim jest")
    ap.add_argument("--dalej", action="store_true", help="nie szukaj nowych materiałów, dokończ to, co zaczęte")
    ap.add_argument("--wyslij", action="store_true", help="wyślij gotową analizę jako pull request")

    def praca(w, a):
        if a.wyslij:
            return n.krok_pr(w)
        co = rodzaj(a.zrodlo)
        if co == "epub":
            ksiazka(w, a)
        else:
            dobierz(w, a, co)
            print("\n== wypowiedzi ==", flush=True)
            n.krok_wypowiedzi(w)
            przebieg(w, a)
        szanse_i_dane(w)
        (w.korpus / "w-toku").unlink(missing_ok=True)
        print(f"\nGotowe. {n.raport(w)}\nSprawdź teraz, czy analiza jest dobra: python3 scripts/zweryfikuj.py \"{w.nazwa}\"")
    uruchom(ap, praca)


if __name__ == "__main__":
    main()
