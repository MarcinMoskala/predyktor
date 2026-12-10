# Analiza artykułów z 1 grudnia 2026 r.

Analiza dotyczy lokalnej wersji korpusu. Każdy z 2946 wpisów wydawniczych ma decyzję o kwalifikacji w rejestrze autora. Spośród 1595 dostępnych plików 983 zawierały pełny tekst, a 612 fragment. Po sprawdzeniu gatunku, powtórzeń, dostępności i autorstwa pozostało 676 artykułów. Trzech recenzentów AI analizowało osobne zbiory, po jednym na autora. Redakcja dodatkowo sprawdzała decyzje dotyczące autorstwa, wersji przed wynikiem, interpretacji i dokumentów potwierdzających zdarzenia.

| Autor | Wpisy wydawnicze | Pliki z treścią | Zakwalifikowane artykuły | Artykuły z kartą | Karty |
|---|---:|---:|---:|---:|---:|
| Krzysztof Wojczal | 338 | 233 | 208 | 40 | 49 |
| Jacek Bartosiak | 1457 | 326 | 139 | 32 | 44 |
| Jakub Dymek | 1151 | 1036 | 329 | 28 | 33 |

W rejestrach pole `sourceId` odpowiada identyfikatorowi w [indeksie korpusu](../indeks.jsonl). Rekord zachowuje powód decyzji oraz kandydatury lub miejsca wykryte w trakcie przesiewu, zależnie od autora. W części tekstów dalsze kandydatury czekają na indywidualne opracowanie. Brak karty nie przesądza o braku prognoz. Przesiew słownikowy może również pominąć tezę wyrażoną pośrednio.

## Kontrola decyzji

Dodatkowa lektura po dwóch pełnych tekstów na autora obejmowała m.in. satyrę podatkową, cudzą prognozę zwolnień i wypowiedź o europejskim funduszu. Adresy wszystkich sześciu tekstów i uwagi są na [stronie kwerendy](http://localhost:3000/metodologia/kwerenda). Dla akcesji Szwecji ustaliliśmy kierunek, ale wyłączyliśmy kartę z głównego bilansu z powodu rozbieżnych odczytań terminu. Dla Senatu USA i Sądu Najwyższego USA oddzieliliśmy instytucje i ich kryteria. Nominacja sędziego przez prezydenta danej partii nie dowodzi partyjnej kontroli wyroków. Dla szacunku 15% PKB w artykule Bartosiaka znaleźliśmy wcześniejsze źródło prognozy liczbowej.

[Rejestr Wojczala](wojczal.jsonl), [rejestr Bartosiaka](bartosiak.jsonl) i [rejestr Dymka](dymek.jsonl) zachowują decyzje recenzentów. Ostateczne [korekty redakcji](../../lib/analiza/korekty.json) mają pierwszeństwo przy budowie [kart używanych na stronie](../../lib/analiza/publikacja.json). Pole `verdict` przy rozstrzygnięciu odnosi się do zajścia zdarzenia, `direction` do kierunku deklaracji autora, a `scoreEligible` do wejścia do głównego bilansu. Wszystkie rozstrzygnięcia opracowano po wydarzeniach. Samo potwierdzenie wcześniejszego cytatu nie oznacza, że test ustalono z wyprzedzeniem.

Polecenie `python3 scripts/publikuj.py` wykonane z katalogu aplikacji sprawdza identyfikatory źródeł, kompletność rejestrów i zgodność każdego cytatu z pełnym tekstem, przelicza numer akapitu oraz zapisuje sumę kontrolną pliku źródłowego. [Pomiary gęstości](../../public/gestosc-artykulow.json) zawierają liczniki, mianowniki i wyłączenia dla czterech wybranych tekstów. [Historia zmian](../../lib/analiza/historia.json) zachowuje datowane wersje dwóch tez Wojczala.

W drugiej kwerendzie dodano 14 kart. Stan po kontroli obejmuje 126 kart ze 100 artykułów. Dla 29 ustalono kierunek, 7 z nich spełnia ścisłe kryteria. Jedna dodatkowa karta rozlicza liczbę ofiar wypadków w jednostkach prognozy. Zestawienie przyczyn jest dostępne na [dashboardzie](http://localhost:3000/#weryfikacja).
