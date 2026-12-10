Predyktor: metryka jakości predykcji i schemat ich opisu
29 lis 2026 · @Marcin Moskała
Wnioski i rekomendacje w skrócie
Najlepszą miarą trafności dla Predyktora jest przewaga nad prognozą odniesienia, liczona wynikiem Briera (Brier score, kwadratowa reguła oceny prawdopodobieństw). Sam odsetek trafień nagradza oczywistości: w trackerze CXO benchmark „zawsze byczo” miał 62% trafień, a oceniani guru 41% (CXO Advisory). Wynik główny to zatem różnica między Brierem prognozy odniesienia z dnia wypowiedzi a Brierem analityka.
Analitycy prawie nigdy nie podają liczb ani terminów, więc prawdopodobieństwo trzeba wywnioskować z tekstu. Najbliższym precedensem jest metoda Lehnera i in. (2012): kilku czytelników odczytuje prawdopodobieństwo z tekstu, badacze ustalają okno czasowe, a wynik kodują osobni, ślepi sędziowie (Lehner i in. 2012). Zgodność czytelników wyniosła tam ICC 0,70, więc metoda jest wykonalna, ale zaszumiona.
Rekomenduję siedem koszyków prawdopodobieństwa (5, 15, 30, 50, 70, 85, 95%), nigdy 0 ani 100. Zaokrąglenie prognoz do siedmiu kategorii ICD 203 pogarsza wynik Briera średnio o około 0,7%, a do dwóch lub trzech kategorii o 31% i 12% (Friedman i in. 2018). Polski słownik zwrotów asekuracyjnych trzeba zwalidować ankietą, bo nie znaleziono żadnych polskich danych empirycznych.
Wymiar
Rekomendowana miara
Podstawa
Trafność
Wskaźnik umiejętności Briera względem odniesienia z dnia wypowiedzi, z przedziałem i liczbą predykcji
Reguły właściwe, benchmarki Tetlocka, CXO; konstrukcja odniesienia to decyzja projektowa
Gęstość
Liczba wypowiedzi o przyszłości, predykcji punktowalnych i istotnych na 10 000 słów i na godzinę
Decyzja projektowa; nie znaleziono standardu
Konkretność
Rubryka (zdarzenie, termin, pewność, warunki) plus zmierzona zgodność czytelników
Test jasnowidza, FinBERT-FLS, Lehner; połączenie to decyzja projektowa
Uzasadnienie
Osobny wymiar opisowy: rubryka ex ante i sprawdzenie twierdzeń pośrednich ex post
Chang i in. 2017, Karvetski i in., Marcoci i in.; rubryka to decyzja projektowa
Cztery wymiary pokazujemy jako profil, sortowany po trafności, bez jednej liczby zbiorczej. Ranking publikujemy dopiero od około 20–30 niezależnych, rozstrzygniętych predykcji, ze ściąganiem wyniku do zera przy małej próbie. Zmiany zdania łączymy w wątki punktowane jak w GJ Open: średnią z dziennych wyników od pierwszej wypowiedzi.
Cztery zastrzeżenia do tych rekomendacji. Lehner uśredniał odczyty i sam wyznaczał okno, więc mediana i okno wnioskowane przez czytelników to rozszerzenia jego metody. GJ Open liczy Briera w skali 0–2, więc porównania wymagają przeliczenia. Automatyczne rozstrzyganie ma zmierzoną dokładność około 95%, co nie zwalnia z przeglądu człowieka. Domyślne 85% dla zdania „będzie X” nie ma oparcia w żadnym znalezionym badaniu.
Trzy największe ryzyka to wiedza modeli językowych o późniejszych wydarzeniach, subiektywność prognozy odniesienia i ocenianie żyjących osób bez analizy prawnej. Najczystszym trybem pracy jest interpretowanie nowych wypowiedzi w dniu publikacji, zanim znany jest wynik (wniosek własny). Wyniki archiwalne i bieżące warto raportować osobno.
Proponowana kolejność prac (rekomendacja własna):
1.  Pilotaż na około 50 wypowiedziach: trzy modele i dwie osoby jako niezależni czytelnicy, z pomiarem zgodności (ICC) dla prawdopodobieństwa i okna.
2.  Krótka ankieta kalibrująca polski słownik zwrotów, w tym zdanie bez asekuracji.
3.  Spisanie procedury wyznaczania prognozy odniesienia i sprawdzenie jej na pilotażu.
4.  Opinia prawna przed publikacją pierwszych ocen.
Jak mierzy się jakość prognoz
Standardem są właściwe reguły oceny (proper scoring rules), a o uczciwości porównania decyduje prognoza odniesienia. Reguła jest właściwa, gdy prognosta maksymalizuje oczekiwany wynik, podając swoje prawdziwe przekonanie (Gneiting i Raftery 2007). Trzy klasyczne reguły ściśle właściwe to kwadratowa (Brier), logarytmiczna i sferyczna.
Wynik Briera ma dwie skale i zawsze trzeba podać, której się używa. Postać binarna 0–1 to kwadrat różnicy między prawdopodobieństwem a wynikiem. GJ Open sumuje kwadraty po wszystkich opcjach, więc skala sięga 2, a prognoza 70% na zdarzenie, które zaszło, daje 0,18 (GJ Open FAQ).
BS_{0\text{-}1} = (p - x)^2, \qquad BS_{0\text{-}2} = \sum_{j=1}^{M} (p_j - x_j)^2, \qquad x_j \in \{0, 1\}
Stałe 50% daje 0,25 w skali 0–1 i 0,5 w skali 0–2 (arXiv 1910.03779). Wynik logarytmiczny to logarytm prawdopodobieństwa przypisanego zdarzeniu, które zaszło. Jest nieograniczony, dlatego Metaculus obcina prognozy do 0,1–99,9%, a najgorszy wynik binarny to −897 punktów (Metaculus Scores FAQ).
Metaculus wybrał logarytm, bo mocniej różnicuje prognozy poniżej 10% i powyżej 90% (Metaculus, kompromisy). Dla prawdopodobieństw wywnioskowanych z tekstu to wada: jeden błędny odczyt skrajnej pewności zdominowałby wynik (wniosek własny). Obie reguły są ściśle właściwe, więc wybór jest decyzją projektową, nie rozstrzygnięciem teorii.
Rozkład Murphy'ego dzieli wynik Briera na niepewność otoczenia, dyskryminację i kalibrację. Kalibracja mówi, czy zdarzenia z etykietą 80% zachodzą w około 80% przypadków. Dyskryminacja mówi, czy wyższe liczby trafiają do zdarzeń, które faktycznie zachodzą (Tetlock i Mellers 2011).
B = VI - DI + CI, \quad VI = \bar{o}(1-\bar{o}), \quad DI = \frac{1}{N}\sum_k N_k(\bar{o}_k - \bar{o})^2, \quad CI = \frac{1}{N}\sum_k N_k(f_k - \bar{o}_k)^2
Mandel i Barnes policzyli to dla 1 514 prognoz kanadyjskich analityków wywiadu: B = 0,074, VI = 0,240, DI = 0,182, CI = 0,016. Pole pod krzywą ROC wyniosło 0,940, a analitycy byli systematycznie zbyt ostrożni, z indeksem −0,076 (Mandel i Barnes 2014). W danych Good Judgment Project (GJP) większość prognostów była dobrze skalibrowana, a najlepszych wyróżniała dyskryminacja (Atanasov i Himmelstein 2023).
Surowy wynik zależy od trudności pytań, więc literatura porównuje go z prognozą odniesienia. Wskaźnik umiejętności Briera (Brier skill score, BSS) wynosi 0 dla prognozy równej odniesieniu i 1 dla doskonałej. Nie jest ściśle właściwy, tylko asymptotycznie, i wymaga dużych prób przy rzadkich zdarzeniach (Wikipedia, Brier score).
BSS = 1 - \frac{BS}{BS_{ref}}
Tetlock w „Expert Political Judgment” (EPJ) zastosował zmodyfikowany wskaźnik Winklera, który dzieli przewagę nad stopą bazową b przez największą możliwą przewagę w danym kierunku. Zero oznacza, że prognosta nie mówi nic ponad stopę bazową (EPJ, dodatek techniczny). Postać wzoru poniżej jest rekonstrukcją z częściowo nieczytelnego skanu książki.
S^*(p) = \frac{S(b) - S(p)}{T(b)}, \qquad T(b) = (1-b)^2 \ \text{dla}\ p \ge b, \qquad T(b) = b^2 \ \text{dla}\ p < b
GJ Open liczy Briera dla każdego dnia z aktywną prognozą i uśrednia dni. Prognoza obowiązuje do zastąpienia nową, a dni przed pierwszą prognozą nie są punktowane. Względny wynik Briera to różnica między średnią własną a średnią dzienną medianą tłumu, pomnożona przez udział dni z aktywną prognozą (GJ Open FAQ).
Metaculus używa dwóch wyników logarytmicznych, uśrednianych w czasie życia pytania. Baseline daje 0 za prognozę losową i +100 za doskonałą, a Peer porównuje z pozostałymi prognostami i sumuje się do zera (kod Metaculus). Przed pierwszą prognozą wynik to 0, „pokrycie” mierzy udział czasu z prognozą, a ranking dopełnia się wirtualnymi pytaniami z wynikiem 0 do łącznie 40 (Metaculus, kompromisy).
Baseline = 100\,(\log_2 p + 1), \qquad Peer = 100\,\frac{n}{n-1}\,\ln\frac{p}{gm}
We wzorze Peer n to liczba prognostów, a gm to średnia geometryczna ich prognoz. Modele teorii odpowiedzi na pozycje testowe (IRT) szacują jednocześnie umiejętność prognosty i trudność pytania. W danych GJP dały rzetelność 0,89 wobec 0,74 dla standaryzowanego Briera (Atanasov i Himmelstein 2023).
IRT wymaga jednak wielu prognostów na tych samych pytaniach. Gęsty podzbiór w pracy Bo i in. obejmował osoby z co najmniej 127 zdarzeniami (Bo i in. 2017). Dla Predyktora to metoda na później, gdy wielu analityków lub użytkowników odpowie na wspólny zestaw pytań (wniosek własny).
Do wiarygodnej oceny potrzeba dziesiątek niezależnych, rozstrzygniętych prognoz. Średni Brier zbliża się do wartości oczekiwanej przy 20–30 zdarzeniach (arXiv 1910.03779). Metaculus uznał, że poniżej 5 pytań ranking jest zdominowany przez szczęście, a do dobrego rankingu wystarcza około 40; Atanasov i Himmelstein zalecają 100 lub więcej (Atanasov i Himmelstein 2023).
Wcześniejsze prognozy są trudniejsze. W GJP Brier z ostatniego tygodnia przed rozstrzygnięciem wynosił około 0,14, a z ostatniego dnia około 0,10 (Moore i in. 2017). Model Merkle'a i in. zawiera wprost liczbę dni do rozstrzygnięcia, a trafność ekspertów w EPJ spadała ku losowej przy horyzoncie około pięciu lat (Open Philanthropy).
Podejście
Reguła
Gdzie stosowane
Zalety
Wady dla Predyktora
Odsetek trafień
trafił / nie trafił
Hamilton, CXO, Arb
Zrozumiały
Ignoruje pewność i trudność
Surowy Brier
(p − x)²
GJP, EPJ, Mandel i Barnes
Ograniczony, właściwy
Nagradza łatwe pytania
Wynik logarytmiczny
ln p
Metaculus
Czuły na ogony
Nieograniczona kara przy błędnym odczycie
Brier względem tłumu
dzienny Brier − mediana
GJ Open
Koryguje trudność i czas
Wymaga tłumu na tym samym pytaniu
Peer i Baseline
różnice logarytmów
Metaculus
Sumuje się do zera, właściwy
Jak wyżej; wymaga wielu prognostów
BSS względem odniesienia
1 − BS/BS_ref
Meteorologia, benchmarki EPJ
Premiuje śmiałe trafienia
Odniesienie bywa sporne
S* Winklera i Tetlocka
wzór powyżej
EPJ
Porównywalność między środowiskami
Trudniejszy do wyjaśnienia, sporne stopy bazowe
IRT
model ukrytej umiejętności
Merkle i in., Bo i in.
Najwyższa rzetelność
Wymaga gęstego pokrycia pytań
Projekty i badania rozliczające ekspertów z wypowiedzi
Żaden znaleziony projekt nie łączy jednocześnie prawdopodobieństw, punktu odniesienia i ślepego rozstrzygania dla nazwanych komentatorów. Najbliżej są EPJ Tetlocka jako wzorzec punktacji i Lehner i in. jako wzorzec interpretacji nieprecyzyjnych tekstów. Projekty medialne upadały lub pozostały nieformalne.
EPJ objęło 284 ekspertów i 82 361 ocen prawdopodobieństwa, czyli około 27 450 pytań. Pytania miały trzy wykluczające się przyszłości i musiały przejść test jasnowidza (clairvoyance test): wynik da się ustalić bez dodatkowej interpretacji. Eksperci ledwo pokonali losowego „szympansa” i algorytmy stóp bazowych, a przegrali z ekstrapolacją trendu i modelami autoregresyjnymi (EPJ).
Tetlock sprawdził pięć korekt i żadna rozsądna nie zmieniła rankingu „lisów” i „jeży”. Korekta trudności (wzór S*) odtworzyła przewagę lisów przy stopach bazowych przesuwanych o 50% w dół i w górę. Korekta wartości, czyli różne wagi fałszywych alarmów i przeoczeń, zrównywała grupy dopiero przy stosunku wag co najmniej 7:1 i tylko w jednym zadaniu.
Korekta kontrowersji objęła około 15% sprawdzeń rzeczywistości, w których wynik był sporny. Tetlock liczył dolną i górną granicę trafności i ranking się nie zmienił. Korekta zbiorów rozmytych dawała częściowy kredyt za obrony typu „prawie miałem rację” i „pomyliłem tylko termin”.
Jeże sięgały po te obrony około dwa razy częściej niż lisy, a parytet wymagał wag wiarygodności powyżej 0,6. Tetlock uznał takie korekty za niewiarygodnie duże. Piąta korekta, ważenie prawdopodobieństw, zrównywała grupy dopiero przy skrajnym parametrze 0,2 (EPJ).
Tetlock opisał siedem obron systemu przekonań, między innymi wstrząs zewnętrzny, „o włos” i „zły termin”. Przegrani popierali je mocniej niż wygrani w 39 z 60 porównań. Test aktualizacji bayesowskiej wymagał pytań zadanych z góry i pokazał, że po przegranej eksperci zmieniali zdanie słabiej, niż nakazywał wzór Bayesa.
Projekt
Próba
Interpretacja wypowiedzi
Punktacja
Lekcja dla Predyktora
EPJ, Tetlock 2005
284 ekspertów, 82 361 ocen
Brak; eksperci sami podawali liczby, anonimowo
Brier, kalibracja, dyskryminacja, pięć korekt
Benchmarki i granice dla sporów; reguły ustalone z góry
Lehner i in. 2012
14 dokumentów (Stratfor, Jane's, 2 NIE), 237 zdarzeń
3–6 czytelników wnioskuje prawdopodobieństwo z tekstu; badacze ustalają okno
Kalibracja; ślepi sędziowie wyniku, zgodność 79%
Wzorzec ról; ICC 0,70 jako punkt odniesienia
Hamilton College 2011
26 komentatorów, 472 predykcje
Słownik słów na skali 1–5, koderzy
+1, 0, −1 i test wobec rzutu monetą
Słownik zwrotów; brak kontroli trudności
CXO Guru Grades
68 guru, 6 582 prognozy (2005–2012)
Odrzucanie zbyt mglistych; horyzont z rytmu publikacji
Trafił / nie trafił wobec S&P 500; 46,9% trafień
Benchmark; od 2022 r. stanowisko guru ocenia model Claude
PunditTracker
Serwis opisany w grudniu 2012 r.
Nieujawniona
Zastrzeżona, ważona „śmiałością”; ocena od 25 predykcji
Próg próby; niejawna metoda podważa zaufanie
Arb, „Wielka Trójka”
Asimov, Clarke, Heinlein
Niedatowane dostają średni horyzont autora
Trafne / nietrafne / niejednoznaczne; trudność 1–5
Skala trudności; niejednoznaczne poza odsetkiem trafień
Kurzweil, LessWrong 2013
172 predykcje
Wolontariusze, skala pięciostopniowa; ok. 10% nierozstrzygalnych
Odsetek prawdziwych; spory między oceniającymi życzliwymi i surowymi
Samoocena autora to inny typ danych
Mandel i Barnes 2014
15 analityków, 1 514 prognoz
Liczby z wewnętrznych szkiców; „could/might” jako 0,5 tylko w analizie wrażliwości
Brier 0,074, AUC 0,940
Ważność kodowana, ale bez ważenia
Grant Open Philanthropy 2016
500 000 USD dla Tetlocka
„Alpha Pundit Challenge”: zamiana mglistych wypowiedzi na liczby
Nie znaleziono wyników
Pomysł uznany za wart finansowania, lecz bez znanych rezultatów
Finfluencerzy, arXiv 2507.08104
Kanały YouTube, transkrypty Whisper
Modele językowe wyławiają rekomendacje
F1 ok. 86% dla tickera, ok. 28% dla działania z poziomem przekonania
Ekstrakcja wymaga kontroli człowieka
Wnioskowanie prawdopodobieństw z cudzego tekstu dodaje błąd. W porównaniu rynku prognostycznego wywiadu USA (ICPM) z raportami analitycznymi prognozy imputowane miały średni Brier 0,252 wobec 0,188 dla rynku. Mandel zwrócił uwagę, że własne prognozy osób imputujących były mniej więcej tak trafne jak rynek, więc porównanie niczego nie rozstrzyga (Mandel 2019).
Powtarzają się te same tryby porażki. Pierwszy to mglistość i sporne odczytania: oceniający Kurzweila dzielili się na życzliwych i surowych. Drugi to prognozy warunkowe, które Hamilton pomijał przy niespełnionym warunku, a Gardner i Tetlock uznali za trudne do punktowania (Cato Unbound).
Trzeci tryb to małe i zależne próby: wielu komentatorów w badaniu Hamilton miało niewiele sprawdzalnych predykcji. Czwarty to selekcja, na przykład lista Pundit Accountability Project zaczęta od osób „najczęściej się mylących” (The Nation). Piąty to brak kontroli stopy bazowej, a szósty to ocenianie faktów, o które nikt nie pytał, jak w konkursie Caplana (Econlib).
Jakie predykcje da się wyciągać z wypowiedzi ekspertów
Z wypowiedzi obu analityków da się realnie punktować tylko mniejszość zdań o przyszłości. W zebranych przykładach nie pojawiło się ani jedno liczbowe prawdopodobieństwo. U Wojczala występują terminy roczne w tytułach, a w przykładach Bartosiaka nie znaleziono ani jednego terminu kalendarzowego.
Zastrzeżenie o materiale: większość treści Strategy&Future to wideo lub posty płatne, a transkryptów nie pozyskano. Wywiady prasowe i wpisy Wojczala czytano przez narzędzie streszczające, więc sformułowania są parafrazami. Poniższe przykłady ilustrują formy wypowiedzi, nie oceniają trafności.
Typ wypowiedzi
Przykład (status weryfikacji)
Punktowalność
Zdarzenie bezwarunkowe z terminem
Wojczal: analiza „Do 2022 roku Rosja wywoła wojnę w Europie lub na Bliskim Wschodzie”, datowana przez autora na 24.09.2019 (O mnie; oryginału nie otwarto)
Tak, po zdefiniowaniu „wojny” i rozbiciu alternatywy
Zdarzenie bezwarunkowe bez terminu
Bartosiak, 12.01.2025: kolejna wojna lub jej faza to kwestia czasu (Patronite; tekst źródłowy)
Tylko z założonym oknem i niską wagą
Prognoza warunkowa
Wojczal, 23.02.2023: jeśli Rosja zajmie Ukrainę, potem Białoruś, Mołdawia i wojna hybrydowa (DGP; widoczny fragment)
Tak, jeśli warunek zajdzie
Lista scenariuszy
Wojczal, 11.07.2025: pięć scenariuszy bez liczbowego rankingu (blog; streszczenie)
Tylko gdy autor wskaże ranking lub szanse
Teza strukturalna
Bartosiak, 4.03.2025: nowy system „niewątpliwie” powstanie, bez definicji i terminu (Patronite; tekst źródłowy)
Zwykle nie; tylko przez wskaźniki pośrednie
Ostrzeżenie lub adwokatura
Bartosiak, 14.12.2021: opis zagrożenia połączony z postulatem Armii Nowego Wzoru (Patronite; tekst źródłowy)
Część prognostyczna z flagą
Rekomendacja normatywna
Wojczal, 10.07.2024: tytuł o strefie zakazu lotów zakończony „Bo powinna” (strona główna; tylko tytuł)
Nie
Tytuł w formie pytania
Wojczal, 11.07.2025: „Do końca 2026 Rosja podbije Ukrainę, albo USA ją rozgromi?” (ten sam wpis co wyżej)
Nie; punktuje się treść
Retoryka i scenariusz fabularny
Bartosiak, 15.08.2023: „Gdyby Rosjanie zajęli Kijów…”, narracja kontrfaktyczna (Patronite; tekst źródłowy)
Nie
Relacja cudzych poglądów
Bartosiak, 5.05.2025: Ukraińcy uznali, że akcesji do NATO nie będzie (Patronite; tekst źródłowy)
Nie jako prognoza autora
Trzeba też umieć zapisać jawny brak prognozy. W tekście z 14.12.2021 Bartosiak napisał, że zachodni analitycy nie wiedzą, czy Rosja wejdzie do Ukrainy, i opisał rosyjską zdolność do zaskoczenia. Nie znaleziono wolno dostępnego tekstu sprzed 24.02.2022, w którym przewiduje on inwazję albo ją wyklucza.
Te same tematy wracają w kolejnych latach, co uzasadnia łączenie wypowiedzi w wątki. Wpis Wojczala z około kwietnia 2021 r. uznawał pełną inwazję za jeden z najbardziej prawdopodobnych scenariuszy w długim okresie, ale nie w ówczesnych warunkach (blog; data wywnioskowana z treści). W wywiadzie z 6.10.2022 mówił według relacji o roku 2023 jako decydującym i końcu wojny do 2024 r. (Forbes).
Osobnym typem rekordu jest samoocena autora. Wpis Wojczala z 23.09.2024 wymienia 22 tezy książki „Trzecia Dekada” i jako spełnioną wskazuje inwazję z 2022 r. (blog). Tytuł nagrania Bartosiaka z 9.05.2024 zapowiada, że każdy może sprawdzić przewidywania zespołu (Patronite; tylko tytuł).
Pierwsze, zgrubne szacunki gęstości pochodzą z trzech wpisów Wojczala i z narzędzia streszczającego. Wpis z 11.07.2025 ma około 12 sprawdzalnych predykcji na 12–14 tys. słów, czyli około 9 na 10 000 słów. Krótki wpis z 1.08.2025 ma około 4 na 850 słów, a długa analiza z 26.01.2026 zawiera niewiele twierdzeń o przyszłości.
Decydenci potrzebują liczb, warunków i sygnałów ostrzegawczych, a nie samych werdyktów. W eksperymentach Friedmana ponad 600 specjalistów bezpieczeństwa narodowego reagowało na różnice prawdopodobieństw (Friedman, „War and Chance”). Raport Perry World House podaje, że wzrost z 1% do 5% może uruchomić przegląd polityki (Keeping Score).
Scoblic i Tetlock proponują rozbijać scenariusze na krótkoterminowe, rozstrzygalne sygnały. Prognozy są ścisłe, ale wąskie, scenariusze trafne tematycznie, ale zbyt panoramiczne, a prawdopodobieństwo słabo oddaje wagę zdarzenia (Scoblic i Tetlock 2020). Drzewa warunkowe Forecasting Research Institute dały pytania około dziewięć razy bardziej informatywne niż popularne pytania z platform, przy małej próbie ośmiu superprognostów (FRI).
Dla Predyktora wynika z tego praktyczna wskazówka (wniosek własny). Tezy strukturalne warto punktować tylko wtedy, gdy autor sam podał sprawdzalne wskaźniki, a prognozy warunkowe typu „jeśli zrobimy X, to Y” są dla decydentów cenniejsze niż bezwarunkowe werdykty. Strona analityka powinna więc pokazywać udział prognoz warunkowych osobno.
Luty 2022 r. pokazuje, że jeden temat trzeba dzielić na osobne pytania. Ostrzeżenia USA i Wielkiej Brytanii o zamiarze inwazji były trafne, a oceny zdolności rosyjskiej armii zawyżone (RFE/RL). Predyktor powinien więc osobno punktować pytania o zamiar, zdolność i wynik (wniosek własny).
Uczciwa interpretacja wypowiedzi
Słowa niosą prawdopodobieństwo bardzo nieprecyzyjnie, więc interpretacja musi być zgrubna, ślepa i jawnie udokumentowana. W 1951 r. zwrot o „poważnej możliwości” ataku na Jugosławię autor rozumiał jako około 65%, a członkowie rady szacunków podawali od 20% do 80% (Kent, CIA). Stąd wzięły się urzędowe skale słowno-liczbowe.
Poziom
Kent 1964
ICD 203 (USA)
PHIA (Wielka Brytania)
IPCC
Koszyk Predyktora
1
almost certainly not, 7%
almost no chance, 1–5%
remote chance, do ok. 5%
exceptionally unlikely, <1%
5%
2
brak
very unlikely, 5–20%
highly unlikely, ok. 10–20%
very unlikely, <10%
15%
3
probably not, 30%
unlikely, 20–45%
unlikely, ok. 25–35%
unlikely, <33%
30%
4
chances about even, 50%
roughly even chance, 45–55%
realistic possibility, ok. 40% do <50%
about as likely as not, 33–66%
50%
5
probable, 75%
likely, 55–80%
likely or probable, ok. 55–75%
likely, >66%
70%
6
brak
very likely, 80–95%
highly likely, ok. 80–90%
very likely, >90%
85%
7
almost certain, 93%
almost certain, 95–99%
almost certain, od ok. 95%
virtually certain, >99%
95%
Źródła skal: Kent i IPCC za Wikipedią, ICD 203, PHIA. Skale opisują intencję nadawcy, nie rozumienie odbiorcy. Ostatnia kolumna to decyzja projektowa.
Odbiorcy czytają te słowa szeroko i ciągną je ku 50%. U Wintle i in. „likely” oznaczało średnio 73–75, a „unlikely” 22–29, przy odchyleniach standardowych około 13 punktów dla zwrotów pozytywnych i 21 dla negatywnych (Wintle i in. 2019). W ankiecie Mauboussinów odpowiedzi dla „real possibility” rozciągały się od 20% do 80% (według streszczenia).
Dodanie liczb mniej więcej podwaja zgodność odbiorcy z nadawcą. U Mandela i Irwina zgodność wyniosła 39,9% dla samych słów i 69,0% dla słów z liczbami (Mandel i Irwin 2021). Badanie Budescu i in. w 24 krajach i 17 językach potwierdziło ciążenie ku 50% (CMU).
Siedem koszyków to rozsądna rozdzielczość. Prognostycy GJP wiarygodnie rozróżniali średnio około 6 koszyków, a zaokrąglenie do skali ICD 203 kosztowało średnio 0,7% dokładności; u superprognostów strata była większa, 6,1% (Friedman i in. 2018). Wynik dotyczy zaokrąglania własnych liczb prognostów, nie odczytu z cudzych słów, więc jest argumentem pośrednim.
Dla języka polskiego nie znaleziono danych empirycznych. Praca Silskiej mapuje pojęciowo „likely” na „prawdopodobnie” i „possible” na „możliwe”, bez próby badawczej (Silska). Nie znaleziono też badania, jakie prawdopodobieństwo słuchacz przypisuje zdaniu bez asekuracji, typu „będzie X”.
Dla horyzontów czasowych dowody są jeszcze słabsze. Tetlock wskazuje, że komentatorzy pomijają warunki, termin i szansę, przez co wypowiedzi nie da się rozliczyć (Edge). Nie znaleziono badań, jak odbiorcy rozumieją „wkrótce” czy „w najbliższych latach”, ani opublikowanego formalizmu dla predykcji bez terminu.
Praktyka jest domowa: Lehner wyznaczał okno sam, Arb przypisywał średni horyzont autora, a CXO horyzont z rytmu publikacji. Z rozmowy Open Philanthropy z Tetlockiem wynika, że typowi prognostycy słabo rozróżniają okna 3, 6 i 12 miesięcy (Open Philanthropy). Wybór okna jest więc zawsze decyzją oceniającego i musi być jawny.
Pewny ton wpływa na wiarygodność mówcy, co uzasadnia istnienie aplikacji. Gdy informacja o trafności jest niedostępna lub kosztowna, pewni siebie doradcy są wpływowi niezależnie od poprawności (Sah, Moore i MacCoun 2013). Gdy trafność jest znana, pewni i mylący się tracą wiarygodność.
Efekt wiedzy po fakcie zagraża każdej retrospektywnej interpretacji. Osoby znające wynik przypisują mu wyższe prawdopodobieństwo, a sama świadomość efektu go nie usuwa (według Wikipedii, za Fischhoffem 1975). Pomaga rozważenie, jak mogły zajść wyniki alternatywne.
Rozróżnienie prognozy, prognozy warunkowej, scenariusza i ostrzeżenia nie ma tu oparcia w literaturze o ostrzeganiu wywiadowczym, do której research nie dotarł. Jedyny twardy punkt to praktyka Metaculusa, który odrzuca pytania samospełniające się i samoznoszące (Metaculus). Klasyfikacja w Predyktorze jest więc decyzją projektową.
Rekomendowane zasady interpretacji
1.  Interpretujemy komunikat tak, jak zrozumiałby go ówczesny odbiorca, na podstawie wiedzy dostępnej w dniu wypowiedzi.
2.  Odczyt robi kilku niezależnych czytelników ślepych na wynik, a rekord zamrażamy przed rozstrzyganiem.
3.  Używamy siedmiu koszyków i opublikowanego słownika polskich zwrotów jako kotwicy, nie automatu. Zdanie kategoryczne bez asekuracji trafia domyślnie do 85%, a 95% wymaga jawnego znacznika pewności, jak „niemal pewne” lub „przesądzone”.
4.  Horyzont zapisujemy z podstawą: jawny, kontekstowy albo założony.
5.  Klasyfikujemy wypowiedź przed punktacją. Odczyt nieliteralny (humor, ironia, hiperbola) wymaga zgody czytelników, a w razie wątpliwości wypowiedź wykluczamy.
6.  Tytuł czytamy razem z treścią i zapisujemy oba odczyty, a punktujemy odczyt staranny.
7.  Te same reguły stosujemy do trafień i pudeł, a rozrzut między czytelnikami publikujemy jako miarę mglistości.
Rekomendowana metryka
Rekomendowaną metryką główną jest wskaźnik umiejętności Briera względem prognozy odniesienia ustalonej na dzień wypowiedzi, liczony na wywnioskowanych prawdopodobieństwach. Każdy element poniżej ma oznaczenie: poparty źródłem albo decyzja projektowa. Wzory w tej części to konstrukcja własna z elementów opisanych wyżej.
Trafność
Dla każdej predykcji liczymy przewagę nad odniesieniem, a dla analityka iloraz sum. Iloraz sum jest stabilniejszy niż średnia ilorazów, gdy odniesienie jest bliskie 0 lub 1 (wniosek własny).
\Delta_i = (r_i - x_i)^2 - (p_i - x_i)^2, \qquad BSS = 1 - \frac{\sum_i w_i\,(p_i - x_i)^2}{\sum_i w_i\,(r_i - x_i)^2}
Tu p to wywnioskowane prawdopodobieństwo, r to prawdopodobieństwo odniesienia, x to wynik (1 lub 0), a w to waga klastra. Przykład: przy odniesieniu 10% i odczycie 85% trafienie daje +0,79, a pudło −0,71. Przy odniesieniu 90% to samo trafienie daje około zera, więc oczywistości nie budują wyniku.
Element
Rekomendacja
Podstawa i status
Odczyt prawdopodobieństwa
Mediana z kilku przebiegów różnych modeli; panel ludzi na próbie; rozrzut zapisany
Poparte: Lehner i in.. Mediana zamiast średniej to decyzja projektowa, odporna na jeden skrajny odczyt
Skala
7 koszyków, bez 0 i 100
Poparte pośrednio: ICD 203, PHIA, Friedman i in.; wartości środkowe to decyzja projektowa
Zdanie „będzie X”
85%; analiza wrażliwości dla 70% i 95%
Decyzja projektowa; brak badań. Wzorem analizy wrażliwości są Mandel i Barnes
Reguła
Brier 0–1; postać wielowynikowa dla list scenariuszy
Poparte: reguła właściwa i ograniczona. Porównanie z GJ Open wymaga przeliczenia na skalę 0–2
Odniesienie
Kolejno: rynek lub platforma prognostyczna z epoki; algorytm stopy bazowej lub status quo; ślepy odczyt ówczesnego konsensusu
Benchmarki poparte: EPJ, CXO, skala trudności Arb. Hierarchia to decyzja projektowa
Alternatywa
S* Winklera i Tetlocka jako analiza wrażliwości
Poparte: EPJ. Nie na wynik główny, bo trudniej go wyjaśnić
Profil trafności
Kalibracja w dużych koszykach lub „calibration-in-the-large”; AUC, gdy próba pozwala
Poparte: Mandel i Barnes; AUC wymaga obu wyników w próbie
Odniesienie jest najsłabszym ogniwem, więc trzeba je raportować z zakresem. Tetlock przyznał, że stopy bazowe w polityce są sporne, i sprawdzał wyniki dla stóp przesuniętych o 50% w obie strony. Algorytm stopy bazowej może korzystać z obserwacji, że status quo utrzymywało się w około 70% przypadków w ciągu roku (Tetlock, Edge).
Słownik startowy polskich zwrotów jest propozycją własną, do walidacji ankietą przed pierwszą publikacją ocen. Służy jako kotwica dla czytelników, którzy mogą od niej odejść z podaniem powodu.
Koszyk
Przykładowe zwroty
5%
„wykluczone”, „nie ma szans”, „na pewno nie”
15%
„mało prawdopodobne”, „wątpliwe”, „nie sądzę”
30%
„raczej nie”, „nie spodziewam się”
50%
„pół na pół”, „trudno powiedzieć”, wyraźne ważenie dwóch wyników
70%
„raczej”, „prawdopodobnie”, „wydaje się, że”, „należy się spodziewać”
85%
„najprawdopodobniej”, „bardzo prawdopodobne”, zdanie kategoryczne bez asekuracji
95%
„na pewno”, „niewątpliwie”, „przesądzone”, „niemal pewne”
Bez punktacji
„może”, „możliwe”, „nie wykluczam” bez innych wskazówek
Ostatni wiersz ma precedens: Mandel i Barnes nie kodowali zwrotów typu „could/might” i przypisywali im 0,5 tylko w analizie wrażliwości. Takie zdania liczą się do gęstości i obniżają konkretność, ale nie wchodzą do trafności.
Horyzont czasowy
Na start rekomenduję wariant prostszy: jedno wywnioskowane okno, domyślnie nie dłuższe niż 5 lat, z flagą „założone”. Dla tez wprost o strukturze długookresowej limit wynosi 10 lat. Limit 5 lat ma oparcie w spadku trafności ekspertów ku losowej przy tym horyzoncie; reszta to decyzja projektowa.
Wariant docelowy to odczyt skumulowany: czytelnicy podają szansę zajścia zdarzenia w ciągu 1, 2, 5 i 10 lat, a każdy horyzont punktujemy po upływie. To decyzja projektowa bez znalezionego precedensu. Odkładam ją, bo wymaga czterech odniesień na predykcję, a prognostycy słabo rozróżniają okna czasowe.
Wariant skumulowany warto równolegle pilotować na próbie i wdrożyć, jeśli zgodność czytelników co do horyzontów będzie zbliżona do ICC 0,6–0,7 u Lehnera. Jego zaletą jest to, że zdanie „będzie wojna” zaczyna tracić punkty już po roku bez wojny, a nie dopiero po upływie całego okna. Wypowiedzi typu „prędzej czy później” bez żadnej wskazówki czasu dostają flagę niskiej wagi.
Terminy zakotwiczone w zdarzeniu, na przykład „po wojnie”, wymagają najpierw rozstrzygnięcia kotwicy. Predykcje otwarte, których okno jeszcze trwa, pokazujemy na stronie analityka osobno i bez wpływu na wynik.
Zmiany zdania
Wypowiedzi o tym samym pytaniu łączymy w wątek, a wynik wątku to średnia z dni ważona czasem obowiązywania stanowiska. Jest to przeniesienie zasad GJ Open: prognoza obowiązuje do zmiany, a dni przed pierwszą wypowiedzią nie są punktowane.
\Delta_{w} = \frac{1}{T}\sum_{k=1}^{K} d_k\left[(r_k - x)^2 - (p_k - x)^2\right], \qquad T = \sum_{k=1}^{K} d_k
Tu d to liczba dni obowiązywania k-tej wypowiedzi, a każda wypowiedź ma własne odniesienie z jej dnia. Zwrot tuż przed wynikiem daje więc niewiele: obowiązuje krótko, a odniesienie jest już wtedy bliskie prawdy. Założenie, że milczenie oznacza podtrzymanie stanowiska, jest decyzją projektową i trzeba je pokazywać na stronie wątku.
Zapisujemy też, czy analityk wprost odniósł się do wcześniejszego pudła. To pole wyłącznie opisowe. Test bayesowski Tetlocka wymagał pytań zadanych z góry, więc na wypowiedziach archiwalnych nie da się go powtórzyć.
Rozstrzygnięcia i zabezpieczenia agregacji
Element
Rekomendacja
Podstawa i status
Kodowanie wyniku
Tak, nie, częściowo, z flagą sporu
Poparte: skale Lehnera i Arb
Spory i wyniki częściowe
Dolna i górna granica wyniku; wynik punktowy tylko z jasnych rozstrzygnięć
Poparte: korekta kontrowersji EPJ, podwójne rozstrzygnięcia w konkursie ACX. Sposób liczenia punktu to decyzja otwarta
„Prawie” i „zły termin”
Bez wpływu na wynik główny; zapis na stronie predykcji
Poparte: obrony stosowano asymetrycznie (EPJ)
Warunek niespełniony
Bez punktacji; liczy się do gęstości i konkretności
Poparte: Hamilton, Metaculus
Zależność predykcji
Jeden klaster na zdarzenie; jednostką jest wątek
Poparte: CXO wymaga niezależnych prognoz; grupowanie to decyzja projektowa
Mała próba
Bez rankingu poniżej 20–30 niezależnych rozstrzygnięć
Poparte: arXiv 1910.03779, PunditTracker (25 predykcji)
Ściąganie
Dopełnienie wirtualnymi predykcjami o zerowej przewadze do 40
Poparte: Metaculus; liczba 40 przeniesiona, więc decyzja projektowa
Przedziały
Bootstrap po klastrach tematycznych
Decyzja projektowa; standardowe narzędzie statystyczne
Ważność
Skala 1–3 jako próg włączenia i przekrój; ważenie tylko w analizach wrażliwości
Poparte: Mandel i Barnes kodują, lecz nie ważą; korekty wartości Tetlocka nie zmieniły wniosków
Dopełnianie ma prostą postać, jeśli wirtualne predykcje dostają średni Brier odniesienia danego analityka. Wtedy wskaźnik mnoży się przez udział rzeczywistych klastrów w czterdziestu (wyprowadzenie własne, n to liczba rozstrzygniętych klastrów).
BSS_{skorygowany} = BSS \cdot \frac{n}{\max(n,\,40)}
Gęstość
Gęstość liczymy na 10 000 słów i na godzinę materiału, na trzech poziomach. Są to wszystkie wypowiedzi o przyszłości, predykcje punktowalne oraz predykcje punktowalne i istotne, plus „udział punktowalnych”. Nie znaleziono opublikowanego standardu; najbliższy precedens to trzy klasy modelu FinBERT-FLS: konkretne, niekonkretne i nieprognostyczne.
Konkretność
Konkretność to rubryka na poziomie predykcji połączona ze zmierzoną zgodnością czytelników. Rubryka ma cztery pytania: czy zdarzenie przechodzi test jasnowidza, czy termin jest jawny, kontekstowy czy brak, czy pewność jest liczbowa, słowna czy brak, oraz czy warunki są jasne. Test jasnowidza jest poparty źródłami (EPJ, Metaculus), a łączenie z rozrzutem czytelników to decyzja projektowa.
Uzasadnienie
Uzasadnienie pozostaje osobnym wymiarem opisowym i nie wchodzi do wyniku trafności. W eksperymencie GJP rozliczanie z wyniku dało Briera 0,28, a rozliczanie z procesu 0,33 (Chang i in. 2017). Ludzkie oceny uzasadnień przeceniają długość tekstu (Karvetski i in.), a związek standardów ICD 203 z trafnością pozostaje nieudowodnionym założeniem (Marcoci i in. 2018).
Część ex ante to rubryka z pięcioma pytaniami. Czy autor używa stóp bazowych lub klas porównawczych, czy rozważa alternatywy i kontrargumenty, czy nazywa wskaźniki zmieniające ocenę, czy oddziela założenia od dowodów i czy podaje mechanizm przyczynowy. Dwa pierwsze kryteria mają oparcie w badaniach uzasadnień (Karvetski i in. 2022), a wskaźniki w idei sygnałów Scoblica i Tetlocka.
Pozostałe kryteria są decyzją projektową, bo nie udało się potwierdzić dokładnego brzmienia standardów ICD 203 ani listy 60 markerów Karvetskiego. Część ex post rozkłada uzasadnienie na jedno do trzech sprawdzalnych twierdzeń pośrednich i rozstrzyga każde. Etykiety to: trafnie z podanych powodów, trafnie z innych powodów, nietrafnie przy potwierdzonym mechanizmie, nietrafnie.
Część ex post też jest decyzją projektową, bo nie znaleziono zwalidowanej metody sprawdzania mechanizmów po fakcie. Markery jakości uzasadnień lepiej wykrywają słabych prognostów niż wyróżniają najlepszych (Karvetski i in.). Wymiar nadaje się więc do flagowania, nie do rankingu.
Prezentacja
Cztery wymiary pokazujemy jako profil, z trafnością jako pierwszym kluczem sortowania, przedziałem i liczbą predykcji. Na starcie nie publikujemy jednej liczby zbiorczej; jeśli będzie potrzebna, wagi muszą być jawne. Rubryka jest jedna, wersjonowana i publiczna, a analityk ma prawo do odpowiedzi widocznej na stronie predykcji (decyzje projektowe).
Schemat opisu predykcji
Rekord predykcji powinien łączyć pola pytania prognostycznego z polami pochodzenia i interpretacji, których platformy nie mają. Najbliższe istniejące schematy to rekord pytania w stylu Metaculusa (tytuł, tło, kryteria rozstrzygnięcia, daty, źródło) i schema.org ClaimReview, które pozwala wskazać fragment nagrania wideo. Poniższy zestaw pól jest decyzją projektową.
Blok
Pola
Źródło
Analityk; materiał; URL; migawka archiwalna; znacznik czasu w nagraniu; data publikacji; krótki cytat; atrybucja mówcy z pewnością; pochodzenie transkryptu
Wypowiedź
Typ (z typologii wyżej); oryginalne brzmienie; nota o kontekście; odczyt tytułu i odczyt treści; flaga nieliteralności
Interpretacja
Pytanie rozstrzygalne; kryteria rozstrzygnięcia i przypadki brzegowe; okno i jego podstawa (jawne, kontekstowe, założone); wywnioskowane prawdopodobieństwo z rozrzutem czytelników; znalezione zwroty asekuracyjne; noty; wersja rubryki; modele i ich daty odcięcia wiedzy
Odniesienie
Prawdopodobieństwo odniesienia; źródło; metoda; zakres wrażliwości
Wątek
Powiązania z wcześniejszymi i późniejszymi wypowiedziami; relacja: podtrzymuje, wzmacnia, osłabia, odwraca; samoocena autora jako osobny rekord
Uzasadnienie
Streszczenie; oceny rubryki; twierdzenia pośrednie z własnymi rozstrzygnięciami
Rozstrzygnięcie
Wynik; data; linki do dowodów z datą pobrania; flaga sporu; status warunku; odpowiedź analityka
Punktacja
Brier; Brier odniesienia; przewaga; granice dolna i górna; wagi; klaster
Meta
Ważność 1–3; temat; region; tryb (bieżący lub archiwalny); dziennik zmian człowieka
Pola dat, źródła rozstrzygnięcia i przypadków brzegowych odpowiadają listom kontrolnym pisania pytań (Metaculus). Automatyczny potok z pracy arXiv 2601.22444 używa tych samych bloków: tytuł, tło, kryteria z datami i źródłem (arXiv 2601.22444).
Strona predykcji w aplikacji powinna pokazywać wszystkie bloki, a nie tylko wynik. Czytelnik widzi wtedy cytat ze znacznikiem czasu, odczyt z rozrzutem, odniesienie i dowody rozstrzygnięcia w jednym miejscu. To warunek zaufania do ocen (wniosek własny, zgodny z lekcją PunditTrackera o niejawnej metodzie).
Proces wyłaniania i oceny predykcji
Proces powinien rozdzielać role interpretatora i rozstrzygającego oraz zamrażać interpretację przed sprawdzeniem wyniku. Taki podział ról pochodzi od Lehnera i in.; reszta potoku to decyzja projektowa oparta na praktykach automatycznego generowania pytań.
1.  Pobranie materiału z pochodzeniem: URL, data, migawka archiwalna, transkrypt ze znacznikami czasu i atrybucją mówców. Człowiek potwierdza mówcę w rozmowach wieloosobowych.
2.  Ekstrakcja kandydatów nastawiona na kompletność, na krótkich fragmentach transkryptu. W badaniu finfluencerów modele słabo odróżniały komentarz od rekomendacji (arXiv 2507.08104).
3.  Klasyfikacja typu wypowiedzi i filtr istotności. Człowiek przegląda próbę odrzuconych, aby mierzyć selekcję.
4.  Ślepa interpretacja przez niezależnych czytelników: kilka modeli z różnych rodzin, a na próbie panel ludzi. Wynikiem jest prawdopodobieństwo, okno i rozrzut.
5.  Sformułowanie pytania i test jasnowidza. Pytania niezdające testu dzielimy albo oznaczamy jako niepunktowalne.
6.  Oszacowanie prawdopodobieństwa odniesienia, również ślepo na wynik.
7.  Powiązanie z wątkiem i klastrem. Zamrożenie rekordu ze skrótem i znacznikiem czasu.
8.  Rozstrzygnięcie przez osobnego rozstrzygającego z cytowanymi dowodami. Nie może on zmieniać kryteriów, ale może zgłosić ich niejasność.
9.  Przegląd człowieka dla sporów, wyników „nie zaszło” i predykcji o dużym wpływie na ranking.
10.  Punktacja, publikacja i zaproszenie analityka do odpowiedzi.
11.  Stały audyt: publikowane ICC lub alfa między czytelnikami, wyrywkowe kontrole ludzi, testy symetrii reguł i ponowna punktacja po zmianie wersji rubryki.
Automatyczne rozstrzyganie jest wystarczająco dobre jako pierwszy krok, nie jako ostatni. W najlepiej zmierzonym potoku około 96% pytań było poprawnie sformułowanych, a kontrola 100 rozstrzygnięć dała błąd około 4,9% (przedział 1,6–9,8%) (arXiv 2601.22444). Dotyczy to czystych pytań wygenerowanych z wiadomości, nie mglistych wypowiedzi komentatorów.
Znane tryby awarii to mylenie braku wyników wyszukiwania z niezajściem zdarzenia i bezkrytyczne przyjmowanie fragmentów stron. Błędy były skorelowane między modelami, więc samo głosowanie ich nie usuwa. W sporach rynku Polymarket modele zgadzały się z ostatecznym rozstrzygnięciem w 89,58% przypadków (arXiv 2604.15674).
Człowiek jest niezbędny w krokach 1, 3, 4 (na próbie), 9 i 11 oraz przy każdym odczycie nieliteralnym. Testy symetrii z kroku 11 porównują, jak często reguły łagodzą pudła, a jak często osłabiają trafienia. Inspiracją jest analiza samousprawiedliwień u Tetlocka; projektu jego „testu odwrócenia” nie udało się zweryfikować.
Humor i ironię najłatwiej pomylić w transkrypcie, bo znika ton głosu. Dlatego rekord przechowuje znacznik czasu, a każda wypowiedź z flagą nieliteralności jest odsłuchiwana przez człowieka przed publikacją (decyzja projektowa).
Ryzyka, ograniczenia i otwarte decyzje
Największe ryzyko metodologiczne to wiedza po fakcie u sędziów maszynowych. Model wytrenowany po zdarzeniu może znać wynik nawet w trybie ślepym, a pomiaru tego efektu nie znaleziono. Środki zaradcze to porównanie daty odcięcia modelu z datą wypowiedzi, panel ludzi, krok „rozważ przeciwieństwo” i priorytet dla trybu bieżącego (wnioski własne).
Selekcja i efekt przetrwania zagrażają na etapie ekstrakcji. Trafienia są częściej cytowane, a starsze treści mogą być usunięte lub zmienione; archiwum Wayback nie zostało sprawdzone. Domena strategyandfuture.org przekierowywała na Patronite, a daty na Patronite bywały niespójne, więc pochodzenie wymaga migawek.
Małe i skorelowane próby ograniczają wnioski na lata. Tezy dziesięcioletnie z książki z 2021 r. dojrzeją około 2031 r., a wiele predykcji dotyczy tej samej wojny. Dlatego wynik bez przedziału i liczby klastrów wprowadzałby w błąd.
Prawdopodobieństwo odniesienia jest subiektywne, a wywnioskowane prawdopodobieństwo mierzy komunikat, nie przekonanie autora. Dane ICPM pokazują, że imputacja dodaje błąd. Oba ograniczenia trzeba opisać w publicznej metodologii.
Jakość transkryptów jest realnym problemem. W jednym porównaniu Whisper large miał 5–6% błędnych słów na polskiej mowie czytanej, ale 42–54% na dialogach; ElevenLabs Scribe miał na tych dialogach około 11–12% (arXiv 2603.02246). Kanał S&F miał 29.11.2026 r. 1 824 filmy z wieloma mówcami (YouTube), więc błędna atrybucja jest prawdopodobna bez kontroli człowieka.
Ostrzeżenia mogą same się znosić: wysłuchane ostrzeżenie zapobiega zdarzeniu i wygląda jak pudło. Nie znaleziono metody korekty; platformy takich pytań unikają. Rekomenduję flagę i wyłączenie z wyniku głównego, gdy adresat podjął postulowane działanie.
Ocenianie żyjących, nazwanych osób niesie ryzyko prawne, którego ten research nie objął: nie zebrano żadnych źródeł prawnych. Przed publikacją potrzebna jest opinia prawnika, między innymi o zakresie cytowania i formie ocen. Treści płatne rodzą dodatkowe pytanie o dopuszczalność ich wykorzystania.
Związek rubryk jakości rozumowania z trafnością nie jest potwierdzony dla komentatorów. Dlatego wymiar uzasadnienia nie może korygować wymiaru trafności. Nieznana jest też trafność polskiego słownika i domyślnych 85%.
Decyzje otwarte dla właściciela projektu
[ ] Czy punktować treści płatne i współautorskie.
[ ] Jaki próg ważności wchodzi do wyniku głównego.
[ ] Jak liczyć wynik punktowy przy rozstrzygnięciach częściowych.
[ ] Kto zasiada w panelu ludzi i jak duża jest próba kontrolna.
[ ] Kiedy przejść na horyzonty skumulowane (1, 2, 5, 10 lat).
[ ] Czy i kiedy wprowadzić jedną liczbę zbiorczą.
[ ] Forma i termin prawa do odpowiedzi analityka.
Luki w researchu
Nie zweryfikowano treści nagrań S&F, oryginału analizy Wojczala z 2019 r., dostępności polskich napisów automatycznych ani błędów rozpoznawania mówców dla polskiego. Nie znaleziono wyników „Alpha Pundit Challenge”, mechanizmu punktacji PunditTrackera, literatury o ostrzeganiu wywiadowczym ani żadnego systematycznego audytu prognoz obu analityków. Część wzorów EPJ odtworzono z nieczytelnego skanu, więc przed implementacją S* warto sprawdzić je w drukowanej książce (strony 273–311).
Źródła
Reguły oceny i statystyka
• Gneiting i Raftery 2007, Strictly Proper Scoring Rules
• Wikipedia, Brier score
• arXiv 1910.03779, punktacja bez znanych wyników i liczba zdarzeń
• Atanasov i Himmelstein 2023, identyfikacja umiejętności prognostycznych
• Bo i in. 2017, model IRT dla prognoz
• Moore i in. 2017, pewność i kalibracja w GJP
• Tetlock i Mellers 2011, American Psychologist
Platformy prognostyczne
• GJ Open FAQ
• Metaculus Scores FAQ
• Metaculus, Scores and medals: tradeoffs and decisions
• Metaculus, kod punktacji score_math.py
• Metaculus, zasady pisania pytań
Tetlock i badania wywiadowcze
• Tetlock, Expert Political Judgment (Internet Archive)
• Cato Unbound, debata o EPJ
• Tetlock, Edge Master Class 2015
• Tetlock, Edge Master Class 2015, część II
• Open Philanthropy, grant dla Tetlocka 2016
• Open Philanthropy, notatki z rozmowy z Tetlockiem 2016
• Open Philanthropy, przegląd prognozowania długoterminowego
• Mandel i Barnes 2014, trafność prognoz wywiadu strategicznego
• Mandel 2019, komentarz do porównania ICPM z raportami
• Lehner i in. 2012, wnioskowane prawdopodobieństwa
• Chang i in. 2017, rozliczanie z wyniku i z procesu
• Karvetski i in., markery jakości wyjaśnień, arXiv 2606.30987
• Karvetski i in. 2022, analiza uzasadnień
• Marcoci i in. 2018, ICD 203
Rozliczanie komentatorów
• Hamilton College 2011, pełny tekst badania
• CXO Advisory, Guru Grades
• AOL/Daily Finance 2012 o PunditTracker
• The Nation o Pundit Accountability Project
• Cold Takes, ocena Asimova, Clarke'a i Heinleina
• LessWrong, ocena predykcji Kurzweila
• Astral Codex Ten, Who predicted 2022?
• Econlib, konkurs prognoz Caplana
Prawdopodobieństwo słowne i interpretacja
• Kent, Words of Estimative Probability (CIA)
• Wikipedia, Words of estimative probability
• ODNI, ICD 203
• GOV.UK, skala PHIA
• Wintle i in. 2019, PLOS ONE
• Mandel i Irwin 2021
• Friedman i in. 2018, wartość precyzji
• Streszczenie badania Mauboussinów
• CMU o badaniu Budescu i in. 2014
• Silska, terminy prawdopodobieństwa w MSSF
• Sah, Moore i MacCoun 2013
• Wikipedia, Hindsight bias
Prognozy a decyzje państwa
• Friedman, War and Chance, wstęp
• Perry World House, Keeping Score
• Scoblic i Tetlock 2020, A Better Crystal Ball
• FRI, drzewa warunkowe
• RFE/RL o prognozach przed inwazją 2022
Ekstrakcja, rozstrzyganie i transkrypty
• arXiv 2601.22444, automatyczne generowanie i rozstrzyganie pytań
• arXiv 2604.15674, spory rozstrzygnięć Polymarket
• arXiv 2507.08104, rekomendacje finfluencerów
• FinBERT-FLS
• schema.org ClaimReview
• arXiv 2603.02246, porównanie polskiego ASR
Materiały analityków
• Krzysztof Wojczal, O mnie
• Krzysztof Wojczal, strona główna bloga
• Wojczal, wpis o koncentracji wojsk rosyjskich (ok. kwietnia 2021)
• Wojczal, 3 lata od premiery Trzeciej Dekady (23.09.2024)
• Wojczal, wpis z 11.07.2025
• Forbes Polska, wywiad z Wojczalem (6.10.2022)
• Dziennik Gazeta Prawna, wywiad z Wojczalem (23.02.2023)
• Bartosiak, wpis z 14.12.2021 (Patronite)
• Bartosiak, Gdyby Rosjanie zajęli Kijów (15.08.2023)
• Bartosiak, tytuł nagrania z 9.05.2024
• Bartosiak, Wyprawa kijowska i szklane domy (12.01.2025)
• Bartosiak, zakończenie książki Oczy szeroko otwarte (4.03.2025)
• Bartosiak, Nasze Transmarium (5.05.2025)
• YouTube, kanał Strategy&Future