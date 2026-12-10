"""Sprawdza opublikowane karty względem korpusu i buduje dane dla interfejsu."""
import hashlib
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "lib/analiza"
CORPUS = ROOT / "korpus"
AUTHORS = {
    "wojczal": ("krzysztof-wojczal", "Krzysztof Wojczal"),
    "bartosiak": ("jacek-bartosiak", "Jacek Bartosiak"),
    "dymek": ("jakub-dymek", "Jakub Dymek"),
}
VERDICTS = {"tak", "nie", "otwarta", "niejednoznaczna", "warunkowa", "poza-punktacja", "liczbowa"}

def lines(file):
    return [json.loads(line) for line in file.read_text().splitlines() if line.strip()]

def normalized(text):
    return " ".join(text.split())

def publish():
    index = {r["id"]: r for r in lines(CORPUS / "indeks.jsonl")}
    overrides_path = DATA / "korekty.json"
    changes = json.loads(overrides_path.read_text()) if overrides_path.exists() else {}
    histories = json.loads((DATA / "historia.json").read_text())
    for record in histories:
        for step in record["revisions"]:
            item = index[step["sourceId"]]
            assert normalized(step["quote"]) in normalized((CORPUS/item["file"]).read_text())
            assert item["date"] == step["date"] and item["status"] == "public_text"
    cards, sources, reviews, documents, ids = [], {}, {}, [], set()
    raw_card_sources = set()
    for key, (slug, name) in AUTHORS.items():
        raw = json.loads((DATA / (key + ".json")).read_text())
        raw_card_sources.update(c["sourceId"] for c in raw["cards"])
        extra_path = DATA / (key + "-uzupelnienie.json")
        additions = json.loads(extra_path.read_text()) if extra_path.exists() else []
        ledger = {r["sourceId"]: r for r in lines(CORPUS / "analiza" / (key + ".jsonl"))}
        assert set(ledger) == {s["id"] for s in index.values() if s["person"] == name}
        review = raw["review"]
        reviews[slug] = {k: review[k] for k in ("eligible", "screened", "manual", "description")}
        for source in index.values():
            if source["person"] != name or not source.get("file"):
                continue
            row = ledger[source["id"]]
            documents.append(dict(id=source["id"], p=slug, t=source["title"], d=source["date"], s=source["source"],
                                  u=source["url"], full=source["status"]=="public_text", stage=row["stage"], why=row.get("reason", ""), candidates=len(row.get("candidates",[]))))
        for original in [*raw["cards"], *additions]:
            c = {**original, **changes.get(original["id"], {})}
            if c.get("withdrawn"):
                continue
            source = index[c["sourceId"]]
            assert source["person"] == name and source["status"] == "public_text", c["id"]
            assert c["id"] not in ids and re.fullmatch(r"[a-z0-9-]+", c["id"]), c["id"]
            ids.add(c["id"])
            assert c["verdict"] in VERDICTS, c["id"]
            assert c["probability"] is None or 0 <= c["probability"] <= 1, c["id"]
            if c["verdict"] in ("tak","nie"):
                assert c.get("direction") in ("tak","nie") and c["evidence"], c["id"]
            assert all(urlparse(e["url"]).scheme in ("http","https") for e in c["evidence"]), c["id"]
            assert len(c["clarity"]) in (4,5) and len(c["reasoning"]) == 4, c["id"]
            assert all(v is None or isinstance(v,str) and v.strip() for v in c["clarity"]+c["reasoning"]), c["id"]
            assert c.get("verifiedBeforeOutcome") in (None,True,False) and c["version"].strip(), c["id"]
            c["verifiedBeforeOutcome"] = c.get("verifiedBeforeOutcome") is True
            text = (CORPUS/source["file"]).read_text()
            q = normalized(c["quote"])
            assert q and q in normalized(text), "Cytat poza źródłem: " + c["id"]
            blocks = [normalized(p) for p in re.split(r"\n\s*\n",text) if p.strip()]
            start = normalized(text).index(q)
            paragraph = next((i for i in range(len(blocks)) if len(" ".join(blocks[:i+1])) > start), None)
            assert paragraph is not None, c["id"]
            if c["verdict"] == "liczbowa":
                assert c["measurementNote"] and c["measurements"] and c["evidence"], c["id"]
                for m in c["measurements"]:
                    assert m["label"] and m["relation"] in ("point", "below"), c["id"]
                    assert all(isinstance(m[k], (int, float)) for k in ("estimate", "observed")), c["id"]
                    assert ("includingPublicationDay" not in m or isinstance(m["includingPublicationDay"], (int,float))), c["id"]
                    assert m.get("unit") or "includingPublicationDay" in m, c["id"]
            if c.get("excludeRubric"):
                c["clarity"], c["reasoning"] = [], []
            fields = ("id","sourceId","title","quote","interpretation","horizon","probability","verdict","ruling","evidence","rationale","clarity","reasoning","version","verifiedBeforeOutcome")
            qualified = c["verdict"] in ("tak","nie") and c["verifiedBeforeOutcome"] and c.get("scoreEligible",True)
            if obs := c.get("observation"):
                assert not qualified and c["verdict"] not in ("liczbowa","poza-punktacja"), c["id"]
                assert obs["direction"] in ("aligned","opposed") and obs["note"].strip(), c["id"]
                assert source["date"] and date.fromisoformat(obs["date"]) > date.fromisoformat(source["date"][:10]), c["id"]
                assert obs["url"] in {e["url"] for e in c["evidence"]}, c["id"]
            score_note = c.get("scoreNote") or ("Udokumentowane brzmienie i kierunek można porównać w okresie tej prognozy." if qualified else "Rozstrzygnięcie ma charakter rekonstrukcji. Brakuje niezależnego potwierdzenia cytatu sprzed wyniku." if c["verdict"] in ("tak","nie") else "Brak rozstrzygnięcia spełniającego warunki porównania kierunku.")
            cards.append({**{k:c[k] for k in ("measurements","measurementNote","observation") if k in c},"scoreEligible":qualified,"scoreNote":score_note,**{f:c[f] for f in fields},"direction":c.get("direction"),"person":slug,"paragraph":paragraph+1,"family":c.get("family") or c["id"]})
            sources[c["sourceId"]] = dict(title=source["title"], person=name, date=source["date"], url=source["url"], publisher=source["source"],
                archive=source.get("archive_url") or source.get("archived_url"), modified=source.get("modified"), file=source["file"], sha256=hashlib.sha256((CORPUS/source["file"]).read_bytes()).hexdigest())
    for doc in documents:
        if doc["id"] in sources and doc["id"] not in raw_card_sources:
            doc["why"] = "Przy ponownym sprawdzeniu opracowano wypowiedź z tej publikacji. Poniżej znajduje się karta z cytatem i decyzją."
    assert set(changes) <= ids
    cards.sort(key=lambda c:(sources[c["sourceId"]]["date"] or "", c["id"]),reverse=True)
    documents.sort(key=lambda r:(r["d"] or "",r["t"]),reverse=True)
    for filename, result in [("publikacja.json", dict(cards=cards, sources=sources, reviews=reviews)), ("materialy.json", documents)]:
        file = DATA / filename
        file.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(f"Sprawdzono {len(cards)} kart, {len(sources)} źródeł kart i {len(documents)} pozycji z tekstem.")

if __name__ == "__main__":
    publish()
