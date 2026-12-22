import type { Metadata } from "next";
import "@fontsource-variable/dm-sans";
import "@fontsource/ibm-plex-mono/400.css";
import Shell from "@/components/Shell";
import { books } from "@/lib/dane";
import "./globals.css";
import "./predyktor.css";
export const metadata: Metadata = {
  title: { default: "Predyktor – ranking analityków", template: "%s | Predyktor" },
  description: "Jak trafne, jasne i częste są prognozy analityków geopolitycznych? Oceny wypowiedzi z artykułów i filmów.",
};
export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="pl">
      <body>
        <Shell ksiazki={books.length > 0}>{children}</Shell>
      </body>
    </html>
  );
}
