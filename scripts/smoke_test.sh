#!/usr/bin/env bash
# Vérifie de bout en bout qu'une instance de ShortLink fonctionne.
# Usage : ./scripts/smoke_test.sh http://localhost:8080
set -euo pipefail

BASE="${1:-http://localhost:8080}"

echo "1) Santé de l'application"
curl -fsS "$BASE/health"
echo

echo "2) Création d'un lien court"
CODE=$(curl -fsS -X POST "$BASE/shorten" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.python.org/"}' \
  | python3 -c "import sys, json; print(json.load(sys.stdin)['code'])")
echo "   code = $CODE"

echo "3) Redirection"
STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$BASE/$CODE")
if [ "$STATUS" != "307" ]; then
  echo "❌ Attendu 307, reçu $STATUS"
  exit 1
fi

echo "4) Compteur de clics"
curl -fsS "$BASE/stats/$CODE" | grep -q '"clicks":1'

echo "✅ Smoke test réussi"