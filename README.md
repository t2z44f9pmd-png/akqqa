# 직장인 계산기 — 연차수당 · 연말정산 환급액 계산기

연봉과 남은 연차일수로 **세후 연차수당**을, 총급여와 카드·월세·연금저축 납입액으로 **연말정산 예상 환급액**을 계산하는 한국어 웹 계산기입니다.

- **라이브 사이트**: https://t2z44f9pmd-png.github.io/akqqa/
- **저장소**: https://github.com/t2z44f9pmd-png/akqqa
- 순수 HTML/CSS/JS 단일 파일. 외부 라이브러리·폰트·추적 스크립트가 없어 어디서나 그대로 동작합니다.

## 파일 구성

| 파일 | 설명 |
| --- | --- |
| `index.html` | 계산기 전체 (UI + 계산 로직). 이 파일 하나로 사이트가 완성됩니다. |
| `robots.txt` | 검색엔진 수집 허용 + sitemap 위치 |
| `sitemap.xml` | 검색엔진용 사이트맵 |
| `og-image.png` | 공유 미리보기 이미지(OG·트위터, 1200×630). `tools/make_og.py`로 생성 |
| `.nojekyll` | GitHub Pages에서 Jekyll 처리를 건너뛰어 파일을 그대로 배포 |
| `tests/verify_calc.py` | 계산 로직 검증 스크립트 (`python3 tests/verify_calc.py`) |

## 계산 기준 (2026년 귀속)

**연차수당**

- 통상시급 = (연봉 − 월 비과세액 × 12) ÷ 12 ÷ 월 소정근로시간(기본 209시간)
- 1일 통상임금 = 통상시급 × 1일 소정근로시간(기본 8시간)
- 연차수당 = 1일 통상임금 × 미사용 연차일수
- 세후 = 연차수당 − 4대보험(9.7174%) − 소득세(한계세율 기준) − 지방소득세(10%)

**연말정산**

- 근로소득공제: 500만원 이하 70% → 1,500만원 40% → 4,500만원 15% → 1억원 5% → 초과 2% (한도 2,000만원)
- 인적공제 1인당 150만원, 국민연금보험료공제(4.75%, 기준소득월액 상한 659만원)
- 신용카드 등 소득공제: 총급여 25% 초과분 × 신용 15% / 체크·현금 30%, 한도 300만원(총급여 7,000만원 이하)·250만원(초과)
- 기본세율 6~45% + 누진공제, 근로소득세액공제 55%/30%(한도 74만~20만원)
- 연금계좌 세액공제: 900만원 한도, 15%(총급여 5,500만원 이하)·12%
- 월세액 세액공제: 총급여 8,000만원 이하, 1,000만원 한도, 17%·15% (표준세액공제 13만원과 택일)
- 2026년 4대보험 근로자 부담: 국민연금 4.75% · 건강보험 3.595% · 장기요양 0.4724% · 고용보험 0.9%

> 모든 결과는 **참고용 추정치**입니다. 회사 취업규칙·상여금 구성·연말정산 공제 항목에 따라 실제 금액과 차이가 날 수 있습니다.

## 광고 붙이기 (수익화)

광고 자리는 `index.html` 안에 주석으로 표시해 두었습니다. 해당 주석을 풀고 ID만 바꾸면 됩니다.

### 1) Google AdSense

1. [adsense.google.com](https://adsense.google.com)에서 사이트(`t2z44f9pmd-png.github.io`)를 추가하고 소유 확인을 마칩니다.
2. 승인 후 **광고 → 광고 단위별**에서 반응형 광고 단위를 만듭니다.
3. `index.html`의 `<!-- ============ 광고 자리 (Google AdSense) ============ -->` 아래 주석을 풀고 `ca-pub-…` 와 `data-ad-slot` 값을 넣습니다.
4. AdSense 정책상 **콘텐츠가 충분한 페이지**여야 승인이 잘 됩니다. 이 사이트에는 계산 원리·법적 근거·FAQ가 함께 들어가 있습니다.

```html
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-XXXXXXXXXXXXXXXX" crossorigin="anonymous"></script>
<ins class="adsbygoogle" style="display:block" data-ad-client="ca-pub-XXXXXXXXXXXXXXXX" data-ad-slot="0000000000" data-ad-format="auto" data-full-width-responsive="true"></ins>
<script>(adsbygoogle = window.adsbygoogle || []).push({});</script>
```

### 2) 카카오 AdFit

1. [adfit.kakao.com](https://adfit.kakao.com)에서 매체를 등록하고 광고 단위를 만듭니다.
2. `index.html`의 AdFit 주석을 풀고 `data-ad-unit`에 발급받은 단위 ID를 넣습니다.

```html
<ins class="kakao_ad_area" style="display:none;" data-ad-unit="YOUR_ADUNIT_ID" data-ad-width="320" data-ad-height="100"></ins>
<script type="text/javascript" src="//t1.daumcdn.net/kas/static/ba.min.js" async></script>
```

광고를 넣은 뒤에는 사이트의 `개인정보처리방침`(AdSense는 필수)과 `쿠키 사용 동의` 안내를 함께 준비하는 것이 좋습니다.

## 로컬에서 확인

`index.html`을 브라우저로 열면 그냥 동작합니다. 서버가 필요하면:

```bash
cd projects/yearend-calculators
python3 -m http.server 8000
# http://localhost:8000
```

## 배포 (GitHub Pages)

```bash
gh api --method POST /user/repos -f name=akqqa -f description="연차수당·연말정산 계산기" -F homepage="https://t2z44f9pmd-png.github.io/akqqa/" -F private=false
git push -u origin main
gh api --method POST /repos/t2z44f9pmd-png/akqqa/pages -f 'source[branch]=main' -f 'source[path]=/'
```

반영까지 1~2분 걸리며, `gh api /repos/t2z44f9pmd-png/akqqa/pages` 로 상태(`status: built`)를 확인할 수 있습니다.

## 검색 노출·광고 연결 체크리스트

사이트 안에서 끝낼 수 있는 것은 모두 넣어 두었습니다(아래 표 ✓). 남은 것은 **계정 로그인이 필요한 단계**입니다.

| 항목 | 상태 | 필요한 것 |
| --- | --- | --- |
| `robots.txt` · `sitemap.xml` · canonical · OG/Twitter · JSON-LD(WebApplication·FAQPage) | ✓ 완료 | — |
| Google Search Console 등록 | ⏳ 사용자 | Google 로그인 → <https://search.google.com/search-console> → “URL 접두어” 방식으로 `https://t2z44f9pmd-png.github.io/akqqa/` 추가 → HTML 태그 확인 시 받은 `<meta name="google-site-verification" …>`를 `index.html` `<head>`에 붙이기(또는 파일 업로드) → 색인 생성 → `sitemap.xml` 제출 |
| 네이버 서치어드바이저 등록 | ⏳ 사용자 | 네이버 로그인 → <https://searchadvisor.naver.com> → 사이트 등록 → `naver-site-verification` 메타태그를 `<head>`에 붙이기 → `robots.txt`·`sitemap.xml` 제출 → “웹페이지 수집” 요청 |
| Google AdSense (애드센스) | ⏳ 사용자 | <https://adsense.google.com> 로그인 → 사이트 추가(`t2z44f9pmd-png.github.io`) → 소유 확인 → 승인 후 `ca-pub-…`·`data-ad-slot`을 `index.html` 주석 자리에 넣기 |
| 카카오 AdFit | ⏳ 사용자 | <https://adfit.kakao.com> 카카오 계정 로그인 → 매체 등록 → 광고 단위 ID를 주석 자리에 넣기 |

- 광고를 넣은 뒤에는 사이트의 `개인정보처리방침`(AdSense는 필수)·쿠키 동의 문구를 먼저 고칩니다.
- Google Search Console·네이버 서치어드바이저에 사이트를 등록하고 `sitemap.xml`을 제출하세요.
- 색인 요청 후 “연차수당 계산기”, “연말정산 환급액 계산기” 같은 검색어로 노출되기까지 보통 며칠~수 주가 걸립니다.
- 사이트맵·canonical URL은 `https://t2z44f9pmd-png.github.io/akqqa/` 기준으로 작성되어 있습니다. 도메인을 바꾸면 세 곳(`canonical`, `og:url`, `sitemap.xml`)을 함께 수정하세요.
- 공유 미리보기 이미지는 `og-image.png`(1200×630)이며 `tools/make_og.py`로 다시 만들 수 있습니다.
