import { notFound, redirect } from "next/navigation";
import { prediction, predictionUrl } from "@/lib/dane";
import { decodeId } from "@/lib/tekst";
export default async function Page({ params }: { params: Promise<{ id: string }> }) {
  const id = decodeId((await params).id);
  if (!prediction(id)) notFound();
  redirect(predictionUrl(id));
}
