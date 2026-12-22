import { books } from "@/lib/dane";
import { Crumbs } from "@/components/Widok";
import KartaKsiazki from "@/components/KartaKsiazki";

export const metadata = { title: "Książki" };
export default function Page() {
  return (
    <div className="pk-page">
      <Crumbs items={[{ href: "/", label: "Ranking" }, { label: "Książki" }]} />
      <h1>Książki</h1>
      <p className="pk-lead">Książki czytamy od pierwszego do ostatniego akapitu i oceniamy jako całość. Każda predykcja należy i do książki, i do jej autora, a jej podstawą są pełne akapity, w których została postawiona.</p>
      {books.length ? <ul className="pk-people">{books.map(b => <KartaKsiazki key={b.id} b={b} />)}</ul> : <p className="pk-empty">Nie ma jeszcze ocenionych książek.</p>}
    </div>
  );
}
