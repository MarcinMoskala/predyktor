import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { analyst } from "@/lib/dane";
import { sprawy } from "@/lib/ewolucja";
import { odmiana } from "@/lib/tekst";
import { Avatar } from "@/components/Widok";

export const metadata = { title: "Ewolucja poglądów" };

export default function Page() {
  return (
    <div className="pk-page">
      <section className="pk-hero">
        <h1>Ewolucja poglądów</h1>
        <p>Co analitycy mówili o najważniejszych sprawach, zanim znali wynik, i jak zmieniało się ich zdanie. Wybierz pytanie, a potem osoby do porównania.</p>
      </section>
      <div className="pk-ew-sprawy">
        {sprawy.map(s => {
          const n = s.people.reduce((x, p) => x + p.statements.length, 0);
          return (
            <Link key={s.id} href={"/ewolucja/" + s.id} className="pk-card pk-ew-sprawa">
              <strong>{s.title}</strong>
              <p>{s.lead}</p>
              <span className="pk-ew-kto">{s.people.slice(0, 6).map(p => <span key={p.person} title={analyst(p.person)?.name}><Avatar id={p.person} size={30} /></span>)}</span>
              <small className="mono">{s.people.length} {odmiana(s.people.length, "osoba", "osoby", "osób")} · {n} {odmiana(n, "wypowiedź", "wypowiedzi", "wypowiedzi")}</small>
              <span className="pk-link">Zobacz <ChevronRight size={14} /></span>
            </Link>
          );
        })}
      </div>
    </div>
  );
}
