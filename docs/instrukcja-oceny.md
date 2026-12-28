# Instrukcja grupowania wypowiedzi i oceny predykcji

Stosuj [definicję prognozy](definicja-prognozy.md). Opis trwającego stanu to nie prognoza.

Stan wiedzy: **5 grudnia 2026 r.** Oceniasz z perspektywy tej daty.

## Etap A – grupowanie

Wejście: lista wypowiedzi jednego analityka (jedna linia = `id | data | typ źródła | topic | type | certainty | CLAIM | HORYZONT | CYTAT`).

Połącz w **predykcję** wszystkie wypowiedzi, które wyrażają **tę samą tezę o przyszłości** (to samo zdarzenie/trend, ten sam kierunek albo jego zmianę), także gdy padają w różnych latach i źródłach. Dzięki temu widać historię: kiedy analityk tezę postawił, czy ją powtarzał, wzmacniał, łagodził albo zmienił zdanie. Nie łącz tez tylko podobnych tematycznie (np. „Rosja zaatakuje Ukrainę w 2022” i „wojna potrwa latami” to dwie predykcje). Każda wypowiedź musi trafić do dokładnie jednej predykcji; większość predykcji będzie miała jedną wypowiedź.

Wyjście – plik JSON (lista):

```json
[{
  "id": "rosja-ukraina-inwazja-2022",
  "title": "Czy Rosja rozpocznie pełnoskalową inwazję na Ukrainę na przełomie 2021/2022?",
  "claim": "Teza analityka jednym zdaniem (najbardziej reprezentatywne brzmienie).",
  "topic": "rosja-ukraina-inwazja",
  "horizon": "zima 2021/2022",
  "statementIds": ["5Yu0ksTOLE4--3", "card-wojczal-…"],
  "stances": {
    "5Yu0ksTOLE4--3": {"stance": "pierwsza", "interpretation": "Jedno zdanie: jak odczytujemy tę wypowiedź w ramach tej predykcji."}
  }
}]
```

- `id`: kebab-case, unikalne, ASCII, z prefiksem analityka (`kw-`, `jb-`, `jd-`) – np. `jb-chiny-tajwan-atak`.
- `title`: pytanie rozstrzygalne (tak/nie lub mierzalne), po polsku.
- `stance` (w kolejności dat): `pierwsza` | `podtrzymuje` | `wzmacnia` | `łagodzi` | `zmienia zdanie` | `uszczegóławia`.
- `stances` musi mieć wpis dla każdej wypowiedzi.

## Etap B – ocena spełnienia

Dla każdej predykcji ustal wynik na 5.12.2026:

| outcome | kiedy |
|---|---|
| `sprawdzona` | zdarzenie rozstrzygnęło się tak, jak przewidywał analityk (w podanym lub rozsądnie wynikającym z kontekstu terminie) |
| `chybiona` | rozstrzygnęło się przeciwnie albo termin minął bez zdarzenia |
| `kierunek-zgodny` | brak ostatecznego rozstrzygnięcia (np. brak terminu, trend), ale późniejsze wydarzenia **wyraźnie** poszły w przewidywaną stronę |
| `kierunek-niezgodny` | jw., ale wyraźnie w przeciwną stronę |
| `otwarta` | termin nie minął i nie widać wyraźnego kierunku |
| `nierozstrzygalna` | sformułowanie zbyt mgliste, by cokolwiek sprawdzić; scenariusz bez wyboru; czysta intencja/ocena wartościująca |

Zasady:
- Bądź uczciwy i symetryczny: ta sama miara dla trafień i pomyłek. Nie „naciągaj” terminów po fakcie. Prognoza warunkowa („jeśli X, to Y”) – oceniaj tylko gdy X zaszło; inaczej `nierozstrzygalna` z adnotacją.
- Mglistość nie jest powodem do pomijania kierunku: jeśli teza ma czytelny kierunek, oceniaj kierunek (`kierunek-…`). `nierozstrzygalna` tylko gdy naprawdę nie da się nic sprawdzić.
- Przy wielu wypowiedziach oceniaj tezę w brzmieniu najmocniejszym/najczęstszym, a zmiany zdania opisz w `outcomeNote`.
- `outcomeNote`: 1–3 zdania konkretnie: co się stało i kiedy, dlaczego taki wynik.
- `evidence`: 1–3 źródła rozstrzygnięcia `{title, url}` (Wikipedia, agencje, dane oficjalne). Możesz użyć wyszukiwarki. Dla `otwarta`/`nierozstrzygalna` może być puste. Nie zmyślaj adresów – podawaj tylko te, których jesteś pewny.
- `outcomeDate`: data rozstrzygnięcia (YYYY-MM-DD lub YYYY) albo null.

Wyjście etapu B – obiekt JSON `{ "<id predykcji>": {"outcome": ..., "outcomeNote": ..., "evidence": [...], "outcomeDate": ...}, ... }`.

Potem każda ocena przechodzi spór: [spor-o-ocene.md](spor-o-ocene.md).
