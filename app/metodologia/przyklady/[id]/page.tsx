import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowLeft } from "lucide-react";
import { examples } from "@/lib/examples";
import { RuleLink } from "@/components/MethodNav";
type Props = { params: Promise<{ id: string }> };
const get = (id: string) => examples.find((e) => e.id === id) ?? notFound();
export const generateStaticParams = () => examples.map((e) => ({ id: e.id }));
export async function generateMetadata({ params }: Props) {
  return { title: get((await params).id).label };
}
export default async function Page({ params }: Props) {
  const e = get((await params).id);
  return (
    <>
      <Link href="/metodologia" className="back">
        <ArrowLeft size={15} /> Metodologia
      </Link>
      <span className="panelCaption">
        Rekonstrukcja archiwalna · trzecia próba
      </span>
      <h1>{e.label}</h1>
      <p className="ruleIntro">
        {e.person} · {e.date}
      </p>
      <article className="panel articlePanel ruleArticle">
        <h2>Dokładne słowa autora</h2>
        <blockquote>{e.quote}</blockquote>
        <p>{e.context}</p>
        <p>{e.location}</p>
        <a className="readLink" href={e.url}>
          Otwórz oryginał · {e.title} ↗
        </a>
        <h2>Jak odczytaliśmy tę wypowiedź</h2>
        <p>{e.claim}</p>
        <RuleLink slug="interpretacja" />
        <p>{e.time}</p>
        <RuleLink slug="czas" />
        <p>{e.strength}</p>
        <RuleLink slug="pewnosc" />
        <h2>{e.verdict}</h2>
        <p>{e.reason}</p>
        {e.id==="hiszpania" && <p><Link className="readLink" href="/prognozy/wojczal-hiszpania-wczesniejsze-wybory/zrodla">Datowana kopia i pełna dokumentacja →</Link></p>}
        <a className="readLink" href={e.proof}>
          {e.reference} ↗
        </a>
        <RuleLink slug="rozstrzygniecie" />
      </article>
    </>
  );
}
