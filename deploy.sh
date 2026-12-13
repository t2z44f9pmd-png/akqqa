#!/usr/bin/env bash
# 저장소가 준비된 뒤 실행: 푸시 → GitHub Pages 활성화 → 상태 확인
set -uo pipefail
OWNER="t2z44f9pmd-png"
REPO="yearend-calculators"
cd "$(dirname "$0")"

if ! git remote get-url origin >/dev/null 2>&1; then
  git remote add origin "https://github.com/$OWNER/$REPO.git"
fi

echo "▶ 1/3 푸시"
git push -u origin main || exit 1

echo "▶ 2/3 GitHub Pages 활성화"
gh api --method POST "/repos/$OWNER/$REPO/pages" \
  -f 'source[branch]=main' -f 'source[path]=/' 2>&1 | head -5

echo "▶ 3/3 상태 확인"
gh api "/repos/$OWNER/$REPO/pages" --jq '{status, html_url, source}' 2>&1 | head -5
