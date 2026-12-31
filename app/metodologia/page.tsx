import Link from "next/link";
import { ArrowRight, BookOpen, Quote, Scale, TextSearch } from "lucide-react";
import { REPO, analysts, books, metricInfo, outcomeInfo, rankInfo } from "@/lib/dane";
import { ranks } from "@/lib/wyniki";
import { Badge, Crumbs, metricKeys, outcomeKeys } from "@/components/Widok";
import { Explain } from "@/components/Wzory";
import { Komentuj } from "@/components/Komentarze";
import { dk } from "@/lib/komentarz-cel";
import { ReadLink } from "@/components/MethodNav";
import { rules } from "@/lib/method";
import { examples } from "@/lib/examples";

export const metadata = { title: "Metodologia" };
export default function Page() {
  const first = analysts[0]?.id;
  const groups = [...new Set(rules.map(r => r.group))];
  const icons = [Scale, TextSearch, BookOpen];
  return (
    <>
      <Crumbs items={[{ href: "/", label: "Ranking" }, { label: "Metodologia" }]} />
      <h1>Metodologia</h1>
      <p className="pk-lead">
        Każdy analityk dostaje trzy oceny. Każda odpowiada na jedno pytanie i jest liczona prostym wzorem. Najważniejsza zasada: <b>tezę oceniamy na tle tego, co było wiadomo w dniu, w którym padła</b> – trafienie oczywistości jest warte mało, trafienie tezy, w którą mało kto wierzył, bardzo dużo. Poniżej skrót; pełny opis z liczbami konkretnego analityka znajdziesz na stronie jego oceny.
      </p>
      <section id="definicja" className="pk-section" {...dk({ label: "Co uznajemy za prognozę", entity: { type: "method", key: "definicja" }, kind: "question" })}>
        <div className="pk-h-row"><h2 className="pk-h2">Co uznajemy za prognozę</h2>
          <Komentuj cel={{ label: "Co uznajemy za prognozę", entity: { type: "method", key: "definicja" }, kind: "question" }} ikona /></div>
        <p>Prognoza to własne twierdzenie autora, że coś się wydarzy, nie wydarzy albo jest bardziej prawdopodobne niż inne możliwości. Dotyczy przyszłości, a nie tego, co już trwa, i da się ją sprawdzić na faktach.</p>
        <h3 className="pk-h3">Cztery testy</h3>
        <ol className="pk-crit">
          <li><b>Własna.</b> Autor podtrzymuje tezę w całym materiale. Cudze słowa, plany innych i teza, którą autor sam potem podważa, odpadają. Dlatego tezy z książek porównujemy z wnioskami z dalszych rozdziałów. Odpadają też ironia, żart i przedrzeźnianie cudzych opinii.</li>
          <li><b>Wskazuje wynik.</b> „Będzie”, „raczej”, „prawdopodobnie” wystarczą. „Może”, „grozi” i „niewykluczone” nie wskazują jednego wyniku.</li>
          <li><b>Wykracza poza stan obecny.</b> Sam opis tego, co już trwa, nie jest prognozą. Zapowiedź zmiany, utrzymania mimo próby albo końca jest prognozą.</li>
          <li><b>Sprawdzalna.</b> Da się nazwać fakt, który by ją obalił.</li>
        </ol>
        <ul className="pk-outcomes">
          <li><b>Prognoza</b><span>Przechodzi cztery testy i po rozstrzygnięciu wchodzi do wyniku.</span></li>
          <li><b>Warunkowa</b><span>„Jeśli X, to Y”. Liczy się tylko, gdy X zaszło.</span></li>
          <li><b>Możliwość</b><span>Autor dopuszcza wariant, ale go nie wskazuje. Nie wpływa na wynik.</span></li>
          <li><b>Opis</b><span>Stan obecny, cudza teza albo ogólna prawidłowość. Nie wpływa na wynik.</span></li>
        </ul>
        <p>Ze scenariuszy prognozą jest tylko wariant wskazany jako najbardziej prawdopodobny. Oczywistość i błędne uzasadnienie nie odbierają tezie miana prognozy. <a className="pk-inline" href={`${REPO}/blob/main/docs/definicja-prognozy.md`}>Pełna definicja i zasady kontroli</a>.</p>
      </section>
      {metricKeys.map(k => (
        <section key={k} id={k} className="pk-section" {...dk({ label: `Jak oceniamy: ${metricInfo[k].label}`, entity: { type: "method", key: k }, path: "components/Wzory.tsx", kind: "question" })}>
          <div className="pk-h-row"><h2 className="pk-h2">{metricInfo[k].label}</h2>
            <Komentuj cel={{ label: `Jak oceniamy: ${metricInfo[k].label}`, entity: { type: "method", key: k }, path: "components/Wzory.tsx", kind: "question" }} ikona /></div>
          <p className="pk-question">{metricInfo[k].question}</p>
          <Explain k={k} />
          {first && (
            <p className="pk-linkrow">
              Zobacz na przykładzie: {analysts.map(a => <Link key={a.id} href={`/analitycy/${a.id}/${k}`}>{a.name}</Link>)}
            </p>
          )}
        </section>
      ))}
      <section id="wyniki" className="pk-section" {...dk({ label: "Kategorie wyniku predykcji", entity: { type: "method", key: "wyniki" }, kind: "question" })}>
        <div className="pk-h-row"><h2 className="pk-h2">Sześć kategorii wyniku predykcji</h2>
          <Komentuj cel={{ label: "Kategorie wyniku predykcji", entity: { type: "method", key: "wyniki" }, kind: "question" }} ikona /></div>
        <ul className="pk-outcomes">
          {outcomeKeys.map(o => (
            <li key={o}>
              <Badge outcome={o} />
              <span>{outcomeInfo[o].desc}</span>
              <small>{["sprawdzona", "chybiona"].includes(o) ? "Wchodzi do trafności w całości." : o.startsWith("kierunek") ? "Wchodzi do trafności w połowie." : o === "otwarta" ? "Nie wchodzi do trafności." : "Nie wchodzi do trafności ani do śmiałości."}</small>
            </li>
          ))}
        </ul>
      </section>
      <section id="ranga" className="pk-section" {...dk({ label: "Ranga tezy", entity: { type: "method", key: "ranga" }, kind: "question" })}>
        <div className="pk-h-row"><h2 className="pk-h2">Ranga tezy: główna czy rzucona mimochodem</h2>
          <Komentuj cel={{ label: "Ranga tezy", entity: { type: "method", key: "ranga" }, kind: "question" }} ikona /></div>
        <p className="pk-question">Teza, której autor poświęcił cały odcinek, liczy się w trafności cztery razy mocniej niż zdanie wtrącone przy innym temacie.</p>
        <ul className="pk-outcomes">
          {ranks.map(r => <li key={r}><b>{rankInfo[r].label}</b><span>{rankInfo[r].desc}</span><small>Waga {rankInfo[r].waga}.</small></li>)}
        </ul>
        <p>Rangę nadaje model językowy na podstawie tytułu, cytatu z otoczeniem i innych prognoz z tego materiału, bez wiedzy o autorze i wyniku. Gdy teza padła kilka razy, liczy się najwyższa ranga. Wagi ustaliliśmy z góry, a nie dobraliśmy do wyników. Oceniający nie widzi całego materiału, więc granice bywają nieostre: gdy część tez oceniono drugi raz, ranga czasem różniła się o jeden stopień. Dlatego na stronie trafności każdego analityka podajemy też wynik bez rang.</p>
      </section>
      <section id="spor" className="pk-section" {...dk({ label: "Spór o każdą ocenę", entity: { type: "method", key: "spor" }, kind: "question" })}>
        <div className="pk-h-row"><h2 className="pk-h2">Spór o każdą ocenę</h2>
          <Komentuj cel={{ label: "Spór o każdą ocenę", entity: { type: "method", key: "spor" }, kind: "question" }} ikona /></div>
        <p className="pk-question">Przy każdym rozstrzygnięciu spisujemy argumenty za oceną, najmocniejszy zarzut przeciw niej i naszą odpowiedź. Znajdziesz je na stronie predykcji. Gdy zarzut okazuje się trafny, sprawdza go druga osoba i jeśli się z nim zgadza, ocena się zmienia, a na stronie zostaje ślad, jaka była wcześniej. Piszący nie wie, kto jest autorem prognozy.</p>
        <p>Wiele ocen przechodzi też weryfikację: kolejna osoba otwiera podane źródła, szuka drugiego, niezależnego i sprawdza, czy nie ma faktu przeciwnego. Zaczynamy od ocen, które stały na jednym źródle, i od prognoz nierozliczonych z braku danych. Gdy fakty dają inną ocenę, rozstrzyga jeszcze jedna osoba. Sprawdzone oceny mają na stronie predykcji datę weryfikacji.</p>
      </section>
      <section id="materialy" className="pk-section" {...dk({ label: "Jakie materiały oceniamy", entity: { type: "method", key: "materialy" }, kind: "question" })}>
        <div className="pk-h-row"><h2 className="pk-h2">Jakie materiały oceniamy</h2>
          <Komentuj cel={{ label: "Jakie materiały oceniamy", entity: { type: "method", key: "materialy" }, kind: "question" }} ikona /></div>
        <p>Dążymy do tego, by wynik każdego analityka opierał się na około 200 rozliczonych prognozach, po równo z czterech okresów (do 2018 r., 2019–2021, 2022–2023 i od 2024 r.). To cel, a nie limit: gdy w okresie brakuje rozliczonych prognoz, oceniamy wszystkie przeczytane materiały, które pasują typem. Kto w którymś okresie nie publikował, ma ich więcej z pozostałych. Bierzemy tylko teksty i nagrania sprzed co najmniej pół roku, żeby prognozy miały czas się rozstrzygnąć.</p>
        <p>Wybieramy poważne analizy z głównej dziedziny danej osoby. Pomijamy żarty, recenzje, debaty wielu osób i sprawy poboczne. Z długiego materiału losujemy najwyżej 10 prognoz, zanim ktokolwiek sprawdzi, czy się spełniły. Nie wszyscy mają już komplet; co jest w analizie, a czego nie ma, pokazuje sekcja „Co analizujemy” na stronie analityka. <a className="pk-inline" href={`${REPO}/blob/main/docs/standard-materialow.md`}>Pełny opis standardu</a>.</p>
        <p>Na stronie głównej są też <Link className="pk-inline" href="/#zrodla">źródła</Link>: własne kanały, blogi i książki analityków, z których mamy co najmniej 20 ocenionych prognoz. Redakcji i kanałów z wieloma gośćmi nie oceniamy, bo znamy z nich tylko wypowiedzi kilku osób. Wynik źródła liczymy tak samo jak wynik analityka. Prognozę powtórzoną w kilku miejscach przypisujemy temu, w którym padła najpierw.</p>
      </section>
      {books.length > 0 && <section id="ksiazki" className="pk-section" {...dk({ label: "Jak oceniamy książki", entity: { type: "method", key: "ksiazki" }, kind: "question" })}>
        <div className="pk-h-row"><h2 className="pk-h2">Jak oceniamy książki</h2>
          <Komentuj cel={{ label: "Jak oceniamy książki", entity: { type: "method", key: "ksiazki" }, kind: "question" }} ikona /></div>
        <p>Książkę czytamy całą, akapit po akapicie, i zapisujemy każdą prognozę razem z pełnymi akapitami, w których padła. Osobna kontrola sprawdza, czy z tych akapitów naprawdę wynika, że autor to zapowiedział; rozważania typu „gdyby…”, opisy stanu obecnego i oczywistości odpadają. Potem predykcje przechodzą tę samą ślepą ocenę co wszystkie inne: oceniający nie zna autora ani tytułu.</p>
        <p>Książka ma własne oceny i <Link className="pk-inline" href="/#zrodla">własną kartę wśród źródeł</Link>, a jej predykcje wchodzą też do oceny autora. Jeśli autor postawił tę samą tezę również w artykule lub filmie, w jego ocenie liczy się ona raz, z datą pierwszej wypowiedzi.</p>
      </section>}
      <section id="pierwszy-etap" className="pk-section">
        <h2 className="pk-h2">Zasady i badania z pierwszego etapu</h2>
        <p>Zaczęliśmy od przeglądu samych artykułów. Te opisy pokazują, skąd wzięły się dzisiejsze reguły. Gdy coś różni się od zasad powyżej, obowiązują zasady powyżej.</p>
      </section>
      <section className="guideLead"><div><h2>Jak oceniliśmy artykuły</h2><p>Od przeszukania archiwów przez sprawdzenie autorstwa aż do oceny konkretnej tezy i datowania jej brzmienia.</p></div><ReadLink href="/metodologia/kwerenda">Zakres tamtej analizy</ReadLink></section>
<p><Link className="readLink" href="/metodologia/audyt">Audyt 60 wylosowanych artykułów · wyniki, cytaty i rozbieżności →</Link></p>
      <div className="guideGroups">
        {groups.map((g, i) => {
          const Icon = icons[i];
          return (
            <section key={g} className="panel ruleGroup">
              <Icon size={20} />
              <h2>{g}</h2>
              {rules
                .filter((r) => r.group === g)
                .map((r) => (
                  <Link key={r.slug} href={"/metodologia/" + r.slug}>
                    {r.title}
                    <ArrowRight size={14} />
                  </Link>
                ))}
            </section>
          );
        })}
      </div>
      <section className="panel articlePanel">
        <h2>Jak odczytaliśmy prawdziwe wypowiedzi</h2>
        <p>
          Dwa przykłady z audytu archiwalnego. Każdy prowadzi do oryginalnego
          zdania i uzasadnienia werdyktu. Oba pochodzą z wcześniejszej próby podwójnego kodowania.
        </p>
        <div className="exampleLinks">
          {examples.map((e) => (
            <Link key={e.id} href={"/metodologia/przyklady/" + e.id}>
              <Quote size={18} />
              <div>
                <small>
                  {e.person} · {e.date}
                </small>
                <strong>{e.label}</strong>
              </div>
              <ArrowRight size={16} />
            </Link>
          ))}
        </div>
      </section>
      <div className="guideEnd">
        <BookOpen size={20} />
        <div>
          <h2>Pełna metodologia i badania</h2>
          <p>
            Instrukcja redakcyjna, obliczenia, literatura i wyniki kolejnych
            prób.
          </p>
        </div>
        <ReadLink href="/metodologia/podrecznik">Czytaj na stronie</ReadLink>
      </div>
    </>
  );
}
