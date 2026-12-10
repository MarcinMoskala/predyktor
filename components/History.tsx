import histories from "@/lib/analiza/historia.json";
import { dateLabel } from "@/lib/data";

export default function History({id, related=false}:{id:string; related?:boolean}) {
  const item=histories.find(h=>(related?h.relatedCardId:h.cardId)===id);
  if (!item) return null;
  return <section className="panel articlePanel sourceArticle"><h2>{item.question}</h2>
    <p>{item.change}</p>
    <ol>{item.revisions.map(r=><li key={r.sourceId}><b>{dateLabel(r.date,true)}</b>
      <blockquote>{r.quote}</blockquote><p>{r.interpretation}</p>
      <a className="readLink" href={r.url}>{r.title} ↗</a><p><a className="readLink" href={r.archive.url}>Kopia z {dateLabel(r.archive.date,true)} ↗</a></p></li>)}</ol>
    <p>{item.measurement}</p></section>;
}
