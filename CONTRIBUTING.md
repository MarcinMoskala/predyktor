# Jak współtworzyć Predyktora

Dziękujemy, że chcesz pomóc. Najbardziej potrzebujemy **nowych analityków** i **dobrze uźródłowionych uwag do ocen**.

## Analiza: nowa osoba albo kolejne materiały

```bash
python3 scripts/badaj.py "Imię Nazwisko"
```

| Opcja | Działanie |
|---|---|
| `--zrodlo …` | tylko z tego źródła: kanał YouTube, adres bloga lub portalu, jeden artykuł lub film, plik z listą adresów albo książka `.epub` (do niej `--tytul`, `--data`, `--adres`) |
| `--od 2022 --do 2023` | tylko z tych lat |
| `--temat "…"` | tylko na ten temat |
| `--materialow 25` | ile nowych materiałów; im więcej, tym pewniejszy wynik i dłuższa praca |
| `--dalej` | nie szukaj nowych materiałów, dokończ to, co zaczęte |
| `--silnik claude` / `--silnik codex` | subskrypcja Claude albo ChatGPT; domyślnie narzędzie, które masz zainstalowane |
| `--rownolegle 2` | ile zleceń naraz; więcej oznacza szybciej, ale limit też znika szybciej |
| `--model`, `--effort` | inny model lub poziom namysłu |
| `--wyslij` | wyślij gotową analizę jako pull request |

Przy 25 materiałach praca trwa zwykle od pół godziny do kilku godzin, zależnie od długości tekstów i modelu. Jeśli po drodze skończy się limit subskrypcji, uruchom skrypt ponownie: postęp jest zapisany. Do rankingu przyjmujemy osoby z co najmniej 10 materiałami, a trafność pokazujemy dopiero od 8 twardych rozstrzygnięć. Ile materiałów i z jakich lat zbieramy docelowo, mówi [docs/standard-materialow.md](docs/standard-materialow.md).

Na liście źródeł na stronie głównej są tylko własne kanały, blogi i książki analityków. Jeśli nowa osoba prowadzi swój kanał lub blog, dopisz go w `lib/analiza/zrodla-glowne.json` z polem `autor`. Redakcji i kanałów z wieloma gośćmi tak nie oznaczaj: kilka rozmów nie mówi nic o całym źródle.

## Sprawdzenie analizy i wnioski

```bash
python3 scripts/zweryfikuj.py "Imię Nazwisko"
```

| Opcja | Działanie |
|---|---|
| `--raport` | stan analizy: ile materiałów i prognoz, co już sprawdzono; nie zużywa subskrypcji |
| `--probka 30` | sprawdza losowe prognozy i podaje liczbę błędów; niczego nie zmienia |
| `--krok wiernosc` | czy każda teza mówi to samo co wypowiedź (dwie niezależne kontrole) |
| `--krok ocena` | druga ślepa ocena, a przy innym wyniku rozjemca |
| `--krok spory` | argumenty za oceną, najmocniejszy zarzut i odpowiedź ([zasady](docs/spor-o-ocene.md)) |
| `--krok wnioski` | wzorce w prognozach: mocne strony i powtarzane błędy, z listą przykładów za i przeciw |
| `--zrodlo …` | tylko prognozy z tego kanału, portalu albo tytułu |

Bez `--krok` skrypt wykona wszystko po kolei i pominie tezy, które mają już ważną kontrolę w rejestrze. Zmienione oceny trafiają do `lib/analiza/predykcje/korekty.json` z powodem widocznym na stronie.

### Kogo dodajemy

Osoby, które publicznie i pod nazwiskiem stawiają prognozy o polityce, gospodarce, wojnie lub sprawach międzynarodowych. Nie dodajemy osób prywatnych ani anonimowych kont. Poglądy analityka nie mają znaczenia.

### Co sprawdzić przed wysłaniem

1. Lista materiałów zawiera właściwą osobę i **jej własne** słowa, z różnych lat. Nie dobieraj tekstów po tym, czy prognoza się sprawdziła: to zafałszuje wynik.
2. Otwórz kilka losowych predykcji na `localhost:3000`. Czy teza zgadza się z cytatem? Czy źródło faktycznie rozlicza tezę?
3. Uruchom `python3 scripts/zweryfikuj.py "Imię Nazwisko"`. Nie poprawiaj wyników ręcznie: jeśli któryś jest zły mimo kontroli, opisz to w pull requeście.

### Co trafia do repozytorium

Pliki z `lib/analiza`: profil, metadane materiałów, cytaty z krótkim kontekstem, predykcje, ślepe oceny, spory, wnioski i rejestr kontroli. Pełne teksty zostają u Ciebie w `korpus/`, bo to cudze utwory. Nie dołączaj też `lib/dane/predyktor.json`: odtworzy go automat.

Skrypt nie omija paywalli, limitów ani blokad. Gdy serwis odmawia, pomija materiał. Prosimy o to samo przy ręcznym dodawaniu.

### Bezpieczeństwo

Agent czyta strony z sieci, więc każde zadanie działa w pustym katalogu tymczasowym, bez powłoki i bez dostępu do repozytorium (Claude) albo w piaskownicy Codexa. Wynik sprawdza skrypt. Klucze API są usuwane ze środowiska, żeby praca szła z subskrypcji.

## Uwaga do oceny

Najprościej przez „Kwestionuję ocenę” na stronie predykcji. Podaj fakt i link: datę zdarzenia, dokument, oficjalną liczbę. Opinia, nawet eksperta, nie wystarczy, żeby zmienić ocenę.

## Co już zrobiono

`lib/analiza/rejestr/` pamięta każdy przeczytany materiał i każdą kontrolę tezy. Skrypty pomijają to, co w nim jest, także to samo nagranie wrzucone pod innym adresem.

```bash
python3 scripts/rejestr.py                                  # podsumowanie
python3 scripts/rejestr.py czy "https://youtu.be/…"         # czy ten materiał był już analizowany
python3 scripts/rejestr.py teza kw-iran-wojna-usa-16        # jakie kontrole przeszła teza
python3 scripts/kontrola.py ocena --zakres trafienia        # druga ślepa ocena tez, których jeszcze nie sprawdzano ponownie
```

Gdy tezie przybędzie wypowiedzi, jej wcześniejsze kontrole przestają się liczyć i można ją sprawdzić znowu.

## Kod

```bash
npm ci && npm run dev                        # strona
python3 scripts/zbuduj.py                    # dane strony
python3 scripts/nowy_analityk.py --sprawdz   # kontrola wkładów, taka sama jak w CI
```

Zmiany metodyki (wzory, wagi, kategorie wyników) zacznij od zgłoszenia: wpływają na oceny wszystkich.

Wysyłając zmianę, zgadzasz się na jej udostępnienie na licencjach projektu: [MIT](LICENSE) dla kodu i [CC BY 4.0](LICENSE-DANE.md) dla danych.
