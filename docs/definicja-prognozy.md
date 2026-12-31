# Co uznajemy za prognozę

Prognoza to własne twierdzenie autora, że coś się wydarzy, nie wydarzy albo jest bardziej prawdopodobne niż inne możliwości. Dotyczy przyszłości, a nie tego, co już trwa, i da się ją sprawdzić na faktach.

## Cztery testy

1. **Własna.** Autor podtrzymuje tezę w całym materiale. Cudze słowa, plany innych i teza, którą autor sam potem podważa, odpadają (tezy z książek sprawdza pod tym kątem `scripts/wnioski.py`). Odpadają też ironia, żart i przedrzeźnianie: liczy się to, co autor naprawdę twierdzi, a nie dosłowne brzmienie. Żeby uznać słowa za ironię, trzeba wskazać, co ją zdradza; w razie wątpliwości czytamy je dosłownie.
2. **Wskazuje wynik.** „Będzie”, „raczej”, „prawdopodobnie”, „należy się spodziewać” wystarczą. „Może”, „grozi”, „niewykluczone”, „istnieje ryzyko” nie. „Spore szanse” liczą się tylko wtedy, gdy z kontekstu wynika, że autor uważa ten wariant za najbardziej prawdopodobny. „Małe szanse na X”, „trudno sobie wyobrazić X”, „X nie grozi” i „nie są w stanie zrobić X” to prognoza, że X nie nastąpi.
3. **Wykracza poza stan obecny.** Gdy zjawisko trwało już w dniu wypowiedzi, a autor tylko je nazywa, to opis. Zapowiedź, że coś się nasili, utrzyma mimo próby (wyborów, nacisku, terminu) albo skończy, jest prognozą.
4. **Sprawdzalna.** Da się nazwać fakt, który by ją obalił.

## Rodzaje

| Rodzaj | Znaczenie | Czy liczy się do wyniku |
|---|---|---|
| `prognoza` | przechodzi cztery testy | po rozstrzygnięciu |
| `warunkowa` | „jeśli X, to Y” | tylko gdy X zaszło |
| `mozliwosc` | autor dopuszcza wariant, ale go nie wskazuje | nie |
| `opis` | stan obecny, cudza teza albo ogólna prawidłowość | nie |

Ze scenariuszy prognozą jest tylko ten, który autor wskazał jako najbardziej prawdopodobny. Prognoza, której nie da się sprawdzić, ma wynik „nierozstrzygalna”.

Oczywistość i błędne uzasadnienie nie odbierają tezie miana prognozy. Pierwszą uwzględnia szansa w dniu wypowiedzi, drugie to osobna miara.

## Kontrola

Rodzaj ustala oceniający, który nie zna autora ani wyniku. Teza wypada z wyniku dopiero wtedy, gdy zgodzą się co do tego dwie niezależne oceny, a przegląd obu uzasadnień nie wykaże sprzeczności z zasadami; wątpliwości rozstrzygamy na rzecz prognozy. Reguła jest ta sama dla trafień i pudeł oraz dla wszystkich analityków. Decyzje są w `lib/analiza/predykcje/rodzaje.json`.
