"""Reprodukcja próby z zachowanej ramy, niezależna od późniejszych zmian rejestru."""
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent

def draw(frame, seed):
    rng = random.Random(seed)
    sample = []
    for author in sorted({r["person"] for r in frame}):
        rows = sorted((r for r in frame if r["person"] == author), key=lambda r:(r["date"], r["id"]))
        strata = [rows[len(rows)*i//4:len(rows)*(i+1)//4] for i in range(4)]
        while True:
            batch = [r for s in strata for r in rng.sample(s,5)]
            if {r["registered"] for r in batch} == {True, False}:
                break
        sample.extend(batch)
    return sample

if __name__ == "__main__":
    setup = json.loads((HERE/"protokol.json").read_text())
    selected = draw(json.loads((HERE/"rama.json").read_text()),setup["seed"])
    assert [r["id"] for r in selected] == setup["ids"]
    print("Odtworzono 60 identyfikatorów.")
    import hashlib
    for field, file in [("registrySnapshotSha256","rejestr-przed.json"),("frameSha256","rama.json")]:
        assert hashlib.sha256((HERE/file).read_bytes()).hexdigest() == setup[field], file
    replacements = json.loads((HERE/"rozwiniecia.json").read_text())
    actual = [replacements.get(r["id"],r)["id"] for r in selected]
    assert len(set(actual)) == 60
    print("Zgodne sumy kontrolne ramy i rejestru. Po rozwinięciu odsyłaczy nadal 60 odrębnych artykułów.")
