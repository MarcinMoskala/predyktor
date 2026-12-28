#!/usr/bin/env bash
# Statyczna kopia strony do GitHub Pages (adres https://<user>.github.io/predyktor/).
# Użycie: scripts/eksport_statyczny.sh [katalog_wyjściowy]   (domyślnie: out-pages)
# Buduje aplikację z BASE_PATH=/predyktor, uruchamia ją lokalnie i zapisuje HTML wszystkich
# podstron (lista adresów z lib/dane/predyktor.json + linki znalezione na stronach).
set -euo pipefail
cd "$(dirname "$0")/.."
OUT="$(realpath -m "${1:-out-pages}")"
BASE=/predyktor
PORT=3199
TMP="$(mktemp -d)"

BASE_PATH=$BASE npm run build
fuser -k $PORT/tcp 2>/dev/null || true
BASE_PATH=$BASE npx next start -p $PORT > "$TMP/server.log" 2>&1 &
SERVER=$!
sleep 1
trap 'pkill -P $SERVER 2>/dev/null; kill $SERVER 2>/dev/null; fuser -k $PORT/tcp 2>/dev/null || true; rm -rf "$TMP"' EXIT
for i in $(seq 60); do curl -sf -o /dev/null "http://localhost:$PORT$BASE" && break; sleep 1; done

python3 - "$PORT" "$BASE" > "$TMP/urls.txt" <<'EOF'
import json, sys
port, base = sys.argv[1], sys.argv[2]
d = json.load(open("lib/dane/predyktor.json"))
u = [base, f"{base}/szukaj.json", f"{base}/analitycy", f"{base}/ksiazki", f"{base}/zrodla", f"{base}/jak-oceniamy", f"{base}/metodologia", f"{base}/wiadomosci", f"{base}/wspoltworz"]
for a in d["analysts"]:
    u.append(f"{base}/analitycy/{a['id']}")
    u += [f"{base}/analitycy/{a['id']}/{m}" for m in ("jakosc", "wyjasnienia", "jasnosc", "czestotliwosc")]
for z in d["outlets"]:
    strona = f"{base}/ksiazki/{z['bookId']}" if z.get("bookId") else f"{base}/zrodla/{z['id']}"
    u += [strona] + [f"{strona}/{m}" for m in ("jakosc", "wyjasnienia", "jasnosc", "czestotliwosc")]
preds = d["predictions"].values() if isinstance(d["predictions"], dict) else d["predictions"]
u += [f"{base}/predykcje/{p['id']}" for p in preds]
u += [f"{base}/wypowiedzi/{s}" for s in d["statements"]]
u += [f"{base}/materialy/{i}" for i, s in d["sources"].items() if s.get("explain") and not s.get("bookId")]
print("\n".join(f"http://localhost:{port}{x}" for x in u))
EOF
echo "Adresów startowych: $(wc -l < "$TMP/urls.txt")"

cd "$TMP"
wget -q -r -l 2 -p -E -nH --reject-regex '(\?_rsc|/api/|[?&]okres=)' -e robots=off -i urls.txt || true
rm -rf "$OUT"; mkdir -p "$OUT"
cp -r "$TMP${BASE}/." "$OUT/"
cp "$TMP${BASE}.html" "$OUT/index.html"
[ -f "$OUT/404.html" ] || curl -s "http://localhost:$PORT$BASE/nie-ma-takiej-strony" > "$OUT/404.html"
touch "$OUT/.nojekyll"
echo "Gotowe: $OUT ($(find "$OUT" -type f | wc -l) plików, $(du -sh "$OUT" | cut -f1))"
