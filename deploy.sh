#!/usr/bin/env bash
# 저장소가 준비된 뒤 실행: 확인 → 푸시 → GitHub Pages 활성화 → 상태 확인
set -uo pipefail
OWNER="t2z44f9pmd-png"
REPO="yearend-calculators"
cd "$(dirname "$0")"

echo "▶ 0/3 저장소 확인"
if ! gh api "/repos/$OWNER/$REPO" >/dev/null 2>&1; then
  cat <<'MSG'
✗ 저장소를 볼 수 없습니다. 둘 중 하나입니다.
  1) 아직 만들지 않음 → https://github.com/new 에서 이름 `yearend-calculators`, Public으로 생성
  2) 만들었지만 Pickle 앱에 권한이 없음 → https://github.com/apps/pickle/installations/new
     (또는 GitHub → Settings → Applications → Pickle → Configure → Repository access에 저장소 추가)
MSG
  exit 2
fi

if ! git remote get-url origin >/dev/null 2>&1; then
  git remote add origin "https://github.com/$OWNER/$REPO.git"
fi

echo "▶ 1/3 푸시"
git push -u origin main || exit 1

echo "▶ 2/3 GitHub Pages 활성화 (이미 켜져 있으면 오류 없이 넘어감)"
gh api --method POST "/repos/$OWNER/$REPO/pages" \
  -f 'source[branch]=main' -f 'source[path]=/' 2>&1 | head -5

echo "▶ 3/3 상태 확인 (status=built 가 되면 라이브)"
for i in 1 2 3 4 5 6; do
  gh api "/repos/$OWNER/$REPO/pages" --jq '{status, html_url, source}' 2>&1 | head -5
  sleep 15
done
