import Wiadomosci from "@/components/Wiadomosci";
import { Crumbs } from "@/components/Widok";

export const metadata = { title: "Wiadomości" };

export default function Page() {
  return (
    <div className="pk-page">
      <Crumbs items={[{ href: "/", label: "Ranking" }, { label: "Wiadomości" }]} />
      <section className="pk-hero">
        <h1>Twoje wiadomości</h1>
        <p>
          Tu widać wszystko, co wysłano do redakcji z tej przeglądarki: uwagi do ocen, zgłoszone błędy, pytania i sugestie,
          razem z odpowiedziami i statusem. Na wiadomości odpowiadamy zwykle w ciągu doby. Jeśli uwaga okaże się słuszna,
          poprawiamy stronę albo ocenę, a w odpowiedzi piszemy, co dokładnie się zmieniło.
        </p>
      </section>
      <Wiadomosci />
    </div>
  );
}
