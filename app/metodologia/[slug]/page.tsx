import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowLeft } from "lucide-react";
import { RuleLink, ReadLink } from "@/components/MethodNav";
import { rules } from "@/lib/method";
type Props = { params: Promise<{ slug: string }> };
const get = (slug: string) => rules.find((r) => r.slug === slug) ?? notFound();
export const generateStaticParams = () => rules.map((r) => ({ slug: r.slug }));
export async function generateMetadata({ params }: Props) {
  return { title: get((await params).slug).title };
}
export default async function Page({ params }: Props) {
  const r = get((await params).slug);
  return (
    <>
      <Link href="/metodologia#pierwszy-etap" className="back">
        <ArrowLeft size={15} /> Wszystkie zasady
      </Link>
      <span className="panelCaption">{r.group}</span>
      <h1>{r.title}</h1>
      <p className="ruleIntro">{r.intro}</p>
      <div className="ruleLayout">
        <article className="panel articlePanel ruleArticle">
          <h2>Dlaczego tak oceniamy</h2>
          <p>{r.why}</p>
          <h2>Jak stosujemy tę zasadę</h2>
          <ol>
            {r.steps.map((s) => (
              <li key={s}>{s}</li>
            ))}
          </ol>
          {r.formula && <div className="mathBox">{r.formula}</div>}
          <h2>Przykład</h2>
          <p>{r.example}</p>
        </article>
        <aside className="panel ruleAside">
          <h2>Powiązane zasady</h2>
          {r.related.map((s) => (
            <RuleLink key={s} slug={s} />
          ))}
          <hr />
          <ReadLink href="/metodologia/podrecznik">Pełna metodologia</ReadLink>
        </aside>
      </div>
    </>
  );
}
