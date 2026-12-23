import { ExternalLink } from "lucide-react";
import { dateLabel, outcomeInfo } from "@/lib/dane";
import type { Spor } from "@/lib/spory";
import type { Cel } from "@/lib/komentarz-cel";
import { dk } from "@/lib/komentarz-cel";
import { Komentuj } from "@/components/Komentarze";

/** Spór o rozstrzygnięcie: argumenty za oceną, najmocniejszy zarzut i nasza odpowiedź. */
export default function SporOcena({ s, cel }: { s: Spor; cel: Cel }) {
  return (
    <section className="pk-box pk-spor" id="spor" {...dk(cel)}>
      <div className="pk-h-row">
        <h2 className="pk-h3">Czy ta ocena jest słuszna? <span className="pk-chip">{s.przedtem ? "zmieniona po zarzucie" : "utrzymana"}</span></h2>
        <Komentuj cel={cel} ikona />
      </div>
      <div className="pk-spor-strony">
        <div className="pk-spor-za"><h3 className="pk-h4">Za tą oceną</h3><p>{s.obrona}</p></div>
        <div className="pk-spor-przeciw"><h3 className="pk-h4">Przeciw tej ocenie</h3><p>{s.atak}</p></div>
      </div>
      <h3 className="pk-h4">Nasza odpowiedź</h3>
      <p>{s.odpowiedz}</p>
      {s.przedtem && <p className="pk-fine pk-correction">Po tym sporze zmieniliśmy ocenę. Wcześniej: <b>{outcomeInfo[s.przedtem].label}</b>.</p>}
      {s.zrodla && s.zrodla.length > 0 && (
        <ul className="pk-links">
          {s.zrodla.map(z => <li key={z.url}><a href={z.url} target="_blank" rel="noreferrer">{z.title}<ExternalLink size={12} /></a></li>)}
        </ul>
      )}
      <p className="pk-fine">Obie strony spisano {dateLabel(s.data)}, bez wiedzy o tym, kto jest autorem prognozy.</p>
    </section>
  );
}
