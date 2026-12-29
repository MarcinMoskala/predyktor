"""Dane strony „Ewolucja poglądów” są spójne: etapy idą po kolei, cytaty istnieją, a wycofane wypowiedzi nie wracają."""
import json
from rodzaje import PRED, ROOT, load
from ewolucja import MIN_MATERIALOW, MIN_WYPOWIEDZI

obce = load(PRED / "nie-ten-mowca.json").keys()
sprawy = json.loads((ROOT / "lib/dane/ewolucja.json").read_text(encoding="utf-8"))
assert sprawy
for s in sprawy:
    assert s["people"], s["id"]
    for p in s["people"]:
        gdzie = f"{s['id']}/{p['person']}"; w = {x["id"]: x for x in p["statements"]}
        assert len(w) >= MIN_WYPOWIEDZI and p["materials"] >= MIN_MATERIALOW, gdzie
        assert not w.keys() & obce, f"{gdzie}: cudze słowa"
        assert all(0 <= x["stance"] < len(s["scale"]) and x["gist"] and x["quote"] and x["url"] for x in w.values()), gdzie
        assert [x["date"] for x in p["statements"]] == sorted(x["date"] for x in p["statements"]), gdzie
        assert all(a["to"] <= b["from"] for a, b in zip(p["stages"], p["stages"][1:])), f"{gdzie}: etapy nachodzą na siebie"
        for e in p["stages"]:
            assert e["statementIds"] and all(e["from"] <= w[i]["date"] <= e["to"] for i in e["statementIds"]), gdzie
print("OK:", ", ".join(f"{s['id']} {len(s['people'])} os." for s in sprawy))
