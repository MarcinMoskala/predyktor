import Link from "next/link";
import { Crumbs } from "@/components/Widok";
import { REPO } from "@/lib/dane";

export const metadata = { title: "Współtwórz", description: "Jak zacząć, pogłębić i sprawdzić analizę prognoz wybranej osoby: dwa skrypty, które działają na Twojej subskrypcji Claude albo ChatGPT." };

const Kod = ({ children }: { children: string }) => <pre className="pk-code" tabIndex={0}>{children}</pre>;

function Opcje({ naglowek, wiersze }: { naglowek: [string, string]; wiersze: [string, string][] }) {
  return (
    <div className="pk-scroll pk-cala pk-opcje">
      <table className="pk-table">
        <thead><tr><th>{naglowek[0]}</th><th>{naglowek[1]}</th></tr></thead>
        <tbody>{wiersze.map(([a, b]) => <tr key={a}><td><code>{a}</code></td><td>{b}</td></tr>)}</tbody>
      </table>
    </div>
  );
}

export default function Page() {
  return (
    <div className="pk-page">
      <Crumbs items={[{ href: "/", label: "Ranking" }, { label: "Współtwórz" }]} />
      <section className="pk-hero">
        <h1>Zbadaj analityka albo sprawdź naszą analizę</h1>
        <p>
          Są do tego dwa skrypty. Pierwszy zaczyna lub pogłębia analizę, drugi sprawdza, czy zrobiono ją dobrze, i szuka wniosków.
          Oba działają na Twojej subskrypcji Claude albo ChatGPT, bez klucza API i bez programowania.
        </p>
        <div className="pk-actions">
          <a className="pk-btn solid" href="#badaj">Zacznij lub pogłęb analizę</a>
          <a className="pk-btn solid" href="#sprawdz">Sprawdź analizę</a>
          <a className="pk-btn" href={REPO} target="_blank" rel="noreferrer">Repozytorium na GitHubie</a>
        </div>
      </section>

      <section className="pk-krok" id="przygotowanie">
        <h2 className="pk-h2">1. Przygotuj komputer (raz)</h2>
        <p className="pk-text">
          Potrzebujesz Pythona 3.10 lub nowszego i jednego z dwóch narzędzi, zalogowanego do Twojej subskrypcji: <a href="https://claude.com/claude-code" target="_blank" rel="noreferrer">Claude Code</a> albo <a href="https://github.com/openai/codex" target="_blank" rel="noreferrer">Codex CLI</a> dla ChatGPT.
          Do filmów z YouTube doinstaluj <a href="https://github.com/yt-dlp/yt-dlp" target="_blank" rel="noreferrer">yt-dlp</a> i Node.js.
        </p>
        <Kod>{`git clone ${REPO}.git\ncd predyktor`}</Kod>
      </section>

      <section className="pk-krok" id="badaj">
        <h2 className="pk-h2">2. Zacznij albo pogłęb analizę</h2>
        <p className="pk-text">Polecenie jest to samo dla nowej osoby i dla kogoś, kto już jest w rankingu. W drugim przypadku skrypt pominie to, co już przeczytano, i dołoży nowe materiały.</p>
        <Kod>{`python3 scripts/badaj.py "Imię Nazwisko"`}</Kod>
        <p className="pk-text">Zanim cokolwiek pobierze, pokaże listę materiałów i zapyta o zgodę. Sprawdź wtedy, czy to właściwa osoba i jej własne słowa.</p>

        <h3 className="pk-h3">Tylko z wybranego źródła</h3>
        <p className="pk-text">Dopisz <code>--zrodlo</code>, a skrypt weźmie materiały tylko stamtąd:</p>
        <Opcje naglowek={["--zrodlo", "Co przeanalizuje"]} wiersze={[
          ["https://www.youtube.com/@kanal", "filmy z tego kanału YouTube"],
          ["https://jego-blog.pl", "teksty z tej strony: bloga, portalu albo gazety"],
          ["https://gazeta.pl/wywiad", "jeden artykuł albo jeden film"],
          ["linki.txt", "własną listę adresów, po jednym w wierszu"],
          ["ksiazka.epub", "całą książkę; dodaj też --tytul, --data (pierwsze wydanie) i --adres (strona wydawcy)"],
        ]} />
        <Kod>{`python3 scripts/badaj.py "Imię Nazwisko" --zrodlo https://www.youtube.com/@kanal --od 2022`}</Kod>

        <h3 className="pk-h3">Inne ustawienia</h3>
        <Opcje naglowek={["Opcja", "Działanie"]} wiersze={[
          ["--od 2022 --do 2023", "tylko materiały z tych lat"],
          ["--temat \"wojna w Ukrainie\"", "tylko ten temat"],
          ["--materialow 10", "ile nowych materiałów (domyślnie 25)"],
          ["--silnik codex", "ChatGPT zamiast Claude, gdy masz oba narzędzia"],
          ["--rownolegle 4", "więcej zleceń naraz: szybciej, ale limit subskrypcji też znika szybciej"],
        ]} />

        <h3 className="pk-h3">Co się dzieje po drodze</h3>
        <ol className="pk-text">
          <li><b>Czytanie.</b> Materiały są czytane w całości, a każda wypowiedź o przyszłości trafia na listę z dosłownym cytatem.</li>
          <li><b>Łączenie.</b> Ta sama teza powtórzona w kilku miejscach liczy się raz.</li>
          <li><b>Ślepa ocena.</b> Oceniający nie wie, czyje to prognozy, i rozlicza je tylko faktami ze źródłem. Drugi ocenia je osobno, a przy różnicy zdań rozstrzyga trzeci.</li>
          <li><b>Szanse.</b> Ktoś, kto nie zna wyniku, szacuje, jak prawdopodobna była teza w dniu, w którym padła.</li>
        </ol>
        <p className="pk-text">Przy 25 materiałach trwa to zwykle od pół godziny do kilku godzin. Możesz przerwać w każdej chwili, także po wyczerpaniu limitu: to samo polecenie podejmie pracę tam, gdzie się skończyła.</p>
      </section>

      <section className="pk-krok" id="sprawdz">
        <h2 className="pk-h2">3. Sprawdź analizę i pogłęb wnioski</h2>
        <p className="pk-text">Możesz sprawdzić własną analizę albo dowolną z naszych. Zacznij od stanu i małej próby, bo to odpowiada na pytanie, czy pracę wykonano dobrze:</p>
        <Kod>{`python3 scripts/zweryfikuj.py "Imię Nazwisko" --raport\npython3 scripts/zweryfikuj.py "Imię Nazwisko" --probka 30`}</Kod>
        <ul className="pk-text">
          <li><code>--raport</code> pokazuje, ile jest materiałów i prognoz oraz co już sprawdzono. Nie zużywa subskrypcji.</li>
          <li><code>--probka 30</code> sprawdza 30 losowych prognoz od nowa i podaje, ile tez nie zgadza się z cytatem i ile ocen wyszło inaczej. Niczego nie zmienia.</li>
        </ul>
        <p className="pk-text">Pełne sprawdzenie poprawia znalezione błędy:</p>
        <Kod>{`python3 scripts/zweryfikuj.py "Imię Nazwisko"`}</Kod>
        <Opcje naglowek={["Krok (--krok)", "Co robi"]} wiersze={[
          ["wiernosc", "dwie osobne kontrole porównują każdą tezę z wypowiedzią: czy to naprawdę zapowiedź i czy jest tak samo stanowcza"],
          ["ocena", "druga ślepa ocena, a przy innym wyniku rozjemca"],
          ["spory", "przy każdej ocenie zapisuje argumenty za, najmocniejszy zarzut i odpowiedź; trafny zarzut zmienia ocenę"],
          ["wnioski", "szuka wzorców: w czym autor trafia i jaki błąd powtarza, zawsze z listą prognoz za i przeciw"],
        ]} />
        <p className="pk-text">Bez <code>--krok</code> wykona wszystkie po kolei i pominie to, co już sprawdzono. <code>--zrodlo</code> zawęża sprawdzanie do jednego kanału, portalu albo tytułu. Oceny zmienia dopiero zgoda drugiej, niezależnej kontroli.</p>
      </section>

      <section className="pk-krok" id="wyslij">
        <h2 className="pk-h2">4. Obejrzyj wynik i wyślij</h2>
        <Kod>{`npm ci && npm run dev`}</Kod>
        <p className="pk-text">Otwórz <code>localhost:3000</code> i przejrzyj kilka losowych prognoz: czy teza zgadza się z cytatem i czy źródło naprawdę ją rozlicza. Potem wyślij pracę do nas (potrzebny jest <a href="https://cli.github.com" target="_blank" rel="noreferrer">GitHub CLI</a>):</p>
        <Kod>{`python3 scripts/badaj.py "Imię Nazwisko" --wyslij`}</Kod>
        <p className="pk-text">Skrypt pokaże, co wysyła, i poprosi o zgodę. Po przejrzeniu zmiany pojawią się na stronie.</p>
      </section>

      <section className="pk-krok" id="zasady">
        <h2 className="pk-h2">Zasady</h2>
        <ul className="pk-text">
          <li>Oceniamy tylko osoby, które publicznie i pod nazwiskiem stawiają prognozy. Oceny dotyczą wypowiedzi, nie ludzi.</li>
          <li>Nie wybieraj materiałów po tym, czy prognoza się sprawdziła. To zafałszowałoby wynik.</li>
          <li>O wyniku decydują fakty i twarde dane, nie opinie. Dla wszystkich obowiązują <Link href="/metodologia">te same reguły</Link>.</li>
          <li>Skrypty nie omijają paywalli ani blokad. Pełne teksty zostają na Twoim komputerze, a do nas trafiają krótkie cytaty z kontekstem i link do wydawcy.</li>
        </ul>
        <p className="pk-text">
          Możesz też pomóc bez instalowania czegokolwiek: przy każdej ocenie jest przycisk „Kwestionuję ocenę”, a osobę do zbadania <a href={REPO + "/issues/new/choose"} target="_blank" rel="noreferrer">zaproponujesz na GitHubie</a>.
        </p>
      </section>
    </div>
  );
}
