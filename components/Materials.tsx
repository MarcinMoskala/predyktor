"use client";
import { useState } from "react";
import Link from "next/link";
import { cards, cardUrl, people } from "@/lib/data";
interface Row {id:string;p:string;t:string;d:string|null;s:string;u:string;full:boolean;stage:string;why:string;candidates:number;}
const grouped = new Map<string,typeof cards>();
for(const c of cards) grouped.set(c.sourceId,[...(grouped.get(c.sourceId)??[]), c]);
export default function Materials({rows,initialPerson,initialMode}:{rows:Row[];initialPerson:string;initialMode:string}) {
  const [person,setPerson]=useState(initialPerson),[term,setTerm]=useState(""),[mode,setMode]=useState(initialMode),[page,setPage]=useState(0);
  const filtered=rows.filter(r=>(!person||r.p===person)&&(!mode||(mode==="karty"?grouped.has(r.id):mode==="slady"?r.candidates>0&&!grouped.has(r.id):mode==="pelne"?r.full:!r.full))&&(r.t+" "+r.s).toLocaleLowerCase("pl").includes(term.toLocaleLowerCase("pl")));
  return <section className="panel"><div className="filters">
    <input className="materialInput" aria-label="Szukaj publikacji" placeholder="Szukaj tytułu lub wydawcy…" value={term} onChange={e=>{setTerm(e.target.value);setPage(0)}}/>
    <select aria-label="Autor" value={person} onChange={e=>{setPerson(e.target.value);setPage(0)}}><option value="">Wszyscy autorzy</option>{people.map(p=><option key={p.id} value={p.id}>{p.name}</option>)}</select>
    <select aria-label="Zakres materiałów" value={mode} onChange={e=>{setMode(e.target.value);setPage(0)}}><option value="">Cały zbiór tekstowy</option><option value="karty">Z opublikowaną kartą</option><option value="slady">Z notatką recenzenta, bez karty</option><option value="pelne">Pełne teksty</option><option value="fragmenty">Fragmenty</option></select></div>
    {filtered.slice(page*15,page*15+15).map(r=><article key={r.id} className="materialRow"><small>{people.find(p=>p.id===r.p)?.name} · {r.s} · {r.d||"Data nieustalona"} · {r.full?"Pełny tekst":"Fragment"}</small>
      <h3><a href={r.u}>{r.t} ↗</a></h3>{r.why && <p>{r.why}</p>}{r.candidates>0 && !grouped.has(r.id) && <small>Liczba wpisów o analizowanych fragmentach w rejestrze recenzenta: {r.candidates}.</small>}
      {grouped.get(r.id)?.map(c=><Link className="readLink" key={c.id} href={cardUrl(c)}>{c.title} →</Link>)}</article>)}
    {!filtered.length && <p className="empty">Brak pasujących publikacji.</p>}
    <div className="pager"><span>{filtered.length? (page*15+1)+"–"+Math.min(page*15+15,filtered.length)+" z "+filtered.length:"0 wyników"}</span><div><button disabled={page===0} onClick={()=>setPage(page-1)}>Wstecz</button><button disabled={(page+1)*15>=filtered.length} onClick={()=>setPage(page+1)}>Dalej</button></div></div></section>;
}
