#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${1:-http://localhost:5000}"

echo "==> Health"
curl -s "$BASE_URL/health" | python -m json.tool

echo "==> Embed"
curl -s -X POST "$BASE_URL/embed" \
  -H "Content-Type: application/json" \
  -d '{"texts":["The cat sits on the mat.","A feline is on a rug."]}' \
  | python -m json.tool

echo "==> Similarity"
curl -s -X POST "$BASE_URL/similarity" \
  -H "Content-Type: application/json" \
  -d '{"text_a":"The cat sits on the mat.","text_b":"A feline is on a rug."}' \
  | python -m json.tool
