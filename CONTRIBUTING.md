# Jak współtworzyć Predyktora

Dziękujemy, że chcesz pomóc. Najbardziej potrzebujemy **nowych analityków** i **dobrze uźródłowionych uwag do ocen**.

## Nowy analityk

```bash
python3 scripts/nowy_analityk.py "Imię Nazwisko"
```

| Opcja | Działanie |
|---|---|
| `--silnik claude` / `--silnik codex` | subskrypcja Claude albo ChatGPT; domyślnie narzędzie, które masz zainstalowane |
| `--materialow 25` | ile materiałów wyszukać; im więcej, tym pewniejszy wynik i dłuższa praca |
| `--lista linki.txt` | własna lista adresów zamiast wyszukanej |
| `--rownolegle 2` | ile zleceń naraz; więcej oznacza szybciej, ale limit też znika szybciej |
| `--model`, `--effort` | inny model lub poziom namysłu |
| `--krok …` | tylko jeden krok: `materialy`, `pobierz`, `wypowiedzi`, `grupy`, `ocena`, `dane`, `pr` |

Przy 25 materiałach praca trwa zwykle od pół godziny do kilku godzin, zależnie od długości tekstów i modelu. Jeśli po drodze skończy się limit subskrypcji, uruchom skrypt ponownie: postęp jest zapisany. Do rankingu przyjmujemy wkłady z co najmniej 10 materiałami, a trafność pokazujemy dopiero od 8 twardych rozstrzygnięć.

### Kogo dodajemy

Osoby, które publicznie i pod nazwiskiem stawiają prognozy o polityce, gospodarce, wojnie lub sprawach międzynarodowych. Nie dodajemy osób prywatnych ani anonimowych kont. Poglądy analityka nie mają znaczenia.

### Co sprawdzić przed wysłaniem

1. Lista materiałów zawiera właściwą osobę i **jej własne** słowa, z różnych lat. Nie dobieraj tekstów po tym, czy prognoza się sprawdziła: to zafałszuje wynik.
2. Otwórz kilka losowych predykcji na `localhost:3000`. Czy teza zgadza się z cytatem? Czy źródło faktycznie rozlicza tezę?
3. Nie poprawiaj ręcznie wyników ślepej oceny. Jeśli któryś jest zły, opisz to w pull requeście.

### Co trafia do repozytorium

Tylko pliki Twojego analityka: profil, metadane materiałów, cytaty z krótkim kontekstem, predykcje i ślepe oceny. Pełne teksty zostają u Ciebie w `korpus/`, bo to cudze utwory. Nie dołączaj też `lib/dane/predyktor.json`: odtworzy go automat.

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
