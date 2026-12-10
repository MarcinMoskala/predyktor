# Korpus źródłowy Predyktora

Stan zbioru na 1 grudnia 2026 r. [Indeks publikacji](indeks.jsonl) zawiera 2946 rekordów. Liczba lokalnych plików tekstowych UTF-8 wynosi 1595. Jednostką jest publikacja pod danym adresem przypisana do kwerendy konkretnej osoby. Do jednego pierwodruku może prowadzić kilka adresów.

| Osoba | Pełny tekst | Fragment | Tylko metadane | Błąd pobrania | Wyłączenie |
|---|---:|---:|---:|---:|---:|
| Krzysztof Wojczal | 231 | 2 | 9 | 0 | 96 |
| Jacek Bartosiak | 220 | 106 | 83 | 0 | 1048 |
| Jakub Dymek | 532 | 504 | 3 | 0 | 112 |
| Razem | 983 | 612 | 95 | 0 | 1256 |

## Gdzie szukać tekstu

W każdym wierszu JSONL pole `title` zawiera tytuł, `url` prowadzi do wydawcy, `source` wskazuje redakcję, a `file` prowadzi do pliku względem tego katalogu. Wartość `null` w polu `file` oznacza brak lokalnej treści. Pole `person` wskazuje, w czyjej kwerendzie znaleziono materiał. Podpis, współautorów, gatunek lub rolę opisują pola z indeksu danego wydawcy, np. `byline`, `coauthors`, `kind`, `role`, `attribution` i `author_role`. W zbiorowych rubrykach Dymka „pełny tekst” może oznaczać cały osobno podpisany wkład.

| Wartość `status` | Co jest dostępne |
|---|---|
| `public_text` | Pełny tekst publicznej wersji, wywiadu lub podpisanego wkładu. |
| `partial` | Publiczny wstęp, fragment, opis wydawcy lub zapis ze wskazanym pominięciem. |
| `metadata` | Opis bibliograficzny albo karta materiału. |
| `error` | Znany adres, spod którego nie udało się pozyskać tekstu. |
| `excluded` | Sprawdzona pozycja poza zakresem. Przyczyną może być nagranie, cudze autorstwo, tłumaczenie cudzego tekstu lub zapowiedź. |

Przykład wypisuje pełne teksty Wojczala z datą, tytułem i lokalną ścieżką. Polecenie działa z katalogu `korpus/`.

```sh
jq -r 'select(.person == "Krzysztof Wojczal" and .status == "public_text") | [.date, .title, .file] | @tsv' indeks.jsonl
```

## Zastosowanie do oceny prognoz

1. **Ustal mówcę.** W wywiadzie przeczytaj pytanie i odpowiedź łącznie. Współautorstwo artykułu lub nazwisko w nagłówku nie rozstrzyga, kto wypowiedział konkretne zdanie.
2. **Sprawdź wersję i datę.** `date` oznacza datę publikacji ustaloną dla danego wydania. Dla 29 pełnych tekstów nie ustalono daty dziennej. Przy historycznej prognozie sprawdź ewentualne aktualizacje i najstarszą udokumentowaną wersję sprzed rozstrzygnięcia. Przy odzyskanym wydaniu indeks może zawierać adres migawki. Sam dostęp do dzisiejszego tekstu nie potwierdza jego dawnego brzmienia.
3. **Połącz przedruki.** W [wykazie podobnych tekstów](podobne-teksty.jsonl) wskazano 27 par o identycznej treści po normalizacji pisowni i 44 dalszych par ze znacznym wspólnym fragmentem. Druga kategoria to wskazówka do ręcznego porównania. Zastosowano próbkę siedmiowyrazowych sekwencji, co najmniej 15 wspólnych znaczników i próg 73% pokrycia krótszej próbki. W indeksach autorskich są również powiązania rozpoznane po podpisie wydawcy, odsyłaczu do pierwodruku, tłumaczeniu lub osobnym porównaniu. Różne brzmienie i język mogą ukryć powtórzenie tej samej prognozy.
4. **Do obliczeń gęstości używaj pełnych tekstów.** Publiczny fragment może wystarczyć do udokumentowania konkretnej, jednoznacznej wypowiedzi. Nie obejmuje jednak całego materiału, więc nie daje wiarygodnej podstawy do obliczenia liczby prognoz na tysiąc słów artykułu.

Każdy lokalny tekst ma w indeksie sumę SHA-256. Kontrola objęła poprawność ścieżek, odczyt UTF-8, przypisanie plików do rekordów oraz unikalność pary osoba–adres. Do aplikacji demonstracyjnej nie wprowadzano ocen na podstawie tego zbioru.

## Pokrycie i luki

Raporty wydawców podają granice kwerendy, liczbę sprawdzonych stron, sposoby ustalenia autorstwa i przypadki częściowego dostępu. Archiwa z paginacją można rozliczyć względem liczby odnalezionych kart. Dla całego dorobku autora obejmującego gazety, portale i materiały zdjęte z sieci nie ma wspólnego katalogu o potwierdzonej kompletności.

- [Krzysztof Wojczal](wojczal/coverage.md)
- [Jacek Bartosiak](bartosiak/coverage.md)
- [Jakub Dymek w czterech głównych archiwach](dymek/coverage.md)
- [Jakub Dymek w pozostałych redakcjach](dymek-inne/coverage.md)
