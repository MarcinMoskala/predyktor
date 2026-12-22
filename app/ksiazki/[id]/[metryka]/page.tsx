import { notFound } from "next/navigation";
import StronaOceny from "@/components/StronaOceny";
import { book, books, bookSubject, metricInfo, type MetricKey } from "@/lib/dane";
import { metricKeys } from "@/components/Widok";

type Props = { params: Promise<{ id: string; metryka: string }> };
export const generateStaticParams = () => books.flatMap(b => metricKeys.map(metryka => ({ id: b.id, metryka })));
export const dynamicParams = false;
export async function generateMetadata({ params }: Props) {
  const { id, metryka } = await params, b = book(id);
  return { title: b && metricKeys.includes(metryka as MetricKey) ? `${metricInfo[metryka as MetricKey].label} – „${b.title}”` : "Ocena" };
}

export default async function Page({ params }: Props) {
  const { id, metryka } = await params, b = book(id) ?? notFound();
  if (!metricKeys.includes(metryka as MetricKey)) notFound();
  return <StronaOceny a={bookSubject(b)} k={metryka as MetricKey} />;
}
