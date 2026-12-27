import Link from "next/link";
import { Komentuj } from "@/components/Komentarze";
import { dk } from "@/lib/komentarz-cel";
import {
  analysts, analystSubject, boldness, books, bookSubject, criteria, dateLabel, metricInfo, outlet, palette, pct, signed, statementUrl, predictionUrl,
  rankInfo, type MetricKey, type Outcome, type Prediction, type Subject,
} from "@/lib/dane";
import { Avatar, Badge, Crumbs, KindIcon, Meter, fmt, metricKeys, metricMissing, metricValue, SnapshotDate } from "@/components/Widok";
import { ZnakZrodla } from "@/components/KartaZrodla";
import { Explain } from "@/components/Wzory";
import { shorten } from "@/lib/tekst";

const OUTCOME_Y: Partial<Record<Outcome, [number, number]>> = {
  sprawdzona: [1, 1], chybiona: [0, 1], "kierunek-zgodny": [1, 0.5], "kierunek-niezgodny": [0, 0.5],
};

/** Jak WAGA_RANGI w scripts/zbuduj.py. */
const WAGA_RANGI = { 0: 0.5, 1: 1, 2: 2 };

function PredRow({ p }: { p: Prediction }) {
  const b = boldness(p.prior), y = OUTCOME_Y[p.outcome];
  const pts = y && p.prior != null ? Math.round(100 * (y[0] - p.prior)) : null;
  return (
    <tr>
      <td><Link href={predictionUrl(p.id)}>{p.thesis ?? p.title}</Link><small>{dateLabel(p.firstDate)}{p.rank != null ? ` · ${rankInfo[p.rank].label}` : ""}{p.scenario ? ` · scenariusz (${p.scenario.size})` : ""}</small></td>
      <td className="r mono">{pct(p.prior ?? null)}{b && <small><span className={"pk-chip tone-" + b.tone}>{b.label}</span></small>}</td>
      <td><Badge outcome={p.outcome} /></td>
      <td className="r mono">{pts == null ? "—" : signed(pts)}{y && <small>waga {fmt(y[1] * WAGA_RANGI[p.rank ?? 1], 2)}</small>}</td>
    </tr>
  );
}

function PredTable({ list }: { list: Prediction[] }) {
  return (
    <div className="pk-scroll">
      <table className="pk-table pk-ptable">
        <thead><tr><th>Teza</th><th className="r">Szansa w dniu wypowiedzi</th><th>Wynik</th><th className="r">Wynik − szansa</th></tr></thead>
        <tbody>{list.map(p => <PredRow key={p.id} p={p} />)}</tbody>
      </table>
    </div>
  );
}

/** Jedna liczba z podpisem i zdaniem, które mówi, co ona znaczy. */
function Kafelek({ tytul, wartosc, jednostka, children }: { tytul: string; wartosc: string; jednostka?: string; children?: React.ReactNode }) {
  return (
    <div>
      <small>{tytul}</small>
      <strong className="mono">{wartosc}{jednostka && <i>{jednostka}</i>}</strong>
      {children && <p>{children}</p>}
    </div>
  );
}

/** Główny wynik jako odejmowanie: ile się sprawdziło, ile można było oczekiwać i co z tego wynika. */
function Rownanie({ hit, exp, score }: { hit: number; exp: number; score: number }) {
  const adv = Math.round(10 * (hit - exp)) / 10, sto = Math.abs(score);
  return (
    <div className="pk-rownanie">
      <Kafelek tytul="Sprawdziło się" wartosc={`${fmt(hit, 1)}%`}>Taka część ocenionych tez okazała się trafna, licząc z ich wagami.</Kafelek>
      <b aria-label="minus">−</b>
      <Kafelek tytul="Można było oczekiwać" wartosc={`${fmt(exp, 1)}%`}>Takie szanse dawał im przeciętnie dobrze poinformowany obserwator w dniu wypowiedzi.</Kafelek>
      <b aria-label="równa się">=</b>
      <Kafelek tytul="Przewaga" wartosc={`${adv > 0 ? "+" : adv < 0 ? "−" : ""}${fmt(Math.abs(adv), 1)}`} jednostka="pp">
        {sto === 0 ? "Tyle trafień, ile można było oczekiwać." : `Na każde 100 prognoz około ${sto} ${sto === 1 ? "trafienie" : sto < 5 ? "trafienia" : "trafień"} ${adv > 0 ? "więcej" : "mniej"}, niż można było oczekiwać.`}
      </Kafelek>
    </div>
  );
}

function Quality({ a }: { a: Subject }) {
  const q = a.metrics.quality, c = q.counts;
  const preds = a.predictions;
  const scored = preds.filter(p => OUTCOME_Y[p.outcome] && p.prior != null);
  const hardScored = scored.filter(p => OUTCOME_Y[p.outcome]![1] === 1);
  const ho = q.hardOnly, uv = q.unverifiable;
  const gain = (p: Prediction) => OUTCOME_Y[p.outcome]![0] - p.prior!;
  const best = [...hardScored].filter(p => gain(p) > 0).sort((x, y) => gain(y) - gain(x)).slice(0, 8);
  const worst = [...hardScored].filter(p => gain(p) < 0).sort((x, y) => gain(x) - gain(y)).slice(0, 8);
  const [lo, hi] = q.ci;
  const others = a.type === "source" ? [] : (a.type === "book" ? books.map(bookSubject) : analysts.map(analystSubject)).filter(o => o.id !== a.id);
  const overlaps = others.filter(o => {
    const [l1, h1] = q.ci, [l2, h2] = o.metrics.quality.ci;
    return l1 != null && l2 != null && h1! >= l2 && h2! >= l1;
  });
  return (
    <>
      {q.score != null && q.exact && <Rownanie hit={q.exact[0]} exp={q.exact[1]} score={q.score} />}
      <div className="pk-facts">
        {q.score != null && lo != null && hi != null && (
          <Kafelek tytul="Na ile to pewne" wartosc={`${signed(lo)} do ${signed(hi)}`} jednostka="pp">
            Prawdziwa przewaga leży w tym zakresie z 90-procentową pewnością. {lo > 0 || hi < 0 ? "Zakres nie obejmuje zera, więc to raczej nie przypadek." : "Zakres obejmuje zero, więc to może być przypadek."}
          </Kafelek>
        )}
        <Kafelek tytul="Ile tez oceniliśmy" wartosc={fmt(q.n)}>
          {q.units < q.n ? <>Składają się na {fmt(q.units)} osobnych prognoz. Kilka tez o tym samym, na przykład o przebiegu jednej wojny, liczymy razem jak jedną.</> : "Każda jest osobną prognozą."}
        </Kafelek>
        <Kafelek tytul="Tylko jednoznaczne wyniki" wartosc={ho.score == null ? "za mało danych" : signed(ho.score)} jednostka={ho.score == null ? undefined : "pp"}>
          Przewaga w {fmt(ho.n)} tezach, które już na pewno się sprawdziły albo nie. {ho.score != null && ho.ci[0] != null && `Zakres: ${signed(ho.ci[0])} do ${signed(ho.ci[1])}.`}
        </Kafelek>
        <Kafelek tytul="Główne tezy i zdania mimochodem" wartosc={`${fmt(q.ranks.glowna)} i ${fmt(q.ranks.mimochodem)}`}>
          Główna teza materiału waży 2, uzasadniona 1, a rzucona mimochodem ½.{q.equalScore != null && ` Gdyby wszystkie ważyły tyle samo, wynik wynosiłby ${signed(q.equalScore)} pp.`}
        </Kafelek>
        {uv.share != null ? (
          <Kafelek tytul="Nie da się sprawdzić" wartosc={`${uv.share}%`}>
            {fmt(uv.n)} z {fmt(uv.of)} tez jest zbyt ogólnych albo zależy od warunku, który nie zaszedł. Nie wpływają na wynik.
          </Kafelek>
        ) : a.metrics.frequency.sampled ? (
          <Kafelek tytul="Nie da się sprawdzić" wartosc="brak danych">
            Z tych materiałów ocenialiśmy tylko prognozy wylosowane spośród sprawdzalnych, więc nie wiemy, jaka część wszystkich jest niesprawdzalna.
          </Kafelek>
        ) : null}
      </div>
      <p className="pk-fine pk-dopisek">
        Teza, w której na razie zgadza się tylko kierunek zmian, liczy się w połowie.
        {q.bold.n > 0 && <> Śmiałych tez, którym dawano najwyżej 35% szans, było {q.bold.n}; sprawdziło się {q.bold.hits}.</>}
        {overlaps.length > 0 && <> Podobny zakres wyniku {overlaps.length > 1 ? "mają" : "ma"} {overlaps.map(o => `${o.name} (${signed(o.metrics.quality.score)} pp)`).join(", ")}, więc nie da się powiedzieć, kto z nich prognozuje trafniej.</>}
      </p>
      <table className="pk-table">
        <thead><tr><th>Wynik predykcji</th><th className="r">Liczba</th><th>Jak się liczy</th></tr></thead>
        <tbody>
          {(["sprawdzona", "chybiona", "kierunek-zgodny", "kierunek-niezgodny"] as Outcome[]).map(o => (
            <tr key={o}><td><Badge outcome={o} /></td><td className="r mono">{c[o]}</td><td>{o === "sprawdzona" ? "1 − szansa (zysk tym większy, im mniej oczywista teza)" : o === "chybiona" ? "0 − szansa (strata tym większa, im bardziej oczywista teza)" : o === "kierunek-zgodny" ? "jak sprawdzona, waga ½" : "jak chybiona, waga ½"}</td></tr>
          ))}
          {(["otwarta", "nierozstrzygalna"] as Outcome[]).map(o => (
            <tr key={o} className="dim"><td><Badge outcome={o} /></td><td className="r mono">{c[o]}</td><td>{o === "nierozstrzygalna" ? "nie wchodzi do wyniku – pokazujemy osobno jako odsetek tez niesprawdzalnych" : "nie wchodzi do wyniku"}</td></tr>
          ))}
        </tbody>
      </table>
      {preds.some(p => OUTCOME_Y[p.outcome] && p.prior == null) && (
        <p className="pk-fine">
          {preds.filter(p => OUTCOME_Y[p.outcome] && p.prior == null).length} rozstrzygniętych predykcji czeka jeszcze na ślepą ocenę tła i nie wchodzi do wyniku.
        </p>
      )}
      <p className="pk-fine">Dla porównania: wynik według poprzedniej metody (odsetek trafień z wygładzeniem, bez uwzględnienia oczywistości tez) wynosiłby {fmt(q.legacy)} / 100.</p>
      {best.length > 0 && <><h3 className="pk-h3">Najcenniejsze trafienia – najmniej oczywiste tezy, które się sprawdziły</h3><PredTable list={best} /></>}
      {worst.length > 0 && <><h3 className="pk-h3">Najdroższe pudła – tezy, które wydawały się pewne, a się nie sprawdziły</h3><PredTable list={worst} /></>}
      <details className="pk-fold">
        <summary>Tezy rozstrzygnięte <span className="mono">{hardScored.length}</span></summary>
        <PredTable list={[...hardScored].sort((x, y) => (x.firstDate ?? "").localeCompare(y.firstDate ?? ""))} />
      </details>
      <details className="pk-fold">
        <summary>Tezy kierunkowe (liczą się w połowie) <span className="mono">{scored.length - hardScored.length}</span></summary>
        <PredTable list={scored.filter(p => OUTCOME_Y[p.outcome]![1] < 1).sort((x, y) => (x.firstDate ?? "").localeCompare(y.firstDate ?? ""))} />
      </details>
    </>
  );
}

function Clarity({ a }: { a: Subject }) {
  const m = a.metrics.clarity;
  const scored = a.statements.filter(s => s.clarityScore != null);
  const byDate = (x: { date: string | null }) => x.date ?? "";
  const best = [...scored].sort((x, y) => (y.clarityScore! - x.clarityScore!) || byDate(y).localeCompare(byDate(x))).slice(0, 3);
  const worst = [...scored].sort((x, y) => (x.clarityScore! - y.clarityScore!) || byDate(y).localeCompare(byDate(x))).slice(0, 3);
  const color = palette[a.person]?.color ?? "#385d9a";
  const Ex = ({ list, title }: { list: typeof best; title: string }) => (
    <div>
      <h3 className="pk-h3">{title}</h3>
      <ul className="pk-examples">
        {list.map(s => (
          <li key={s.id}>
            <Link href={statementUrl(s.id)}>
              <span className="mono pk-score">{s.clarityScore}</span>
              <q>{shorten(s.quote, 200)}</q>
              <small>{dateLabel(s.date)}</small>
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
  return (
    <>
      <div className="pk-facts">
        <Kafelek tytul="Wynik" wartosc={fmt(m.score)} jednostka="/ 100">Średnia ocena jasności wszystkich wypowiedzi.</Kafelek>
        <Kafelek tytul="Ile wypowiedzi oceniliśmy" wartosc={fmt(m.statements)}>Każda dostaje punkty za kryteria wymienione niżej.</Kafelek>
      </div>
      <h3 className="pk-h3">Ile wypowiedzi spełnia każde kryterium</h3>
      <ul className="pk-bars">
        {criteria.map(c => (
          <li key={c.key}>
            <span>{c.label}<small>{c.question}</small></span>
            <b className="mono">{m.criteria[c.key] == null ? "—" : m.criteria[c.key] + "%"}</b>
            <Meter value={m.criteria[c.key]} color={color} />
          </li>
        ))}
      </ul>
      {scored.length > 0 && <div className="pk-two"><Ex list={best} title="Najjaśniejsze wypowiedzi" /><Ex list={worst} title="Najmglistsze wypowiedzi" /></div>}
    </>
  );
}

function Frequency({ a }: { a: Subject }) {
  const f = a.metrics.frequency, sprawdzalne = f.classes.smiala + f.classes.umiarkowana + f.classes.oczywista;
  const own = a.sources.filter(s => s.fullyRead);
  const rows = own.map(s => {
    const share = s.kind === "video" ? s.speakerShare ?? null : 1;
    return {
      s, share, words: share == null ? null : Math.round(s.words * share),
      n: s.statementCount ?? a.statements.filter(x => x.sourceId === s.id).length,
    };
  }).sort((x, y) => (y.s.date ?? "").localeCompare(x.s.date ?? ""));
  if (f.score == null)
    return (
      <div className="pk-null"><strong>brak danych</strong><p>{metricMissing(a, "czestotliwosc")}</p></div>
    );
  return (
    <>
      <div className="pk-facts">
        <Kafelek tytul="Wynik" wartosc={`${f.score}%`}>{fmt(f.classes.smiala)} z {fmt(sprawdzalne)} sprawdzalnych tez miało w dniu wypowiedzi najwyżej 35% szans.</Kafelek>
        {f.per100k != null && (
          <Kafelek tytul="Tempo na 100 tys. słów" wartosc={fmt(f.per100k, 1)} jednostka="pkt">
            Razem {fmt(f.boldSum, 1)} pkt: im mniejszą szansę miała teza, tym więcej daje. Tempo zależy od formy materiału, więc nie ustawiamy według niego rankingu.
          </Kafelek>
        )}
        <Kafelek tytul="Ile słów przeczytaliśmy" wartosc={fmt(f.analystWords)}>Liczymy tylko słowa tego analityka z materiałów czytanych w całości.{f.sampled ? ` Z ${f.sampled} materiałów ocenialiśmy tylko wylosowane prognozy, więc bierzemy taką samą część ich słów.` : ""}</Kafelek>
        <Kafelek tytul="Wszystkie prognozy" wartosc={fmt(f.statements)}>Tyle zapowiedzi padło w tych materiałach, czyli {fmt(f.allPer100k, 1)} na 100 tys. słów.</Kafelek>
      </div>
      <table className="pk-table">
        <thead><tr><th>Rodzaj tezy (predykcje z materiałów czytanych w całości)</th><th className="r">Liczba</th><th>Punkty do tempa</th></tr></thead>
        <tbody>
          <tr><td><span className="pk-chip tone-good">śmiała</span> szansa w dniu wypowiedzi ≤ 35%</td><td className="r mono">{f.classes.smiala}</td><td>1 − szansa, czyli 0,65–0,99</td></tr>
          <tr><td><span className="pk-chip tone-neutral">umiarkowana</span> szansa 36–79%</td><td className="r mono">{f.classes.umiarkowana}</td><td>0,21–0,64</td></tr>
          <tr><td><span className="pk-chip tone-muted">oczywista</span> szansa ≥ 80%</td><td className="r mono">{f.classes.oczywista}</td><td>0,01–0,20</td></tr>
          <tr className="dim"><td>niesprawdzalna (nierozstrzygalna)</td><td className="r mono">{f.classes.niesprawdzalna}</td><td>0</td></tr>
          {f.classes.nieoceniona > 0 && <tr className="dim"><td>jeszcze bez oszacowania tła</td><td className="r mono">{f.classes.nieoceniona}</td><td>0 (do uzupełnienia)</td></tr>}
        </tbody>
      </table>
      <h3 className="pk-h3">Najśmielsze tezy</h3>
      <PredTable list={a.predictions.filter(p => p.prior != null && p.outcome !== "nierozstrzygalna").sort((x, y) => x.prior! - y.prior!).slice(0, 10)} />
      <h3 className="pk-h3">Rodzaje materiałów</h3>
      <table className="pk-table">
        <thead><tr><th>Rodzaj</th><th className="r">Źródła</th><th className="r">Słowa analityka</th><th className="r">Wypowiedzi</th><th className="r">Na 100 tys. słów</th></tr></thead>
        <tbody>
          {(["video", "article", "book"] as const).filter(k => f.byKind[k]?.sources).map(k => (
            <tr key={k}><td><KindIcon kind={k} /></td><td className="r mono">{f.byKind[k].sources}</td><td className="r mono">{fmt(f.byKind[k].analystWords)}</td><td className="r mono">{f.byKind[k].statements}</td><td className="r mono">{f.byKind[k].per100k == null ? "—" : fmt(f.byKind[k].per100k, 1)}</td></tr>
          ))}
        </tbody>
      </table>
      <h3 className="pk-h3">Materiały przeczytane w całości ({rows.length})</h3>
      <div className="pk-scroll">
        <table className="pk-table">
          <thead><tr><th>Źródło</th><th>Data</th><th className="r">Słowa analityka</th><th className="r">Wypowiedzi</th></tr></thead>
          <tbody>
            {rows.map(({ s, share, words, n }) => (
              <tr key={s.id}>
                <td><KindIcon kind={s.kind} label={false} /> <a href={s.url} target="_blank" rel="noreferrer">{s.title}</a><small className="pk-sub">{s.publisher}{s.kind === "video" && share != null ? ` · udział analityka ${Math.round(share * 100)}%` : ""}</small></td>
                <td className="nowrap">{dateLabel(s.date)}</td>
                <td className="r mono">{words == null ? "—" : fmt(words)}</td>
                <td className="r mono">{n}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}

/** Szczegóły jednej miary: ta sama strona dla analityka, książki i źródła. */
export default function StronaOceny({ a, k }: { a: Subject; k: MetricKey }) {
  const info = metricInfo[k], v = metricValue(a, k), zrodlo = a.type === "source" ? outlet(a.id) : undefined;
  const cel = { label: `${info.label} – ${a.name}`, entity: { type: "metric", key: `${a.id}/${k}`, parentKey: a.person }, path: "scripts/zbuduj.py", kind: "dispute" as const };
  const metoda = { label: `Jak liczymy: ${info.label}`, entity: { type: "method", key: k }, path: "components/Wzory.tsx", kind: "question" as const };
  return (
    <div className="pk-page">
      <Crumbs items={[{ href: "/", label: "Ranking" }, { href: a.base, label: a.name }, { label: info.label }]} />
      <header className="pk-profile">
        {zrodlo ? <ZnakZrodla z={zrodlo} size={52} /> : <Avatar id={a.person} size={52} />}
        <div>
          <h1>{info.label}</h1>
          <p>{a.name} · {info.question}</p>
          <div className="pk-actions"><Komentuj cel={cel} /><Komentuj cel={{ ...cel, kind: "question" }} label="Zadaj pytanie" /></div>
        </div>
        <SnapshotDate />
      </header>
      <nav className="pk-tabs" aria-label="Oceny">
        {metricKeys.map(m => <Link key={m} href={`${a.base}/${m}`} aria-current={m === k ? "page" : undefined}>{metricInfo[m].short}</Link>)}
      </nav>
      <section className="pk-section" {...dk(cel)}>
        <div className="pk-h-row"><h2 className="pk-h2">{a.type === "book" ? "Dlaczego taki wynik tej książki" : zrodlo ? "Dlaczego taki wynik tego źródła" : "Dlaczego taki wynik u tego analityka"}</h2><Komentuj cel={cel} ikona /></div>
        {a.pending > 0 && <p className="pk-fine pk-czesciowy"><b>Wynik jest częściowy.</b> Kolejne prognozy są jeszcze oceniane i nie wchodzą do wyniku.</p>}
        {v == null && k !== "czestotliwosc" ? <div className="pk-null"><strong>brak danych</strong><p>{metricMissing(a, k)}</p></div> : null}
        {k === "jakosc" && v != null && <Quality a={a} />}
        {k === "jasnosc" && v != null && <Clarity a={a} />}
        {k === "czestotliwosc" && <Frequency a={a} />}
      </section>
      <section className="pk-section" {...dk(metoda)}>
        <div className="pk-h-row"><h2 className="pk-h2">Jak liczymy ten parametr</h2><Komentuj cel={metoda} ikona /></div>
        <Explain k={k} />
      </section>
    </div>
  );
}
