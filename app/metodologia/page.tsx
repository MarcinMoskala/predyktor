import Link from "next/link";
import { ArrowRight, BookOpen, Quote, Scale, TextSearch } from "lucide-react";
import { Heading } from "@/components/UI";
import { ReadLink } from "@/components/MethodNav";
import { rules } from "@/lib/method";
import { examples } from "@/lib/examples";
export const metadata = { title: "Jak oceniamy prognozy" };
export default function Page() {
  const groups = [...new Set(rules.map((r) => r.group))];
  const icons = [Scale, TextSearch, BookOpen];
  return (
    <>
      <Heading
        title="Jak oceniamy prognozy"
        desc="Sprawdź, co oznacza wynik, z jakich wypowiedzi powstał i jak możesz zweryfikować nasz odczyt."
      />
      <section className="guideLead"><div><h2>Jak oceniliśmy artykuły</h2><p>Od przeszukania archiwów przez sprawdzenie autorstwa aż do oceny konkretnej tezy i datowania jej brzmienia.</p></div><ReadLink href="/metodologia/kwerenda">Zakres obecnej analizy</ReadLink></section>
<p><Link className="readLink" href="/metodologia/audyt">Audyt 60 wylosowanych artykułów · wyniki, cytaty i rozbieżności →</Link></p>
      <div className="guideGroups">
        {groups.map((g, i) => {
          const Icon = icons[i];
          return (
            <section key={g} className="panel ruleGroup">
              <Icon size={20} />
              <h2>{g}</h2>
              {rules
                .filter((r) => r.group === g)
                .map((r) => (
                  <Link key={r.slug} href={"/metodologia/" + r.slug}>
                    {r.title}
                    <ArrowRight size={14} />
                  </Link>
                ))}
            </section>
          );
        })}
      </div>
      <section className="panel articlePanel">
        <h2>Jak odczytaliśmy prawdziwe wypowiedzi</h2>
        <p>
          Dwa przykłady z audytu archiwalnego. Każdy prowadzi do oryginalnego
          zdania i uzasadnienia werdyktu. Oba pochodzą z wcześniejszej próby podwójnego kodowania.
        </p>
        <div className="exampleLinks">
          {examples.map((e) => (
            <Link key={e.id} href={"/metodologia/przyklady/" + e.id}>
              <Quote size={18} />
              <div>
                <small>
                  {e.person} · {e.date}
                </small>
                <strong>{e.label}</strong>
              </div>
              <ArrowRight size={16} />
            </Link>
          ))}
        </div>
      </section>
      <div className="guideEnd">
        <BookOpen size={20} />
        <div>
          <h2>Pełna metodologia i badania</h2>
          <p>
            Instrukcja redakcyjna, obliczenia, literatura i wyniki kolejnych
            prób.
          </p>
        </div>
        <ReadLink href="/metodologia/podrecznik">Czytaj na stronie</ReadLink>
      </div>
    </>
  );
}
