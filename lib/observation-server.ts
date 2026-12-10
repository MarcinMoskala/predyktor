import { DatabaseSync } from "node:sqlite";
import { readFileSync, mkdirSync } from "node:fs";
import { createHash } from "node:crypto";
import path from "node:path";
import { type Entry, type LogItem, windowDate } from "./observation";

let database: DatabaseSync | undefined;
function db(){
  if(!database){
    const folder=process.env.PREDYKTOR_LOG_DIR || path.join(process.cwd(),".predyktor-local");
    mkdirSync(folder,{recursive:true});
    const conn = new DatabaseSync(path.join(folder,"wypowiedzi.sqlite"));
    conn.exec("PRAGMA journal_mode=WAL; PRAGMA busy_timeout=5000; CREATE TABLE IF NOT EXISTS entries(id INTEGER PRIMARY KEY,parent INTEGER REFERENCES entries(id),kind TEXT NOT NULL,recorded TEXT NOT NULL,data TEXT NOT NULL,token TEXT NOT NULL UNIQUE)");
    database=conn;
  }
  return database;
}
export function entries(): LogItem[]{
  const rows=db().prepare("SELECT id,parent,kind,recorded,data FROM entries ORDER BY id DESC").all();
  return rows.map(r=>({id:Number(r.id),parent:r.parent===null?null:Number(r.parent),kind:r.kind as LogItem["kind"],recorded:String(r.recorded),data:JSON.parse(String(r.data))}));
}
export class InvalidEntry extends Error {}
function need(ok:unknown,msg:string):asserts ok {if(!ok) throw new InvalidEntry(msg);}
function field(raw:Record<string,unknown>, key:string, max=4000){
  const v=raw[key];
  need(typeof v === "string" && v.trim().length && v.length<=max,"Uzupełnij pole „"+key+"” (maks. "+max+" znaków).");
  return v.trim();
}
function url(raw:Record<string,unknown>, key:string){
  const value=field(raw,key,1500);
  try { const u=new URL(value); if(["https:","http:"].includes(u.protocol) && u.hostname) return value; } catch {}
  throw new InvalidEntry("Podaj pełny adres HTTP lub HTTPS.");
}
function date(raw:Record<string,unknown>, key:string){
  const v=field(raw,key,10);
  need(/^\d{4}-\d{2}-\d{2}$/.test(v) && !Number.isNaN(Date.parse(v)) && new Date(v).toISOString().slice(0,10)===v,"Nieprawidłowa data.");
  return v;
}
type Indexed={id:string;person:string;title:string;url:string;date:string;file:string;status:string};
let corpus: Map<string,Indexed> | undefined;
function findSource(id:string){
  if(!corpus) {
    const rows = readFileSync(path.join(process.cwd(),"korpus","indeks.jsonl"),"utf8").trim().split("\n").map(line=>JSON.parse(line) as Indexed);
    corpus=new Map(rows.filter(r=>r.status==="public_text" && r.file).map(r=>[r.id,r]));
  }
  return corpus.get(id);
}
export function save(raw:Record<string,unknown>){
  const stamp=new Date().toISOString();
  const today=stamp.slice(0,10);
  const token=field(raw,"token",64);
  need(/^[a-z0-9-]{36}$/i.test(token),"Brak identyfikatora zapisu.");
  const old=db().prepare("SELECT id FROM entries WHERE token=?").get(token);
  if(old) return Number(old.id);
  let parent:number|null=null, data:Record<string,string>;
  if(raw.kind==="observation"){
    need(Number.isSafeInteger(raw.parent),"Wybierz zapis wypowiedzi.");
    parent=Number(raw.parent);
    const root=db().prepare("SELECT data FROM entries WHERE id=? AND kind='interpretation'").get(parent);
    need(root,"Brak wskazanej wypowiedzi.");
    const original=JSON.parse(String(root.data)) as Entry;
    const window=field(raw,"window",2);
    need(["12","36"].includes(window),"Wybierz okno obserwacji.");
    const due=windowDate(original.published,Number(window)/12);
    need(today>=due,"Okno obserwacji nadal trwa.");
    data={window,asOf:due,note:field(raw,"note"),evidence:url(raw,"evidence")};
  } else {
    need(raw.kind==="interpretation","Nieznany rodzaj zapisu.");
    const id=typeof raw.sourceId==="string"?raw.sourceId.trim():"";
    const source=id?findSource(id):undefined;
    need(!id || source,"Nie znaleziono pełnego artykułu o takim identyfikatorze.");
    const quote=field(raw,"quote");
    let sourceHash="";
    if(source) {
      const bytes=readFileSync(path.join(process.cwd(),"korpus",source.file));
      const norm=(s:string)=>s.replace(/\s+/gu," ").trim();
      need(norm(bytes.toString("utf8")).includes(norm(quote)),"Nie znaleziono tego cytatu w pełnym tekście artykułu.");
      sourceHash=createHash("sha256").update(bytes).digest("hex");
    }
    const published=source?.date?.slice(0,10) || date(raw,"published");
    need(/^\d{4}-\d{2}-\d{2}$/.test(published) && published<=today,"Wymagana dokładna data już opublikowanej wypowiedzi.");
    const horizonType=field(raw,"horizonType",50);
    need(["jawny","kontekst","brak"].includes(horizonType),"Wskaż pochodzenie terminu.");
    const knowledge=field(raw,"knowledge",60);
    need(["Wynik jest już znany","Wynik jest nadal otwarty","Do ustalenia"].includes(knowledge),"Wskaż stan wiedzy o wyniku.");
    data={knowledge,sourceId:id,sourceHash,author:source?.person || field(raw,"author",150),title:source?.title || field(raw,"title",500),url:source?.url || url(raw,"url"),published,quote,
      context:field(raw,"context"),event:field(raw,"event"),horizonType,horizon:horizonType==="brak"?"Autor nie wskazał terminu.":field(raw,"horizon"),
      test:field(raw,"test"),evidence:url(raw,"evidence")};
  }
  const insert=db().prepare("INSERT INTO entries(parent,kind,recorded,data,token) VALUES(?,?,?,?,?) ON CONFLICT(token) DO NOTHING");
  insert.run(parent,raw.kind,stamp,JSON.stringify(data),token);
  return Number(db().prepare("SELECT id FROM entries WHERE token=?").get(token)!.id);
}
