import Link from "next/link";
import { dateLabel, explainCriteria, explainLabel, flawLabel, itemLabel, materialUrl, palette, pts, type Explained, type Source, type Subject } from "@/lib/dane";
import { fmt, KindIcon } from "@/components/Widok";
import { Meter } from "@/components/Miary";
import { odmiana } from "@/lib/tekst";

/** Główne tezy jednego materiału albo rozdziału: jak autor je wyjaśnił, ile dostał punktów i za co je stracił. */
export function TezyMaterialu({ e }: { e: Explained }) {
  return (
    <ol className="pk-wyj">
      {e.theses.map((t, i) => (
        <li key={i} className="pk-box">
          <div className="pk-wyj-glowa"><h3 className="pk-h3">{t.text}</h3><b className="mono" title="Punkty tej tezy">{t.score}<small> / 100</small></b></div>
          {t.items.length > 0 ? (
            <ul className="pk-wyj-lista">{t.items.map((x, n) => <li key={n}><b>{itemLabel[x.kind]}.</b> {x.text}</li>)}</ul>
          ) : <p className="pk-fine">Autor podał tę tezę bez wyjaśnienia.</p>}
          {t.flaws.length > 0 && (
            <ul className="pk-wyj-lista pk-wyj-wady">
              {t.flaws.map((x, n) => <li key={n}><b>{flawLabel[x.kind]} (−{x.cost} pkt).</b> {x.text} <q>{x.quote}…</q></li>)}
            </ul>
          )}
          <p className="pk-wyj-punkty mono">{explainCriteria.map((c, n) => <span key={c.key} title={c.question}>{c.label}: {t.points[n]}/2</span>)}</p>
          {t.why && <p className="pk-fine">{t.why}</p>}
        </li>
      ))}
    </ol>
  );
}

const Wynik = ({ v }: { v: number }) => <><span className="mono">{fmt(v, 0)}</span><small className="pk-sub">{explainLabel(v)}</small></>;

/** Skąd się wzięła ocena osoby, źródła albo książki: lista materiałów (rozdziałów) z ich wynikami i wagami. */
export default function StronaWyjasnien({ a }: { a: Subject }) {
  const m = a.metrics.explain, color = palette[a.person]?.color ?? "#385d9a";
  const ocenione = a.sources.filter((s): s is Source & { explain: NonNullable<Source["explain"]> } => !!s.explain).sort((x, y) => y.explain.score - x.explain.score);
  const rozdzialy = a.type === "book" ? ocenione[0]?.explain.chapters ?? [] : [];
  return (
    <>
      <div className="pk-facts">
        <div><small>Wynik</small><strong className="mono">{fmt(m.score)}<i>/ 100</i></strong><p>Średnia z {rozdzialy.length ? "rozdziałów" : "materiałów"}. Im więcej słów autora w {rozdzialy.length ? "rozdziale" : "materiale"}, tym więcej waży.</p></div>
        {m.ci[0] != null && <div><small>Na ile to pewne</small><strong className="mono">{m.ci[0]} do {m.ci[1]}</strong><p>Tak bardzo wynik zależy od tego, które {rozdzialy.length ? "rozdziały" : "materiały"} oceniliśmy (90-procentowy przedział).</p></div>}
        <div><small>Ile oceniliśmy</small><strong className="mono">{rozdzialy.length || m.n}<i>{rozdzialy.length ? odmiana(rozdzialy.length, "rozdział", "rozdziały", "rozdziałów") : odmiana(m.n, "materiał", "materiały", "materiałów")}</i></strong><p>{fmt(m.words)} słów autora i {fmt(m.theses)} głównych tez.</p></div>
        <div><small>Tezy z wadami wyjaśnienia</small><strong className="mono">{fmt(m.flawed)}%</strong><p>Błąd faktyczny, sprzeczność, błąd logiczny albo chaos. Za każdą potwierdzoną wadę odejmujemy punkty.</p></div>
      </div>
      <h3 className="pk-h3">Co odbiorca dostaje razem z tezą</h3>
      <ul className="pk-bars">
        {explainCriteria.map(c => {
          const v = m.criteria[c.key];
          return (
            <li key={c.key}>
              <span>{c.label}<small>{c.question}</small></span>
              <b className="mono">{v ? `${v[1]}%` : "—"}{v && <small className="pk-sub">częściowo: {v[0]}%</small>}</b>
              <Meter value={v ? v[1] : null} color={color} />
            </li>
          );
        })}
      </ul>
      {rozdzialy.length > 0 ? (
        <>
          <h3 className="pk-h3">Rozdziały</h3>
          {rozdzialy.map((r, i) => (
            <details key={i} className="pk-fold">
              <summary>{r.chapter} <span className="mono">{pts(r.score)} / 100 · {fmt(r.words)} słów</span></summary>
              <TezyMaterialu e={r} />
            </details>
          ))}
        </>
      ) : (
        <>
          <h3 className="pk-h3">Ocenione materiały, od najlepiej wyjaśnionych</h3>
          <div className="pk-scroll">
            <table className="pk-table">
              <thead><tr><th>Materiał</th><th>Data</th><th className="r">Słowa autora (waga)</th><th className="r">Punkty</th></tr></thead>
              <tbody>
                {ocenione.map(s => (
                  <tr key={s.id}>
                    <td><KindIcon kind={s.kind} label={false} /> <Link href={s.bookId ? `/ksiazki/${s.bookId}/wyjasnienia` : materialUrl(s.id)}>{s.title}</Link><small className="pk-sub">{s.publisher}</small></td>
                    <td className="nowrap">{dateLabel(s.date)}</td>
                    <td className="r mono">{fmt(s.explain.words)}</td>
                    <td className="r"><Wynik v={s.explain.score} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </>
  );
}
