import type { Metadata } from "next";
import "@fontsource-variable/dm-sans";
import "@fontsource/ibm-plex-mono/400.css";
import Shell from "@/components/Shell";
import "./globals.css";
import "./predyktor.css";
export const metadata: Metadata = {
  title: { default: "Predyktor – ranking analityków", template: "%s | Predyktor" },
  description: "Jak trafne, dobrze wyjaśnione i śmiałe są prognozy analityków geopolitycznych? Oceny wypowiedzi z artykułów, nagrań i książek.",
};
export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="pl">
      <body>
        <Shell>{children}</Shell>
      </body>
    </html>
  );
}
