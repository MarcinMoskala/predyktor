"use client";
import { useState, useRef, type FormEvent } from "react";
import { useRouter } from "next/navigation";

function Field({name,label,type="text",long=false}:{name:string;label:string;type?:string;long?:boolean}){
  return <label>{label}{long?<textarea name={name} required rows={2} maxLength={4000}/>:<input name={name} required type={type} maxLength={type==="url"?1500:500}/>}</label>;
}
export default function ObservationForm({parent,windows,sources=[],sourceId}:{parent?:number;windows?:number[];sourceId?:string;sources?:{id:string;label:string}[]}){
  const router=useRouter();
  const [outside,setOutside]=useState(false),[horizon,setHorizon]=useState("jawny"),[busy,setBusy]=useState(false),[message,setMessage]=useState("");
  const token=useRef("");
  async function submit(e:FormEvent<HTMLFormElement>){
    e.preventDefault();
    const form=e.currentTarget;
    if(busy) return;
    setBusy(true);setMessage("");
    const values=Object.fromEntries(new FormData(form));
    token.current ||= crypto.randomUUID();
    try{
      const response=await fetch("/api/obserwatorium",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({...values,parent,kind:parent?"observation":"interpretation",token:token.current})});
      const data=await response.json();
      if(!response.ok) throw new Error(data.error||"Błąd zapisu.");
      token.current=""; form.reset();setHorizon("jawny");setMessage("Zapisano wpis nr "+data.id+"."); router.refresh();
    }catch(error){setMessage(error instanceof Error?error.message:"Nie udało się zapisać.");}finally{setBusy(false);}
  }
  return <form className="logForm" onSubmit={submit} onChange={()=>{if(!busy) token.current="";}}>
    {parent?<>
      <label>Okno obserwacji redakcji<select name="window" required>{windows?.map(n=><option key={n} value={n}>{n} miesięcy</option>)}</select></label>
      <Field name="note" label="Co dało się ustalić do ostatniego dnia tego okna?" long/>
      <Field name="evidence" label="Źródło obserwacji" type="url"/>
    </>:<>
      <label>Pochodzenie artykułu<select value={outside?"other":"corpus"} onChange={e=>setOutside(e.target.value==="other")}><option value="corpus">Pełny tekst w korpusie</option><option value="other">Inna opublikowana wypowiedź</option></select></label>
      {outside?<><Field name="author" label="Autor"/><Field name="title" label="Tytuł materiału"/><Field name="url" label="Adres źródła" type="url"/><Field name="published" label="Data publikacji" type="date"/></>:<label>Artykuł<select name="sourceId" defaultValue={sourceId||""} required><option value="" disabled>Wybierz artykuł</option>{sources.map(s=><option key={s.id} value={s.id}>{s.label}</option>)}</select></label>}
      <Field name="quote" label="Dosłowny cytat" long/>
      <Field name="context" label="Co oznaczał w kontekście publikacji? Wskaż głos autora, siłę deklaracji i ewentualny warunek." long/>
      <Field name="event" label="Jakie zdarzenie przewidywał autor?" long/>
      <label>Skąd znamy termin?<select name="horizonType" value={horizon} onChange={e=>setHorizon(e.target.value)}><option value="jawny">Autor podał termin</option><option value="kontekst">Termin wynika z konkretnego wydarzenia w tekście</option><option value="brak">Brak terminu autora</option></select></label>
      {horizon!=="brak" && <Field name="horizon" label="Termin i słowa, które go uzasadniają"/>}
      <Field name="test" label="Co potwierdzi lub obali prognozę? Przy braku testu zapisz, czego brakuje." long/>
      <label>Wiedza o wyniku w chwili zapisu<select name="knowledge" defaultValue="" required><option disabled value="">Wybierz stan wiedzy redakcji</option><option>Wynik jest już znany</option><option>Wynik jest nadal otwarty</option><option>Do ustalenia</option></select></label>
      <Field name="evidence" label="Adres źródła do przyszłego sprawdzenia" type="url"/>
    </>}
    <button className="logButton" type="submit" disabled={busy}>{busy?"Zapisywanie…":parent?"Dodaj obserwację":"Zapisz interpretację"}</button><span role="status">{message}</span>
  </form>;
}
