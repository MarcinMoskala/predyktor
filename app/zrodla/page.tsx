import Przekieruj from "@/components/Przekieruj";

/** Lista źródeł jest na stronie głównej. Statyczny eksport nie obsługuje przekierowań serwera, więc robi to przeglądarka. */
export const metadata = { title: "Źródła", robots: { index: false } };
export default function Page() {
  return <Przekieruj cel="/#zrodla" nazwa="Źródła" />;
}
