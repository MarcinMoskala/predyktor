import { Heading } from "@/components/UI";
import Materials from "@/components/Materials";
import inventory from "@/lib/analiza/materialy.json";
export const metadata = { title:"Materiały źródłowe" };
export default async function Page({searchParams}:{searchParams:Promise<{osoba?:string;zakres?:string}>}) {
  const query = await searchParams, who=query.osoba || "", mode=query.zakres==="karty"?"karty":"";
  return <><Heading title="Materiały źródłowe" desc="Wykaz publikacji z lokalną treścią. Otwórz oryginał lub sprawdź, jakie wypowiedzi z niego oceniono." asOf/>
    <Materials key={who+mode} initialPerson={who} initialMode={mode} rows={inventory}/></>;
}
