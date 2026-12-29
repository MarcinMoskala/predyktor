# Instrukcja wyłowienia wypowiedzi prognostycznych

Stosuj [definicję prognozy](definicja-prognozy.md). Opis trwającego stanu to nie prognoza.

Czytasz **w całości** wskazane transkrypcje (lub artykuły) i zapisujesz **każdą** wypowiedź analityka o przyszłości. Nie pomijamy wypowiedzi mglistych – ich mglistość zostanie oceniona w kryteriach jasności. Lepiej zapisać za dużo niż za mało, ale tylko słowa samego analityka.

## Co jest wypowiedzią prognostyczną

Zdanie lub krótki fragment, w którym analityk **twierdzi coś o przyszłym stanie świata** (zdarzeniu, trendzie, decyzji, wyniku), np.:
- „Rosja nie zaatakuje Ukrainy na pełną skalę”, „Chiny zaatakują Tajwan przed 2027”, „PiS wygra wybory”,
- „ta wojna potrwa latami”, „inflacja będzie rosła”, „Niemcy się dogadają z Rosją”,
- ostrzeżenia z ukrytą prognozą: „jeżeli nic nie zrobimy, za 10 lat będzie wojna”,
- prognozy warunkowe („jeśli X, to Y”) – oznacz `type: "warunkowa"`.

**Nie zapisuj:** opisów teraźniejszości i przeszłości, postulatów („Polska powinna…”) bez przewidywania, pytań retorycznych bez odpowiedzi, słów prowadzącego/innych gości, cytowania cudzych prognoz bez przyjęcia ich za swoje, ironii, żartów i przedrzeźniania cudzego toku myślenia wziętych dosłownie.

W transkrypcjach wideo brak podziału na mówców. Ustal z kontekstu, kto mówi (pytania prowadzącego, odpowiedzi gościa, zwroty do rozmówcy). Jeśli w debacie jest kilku gości i nie masz pewności – pomiń wypowiedź lub ustaw `speaker: "prawdopodobnie"`.

## Pola rekordu

```json
{
  "quote": "dosłowny fragment, 1–3 zdania, skopiowany z tekstu bez znaczników [mm:ss] i bez poprawek",
  "time": "12:34",
  "speaker": "pewne",
  "claim": "Jednozdaniowa, jasna parafraza: kto/co, co się stanie, kiedy. Np. „Rosja nie rozpocznie pełnoskalowej inwazji na Ukrainę w 2022 r.”",
  "topic": "rosja-ukraina-inwazja",
  "type": "prognoza",
  "horizon": "2022" ,
  "certainty": "wysoka",
  "certaintyWords": "„na pewno nie”",
  "clarity": {
    "podmiot": [true, "Rosja, inwazja na Ukrainę"],
    "rozstrzygalnosc": [true, "da się stwierdzić, czy inwazja nastąpiła"],
    "termin": [false, "brak okna czasowego"],
    "kierunek": [true, "jednoznaczne „nie zaatakuje”, wysoka pewność"]
  }
}
```

- `quote` **musi być dosłownym podciągiem** tekstu (wielkość liter i interpunkcja jak w pliku, bez znaczników czasu; może przechodzić przez granicę bloków – wtedy pomiń znacznik). To jest automatycznie sprawdzane; rekordy z niedosłownym cytatem są odrzucane. Kopiuj, nie przepisuj z pamięci. 8–60 słów.
- `time` – znacznik `[mm:ss]` lub `[h:mm:ss]` bloku, w którym zaczyna się cytat (tylko wideo; dla artykułów `null`).
- `topic` – krótki klucz kebab-case tematu prognozy, używaj powtarzalnie dla tej samej tezy w różnych źródłach (np. `rosja-ukraina-inwazja`, `chiny-tajwan-atak`, `usa-chiny-wojna`, `wybory-pl-2023`, `niemcy-rosja-zblizenie`).
- `type`: `prognoza` | `warunkowa` | `scenariusz` (jeden z kilku wariantów bez wyboru) | `ostrzezenie`.
- `horizon`: okno czasowe jak w wypowiedzi albo `null`.
- `certainty`: `wysoka` | `srednia` | `niska` | `brak` – jak mocno sformułowano; `certaintyWords` – słowa, z których to wynika.
- `clarity` – cztery kryteria jasności, każde `[spełnione, krótkie uzasadnienie]`:
  1. **podmiot** – wiadomo, kto/co i jakie zdarzenie (nie „coś się wydarzy w regionie”);
  2. **rozstrzygalnosc** – da się obiektywnie stwierdzić, czy się spełniło (mierzalny wynik, a nie „pozycja się wzmocni”);
  3. **termin** – podano okno czasowe lub wynika ono jednoznacznie z kontekstu;
  4. **kierunek** – jednoznaczne „stanie się / nie stanie się” z wyrażonym poziomem pewności, bez asekuracji typu „może tak, a może nie”.

## Format pliku wyjściowego

Jeden plik JSON na źródło:

```json
{
  "sourceId": "ID filmu lub artykułu",
  "kind": "video",
  "person": "jacek-bartosiak",
  "speakerShare": 0.7,
  "notes": "Krótko: kim są inni mówcy, czy analityk mówi większość czasu, problemy z jakością napisów.",
  "statements": [ ... ]
}
```

`speakerShare` – szacowany udział słów analityka w całym materiale (0–1); posłuży do liczenia częstotliwości na 100 000 słów analityka. Jeśli w materiale nie ma żadnych prognoz, zapisz pustą listę – to też jest wynik.
