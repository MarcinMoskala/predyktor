import { InvalidEntry,save } from "@/lib/observation-server";
export const runtime="nodejs";
export async function POST(req: Request){
  const origin=req.headers.get("origin");
  let caller: URL;
  try { caller=new URL(origin || ""); } catch { return Response.json({error:"Brak prawidłowego pochodzenia żądania."},{status:403}); }
  if(!["localhost","127.0.0.1","[::1]"].includes(caller.hostname) || !["http:","https:"].includes(caller.protocol) || caller.host!==req.headers.get("host"))
    return Response.json({error:"Zapis jest dostępny w lokalnej aplikacji."},{status:403});
  if(!req.headers.get("content-type")?.startsWith("application/json")) return Response.json({error:"Wymagany JSON."},{status:415});
  try {
    const payload=await req.text();
    if(payload.length>40000) return Response.json({error:"Za długi zapis."},{status:413});
    const raw:unknown=JSON.parse(payload);
    if(!raw || typeof raw!=="object" || Array.isArray(raw)) throw new InvalidEntry("Nieprawidłowe dane.");
    return Response.json({id:save(raw as Record<string,unknown>)},{status:201});
  } catch(e) {
    if(e instanceof InvalidEntry || e instanceof SyntaxError) return Response.json({error:e.message},{status:400});
    throw e;
  }
}
