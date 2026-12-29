import { notFound } from "next/navigation";
import { analyst } from "@/lib/dane";
import { sprawa, sprawy } from "@/lib/ewolucja";
import { Komentuj } from "@/components/Komentarze";
import Ewolucja, { type OsobaEwolucji } from "@/components/Ewolucja";
import { Avatar, Crumbs } from "@/components/Widok";

// Na wspólnym wykresie barwy profili są zbyt podobne, więc osoby dostają kolejne z tej listy.
const BARWY = ["#00796b", "#c2410c", "#3b5bdb", "#a3166f", "#7a8b00", "#6741d9", "#b07d00", "#0b7fab", "#8d4b2f", "#c92a4b", "#3f6b2a", "#5c6770"];

type Props = { params: Promise<{ id: string }> };
export const generateStaticParams = () => sprawy.map(s => ({ id: s.id }));
export async function generateMetadata({ params }: Props) {
  return { title: sprawa((await params).id)?.title ?? "Ewolucja poglądów" };
}

export default async function Page({ params }: Props) {
  const s = sprawa((await params).id) ?? notFound();
  const osoby: OsobaEwolucji[] = s.people.map((p, i) => {
    const cytowane = new Set(p.stages.flatMap(e => e.statementIds)); // cytat tylko tam, gdzie go pokazujemy: strona jest lżejsza
    return { ...p, name: analyst(p.person)!.name, color: BARWY[i % BARWY.length], avatar: <Avatar id={p.person} size={38} />, statements: p.statements.map(x => ({ ...x, quote: cytowane.has(x.id) ? x.quote : "" })) };
  });
  return (
    <div className="pk-page">
      <Crumbs items={[{ href: "/ewolucja", label: "Ewolucja poglądów" }, { label: s.title }]} />
      <h1>{s.title}</h1>
      <p className="pk-lead">{s.lead}</p>
      <Ewolucja id={s.id} osoby={osoby} skala={s.scale} zdarzenia={s.events} />
      <p className="pk-fine">
        Pokazujemy tylko wypowiedzi z materiałów, które przeczytaliśmy, więc brak zmiany może oznaczać brak nagrania, a nie brak zmiany zdania. Osoby z mniej niż czterema wypowiedziami pomijamy.
        Miejsce na skali ustalały niezależnie dwie oceny, które nie znały autora; wypowiedzi, co do których się nie zgodziły, pominięto. Opisy etapów to streszczenia, a rozstrzygają cytaty.
      </p>
      <Komentuj cel={{ label: `Ewolucja poglądów – ${s.title}`, entity: { type: "ewolucja", key: s.id }, path: "lib/analiza/ewolucja", kind: "dispute" }} label="Zgłoś błąd lub brakującą wypowiedź" />
    </div>
  );
}
