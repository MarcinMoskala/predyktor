import { Komentuj } from "@/components/Komentarze";
import { fmt } from "@/components/Widok";
import { dk } from "@/lib/komentarz-cel";
import { dateLabel, periods, REPO, type Analyst, type CoverageRow, type KnownList } from "@/lib/dane";
import { odmiana } from "@/lib/tekst";

const TYPY_DOMYSLNE = "żarty, recenzje, debaty wielu osób i tematy spoza głównej dziedziny"; // gdy profil nie podaje własnych
const suma = (xs: number[]) => xs.reduce((a, b) => a + b, 0);

function Komorka({ read, withForecasts, graded }: Pick<CoverageRow, "read" | "withForecasts" | "graded">) {
  return <td>{read ? <><b className="mono">{fmt(read)}</b><small><span>z prognozami </span>{fmt(withForecasts)}</small><small><span>ocenione </span>{fmt(graded)}</small></> : <span className="pk-muted" aria-label="brak">–</span>}</td>;
}

function Wiersz({ w }: { w: CoverageRow }) {
  return <tr><th scope="row">{w.label}</th><td className="pk-zakres-podpisy" aria-hidden><b>przeczytane</b><small>z prognozami</small><small>ocenione</small></td>{w.periods.map(([read, withForecasts, graded], i) => <Komorka key={i} read={read} withForecasts={withForecasts} graded={graded} />)}<Komorka read={w.read} withForecasts={w.withForecasts} graded={w.graded} /></tr>;
}

function Nieprzeczytane({ s }: { s: KnownList }) {
  const zostalo = s.known - s.read, kiedy = `spis z ${dateLabel(s.date, true)}`;
  return s.what === "nagrania"
    ? <li><b>Nieprzeczytane nagrania:</b> {fmt(zostalo)} z {fmt(s.known)} na kanale {s.name} ({kiedy}).{s.note && ` ${s.note}`}</li>
    : <li><b>Nieprzeczytane teksty:</b> {fmt(zostalo)} z {fmt(s.known)} znalezionych w całości{s.partial ? `, a ${fmt(s.partial)} ${odmiana(s.partial, "kolejny jest znany", "kolejne są znane", "kolejnych jest znanych")} tylko z fragmentu lub opisu` : ""} ({kiedy}).</li>;
}

/** Co z dorobku analityka jest w analizie, a co nie: rodzaj materiału i okres. Liczby liczy scripts/zbuduj.py (pokrycie). */
export default function CoAnalizujemy({ a }: { a: Analyst }) {
  const { rows, known, exceptions, places } = a.coverage;
  const razem: CoverageRow = {
    label: "Razem", kind: "article", own: false, read: suma(rows.map(r => r.read)), withForecasts: suma(rows.map(r => r.withForecasts)), graded: suma(rows.map(r => r.graded)), undated: suma(rows.map(r => r.undated)),
    periods: periods.map((_, i) => [suma(rows.map(r => r.periods[i][0])), suma(rows.map(r => r.periods[i][1])), suma(rows.map(r => r.periods[i][2]))]),
  };
  const puste = periods.filter((_, i) => !razem.periods[i][0]);
  const cel = { label: `Co analizujemy – ${a.name}`, entity: { type: "materials", key: a.id, parentKey: a.id }, path: "docs/standard-materialow.md", kind: "question" as const };
  return (
    <section id="materialy" className="pk-kotwica" {...dk(cel)}>
      <div className="pk-h-row"><h2 className="pk-h2">Co analizujemy</h2><Komentuj cel={cel} ikona /></div>
      <h3 className="pk-h3 pk-zakres-h">Włączone</h3>
      <table className="pk-table pk-zakres">
        <thead><tr><th scope="col">Rodzaj materiału</th>{periods.map(p => <th key={p} scope="col">{p}</th>)}<th scope="col">Razem</th></tr></thead>
        <tbody>{rows.map(w => <Wiersz key={w.label} w={w} />)}</tbody>
        {rows.length > 1 && <tfoot><Wiersz w={razem} /></tfoot>}
      </table>
      <p className="pk-fine">
        Duża liczba to przeczytane materiały. „Z prognozami” to te, w których autor coś zapowiada, a „ocenione” to te, z których co najmniej jedna prognoza liczy się do trafności. Nie oceniamy wszystkich, żeby każdego analityka mierzyć na podobnej próbie: o wyborze decyduje losowanie. Odpadają też prognozy zbyt ogólne, by je sprawdzić, i te, które jeszcze czekają na rozstrzygnięcie.
        {razem.undated > 0 && ` ${fmt(razem.undated)} ${odmiana(razem.undated, "materiał nie ma", "materiały nie mają", "materiałów nie ma")} ustalonej daty, więc ${odmiana(razem.undated, "jest", "są", "jest")} tylko w kolumnie „Razem”.`}
      </p>
      {places.length > 0 && <p className="pk-fine"><b>Najczęstsze redakcje i cudze kanały:</b> {places.map(m => `${m.name} (${fmt(m.read)})`).join(", ")}. W nawiasie jest liczba przeczytanych materiałów.</p>}
      {a.scope && <p className="pk-fine">{a.scope}</p>}
      <h3 className="pk-h3">Poza analizą</h3>
      <ul className="pk-poza">
        <li><b>Pomijane typy:</b> {a.outside?.types ?? TYPY_DOMYSLNE}.{exceptions > 0 && ` W wyniku ${odmiana(exceptions, "został", "zostały", "zostało")} ${exceptions} ${odmiana(exceptions, "taki materiał", "takie materiały", "takich materiałów")} sprzed ustalenia tej zasady.`}</li>
        {(puste.length > 0 || a.outside?.periods) && <li><b>{puste.length ? "Okresy bez materiałów" : "Luki"}:</b> {puste.length > 0 && `${puste.join(", ")}. `}{a.outside?.periods}</li>}
        {known.map(s => <Nieprzeczytane key={s.what + s.name} s={s} />)}
        {rows.some(r => r.kind === "video") && !known.some(s => s.what === "nagrania") && <li><b>Pozostałe nagrania:</b> nie ma ich pełnego spisu, więc nie wiadomo, ile jeszcze zostało.</li>}
        <li><b>Ostatnie pół roku:</b> nowe materiały na ogół czekają z oceną, żeby prognozy miały czas się rozstrzygnąć.</li>
      </ul>
      <p className="pk-fine"><a href={`${REPO}/blob/main/docs/standard-materialow.md`} target="_blank" rel="noreferrer">Jak wybieramy materiały</a></p>
    </section>
  );
}
