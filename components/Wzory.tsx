import Link from "next/link";
import { explainCriteria, metricInfo, type MetricKey } from "@/lib/dane";

/** Jedno brzmienie zastrzeżenia na stronie oceny i w metodologii. */
export const UWAGA_SUBIEKTYWNA = "To ocena subiektywna. Trafność rozliczają późniejsze fakty, a jakości wyjaśnień nie da się tak sprawdzić: punkty przyznaje model językowy według stałych kryteriów.";

const Frac = ({ top, bottom }: { top: React.ReactNode; bottom: React.ReactNode }) => (
  <span className="pk-frac"><span>{top}</span><span>{bottom}</span></span>
);

export function Formula({ k }: { k: MetricKey }) {
  if (k === "jakosc")
    return (
      <div className="pk-formula mono" role="math">
        Przewaga = trafność faktyczna − trafność oczekiwana = <Frac top="Σ waga · (wynik − szansa)" bottom="Σ waga" /> × 100 pp
      </div>
    );
  if (k === "wyjasnienia")
    return <div className="pk-formula mono" role="math">Jakość wyjaśnień = <Frac top="Σ punkty materiału · słowa autora w materiale" bottom="Σ słowa autora" /></div>;
  return (
    <div className="pk-formula mono" role="math">
      Śmiałość = <Frac top="tezy z szansą najwyżej 35% w dniu wypowiedzi" bottom="wszystkie sprawdzalne tezy" /> × 100%
    </div>
  );
}

/** Opis „Jak liczymy ten parametr” dla laika. `own` – opcjonalnie liczby konkretnego analityka. */
export function Explain({ k, own }: { k: MetricKey; own?: React.ReactNode }) {
  return (
    <div className="pk-explain">
      <Formula k={k} />
      {k === "jakosc" && (
        <>
          <p>
            Sam odsetek trafień nagradza mówienie rzeczy oczywistych: kto zapowiada, że „Putin wygra wybory”, trafia zawsze. Dlatego każdą tezę porównujemy
            z tym, <b>na ile była prawdopodobna w dniu, w którym padła</b>.
          </p>
          <ul className="pk-defs">
            <li><b>Szansa</b> (0–100%) – z jakim prawdopodobieństwem dobrze poinformowany obserwator oceniłby tezę w dniu pierwszej wypowiedzi: na podstawie ówczesnego konsensusu ekspertów, sondaży, rynków prognostycznych, oficjalnych planów i bazowej częstości podobnych zdarzeń – a nie tego, co wiemy dziś. Szanse szacuje osobne zlecenie, które dostaje tylko tezę, słowa autora i datę, bez wyniku i bez wyszukiwarki; tezy sprawdzone i chybione szacujemy dwa razy, niezależnie, i bierzemy średnią. Kto zna wynik, łatwo uznaje go potem za oczywisty. Model może jednak pamiętać część późniejszych wydarzeń, więc tego błędu nie da się usunąć całkowicie. Na stronie każdej predykcji pokazujemy ten kontekst i, gdzie się udało, źródło z tamtego czasu.</li>
            <li><b>Korekta szans</b> – szacowane szanse okazały się zbyt ostrożne: tezy, którym dawano 90%, sprawdzały się niemal zawsze. Przez to bezpieczne tezy dostawały punkty za darmo, a śmiałe traciły. Dlatego każdą szansę przeliczamy jednym wzorem, wspólnym dla wszystkich i dopasowanym do tez wszystkich analityków razem: 90% zmienia się w 96%, 70% w 77%, 50% zostaje, a 10% zmienia się w 4%. Na stronie predykcji podajemy też szansę sprzed korekty. Szanse są naszymi szacunkami i prawdopodobnie pozostają zbyt ostrożne, dlatego wynik służy przede wszystkim do porównywania analityków.</li>
            <li><b>Wynik</b> – 1, gdy teza się sprawdziła, 0, gdy chybiła. Teza bez ostatecznego rozstrzygnięcia, w której fakty wyraźnie idą w jedną stronę (kierunek zgodny lub niezgodny), liczy się tak samo, ale <b>z wagą ½</b>, bo kierunek łatwiej dopasować po fakcie. Obok pokazujemy też wynik z samych tez rozstrzygniętych.</li>
            <li><b>Ranga</b> – teza, o której jest cały materiał, mówi o analityku więcej niż zdanie rzucone przy okazji. Dlatego główna teza ma <b>wagę 2</b>, uzasadniona 1, a rzucona mimochodem <b>½</b>. Wagę rangi mnożymy przez wagę wyniku. Rangę nadaje oceniający, który nie zna autora ani wyniku; <Link href="/metodologia#ranga">zasady i ograniczenia</Link>.</li>
            <li><b>Tezy niesprawdzalne</b> – nie dają ani plusa, ani minusa, ale pokazujemy ich odsetek obok wyniku. Analityk, który mówi ogólnikami, jest oceniany tylko na nielicznych sprawdzalnych tezach – trzeba to widzieć. Odsetek liczymy z materiałów ocenionych w całości, wśród wszystkich ocenionych tez – także tych, na których wynik jeszcze czekamy, bo da się je sprawdzić, tylko później. Tak samo liczymy go dla analityka, książki i każdej dziedziny. Gdy z każdego materiału ocenialiśmy tylko prognozy wylosowane spośród sprawdzalnych, nie podajemy go, bo byłby zaniżony.</li>
            <li><b>Scenariusze</b> – jeśli kilka predykcji to szczegóły jednej wizji (np. przebieg tej samej wojny), łącznie ważą tyle, co jedna prognoza (średnia ich wag). Bez tego jeden trafny lub chybiony scenariusz liczyłby się wielokrotnie.</li>
            <li><b>Przedział niepewności</b> – liczony metodą bootstrap (4000 losowań z powtórzeniami spośród osobnych prognoz; tezy z jednego scenariusza losujemy razem), 90%. Gdy przedziały dwóch analityków się nakładają, różnicy między nimi nie uznajemy za rozstrzygniętą.</li>
          </ul>
          <p><b>Jak czytać wynik.</b> 0 pp – analityk trafia dokładnie tak często, jak można było oczekiwać. Wynik dodatni – trafia częściej, niż wynikało z ówczesnej wiedzy, czyli jego analiza wnosi informację. Ujemny – częściej się myli, niż wskazywałby zdrowy rozsądek.</p>
          <p className="pk-example"><b>Przykład.</b> Teza z szansą 20%, która się sprawdziła: +80 pp. Teza z szansą 95%, która się sprawdziła: +5 pp. Teza z szansą 90%, która chybiła: −90 pp. Średnia ważona tych różnic to przewaga analityka.</p>
          <p><b>Ślepa ocena.</b> Rozstrzygnięcia i szanse ustalano bez wiedzy, kto jest autorem tezy: prognozy różnych osób były przemieszane, a nazwiska usunięte. Otwarte i nierozstrzygalne predykcje nie wchodzą do wyniku.</p>
          <p><b>Tylko fakty.</b> O wyniku decydują zdarzenia z datą, oficjalne dane, dokumenty i wartości wskaźników. Opinie, komentarze i konsensus ekspertów, nawet powszechne, niczego nie rozstrzygają. Gdy brakuje faktu, który rozlicza tezę, zostaje ona otwarta albo nierozstrzygalna. Oceniający sprawdza też najmocniejszy argument faktyczny na rzecz tezy, ale bez wiedzy, czyja to teza.</p>
          <p><b>Czytamy jak zwykły czytelnik.</b> Tezę oceniamy w kontekście całej wypowiedzi. „Sprawdzona” i „chybiona” należą się zapowiedzi, o której fakty jasno mówią, że się spełniła albo nie; stopniowy trend dostaje „kierunek”. Samo „niewykluczone, że” nie jest ani trafieniem, ani pudłem, a pojedynczy przypadek nie przesądza o zjawisku.</p>
          <p><b>Terminy.</b> „Wkrótce” i „w najbliższych miesiącach” rozumiemy jako czas do około roku, „w najbliższych latach” jako około pięć lat. Niewielkie przekroczenie terminu, do jednej dziesiątej horyzontu, nie zmienia wyniku. Te reguły działają tak samo przy trafieniach i pudłach i są wspólne dla wszystkich analityków.</p>
        </>
      )}
      {k === "wyjasnienia" && (
        <>
          <p><b>{UWAGA_SUBIEKTYWNA}</b></p>
          <p>Kto dobrze tłumaczy swoje rozumowanie, uczy odbiorcę więcej niż ktoś, kto ma tylko dobrą intuicję. Dlatego w każdym materiale sprawdzamy, <b>jak autor uzasadnia swoje najważniejsze tezy</b>. Ta ocena nie zależy od tego, czy tezy się sprawdziły, i nie zmienia trafności.</p>
          <ol className="pk-crit">
            {explainCriteria.map(c => <li key={c.key}><b>{c.label}.</b> {c.question}</li>)}
          </ol>
          <ul className="pk-defs">
            <li><b>Punkty.</b> Z materiału wybieramy od jednej do czterech głównych tez, czyli te, którym autor poświęca najwięcej miejsca. Za każde kryterium teza dostaje 0, 10 albo 20 punktów. Liczba argumentów nie ma znaczenia: jeden dobry wystarczy.</li>
            <li><b>Wady.</b> Za błąd faktyczny, sprzeczność, błąd logiczny albo chaos, w którym nie da się odtworzyć toku rozumowania, odejmujemy 10 punktów, a za poważną wadę 20. Wada liczy się tylko wtedy, gdy potwierdzi ją osobna kontrola. Prognoza, która później się nie sprawdziła, nie jest wadą. Wynik tezy nie spada poniżej zera.</li>
            <li><b>Materiał.</b> Jego wynik to średnia z głównych tez. Książkę oceniamy rozdziałami.</li>
            <li><b>Analityk, źródło i książka.</b> To średnia z materiałów (w książce z rozdziałów) ważona liczbą słów autora. Godzinny wykład znaczy więcej niż krótki komentarz.</li>
            <li><b>Kto ocenia.</b> Model językowy czyta cały materiał i wypisuje tezy, wyjaśnienia i podejrzane miejsca. Potem w osobnym zleceniu, bez autora i tytułu, przyznaje punkty i sprawdza każdą wadę.</li>
          </ul>
          <p><b>Ograniczenia.</b> Nie oceniamy tekstów, w których autor ma mniej niż 500 słów. W dłuższych materiałach jest więcej miejsca na wyjaśnienia, więc zwykle dostają więcej punktów. Błędy faktyczne oznaczamy tylko wtedy, gdy obie kontrole są ich pewne, więc część na pewno umyka. Wynik pojedynczego materiału jest przybliżony: gdy 340 materiałów oceniliśmy dwa razy niezależnie, oceny różniły się średnio o 8 punktów. Ocen nie porównaliśmy jeszcze z ocenami ludzi, dlatego przy każdym materiale pokazujemy, z czego wynikają punkty.</p>
          <p className="pk-example"><b>Przykład.</b> Teza ma mocne fakty (20) i w pełni wyjaśniony mechanizm (20), wspomina o innej możliwości (10), ale brakuje w niej wiedzy ogólnej i sygnałów (0). Autor przeczy sobie w mniej ważnym miejscu (−10). Wynik: <b>40</b>.</p>
        </>
      )}
      {k === "czestotliwosc" && (
        <>
          <p>Mierzymy, <b>jaka część sprawdzalnych tez analityka była śmiała</b>. Zapowiedź czegoś, czego wszyscy się spodziewali, prawie nic nie wnosi; odważna, konkretna teza – dużo.</p>
          <ul className="pk-defs">
            <li><b>Śmiała teza</b> to taka, której w dniu wypowiedzi dawano najwyżej 35% szans. Szansę szacujemy tak samo jak przy <Link href="/metodologia#jakosc">trafności</Link>: osobno, bez wiedzy o wyniku.</li>
            <li>Liczymy tylko tezy <b>sprawdzalne</b> z materiałów przeczytanych w całości. Predykcje nierozstrzygalne (mgliste, bez sprawdzalnego skutku) nie wchodzą ani do licznika, ani do mianownika.</li>
            <li>Odsetek nie zależy od tego, ile materiału przeczytaliśmy ani w jakiej jest formie. Nie zmienia go też losowanie prognoz z długich materiałów, bo losujemy, nie znając szansy.</li>
            <li><b>Tempo</b> podajemy obok jako informację. Każda sprawdzalna predykcja dostaje punkty śmiałości = 1 − szansa (teza z szansą 20% daje 0,8 pkt, z szansą 95% – 0,05 pkt), szczegóły jednego scenariusza dzielą punkty między siebie, a sumę dzielimy przez liczbę słów analityka i mnożymy przez 100 000. W filmach słowa analityka = słowa transkrypcji × szacowany udział analityka w rozmowie.</li>
            <li>Do grudnia 2026 r. to tempo było głównym wynikiem. Okazało się jednak, że mierzy głównie formę materiału: w krótkim wywiadzie pada więcej prognoz na słowo niż w długim eseju, nagraniu albo książce, a teza powtarzana w wielu materiałach liczy się raz. Dlatego ranking układamy według odsetka.</li>
            <li>Śmiałość nie mówi, czy tezy się sprawdziły – od tego jest <Link href="/metodologia#jakosc">trafność</Link>. Razem pokazują, czy analityk mówi coś nieoczywistego i czy ma przy tym rację.</li>
          </ul>
          <p className="pk-example"><b>Przykład.</b> Analityk postawił 40 sprawdzalnych tez. Dziesięć z nich miało w dniu wypowiedzi najwyżej 35% szans. Wynik: 10 / 40 = <b>25%</b>.</p>
        </>
      )}
      {own}
    </div>
  );
}

export const metricTitle = (k: MetricKey) => metricInfo[k].label;
