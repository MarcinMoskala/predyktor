# Audyt pełnej lektury z 1 grudnia 2026 r.

W stosowanej dotąd procedurze przesiewowej szukano kandydatów na karty, m.in. po językowych wskazówkach. Aby zmierzyć pominięcia, dwoje recenzentów AI niezależnie przeczytało 20 artykułów każdego autora. Do czasu zamrożenia obu odczytów mieli wyłącznie teksty, daty, autorów i tytuły. Dopiero potem porównano wskazania między sobą i ze stanem rejestru sprzed losowania.

| Autor | Pełne teksty | Wcześniej bez karty | Nowe rozliczalne | Na 10 tekstów |
|---|---:|---:|---:|---:|
| Jacek Bartosiak | 20 | 14 | 0 | 0 |
| Jakub Dymek | 20 | 19 | 0 | 0 |
| Krzysztof Wojczal | 20 | 17 | 6 | 3 |
| **Razem** | **60** | **50** | **6** | **1** |

Cztery tezy pochodzą z wcześniej niereprezentowanych artykułów, dwie z już reprezentowanych. Trzy mają końcowy werdykt, jedna pomiar liczbowy, jedna obserwację kierunku. W przypadku jednej brakuje dowodu rozstrzygającego dokładny przebieg decyzji politycznej. Wynik sześciu dotyczy rozliczalności wylosowanych wypowiedzi. Próba nie służy do obliczenia względnej trafności autorów.

## Odtworzenie

- `rama.json` zawiera 513 zakwalifikowanych rekordów do 1 grudnia 2021 r. włącznie, z datą dzienną i lokalnym pełnym tekstem. Pole `registered` oznacza obecność karty sprzed audytu.
- `protokol.json` zawiera ziarno, uporządkowaną próbę, definicję miernika i sumy kontrolne. `losuj.py` odtwarza dobór pięciu tekstów z każdego kwartyla chronologicznego autora. Każda dwudziestka musiała zawierać obie kategorie pokrycia. `rejestr-przed.json` przechowuje tytuły, interpretacje i rodziny 126 wcześniejszych kart.
- Identyfikatory prowadzą do `../indeks.jsonl`, gdzie pole `file` wskazuje plik artykułu względem katalogu `korpus`. Dla czterech komentarzy Wojczala z odsyłaczem obaj recenzenci przeczytali również wskazany przez autora artykuł. Odwzorowanie i sumy SHA-256 są w `rozwiniecia.json`. W odczycie głównym użyto pełnych artykułów. Łącznie 131 333 słowa. Rama zawierała zarówno odsyłacze, jak i artykuły, więc miały one różną szansę wylosowania.
- `recenzja-A.jsonl` i `recenzja-B.jsonl` podają odczyty 60 kanonicznych artykułów, w kolejności losowania. Wskazania obejmują m.in. pytania o przyszłość, scenariusze i propozycje, które następnie można odrzucić. Pliki z pierwotnymi odczytami czterech zapowiedzi i czterema pełnymi zamiennikami zachowano w katalogu roboczym audytu.
- `arbitraz.json` zawiera decyzje o kandydatach, rozpoznanych powtórzeniach i sprawach granicznych. A1 i B1 oznaczają pierwsze wskazanie odpowiedniego recenzenta w danym artykule. Wartość pusta oznacza kontrolę przy ponownej lekturze. `wyniki.json` zawiera widok strony, w tym 26 różnych tez, które co najmniej jeden recenzent wstępnie uznał za rozliczalne. Każdy wskazał 20, w 14 przypadkach wskazania się pokryły.
- `odzysk.json` i `feedly-inne.json` dokumentują kwerendy po wcześniejsze wersje osobno od losowego testu. Trzy pliki `feedly-*.json` o numerycznych nazwach zawierają odpowiedzi o wcześniejszych kartach. Ze znacznikiem aktualizacji cytat datujemy dopiero na ostatnią odnotowaną wersję treści.

Zestaw uzupełnił rejestr o sześć kart. Kontrola archiwów przyniosła cztery dodatkowe werdykty dla już istniejących kart. Oba wyniki odpowiadają na inne pytania i mają osobne mianowniki. Rekomendujemy kolejną pełną lekturę Wojczala, deduplikację odsyłaczy przed losowaniem i zachowanie ślepej próby u pozostałych autorów, jeśli celem będzie wnioskowanie o całym dorobku.
