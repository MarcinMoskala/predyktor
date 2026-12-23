import Przekieruj from "@/components/Przekieruj";

/** Dawny adres: książki są teraz wśród źródeł na stronie głównej. Statyczny eksport nie obsługuje przekierowań serwera, więc robi to przeglądarka. */
export const metadata = { title: "Źródła", robots: { index: false } };
export default function Page() {
  return <Przekieruj cel="/#zrodla" nazwa="Źródła" />;
}
