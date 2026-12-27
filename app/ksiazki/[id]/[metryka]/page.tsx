import { notFound } from "next/navigation";
import Przekieruj from "@/components/Przekieruj";
import StronaOceny from "@/components/StronaOceny";
import { book, books, bookSubject, metricInfo, type MetricKey } from "@/lib/dane";
import { metricKeys } from "@/components/Widok";

type Props = { params: Promise<{ id: string; metryka: string }> };
export const generateStaticParams = () => books.flatMap(b => [...metricKeys, "jasnosc"].map(metryka => ({ id: b.id, metryka })));
export const dynamicParams = false;
export async function generateMetadata({ params }: Props) {
  const { id, metryka } = await params, b = book(id);
  return { title: b && metricKeys.includes(metryka as MetricKey) ? `${metricInfo[metryka as MetricKey].label} – „${b.title}”` : "Ocena" };
}

export default async function Page({ params }: Props) {
  const { id, metryka } = await params, b = book(id) ?? notFound();
  if (metryka === "jasnosc") return <Przekieruj cel={`/ksiazki/${id}/wyjasnienia`} nazwa={metricInfo.wyjasnienia.label} />; // dawna miara
  if (!metricKeys.includes(metryka as MetricKey)) notFound();
  return <StronaOceny a={bookSubject(b)} k={metryka as MetricKey} />;
}
