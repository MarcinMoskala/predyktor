# Predyktor

**Kto z komentatorów naprawdę przewiduje przyszłość, a kto tylko brzmi przekonująco?**

Predyktor zbiera prognozy analityków z artykułów i filmów, rozlicza je faktami i sprawdza, czy trafiają częściej, niż można było oczekiwać w dniu, w którym je postawili. Trafienie oczywistości jest warte mało. Trafienie tezy, w którą mało kto wierzył, bardzo dużo.

[![Strona](https://github.com/MarcinMoskala/predyktor/actions/workflows/pages.yml/badge.svg)](https://marcinmoskala.com/predyktor/) [![Licencja: MIT](https://img.shields.io/badge/kod-MIT-087e79)](LICENSE) [![Dane: CC BY 4.0](https://img.shields.io/badge/dane-CC%20BY%204.0-087e79)](LICENSE-DANE.md)

### → [Zobacz ranking](https://marcinmoskala.com/predyktor/)

To publiczny projekt otwartoźródłowy. Kod, dane, zasady i uzasadnienie każdej oceny są w tym repozytorium.

## Dodaj swojego analityka

Brakuje kogoś? Dodasz go jednym poleceniem, na własnej subskrypcji Claude albo ChatGPT, bez klucza API:

```bash
git clone https://github.com/MarcinMoskala/predyktor.git
cd predyktor
python3 scripts/nowy_analityk.py "Imię Nazwisko"
```

Potrzebujesz Pythona 3.10+ i jednego z dwóch narzędzi, zalogowanego do Twojej subskrypcji:

| Subskrypcja | Narzędzie | Wybór w skrypcie |
|---|---|---|
| Claude | [Claude Code](https://claude.com/claude-code) | `--silnik claude` |
| ChatGPT | [Codex CLI](https://github.com/openai/codex) | `--silnik codex` |

Do filmów z YouTube przyda się [yt-dlp](https://github.com/yt-dlp/yt-dlp) i Node.js, a do wysłania pull requesta [GitHub CLI](https://cli.github.com).

Skrypt znajdzie materiały, przeczyta je w całości, wypisze prognozy z dosłownymi cytatami, oceni je na ślepo i pokaże wynik. Możesz go przerwać w każdej chwili: to samo polecenie podejmie pracę tam, gdzie się skończyła, także po wyczerpaniu limitu. Gdy wynik Ci się spodoba:

```bash
python3 scripts/nowy_analityk.py "Imię Nazwisko" --krok pr
```

Wyśle to pull request z samymi plikami Twojego analityka. Po przejrzeniu pojawi się on w rankingu. Szczegóły i opcje są w [CONTRIBUTING.md](CONTRIBUTING.md).

**Nie chcesz nic instalować?** [Zaproponuj analityka](https://github.com/MarcinMoskala/predyktor/issues/new/choose) albo kliknij „Kwestionuję ocenę” przy dowolnej predykcji na stronie.

## Jak oceniamy

1. **Tylko fakty.** O wyniku decydują zdarzenia z datą, oficjalne dane i dokumenty ze źródłem. Opinie i komentarze, nawet powszechne, niczego nie rozstrzygają.
2. **Na ślepo.** Oceniający nie wie, kto jest autorem tezy. Prognozy różnych osób są przemieszane, a nazwiska usunięte.
3. **Na tle oczekiwań.** Każda teza ma szansę, jaką można jej było dać w dniu wypowiedzi. Szacuje ją osobne zlecenie, które nie zna wyniku, a wspólny dla wszystkich przelicznik koryguje zbyt ostrożne oszacowania. Wynik analityka to różnica między trafnością faktyczną a oczekiwaną, z przedziałem niepewności.
4. **Tak samo dla wszystkich.** Termin minął bez zdarzenia: chybiona. Bez terminu i bez zdarzenia: otwarta. Nie da się sprawdzić: nierozstrzygalna, i to też pokazujemy.
5. **Ze sporem.** Każda ocena ma spisaną obronę, najmocniejszy zarzut i odpowiedź. Jeśli zarzut jest trafny i potwierdzi to druga osoba, ocena się zmienia. [Zasady](docs/spor-o-ocene.md).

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
| `scripts/` | potok analizy (`nowy_analityk.py` – kolejne osoby, `ksiazka.py` – całe książki) |

## Licencja

Kod: [MIT](LICENSE). Nasze oceny i opracowanie danych: [CC BY 4.0](LICENSE-DANE.md). Cytaty należą do ich autorów i wydawców, a przytaczamy je na prawach cytatu, z linkiem do źródła.
