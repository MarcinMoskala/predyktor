import { Heading } from "@/components/UI";
import ObservationForm from "@/components/ObservationForm";
import {entries} from "@/lib/observation-server";
import {windowDate} from "@/lib/observation";
import materials from "@/lib/analiza/materialy.json";
import {people} from "@/lib/data";
export const metadata={title:"Dziennik interpretacji"};
export const dynamic="force-dynamic";
export default async function Page({searchParams}:{searchParams:Promise<{zrodlo?:string}>}){
  const {zrodlo}=await searchParams;
  const rows=entries(), roots=rows.filter(r=>r.kind==="interpretation");
  const sources=materials.filter(s=>s.full&&s.d&&s.stage!=="wyłączone").map(s=>({id:s.id,label:[people.find(p=>p.id===s.p)?.name,s.d,s.t].join(" · ")}));
  const today=new Date().toISOString().slice(0,10);
  return <><Heading title="Dziennik interpretacji" desc="Zapisuj, jak redakcja odczytała opublikowane słowa. Każdy wpis zachowuje datę zapisu, cytat i sposób sprawdzenia."/>
    <section className="panel articlePanel"><h2>Dodaj opublikowaną wypowiedź</h2><p>Data zapisu pochodzi z zegara serwera. Przy dawnym artykule jest to dzisiejsza rekonstrukcja. Dopiero osobna kontrola chronologii, autorstwa i wyniku pozwala włączyć tezę do bilansu analityka.</p>
    <details open={zrodlo?true:undefined}><summary>Otwórz formularz interpretacji</summary><ObservationForm sources={sources} sourceId={zrodlo}/></details></section>
    <h2 className="sectionStart">Zapisane interpretacje ({roots.length})</h2>
    {!roots.length && <p>W dzienniku nie zapisano jeszcze interpretacji. Dotychczas ocenione wypowiedzi znajdziesz w rejestrze prognoz.</p>}
    {roots.map(r=>{const d=r.data; const windows=[12,36].filter(n=>windowDate(d.published,n/12)<=today);return <section className="panel articlePanel" key={r.id}>
      <p className="panelCaption">{d.author} · publikacja {d.published} · zapis {r.recorded.replace("T"," ").slice(0,19)} UTC</p>
      <h2>{d.event}</h2><blockquote>{d.quote}</blockquote><a className="readLink" href={d.url}>{d.title} ↗</a><p>{d.context}</p>
      <p><b>Horyzont wypowiedzi</b> · {d.horizon} {d.horizonType==="kontekst" && "(odczytany z kontekstu)"}</p>
      <p>{d.knowledge} · deklaracja redakcji przy zapisie.</p><p>{d.test} <a className="readLink" href={d.evidence}>Źródło do weryfikacji ↗</a></p>
      <p>{d.sourceHash?"Cytat zgodny z pełnym tekstem zachowanym w korpusie.":"Tekst spoza korpusu. Zgodność z oryginałem wymaga sprawdzenia."}</p>
      <h3>Okna obserwacji redakcji</h3><p>12 miesięcy · {windowDate(d.published,1)}. 36 miesięcy · {windowDate(d.published,3)}. Są to daty przeglądu redakcji. Sam upływ okna nie rozstrzyga tezy.</p>
      {rows.filter(o=>o.parent===r.id).reverse().map(o=><p key={o.id}><b>{o.data.window} mies. · do {o.data.asOf}</b> {o.data.note} <a className="readLink" href={o.data.evidence}>Dowód ↗</a> · zapis {o.recorded.slice(0,10)}</p>)}
      {!!windows.length&&<details><summary>Zapisz stan po upływie okna</summary><ObservationForm parent={r.id} windows={windows}/></details>}
    </section>;})}</>;
}
