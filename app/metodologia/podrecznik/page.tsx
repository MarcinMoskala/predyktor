import { readFile } from "node:fs/promises";
import path from "node:path";
import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";
export const metadata = { title: "Pełna metodologia i badania" };
export default async function Handbook() {
  const source = await readFile(
    path.join(process.cwd(), "public", "metodologia.md"),
    "utf8",
  );
  const [intro, ...parts] = source.split(/^## /m);
  const sections = parts.map((p) => {
    const newline = p.indexOf("\n");
    return { title: p.slice(0, newline), body: p.slice(newline + 1) };
  });
  const render = (s: string) => (
    <Markdown
      remarkPlugins={[remarkGfm]}
      components={{
        table: ({ children }) => (
          <div className="tableScroll">
            <table>{children}</table>
          </div>
        ),
        a: ({ href, children }) => (
          <a href={href && !/^(https?:|#|\/)/.test(href) ? "/" + href : href}>
            {children}
          </a>
        ),
      }}
    >
      {s}
    </Markdown>
  );
  return (
    <>
      <Link className="back" href="/metodologia">
        <ArrowLeft size={15} /> Przewodnik po zasadach
      </Link>
      <article className="panel articlePanel handbook">
        {render(intro)}
        <nav aria-label="Spis treści podręcznika">
          <h2>Spis treści</h2>
          <ol>
            {sections.map((s, i) => (
              <li key={s.title}>
                <a href={"#rozdzial-" + (i + 1)}>{s.title}</a>
              </li>
            ))}
          </ol>
        </nav>
        {sections.map((s, i) => (
          <section key={s.title} id={"rozdzial-" + (i + 1)}>
            <h2>{s.title}</h2>
            {render(s.body)}
          </section>
        ))}
        <a href="/metodologia.md" download className="readLink">
          Pobierz tekst w formacie Markdown ↓
        </a>
      </article>
    </>
  );
}
