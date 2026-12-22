import Przekieruj from "@/components/Przekieruj";

/** Dawny adres: książki są teraz na stronie głównej. Statyczny eksport nie obsługuje przekierowań serwera, więc robi to przeglądarka. */
export const metadata = { title: "Ranking", robots: { index: false } };
export default function Page() {
  return <Przekieruj cel="/#ksiazki" nazwa="Ranking" />;
}
