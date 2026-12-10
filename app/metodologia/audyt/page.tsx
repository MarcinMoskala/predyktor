import Link from "next/link";
import { readFileSync } from "node:fs";
import path from "node:path";
import { Heading } from "@/components/UI";
import { type Audit, type ArchiveCase } from "@/lib/audit-types";
const archiveLabels:Record<string,string>={
 "wojczal-referendum-kurdystan-2017":"Wojczal · referendum w Kurdystanie",
 "wojczal-hiszpania-wczesniejsze-wybory":"Wojczal · wcześniejsze wybory w Hiszpanii",
 "dymek-pensylwania-usa-2020":"Dymek · Pensylwania a wybory w USA",
 "wojczal-hiszpania-centroprawica":"Wojczal · przejęcie rządu przez centroprawicę",
 "wojczal-indie-pakistan-2019-eskalacja":"Wojczal · zakres kryzysu indyjsko-pakistańskiego",
 "wojczal-katalonia-reakcja-madrytu":"Wojczal · warunkowa zapowiedź reakcji Madrytu",
};
export const metadata={title:"Pełna lektura 60 artykułów"};
function read<T>(file:string):T { return JSON.parse(readFileSync(path.join(process.cwd(),"korpus","audyt60",file),"utf8")) as T; }
export default function Page(){
  const audit=read<Audit>("wyniki.json"), recovery=read<ArchiveCase[]>("odzysk.json");
  const other=read<ArchiveCase[]>("feedly-inne.json");
  const count=audit.cases.filter(c=>c.status==="nowa").length;
  return <><Link className="back" href="/metodologia">← Metodologia</Link>
    <Heading title="Co pominął wcześniejszy przegląd?" desc="Dwóch recenzentów AI osobno przeczytało te same 60 pełnych artykułów. Dopiero po zamknięciu obu odczytów porównaliśmy wskazania z zamrożonym rejestrem."/>
    <section className="panel articlePanel"><h2>Nowe rozliczalne prognozy na 10 artykułów · {(count/6).toLocaleString("pl-PL",{maximumFractionDigits:2})}</h2>
      <p>{count} wcześniej pominiętych tez w 60 publikacjach. Rozliczalność oznacza, że wiadomo, jakie zdarzenie i w jakim okresie trzeba sprawdzić. Uznanie trafienia lub chybienia wymaga jeszcze osobnych dowodów.</p>
      <div className="tableScroll"><table><thead><tr><th>Autor</th><th>Pełne teksty</th><th>Teksty bez karty przed audytem</th><th>Nowe rozliczalne</th><th>Na 10 tekstów</th></tr></thead><tbody>
      {audit.authors.map(a=><tr key={a.name}><td>{a.name}</td><td>{a.articles}</td><td>{a.without}</td><td>{a.new}</td><td>{(10*a.new/a.articles).toLocaleString("pl-PL")}</td></tr>)}</tbody></table></div>
      <p>{audit.conclusion}</p></section>
    <section className="panel articlePanel"><h2>Jak dobraliśmy i przeczytaliśmy próbę</h2><p>Losowanie objęło 513 pozycji z datą najpóźniej 1 grudnia 2021 r. Dla każdej osoby uporządkowaliśmy artykuły po dacie, podzieliliśmy je na cztery możliwie równe części i wylosowaliśmy po pięć z każdej części. Cztery wylosowane pozycje były komentarzami z linkiem. Obaj recenzenci przeczytali również wskazane przez Wojczala pełne teksty. Każdą z tych publikacji liczymy raz. Pełne teksty obejmują łącznie 131 333 słowa, liczone po białych znakach. Każda dwudziestka miała zawierać publikacje z kartami i bez nich. W równym stopniu reprezentujemy trzech autorów, choć napisali różne liczby tekstów.</p>
      <p>Recenzenci znali autora, tytuł, datę i tekst. Każdy zapisał cytaty, przewidywane zdarzenia, terminy i zastrzeżenia. Porównanie sprawdza sens tezy u tego samego autora także w innych artykułach. Artykuł dostępny bezpłatnie i odsyłacz do niego mogły osobno znaleźć się w ramie. To dodatkowe ograniczenie, gdybyśmy chcieli uogólnić częstość na cały dorobek. Obaj recenzenci korzystali z tej samej rodziny modeli i mogą wspólnie przeoczyć tę samą prognozę.</p><p>{audit.agreement}</p></section>
    <section className="panel articlePanel"><h2>Jak rozstrzygamy spory o interpretację</h2><ol>
      <li><b>Oddziel zapowiedź instytucji od oceny autora.</b> Ustal, kto pierwszy podał plan i czy autor przewiduje jego realizację własnymi słowami. Przytoczenie harmonogramu samo nie pozwala przypisać trafienia.</li>
      <li><b>Poszukaj testu w sąsiednich akapitach.</b> Kadencja, data głosowania lub wygaśnięcie kontraktu mogą wyznaczyć okres. Rok w tytule nie zamyka wszystkich opisanych procesów, szczególnie gdy autor zaznacza niepewność terminu.</li>
      <li><b>Dla liczby ustal jednostkę i moment pomiaru.</b> Stan niewypłaconych zwrotów VAT 31 grudnia i suma zwrotów wstrzymanych od stycznia do grudnia odpowiadają na różne pytania. Gdy autor pisze „około”, podajemy różnicę w jego jednostkach i pokazujemy źródło pomiaru.</li>
      <li><b>Sprawdź, kiedy utrwalono dokładne słowa.</b> W pełnym kanale RSS może przetrwać wcześniejsza wersja niż w zwykłym archiwum stron. Trzeba porównać tekst, czas ostatniej aktualizacji rekordu i najwcześniejszy publiczny sygnał wyniku.</li>
    </ol><p>Trzy nowe werdykty końcowe w 60 artykułach to 0,5 werdyktu na 10 artykułów. Wliczenie pomiaru VAT daje cztery nowe tezy z jednoznacznym wynikiem liczbowym lub końcowym. Odzyskane werdykty wcześniej istniejących kart rozliczamy osobno.</p></section>
    <section className="panel articlePanel"><h2>Decyzje po porównaniu odczytów</h2><p>Każdy wpis wyjaśnia, czy da się określić test, skąd wynika termin oraz czy wcześniej istniała karta tej samej tezy. A i B oznaczają niezależne odczyty.</p>
      <div className="auditList">{audit.cases.map((c,i)=><details key={i}><summary>{c.label} · {c.title}</summary><p>{c.person} · {c.by}</p><blockquote>{c.quote}</blockquote><p>{c.why}</p><p><a className="readLink" href={c.url}>Artykuł ↗</a>{c.sources?.map((url,j)=><span key={url}> · <a className="readLink" href={url}>Dokument {j+1} ↗</a></span>)}{c.card && <> · <Link className="readLink" href={"/prognozy/"+c.card}>Karta prognozy →</Link></>}</p></details>)}</div></section>
    <section className="panel articlePanel"><h2>Datowanie cytatów sprzed wyniku</h2><p>Trzy wskazane sprawy i dodatkowe wypowiedzi sprawdzone w tym samym archiwum.</p>{[...recovery,...other].map(r=><details key={r.id}><summary>{archiveLabels[r.id] || r.id}</summary><p>{r.detail}</p><ul>{r.sources.map((s,i)=><li key={i}><a className="readLink" href={s.url}>{s.note} ↗</a></li>)}</ul><Link className="readLink" href={"/prognozy/"+r.id}>Karta prognozy →</Link></details>)}</section>
    <section className="panel articlePanel"><h2>Wykaz 60 przeczytanych publikacji</h2>
      <div className="auditList">{audit.articles.map(a=><details key={a.id}><summary>{a.person} · {a.date} · {a.title}</summary>
        <p>{a.registered?"Wcześniej z kartą.":"Wcześniej bez karty."} <a className="readLink" href={a.url}>Publikacja źródłowa ↗</a></p>
        {a.readings.map((r,i)=><details key={i}><summary>Odczyt {i===0?"A":"B"} · wskazania {r.claims.length}</summary><p>{r.note}</p>{r.claims.map((c,j)=><div key={j}><h4>{c.event}</h4><blockquote>{c.quote}</blockquote><p>{c.horizon} {c.test}</p><p>Recenzent uznał tezę za {c.testable?"rozliczalną":"nierozliczalną"}.</p></div>)}</details>)}</details>)}</div>
    </section></>;
}
