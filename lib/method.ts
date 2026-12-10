export interface Rule {
  slug: string;
  group: string;
  title: string;
  intro: string;
  why: string;
  steps: string[];
  example: string;
  formula?: string;
  related: string[];
}
export const rules: Rule[] = [
  {
    slug: "wynik-osoby",
    group: "Czytanie wyników",
    title: "Wynik osoby i pokrycie",
    intro:
      "Ocena mówi, o ile średnio opinia danej osoby poprawiła lub pogorszyła wynik w porównaniu z informacją, którą decydent już miał.",
    why: "Łatwo dobrze wypaść, wybierając wyłącznie oczywiste pytania. Wspólna lista spraw i wspólny termin pozwalają porównać podobne zadania.",
    steps: [
      "Ustal pytania, ich znaczenie dla decyzji, daty i wagi przed zebraniem odpowiedzi.",
      "Dla każdej zamkniętej sprawy porównaj ostatnią deklarację dostępną w terminie decyzji z bazą dostępną w tej samej chwili. Oblicz średnią przewagę. W tabeli wkładów każda prognoza prowadzi do swojego źródła.",
      "Podaj liczbę rozstrzygniętych spraw, liczbę niezależnych rodzin i pokrycie, czyli na ile pytań osoba odpowiedziała. Przy brakach porównuj osoby na wspólnej części i pokaż jej wielkość.",
      "Na wykresie każdy punkt to średnia od początku obserwacji do wskazanego rozstrzygnięcia. Przy małym zbiorze oglądaj wyniki pojedynczych pytań. Przy dużym zbiorze badaj niepewność, losując całe rodziny pytań.",
    ],
    formula: "Wynik osoby = suma (waga × przewaga) / suma wag",
    example:
      "W serii 12 pytań o równych wagach jedna prognoza z przewagą +0,12 wnosi +0,01 do końcowej średniej. Pięć aktualizacji tej prognozy nadal zajmuje jedno miejsce.",
    related: ["przewaga", "czas", "rodziny"],
  },
  {
    slug: "brier",
    group: "Czytanie wyników",
    title: "Błąd Briera",
    intro:
      "Mierzy odległość między podaną szansą a tym, co się wydarzyło. Mniejsza liczba oznacza mniejszy błąd.",
    why: "Kwadrat sprawia, że pewna, chybiona deklaracja kosztuje więcej niż ostrożna. W długiej serii najlepszą strategią jest podawanie rzeczywiście ocenianej przez siebie szansy.",
    steps: [
      "Zapisz podany przez autora procent jako liczbę od 0 do 1. Na przykład 80% to 0,80.",
      "Po terminie odczytaj wynik. Dla „tak” przyjmij 1, dla „nie” przyjmij 0. Odejmij wynik od prognozy i pomnóż różnicę przez nią samą.",
      "Dla serii spraw pokaż średni błąd. Pojedyncze zdarzenie ocenione na 20% może się zdarzyć również dobrze skalibrowanemu analitykowi. Kalibrację badamy na serii podobnych deklaracji.",
    ],
    formula: "Brier = (podana szansa − wynik)²",
    example:
      "Przy 80% i wyniku „tak” błąd to (0,80 − 1)² = 0,04. Gdy wynik brzmi „nie”, ta sama deklaracja daje 0,64. Sama wypowiedź „raczej tak” pozostawia to pole puste.",
    related: ["pewnosc", "rozstrzygniecie", "przewaga"],
  },
  {
    slug: "przewaga",
    group: "Czytanie wyników",
    title: "Przewaga nad bazą",
    intro:
      "Pokazuje, ile błędu udało się uniknąć dzięki prognozie analityka. Zero oznacza remis z bazą.",
    why: "Przewidzenie łatwego zdarzenia może dać mały błąd również komuś, kto korzysta wyłącznie z powszechnie dostępnej informacji. Baza pozwala sprawdzić wartość dodaną.",
    steps: [
      "Weź to samo pytanie, ten sam wynik, tę samą datę decyzji i dwie liczby dostępne do tego dnia.",
      "Oblicz błąd Briera dla bazy i dla osoby. Od pierwszego odejmij drugi. Dodatnia liczba oznacza przewagę osoby, ujemna przewagę bazy.",
      "W archiwum publicystyki pokaż osobno liczbę rozstrzygnięć i jakość dowodu sprzed wyniku. Średnia przewaga wymaga odpowiedniej grupy porównawczej.",
    ],
    formula: "Δ = błąd bazy − błąd osoby",
    example:
      "Przy wyniku „tak”, bazie 50% i prognozie 80% błędy wynoszą 0,25 i 0,04. Przewaga to +0,21 na skali błędu. To nie jest odsetek trafień. Bez udokumentowanej bazy można pokazać sam błąd autora, jeśli podał procent.",
    related: ["baza", "brier", "wynik-osoby"],
  },
  {
    slug: "baza",
    group: "Czytanie wyników",
    title: "Skąd pochodzi baza porównania",
    intro:
      "Baza to oszacowanie szans dostępne w chwili podejmowania decyzji.",
    why: "Po wydarzeniu łatwo przypisać obserwatorom wiedzę, której jeszcze nie mieli. Źródło, czas i sposób wyboru bazy pozwalają czytelnikowi to sprawdzić.",
    steps: [
      "Dla nowego pytania wybierz wcześniej źródło: datowany panel niezależnych ocen, prognozę instytucji, rynek albo częstość w porównywalnych wcześniejszych przypadkach. Ustal regułę aktualizacji i zachowaj pierwotny zapis.",
      "Dla archiwum porównaj dokładne zdarzenie i termin kontraktu. Kurs na zwycięzcę wyborów odpowiada na inne pytanie niż kurs na rozpisanie wyborów. Sprawdź godzinę, płynność i wiek notowania. Przy kursach bukmacherskich uwzględnij marżę.",
      "Gdy badamy wartość w chwili publikacji, odczyt bazy musi ją poprzedzać. Przy ocenie dla urzędu stosujemy wspólny termin decyzji. Bez godziny publikacji można według z góry ustalonej reguły użyć poprzedniego dnia.",
      "Oznacz stan dowodu: udokumentowana liczba, udokumentowany kontekst bez procentu albo brak wiarygodnego odniesienia. W dwóch ostatnich przypadkach przewaga pozostaje pusta.",
    ],
    example:
      "Sondaż poparcia 40% dla partii nie oznacza 40% szans na stworzenie rządu. Na karcie można przytoczyć sondaż jako kontekst bez przeliczania go na szansę objęcia władzy.",
    related: ["przewaga", "czas", "pewnosc"],
  },
  {
    slug: "interpretacja",
    group: "Czytanie wypowiedzi",
    title: "Od zdania do prognozy",
    intro:
      "Najpierw ustalamy, co autor osobiście uznał za spodziewany wynik. Samo wymienienie scenariusza wystarcza jedynie do zapisania, że go rozważał.",
    why: "Można poprawnie nazwać ryzyko, przytoczyć cudzy plan albo coś doradzić, nie przewidując, że do tego dojdzie. Rozróżnienie chroni sens oryginalnej wypowiedzi.",
    steps: [
      "Ustal autora, datę, wersję i lokalizację. Przeczytaj pełną wypowiedź, sąsiednie akapity lub pytanie prowadzącego. W nagraniu sprawdź głos, zaprzeczenia, intonację, żart i poprawność napisów.",
      "Zapisz dwa zdania. Pierwsze opisuje omawiane zdarzenie. Drugie odtwarza najwęższe zobowiązanie autora. Oddziel jego głos od głosu rozmówcy, cytowanej instytucji i redakcyjnego nagłówka.",
      "Zakwalifikuj fragment jako prognozę, prognozę warunkową, scenariusz, rekomendację, plan lub wstrzymanie od oceny. Zapisz alternatywne odczytanie, jeśli zmieniłoby ocenę.",
      "Dla prognozy wypisz termin, siłę deklaracji i warunek. Sformułuj test jeszcze przed sprawdzeniem wyniku. Gdy kontekst nie wybiera między odczytaniami, oznacz wieloznaczność.",
    ],
    example:
      "„Jeśli zabraknie większości, premier prawdopodobnie rozpisze wybory” wyraża oczekiwanie co do reakcji premiera. Nie wynika z niego, że autor przewiduje utratę większości.",
    related: ["pewnosc", "czas", "rodziny", "kontrola"],
  },
  {
    slug: "pewnosc",
    group: "Czytanie wypowiedzi",
    title: "Pewność i niejednoznaczność",
    intro:
      "Pokazujemy słowa użyte przez autora i wskazujemy, czy pozwalają odczytać kierunek oraz konkretną liczbę.",
    why: "Dwie osoby mogą inaczej rozumieć „prawdopodobnie”. Dopisanie procentu po poznaniu wyniku mogłoby przesądzić o pozornej przewadze lub porażce autora.",
    steps: [
      "Zachowaj dokładne wyrażenie, w tym zaprzeczenie. „Raczej nie” wskazuje kierunek, a „nie można wykluczyć” zazwyczaj pozostawia otwarte obie możliwości.",
      "Do Briera użyj jawnej wartości autora lub punktowego słownika przyjętego przez niego przed wypowiedzią. Zapisz podstawę takiego przypisania.",
      "Jeśli panel odbiorców zrekonstruował zakres szans, zapisz oddzielnie jego odczyt i wrażliwość wyniku na zakres. Przy braku liczby od autora oceniaj możliwy do sprawdzenia kierunek.",
    ],
    example:
      "„Wydaje mi się prawdopodobne, że rząd upadnie” pozwala zapisać oczekiwanie upadku. Słuchacz może odczytać 60% lub 80%. Żadna z tych wartości nie jest liczbową deklaracją autora.",
    related: ["interpretacja", "brier"],
  },
  {
    slug: "czas",
    group: "Czytanie wypowiedzi",
    title: "Termin, warunki i zmiany zdania",
    intro:
      "Ustalamy, od kiedy i do kiedy coś miało się wydarzyć oraz co musiałoby zajść najpierw. Kolejne wersje zostają na osi czasu.",
    why: "Późna aktualizacja może być cenna dla następnej decyzji. Zachowanie wersji z dnia wcześniejszej decyzji pozwala też ocenić informację, którą urząd miał wtedy do dyspozycji.",
    steps: [
      "Zapisz brzmienie terminu, początek, koniec i źródło odczytu. Rok z pytania dziennikarza może obejmować odpowiedź. „Po wyborach” wyznacza początek, a „szybko” komunikuje pilność.",
      "Przypisz termin do warunku, skutku lub decyzji. Przy „jeśli A, to B” ustal sposób sprawdzenia A oraz okno na B. Potwierdzony brak aktywacji daje status warunku niespełnionego. Brak danych o A pozostawia rozstrzygnięcie otwarte.",
      "Przy zmianie szansy zachowaj obie wersje z datami. Zmiana terminu lub definicji zdarzenia tworzy powiązaną nową kartę. Do oceny decyzji wybierz ostatnią wersję dostępną na czas.",
      "Gdy rozliczasz cały okres, obliczaj błąd każdej wersji przez dni, w których obowiązywała, i uśredniaj błędy z wagami odpowiadającymi liczbie dni. Stosuj te same chwile i dni do bazy.",
    ],
    example:
      "Przez dwa dni autor dawał 40%, a przez kolejne dwa 80%. Przy wyniku „tak” średni błąd czasu to (0,36 + 0,04)/2 = 0,20. Dla posiedzenia w drugim dniu obowiązywało jeszcze 40%.",
    related: ["rozstrzygniecie", "rodziny", "wynik-osoby"],
  },
  {
    slug: "rozstrzygniecie",
    group: "Czytanie wypowiedzi",
    title: "Jak sprawdzamy wynik zdarzenia",
    intro:
      "Werdykt opiera się na ustalonym teście i datowanym dowodzie. Osobno dokumentujemy słowa autora i późniejszy przebieg wydarzeń.",
    why: "Podpisanie umowy, jej ratyfikacja i wejście w życie to trzy różne zdarzenia. Wybranie jednego z nich dopiero po fakcie mogłoby zmienić ocenę.",
    steps: [
      "Przed poznaniem wyniku określ, co liczy się jako „tak” i „nie”, termin, strefę czasową, źródło rozstrzygnięcia i sposób postępowania, gdy dane będą niedostępne.",
      "Sprawdź aktywację warunku, a potem skutek. Zachowaj dokument i jego datę. Brak potwierdzenia wystarcza do „nie” tylko przy regule i źródle, które rzeczywiście pozwalają stwierdzić brak zdarzenia.",
      "„Sprawdzona predykcja” oznacza, że udokumentowany wynik odpowiada przewidywaniu autora. „Chybiona predykcja” oznacza wynik przeciwny. Oba werdykty wymagają cytatu sprzed wyniku, rozpoznawalnego okresu i jednoznacznego testu całej prognozy.",
      "„Kierunek zgodny” lub „Kierunek niezgodny” przyznajemy, gdy po wypowiedzi nastąpiła udokumentowana zmiana w spodziewaną lub przeciwną stronę, a pełna weryfikacja pozostaje niepewna. Przy etykiecie podajemy datę, źródło, zaobserwowaną zmianę i granicę wniosku. Sam upływ czasu lub brak wiadomości nie wystarcza do ustalenia kierunku. W bilansie trafień i pomyłek uwzględniamy wyłącznie końcowe werdykty. Po pełnej weryfikacji zastępuje ją werdykt końcowy.",
      "Przed końcem okresu oznacz prognozę jako otwartą. Przy brakujących danych lub spornym kryterium wstrzymaj werdykt. W rekonstrukcji archiwalnej ujawnij, kiedy opracowano test.",
    ],
    example:
      "Komunikat o rozpoczęciu rozmów nie rozstrzyga prognozy o podpisaniu umowy. Dowodem może być datowany rejestr podpisanych umów obu stron.",
    related: ["interpretacja", "czas", "kontrola"],
  },
  {
    slug: "rodziny",
    group: "Czytanie wypowiedzi",
    title: "Jedna teza, kilka skutków i powtórzenia",
    intro:
      "Pod jedną rodziną zbieramy powiązane przewidywania. Kolejne wzmianki o tym samym zdarzeniu nie mnożą liczby sukcesów.",
    why: "Gdy jeden recenzent zapisze trzy zdania na jednej karcie, a drugi na trzech, może zmienić się gęstość i waga głosu autora.",
    steps: [
      "Dopasuj autora, zdarzenie, skutek, okres i zakres warunku. Zapisz wspólną rodzinę i wszystkie lokalizacje.",
      "Podziel fragment, jeśli autor podejmuje dwa zobowiązania i umiesz wskazać stan świata, w którym jedno się spełni, a drugie nie. Alternatywę „A lub B” zachowaj łącznie, gdy autor nie wybiera żadnej gałęzi.",
      "Przedruk zapisz jako wzmiankę. Przy łącznym wyniku rozdziel ustaloną wagę rodziny między jej karty.",
    ],
    example:
      "„Będą wcześniejsze wybory, a po nich powstanie rząd prawicy” pozwala na dwa testy. Wybory mogą się odbyć, a rząd może utworzyć inne ugrupowanie.",
    related: ["interpretacja", "gestosc", "kontrola"],
  },
  {
    slug: "konkretnosc",
    group: "Jakość komunikacji",
    title: "Konkretność prognozy",
    intro:
      "Pytamy, ile elementów potrzebnych do późniejszego sprawdzenia można odnaleźć w słowach autora lub ich jednoznacznym kontekście.",
    why: "Prognoza może być precyzyjna i chybiona albo prawdziwa i bardzo ogólna. Osobna ocena konkretności pozwala dostrzec tę różnicę.",
    steps: [
      "Przyznaj po jednym punkcie za wskazanie aktora i obiektu, obserwowalnego wyniku z rozpoznawalną granicą, zamkniętego terminu oraz kierunku, zakresu lub siły deklaracji.",
      "Przy tezie warunkowej sprawdź piąte kryterium: czy wiadomo, kiedy warunek się spełnia? Przy bezwarunkowej pomiń to kryterium w mianowniku.",
      "Przy każdym punkcie wskaż fragment i powód. Przy dostępnym materiale brak elementu daje zero. Brak potrzebnego kontekstu wstrzymuje ocenę rubryki.",
    ],
    formula: "K = 100 × spełnione kryteria / kryteria mające zastosowanie",
    example:
      "Dla prognozy bezwarunkowej z aktorem, zdarzeniem i kierunkiem, lecz bez terminu, wynik to 3/4, czyli 75 na 100.",
    related: ["czas", "interpretacja", "uzasadnienie"],
  },
  {
    slug: "uzasadnienie",
    group: "Jakość komunikacji",
    title: "Jakość uzasadnienia",
    intro:
      "Sprawdzamy, czy odbiorca mógł zrozumieć i samodzielnie sprawdzić tok rozumowania w dniu prognozy.",
    why: "Słuszny wynik może wynikać z innej przyczyny niż opisana przez autora. Ocena wyjaśnienia wymaga śladu w materiale dostępnym przed wynikiem.",
    steps: [
      "Sprawdź cztery elementy: weryfikowalną przesłankę, wyjaśnienie związku ze skutkiem, istotną alternatywę lub klasę porównawczą oraz obserwację, która skłoniłaby do rewizji.",
      "Za każdy udokumentowany element przyznaj 25 punktów. Wskaż konkretne zdanie autora. Przy niedostępnym pełnym kontekście wstrzymaj ocenę. Dokonana korekta i zapowiedziany warunek przyszłej rewizji mają odrębne znaczenia.",
      "Po wydarzeniu sprawdź każde ogniwo oddzielnie. Sama kolejność dwóch zdarzeń nie dowodzi przyczynowości.",
    ],
    formula: "U = 25 × liczba spełnionych kryteriów (od 0 do 4)",
    example:
      "Jeżeli autor podaje sprawdzalne dane i wyjaśnia, jak wpłyną na głosowanie, otrzymuje 50/100. Do dalszych punktów potrzeba alternatywy lub klasy odniesienia oraz konkretnego sygnału do zmiany opinii.",
    related: ["konkretnosc", "kontrola"],
  },
  {
    slug: "gestosc",
    group: "Jakość komunikacji",
    title: "Gęstość prognoz",
    intro:
      "Mierzymy, jak często w pełnym materiale pojawia się nowa teza o przyszłości. Wynik podajemy na 10 000 słów autora.",
    why: "Dwie celne wypowiedzi w krótkim wywiadzie i dwie w całej książce to inna częstotliwość. Wybór wyłącznie ciekawych cytatów ukryłby tę różnicę.",
    steps: [
      "Ustal korpus przed lekturą. Policz słowa autora w całej próbie, z uwzględnieniem materiałów bez prognoz. Usuń reklamy, powtórki montażowe i wypowiedzi prowadzącego.",
      "Policz osobno wszystkie nowe tezy o przyszłości, te rozstrzygalne oraz te spośród rozstrzygalnych, które są istotne dla wcześniej zdefiniowanej decyzji. Pokaż także rodziny, powtórzenia i aktualizacje.",
      "W każdym liczniku podziel liczbę tez przez liczbę słów i pomnóż przez 10 000. Przy nagraniu można dodatkowo podać wynik na godzinę wypowiedzi autora.",
    ],
    formula: "D = 10 000 × liczba nowych tez / liczba słów autora",
    example:
      "W artykule Dymka o płacy minimalnej odnotowano trzy własne tezy na 840 słów, czyli 35,7 tezy na 10 000 słów. Żadna nie miała dostatecznie określonego testu rozstrzygnięcia.",
    related: ["rodziny", "rozstrzygniecie"],
  },
  {
    slug: "kontrola",
    group: "Jakość komunikacji",
    title: "Niezależna ocena i korekty",
    intro:
      "Zachowujemy pierwotne odczytania dwóch recenzentów oraz decyzję redakcji, dzięki czemu czytelnik może wskazać moment, w którym powstała różnica.",
    why: "Zgodność przy ocenie wskazanego cytatu nie mówi, czy dwie osoby same znalazłyby tę samą prognozę w pełnym materiale.",
    steps: [
      "Przed lekturą ustal korpus, zakres decyzji i zasady doboru. Dwaj recenzenci samodzielnie czytają te same pełne źródła. Każdy zapisuje też istotne odrzucenia.",
      "Utrwal listy i oceny. Dopasuj tylko równoważne zobowiązania; opisz osobno podziały jednej tezy na kilka. Raportuj liczbę wspólnych tez podzieloną przez liczbę wszystkich odrębnych tez oraz zgodność punktacji na parach.",
      "Po zamrożeniu interpretacji sprawdź wynik. Przy sporze zachowaj odmienne odczyty i powód decyzji redakcji. Analityk lub czytelnik może wskazać źródło korekty. Korekcie nadaj datę i zachowaj poprzednią wersję.",
    ],
    example:
      "W trzeciej próbie dwa modele AI wyłoniły 26 i 33 karty. Ściśle pasowały 24 pary, więc zgodność wykrycia wyniosła 24/(26 + 33 − 24) = 68,6%. To wynik procedury na dwóch artykułach.",
    related: ["rodziny", "interpretacja"],
  },
];
