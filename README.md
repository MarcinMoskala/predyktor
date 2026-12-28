# Predyktor

**Kto z komentatorów naprawdę przewiduje przyszłość, a kto tylko brzmi przekonująco?**

Predyktor zbiera prognozy analityków z artykułów i filmów, rozlicza je faktami i sprawdza, czy trafiają częściej, niż można było oczekiwać w dniu, w którym je postawili. Trafienie oczywistości jest warte mało. Trafienie tezy, w którą mało kto wierzył, bardzo dużo.

[![Strona](https://github.com/MarcinMoskala/predyktor/actions/workflows/pages.yml/badge.svg)](https://marcinmoskala.com/predyktor/) [![Licencja: MIT](https://img.shields.io/badge/kod-MIT-087e79)](LICENSE) [![Dane: CC BY 4.0](https://img.shields.io/badge/dane-CC%20BY%204.0-087e79)](LICENSE-DANE.md)

### → [Zobacz ranking](https://marcinmoskala.com/predyktor/)

To publiczny projekt otwartoźródłowy. Kod, dane, zasady i uzasadnienie każdej oceny są w tym repozytorium.

## Zbadaj analityka albo sprawdź analizę

Dwa skrypty, oba na Twojej subskrypcji Claude albo ChatGPT, bez klucza API:

```bash
git clone https://github.com/MarcinMoskala/predyktor.git
cd predyktor

# 1. Zacznij albo pogłęb analizę (ta sama komenda dla nowej osoby i dla kogoś z rankingu)
python3 scripts/badaj.py "Imię Nazwisko"
python3 scripts/badaj.py "Imię Nazwisko" --zrodlo https://www.youtube.com/@kanal   # tylko ten kanał, blog, artykuł, lista linków albo książka .epub

# 2. Sprawdź, czy zrobiono ją dobrze, i pogłęb wnioski
python3 scripts/zweryfikuj.py "Imię Nazwisko" --raport       # co już sprawdzono; nie zużywa subskrypcji
python3 scripts/zweryfikuj.py "Imię Nazwisko" --probka 30    # ile błędów jest w losowej próbie; niczego nie zmienia
python3 scripts/zweryfikuj.py "Imię Nazwisko"                # pełne sprawdzenie, poprawki i wnioski

# 3. Wyślij wynik jako pull request
python3 scripts/badaj.py "Imię Nazwisko" --wyslij
```

Potrzebujesz Pythona 3.10+ i jednego z dwóch narzędzi, zalogowanego do Twojej subskrypcji:

| Subskrypcja | Narzędzie | Wybór w skrypcie |
|---|---|---|
| Claude | [Claude Code](https://claude.com/claude-code) | `--silnik claude` |
| ChatGPT | [Codex CLI](https://github.com/openai/codex) | `--silnik codex` |

Do filmów z YouTube przyda się [yt-dlp](https://github.com/yt-dlp/yt-dlp) i Node.js, a do wysłania pull requesta [GitHub CLI](https://cli.github.com).

Oba skrypty możesz przerwać w każdej chwili: to samo polecenie podejmie pracę tam, gdzie się skończyła, także po wyczerpaniu limitu. Instrukcja krok po kroku jest na [stronie](https://marcinmoskala.com/predyktor/wspoltworz), a szczegóły w [CONTRIBUTING.md](CONTRIBUTING.md).

## Jak oceniamy

1. **Tylko fakty.** O wyniku decydują zdarzenia z datą, oficjalne dane i dokumenty ze źródłem. Opinie i komentarze, nawet powszechne, niczego nie rozstrzygają.
2. **Na ślepo.** Oceniający nie wie, kto jest autorem tezy. Prognozy różnych osób są przemieszane, a nazwiska usunięte.
3. **Na tle oczekiwań.** Każda teza ma szansę, jaką można jej było dać w dniu wypowiedzi. Szacuje ją osobne zlecenie, które nie zna wyniku, a wspólny dla wszystkich przelicznik koryguje zbyt ostrożne oszacowania. Wynik analityka to różnica między trafnością faktyczną a oczekiwaną, z przedziałem niepewności.
4. **Według rangi.** Główna teza materiału waży 2, uzasadniona 1, a rzucona mimochodem ½. Rangę nadaje oceniający, który nie zna autora ani wyniku (`scripts/rangi.py`).
5. **Tak samo dla wszystkich.** Termin minął bez zdarzenia: chybiona. Bez terminu i bez zdarzenia: otwarta. Nie da się sprawdzić: nierozstrzygalna, i to też pokazujemy.
6. **Osobno za wyjaśnienia.** To ocena subiektywna, bo nie da się jej rozliczyć faktami. W każdym materiale oceniamy, ile można się nauczyć z uzasadnienia głównych tez. Za błędy faktyczne, sprzeczności, błędy logiczne i chaos odejmujemy punkty. Wynik analityka i źródła to średnia z materiałów ważona liczbą słów (`scripts/wyjasnienia.py`). Nie wpływa on na trafność.
7. **Ze sporem.** Każda ocena ma spisaną obronę, najmocniejszy zarzut i odpowiedź. Jeśli zarzut jest trafny i potwierdzi to druga osoba, ocena się zmienia. [Zasady](docs/spor-o-ocene.md).

Pełny opis: [Metodologia](https://marcinmoskala.com/predyktor/metodologia). Oceny dotyczą wypowiedzi, nie osób.

Oceny przygotowują modele językowe według jawnych reguł, więc mogą zawierać błędy. Dlatego każda ma źródła, historię zmian i przycisk do jej zakwestionowania.

## Uruchomienie strony

```bash
npm ci
npm run dev
```

Strona działa pod adresem [localhost:3000](http://localhost:3000). Dane buduje `python3 scripts/zbuduj.py`.

| Katalog | Zawartość |
|---|---|
| `app/`, `components/` | strona (Next.js) |
| `lib/analiza/` | wypowiedzi, predykcje, ślepe oceny i ich źródła |
| `lib/dane/predyktor.json` | gotowy zbiór danych, z którego korzysta strona |
| `korpus/` | indeks materiałów; pełne teksty nie są publikowane |
| `scripts/` | `badaj.py` – zacznij lub pogłęb analizę, `zweryfikuj.py` – sprawdź ją i wyciągnij wnioski; reszta to kroki, z których te dwa korzystają |

## Licencja

Kod: [MIT](LICENSE). Nasze oceny i opracowanie danych: [CC BY 4.0](LICENSE-DANE.md). Cytaty należą do ich autorów i wydawców, a przytaczamy je na prawach cytatu, z linkiem do źródła.
