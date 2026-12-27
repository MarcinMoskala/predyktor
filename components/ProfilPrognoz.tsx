import Link from "next/link";
import { Komentuj } from "@/components/Komentarze";
import { dk } from "@/lib/komentarz-cel";
import { palette, signed, type Metrics, type ProfileGroup } from "@/lib/dane";

const typeLabels: Record<string, string> = { prognoza: "Prognozy", warunkowa: "Warunkowe", scenariusz: "Scenariusze", ostrzezenie: "Ostrzeżenia" };
const certLabels: Record<string, string> = { wysoka: "Wysoka", srednia: "Średnia", niska: "Niska", brak: "Brak" };
const horizonLabels: Record<string, string> = { termin: "Z terminem", "bez-terminu": "Bez terminu" };

const MIN_TWARDYCH = 8; // jak MIN_N w scripts/zbuduj.py

const share = (n: number, of: number) => (of ? Math.round((100 * n) / of) : 0);
const ciText = (g: ProfileGroup) => (g.ci[0] == null ? "" : `[${signed(g.ci[0])}, ${signed(g.ci[1]!)}]`);

/** Jednozdaniowe wnioski liczone wprost z danych – bez interpretacji, której nie da się sprawdzić w tabelach. */
function summary(a: { metrics: Metrics }): string[] {
  const p = a.metrics.profile, out: string[] = [];
  if (!p) return out;
  const top = p.domains.slice(0, 3).map(d => `„${d.label}” (${d.share}%)`);
  if (top.length) out.push(`Najczęstsze dziedziny prognoz: ${top.join(", ")}.`);
  const t = p.types, total = Object.values(t).reduce((x, y) => x + y, 0);
  if (total) {
    const cond = share(t.warunkowa + t.scenariusz, total), dated = share(p.horizon.termin, p.horizon.termin + p.horizon["bez-terminu"]);
    out.push(`${share(t.prognoza, total)}% predykcji to wprost postawione prognozy, ${cond}% – tezy warunkowe lub scenariusze; termin podaje w ${dated}% przypadków.`);
  }
  const ok = p.domains.filter(d => d.enough && d.score != null);
  const best = ok.find(d => d.key === p.best), worst = ok.find(d => d.key === p.worst);
  if (best && worst && best.key !== worst.key) {
    const overlap = best.ci[0] != null && worst.ci[1] != null && best.ci[0] <= worst.ci[1];
    out.push(`Najlepiej wypada w dziedzinie „${best.label}” (${signed(best.score!)} pp), najsłabiej w „${worst.label}” (${signed(worst.score!)} pp)` +
      (overlap ? " – przedziały ufności się nakładają, więc to wskazówka, nie pewny wniosek." : "."));
  } else if (best) {
    out.push(`Wystarczająco dużo ocenionych predykcji jest tylko w dziedzinie „${best.label}” (${signed(best.score!)} pp).`);
  }
  const bold = p.boldness.find(b => b.key === "smiala");
  if (bold && bold.enough && bold.hitRate != null)
    out.push(`Śmiałe tezy (w dniu wypowiedzi szansa ≤ 35%) sprawdzają się w ${bold.hitRate}% przy oczekiwanych ${bold.expectedRate}%.`);
  return out;
}

function Stack({ title, data, labels, color }: { title: string; data: Record<string, number>; labels: Record<string, string>; color: string }) {
  const keys = Object.keys(labels).filter(k => data[k]);
  const total = keys.reduce((s, k) => s + data[k], 0);
  return (
    <div className="pk-stack">
      <h3>{title}</h3>
      <div className="pk-stackbar" role="img" aria-label={title}>
        {keys.map((k, i) => <span key={k} style={{ flexGrow: data[k], background: color, opacity: 1 - i * 0.22 }} title={`${labels[k]}: ${data[k]}`} />)}
      </div>
      <ul>
        {keys.map((k, i) => (
          <li key={k}><i style={{ background: color, opacity: 1 - i * 0.22 }} />{labels[k]} <b className="mono">{share(data[k], total)}%</b></li>
        ))}
      </ul>
    </div>
  );
}

function Score({ g }: { g: ProfileGroup }) {
  if (!g.enough || g.score == null) return <span className="pk-muted">za mało danych{g.n ? ` (n=${g.n})` : ""}</span>;
  return (
    <>
      <b className={g.score > 0 ? "pk-pos" : g.score < 0 ? "pk-neg" : ""}>{signed(g.score)} pp</b>
      <small className="mono">{ciText(g)}</small>
    </>
  );
}

/** Ta sama przewaga bez tez kierunkowych. */
function Twarde({ g }: { g: ProfileGroup }) {
  if (g.hard < MIN_TWARDYCH || g.hardScore == null) return <span className="pk-muted">za mało danych{g.hard ? ` (n=${g.hard})` : ""}</span>;
  return (
    <>
      <b className={g.hardScore > 0 ? "pk-pos" : g.hardScore < 0 ? "pk-neg" : ""}>{signed(g.hardScore)} pp</b>
      <small className="mono">z {g.hard}</small>
    </>
  );
}

export default function ProfilPrognoz({ a, person = a.id }: { a: { id: string; name: string; metrics: Metrics }; person?: string }) {
  const p = a.metrics.profile;
  if (!p || !p.domains.length) return null;
  const color = palette[person]?.color ?? "#555";
  const maxShare = Math.max(...p.domains.map(d => d.share));
  const cel = { label: `Profil prognoz – ${a.name}`, entity: { type: "profile", key: a.id, parentKey: person }, path: "scripts/zbuduj.py", kind: "dispute" as const };
  return (
    <section className="pk-profil" {...dk(cel)}>
      <div className="pk-h-row"><h2 className="pk-h2">Profil prognoz</h2><Komentuj cel={cel} ikona /></div>
      <ul className="pk-profil-lead">{summary(a).map((s, i) => <li key={i}>{s}</li>)}</ul>

      <h3 className="pk-h3">Gdzie się sprawdza</h3>
      <div className="pk-scroll pk-cala">
        <table className="pk-table pk-domtable">
          <thead>
            <tr><th>Dziedzina</th><th>Udział</th><th className="r">Predykcji</th><th className="r">Niesprawdzalne</th>
              <th className="r">Trafność vs oczekiwana</th><th className="r">Przewaga [90%]</th><th className="r">Bez kierunkowych</th></tr>
          </thead>
          <tbody>
            {p.domains.map(d => (
              <tr key={d.key} className={d.enough ? "" : "dim"}>
                <td><Link href={`?dziedzina=${d.key}#predykcje`} scroll={false}>{d.label}</Link></td>
                <td className="pk-sharecell"><span style={{ width: `${(100 * d.share) / maxShare}%`, background: color }} /><small className="mono">{d.share}%</small></td>
                <td className="r mono">{d.predictions}</td>
                <td className="r mono">{d.unverifiable == null ? "—" : `${d.unverifiable}%`}</td>
                <td className="r mono">{d.hitRate == null ? "—" : `${d.hitRate}% vs ${d.expectedRate}%`}<small>ocenionych {d.n}</small></td>
                <td className="r mono"><Score g={d} /></td>
                <td className="r mono"><Twarde g={d} /></td>
              </tr>
            ))}
          </tbody>
          <tfoot>
            <tr>
              <td>Razem</td><td /><td className="r mono">{p.total.predictions}</td><td className="r mono">{a.metrics.quality.unverifiable.share == null ? "—" : `${a.metrics.quality.unverifiable.share}%`}</td>
              <td className="r mono">{p.total.hitRate == null ? "—" : `${p.total.hitRate}% vs ${p.total.expectedRate}%`}<small>ocenionych {p.total.n}</small></td>
              <td className="r mono"><Score g={p.total} /></td>
              <td className="r mono"><Twarde g={p.total} /></td>
            </tr>
          </tfoot>
        </table>
      </div>

      <h3 className="pk-h3">Jakie prognozy stawia</h3>
      <div className="pk-stacks">
        <Stack title="Rodzaj tezy" data={p.types} labels={typeLabels} color={color} />
        <Stack title="Pewność sformułowania" data={p.certainty} labels={certLabels} color={color} />
        <Stack title="Termin" data={p.horizon} labels={horizonLabels} color={color} />
      </div>

      <h3 className="pk-h3">Śmiałość a trafność</h3>
      <div className="pk-scroll pk-cala">
        <table className="pk-table pk-domtable">
          <thead><tr><th>Szansa tezy w dniu wypowiedzi</th><th className="r">Predykcji</th><th className="r">Trafność vs oczekiwana</th><th className="r">Przewaga [90%]</th><th className="r">Bez kierunkowych</th></tr></thead>
          <tbody>
            {p.boldness.map(b => (
              <tr key={b.key} className={b.enough ? "" : "dim"}>
                <td>{b.label}</td>
                <td className="r mono">{b.predictions}</td>
                <td className="r mono">{b.hitRate == null ? "—" : `${b.hitRate}% vs ${b.expectedRate}%`}<small>ocenionych {b.n}</small></td>
                <td className="r mono"><Score g={b} /></td>
                <td className="r mono"><Twarde g={b} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="pk-footnote">
        Przewagę liczymy tak jak w kafelku „Trafność”: tezy rozstrzygnięte mają wagę 1, kierunkowe ½, a do tego główna teza materiału liczy się podwójnie, a rzucona mimochodem w połowie. Wiersz „Razem” to średnia ważona liczbą
        ocenionych tez, a nie suma; szczegóły jednego scenariusza ważą łącznie tyle, co jedna teza.
        Wniosków nie wyciągamy poniżej 8 ocenionych predykcji. Dziedzinę każdej tezy przypisał oceniający, który nie znał jej autora.
        {p.unclassified ? ` Bez przypisanej dziedziny: ${p.unclassified}.` : ""}
      </p>
    </section>
  );
}
