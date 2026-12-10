# Matematyka Predyktora w skrócie

**Jak policzyć, czy warto było posłuchać prognozy?** Porównujemy jej błąd z błędem prostej prognozy dostępnej w tej samej chwili. Dla instytucji najważniejsza jest chwila, w której musiała zdecydować. Poniższy przykład jest fikcyjny.

## 1. Błąd jednej prognozy

Dla pytania tak/nie zapisujemy szansę podaną przez autora jako **p** (od 0 do 1), a rzeczywisty wynik jako **y** (1 = tak, 0 = nie). Binarny błąd Briera wynosi **BS = (p − y)²**. Im niższy, tym lepiej. Przy prognozie 80% i zdarzeniu, które zaszło, błąd wynosi 0,04. Gdy zdarzenie nie zaszło, błąd wynosi 0,64. Jedno rzadkie zdarzenie może się ziścić nawet przy dobrze ocenionych szansach.

Dlaczego kwadrat? Jeśli sam oceniasz rzeczywistą szansę na **q**, oczekiwany błąd Twojej deklaracji wynosi **q(1−p)² + (1−q)p² = q(1−q) + (p−q)²**. Pierwszy składnik jest niezależny od deklaracji, drugi jest najmniejszy przy p = q. Zaokrąglanie w górę dla efektu szkodzi średnio samemu prognostykowi. Stosujemy skalę 0–1. GJ Open sumuje straty obu odpowiedzi, więc przy pytaniu binarnym pokazuje dwa razy większą liczbę. [Gneiting i Raftery](https://doi.org/10.1198/016214506000001437) · [Zasady GJ Open](https://www.gjopen.com/faq)

## 2. Przewaga nad bazą i aktualizacje

Niech **r** będzie szansą według wcześniej wybranej bazy, np. datowanego modelu. **Δ = (r − y)² − (p − y)².** Dodatnia wartość oznacza, że prognoza zmniejszyła błąd. Dla hipotetycznej ratyfikacji przyjmijmy, że ostatecznie nastąpiła (y = 1), a baza przez cztery dni wynosiła 50%.

| Kiedy informacja była dostępna | Prognoza p | Brier osoby | Brier bazy | Przewaga Δ |
|---|---:|---:|---:|---:|
| Dni 1–2, w tym posiedzenie komisji | 40% | 0,36 | 0,25 | −0,11 |
| Dni 3–4, po aktualizacji | 80% | 0,04 | 0,25 | +0,21 |

**Dla komisji wynik wyniósł −0,11.** W całym czterodniowym oknie średni błąd osoby wyniósł **(2 × 0,36 + 2 × 0,04) / 4 = 0,20**, więc przewaga czasowa to **+0,05**. Jeśli baza też się zmienia, korzystamy z jej wartości w każdym ocenianym dniu. Przy zmiennych długościach okresów liczymy **Σ(dni × Δ) / Σ dni**. Wersje po rozstrzygnięciu odpadają. Pokrycie informuje, w jakiej części wspólnego okna istniała prognoza.

## 3. Wynik osoby i niepewność

Na wspólnych pytaniach wynik osoby to **Σ(waga × Δ) / Σ wag**. Rodzinie pytań o to samo zdarzenie można z góry przyznać łączną wagę 1. Wtedy pięć wersji jednej opinii nie staje się pięcioma niezależnymi trafieniami. Przy trzech niezależnych, równoważnych pytaniach karta z Δ = +0,06 wnosi +0,02 do końcowej średniej.

Procent redukcji błędu to **BSS = 1 − średni BS osoby / średni BS bazy** na tych samych pytaniach i wagach. W przykładzie czasowym BSS = 1 − 0,20/0,25 = **20%**. Δ = 0,05 to różnica błędów, a 20% to jej wielkość względem bazy. Gdy błąd bazy wynosi zero, iloraz nie istnieje. Do porównań podajemy liczbę rodzin i pokrycie. Przy wystarczającej próbie przedział różnicy między osobami wyznaczamy, wielokrotnie losując ze zwracaniem całe rodziny razem z wynikami obu osób. Dla kilku wybranych przypadków pokazujemy poszczególne karty.

**Kalibracja** odpowiada na inne pytanie. Grupujemy podobne deklaracje i porównujemy średnie p z częstością zdarzenia. Gdy w 50 prognozach o szansie 70% zdarzenie zaszło 30 razy, częstość wynosi 30/50 = 60%, a różnica wynosi 10 punktów procentowych. Warto pokazać liczebność każdej grupy. Osoba może być dobrze skalibrowana, podając zawsze częstość historyczną. Przewaga nad tą bazą sprawdza dodatkowo, czy umiała wskazać przypadki o wyższych i niższych szansach.

## 4. Co liczymy, gdy autor nie podał procentu

| Miara | Rachunek | Przykład |
|---|---|---|
| Gęstość | 10 000 × liczba tez / liczba słów autora w pełnej próbie | 3 rozstrzygalne tezy na 5000 słów = **6 na 10 000 słów**. Osobne liczniki dla wszystkich tez o przyszłości, rozstrzygalnych i istotnych wśród rozstrzygalnych. |
| Konkretność K | 100 × spełnione kryteria / mające zastosowanie | Aktor i obiekt, mierzalny wynik, termin, kierunek lub siła oraz ewentualny warunek. 3 z 4 = **75/100**. |
| Uzasadnienie U | 25 × liczba spełnionych kryteriów z czterech | Weryfikowalna przesłanka, mechanizm, alternatywa lub klasa odniesienia, sygnał do rewizji. 2 z 4 = **50/100**. Późniejsze dowody o mechanizmie zapisujemy oddzielnie. |

K i U są umownymi rubrykami redakcji. Brak kontekstu lub prognozy oznaczamy jako brak oceny. W drugiej próbie tylko jedno z 12 zdań pozwalało sprawdzić kierunek, a w żadnym nie podano liczbowego p. Dlatego pole Briera autora pozostaje puste nawet dla rozstrzygniętej karty. Jeśli grupa odbiorców odczytała z wypowiedzi 60–80%, po wyniku „tak” odpowiada temu przedział błędu **0,04–0,16**. Rozpiętość pokazuje, jak bardzo wynik zależy od interpretacji odbiorców.

**Decyzja ma jeszcze własny próg.** Gdy zabezpieczenie kosztuje 2 mln zł i w razie zdarzenia pozwala uniknąć całej straty 10 mln zł, opłaca się je kupić przy p > 2/10 = **20%**. Przy dokładnie 20% obie opcje mają ten sam oczekiwany koszt. Dlatego nawet prognoza zdarzenia mało prawdopodobnego może zmienić decyzję.
