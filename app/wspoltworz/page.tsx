import Link from "next/link";
import { Crumbs } from "@/components/Widok";
import { REPO } from "@/lib/dane";

export const metadata = { title: "Współtwórz", description: "Predyktor to projekt otwartoźródłowy. Dodaj kolejnego analityka na własnej subskrypcji Claude lub ChatGPT." };

export default function Page() {
  return (
    <div className="pk-page">
      <Crumbs items={[{ href: "/", label: "Ranking" }, { label: "Współtwórz" }]} />
      <section className="pk-hero">
        <h1>Dodaj analityka, którego chcesz sprawdzić</h1>
        <p>
          Predyktor to publiczny projekt otwartoźródłowy. Kod, dane, zasady oceny i uzasadnienie każdej oceny są
          w <a href={REPO} target="_blank" rel="noreferrer">repozytorium na GitHubie</a>. Nikt nie płaci za miejsce w rankingu, a każdą ocenę można zakwestionować.
        </p>
        <div className="pk-actions">
          <a className="pk-btn solid" href={REPO} target="_blank" rel="noreferrer">Otwórz repozytorium</a>
          <a className="pk-btn" href={REPO + "/issues/new/choose"} target="_blank" rel="noreferrer">Zaproponuj analityka</a>
        </div>
      </section>

      <h2 className="pk-h2">Jedno polecenie, Twoja subskrypcja</h2>
      <p className="pk-text">
        Wystarczy subskrypcja Claude (przez <a href="https://claude.com/claude-code" target="_blank" rel="noreferrer">Claude Code</a>) albo
        ChatGPT (przez <a href="https://github.com/openai/codex" target="_blank" rel="noreferrer">Codex CLI</a>). Nie potrzebujesz klucza API ani umiejętności programowania.
      </p>
      <pre className="pk-code" tabIndex={0}>{`git clone ${REPO}.git\ncd predyktor\npython3 scripts/nowy_analityk.py "Imię Nazwisko"`}</pre>
      <p className="pk-text">Pracę możesz przerwać w dowolnej chwili. To samo polecenie podejmie ją tam, gdzie się skończyła, także po wyczerpaniu limitu subskrypcji.</p>

      <h2 className="pk-h2">Co zrobi skrypt</h2>
      <ol className="pk-text">
        <li><b>Znajdzie materiały</b> z różnych lat, dobrane bez patrzenia na to, czy prognozy się sprawdziły. Zanim je pobierze, pokaże Ci listę.</li>
        <li><b>Przeczyta je w całości</b> i wypisze każdą wypowiedź o przyszłości. Cytat, którego nie ma słowo w słowo w tekście, odrzuca.</li>
        <li><b>Połączy wypowiedzi w predykcje</b>, żeby ta sama teza nie liczyła się wiele razy.</li>
        <li><b>Oceni je na ślepo</b>: oceniający nie wie, czyje to prognozy, a rozlicza je wyłącznie faktami ze źródłem. Wśród nowych tez są już ocenione tezy kontrolne, które sprawdzają samego oceniającego.</li>
        <li><b>Oszacuje szanse</b> każdej tezy w dniu, w którym padła. Robi to osobne zlecenie, które nie zna wyniku.</li>
        <li><b>Pokaże wynik u Ciebie</b>, a za Twoją zgodą wyśle go jako pull request. Po przejrzeniu analityk pojawi się na stronie.</li>
      </ol>

      <h2 className="pk-h2">Zasady</h2>
      <ul className="pk-text">
        <li>Oceniamy tylko osoby, które publicznie i pod nazwiskiem stawiają prognozy. Oceny dotyczą wypowiedzi, nie ludzi.</li>
        <li>O wyniku decydują fakty i twarde dane, nie opinie. Dla wszystkich obowiązują <Link href="/jak-oceniamy">te same reguły</Link>.</li>
        <li>Nie omijamy paywalli ani blokad. Pełne teksty zostają na Twoim komputerze, a do repozytorium trafiają krótkie cytaty z kontekstem i link do wydawcy.</li>
      </ul>
      <p className="pk-text">Możesz też pomóc bez instalowania czegokolwiek: przy każdej ocenie jest przycisk „Kwestionuję ocenę”. Uwaga z linkiem do źródła jest dla nas najcenniejsza.</p>
    </div>
  );
}
