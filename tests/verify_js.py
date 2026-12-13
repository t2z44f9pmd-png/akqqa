"""Verify index.html: JS syntax + calculation logic against expected values."""
import re, json, sys
import quickjs

html = open('index.html', encoding='utf-8').read()

# --- 1) 모든 <script> 본문 추출 (인라인 JS) ---
scripts = re.findall(r'<script(?![^>]*type="application/ld\+json")[^>]*>(.*?)</script>', html, re.S)
js = "\n".join(s for s in scripts if s.strip())
print(f"script blocks: {len(scripts)}, chars: {len(js)}")

ctx = quickjs.Context()
# new Function(...) 은 실행하지 않고 컴파일만 한다 → 문법 오류 검출
try:
    ctx.eval("new Function(%s)" % json.dumps(js))
    print("✓ JS 문법 오류 없음")
except Exception as e:
    print("✗ JS 문법 오류:", e)
    sys.exit(1)

# --- 2) 계산 로직만 떼어내 실행 ---
def slice_between(start, end):
    i = js.index(start); j = js.index(end, i)
    return js[i:j]

constants = slice_between("const RATE = {", "/* =========================================================================\n   2. 상태")
logic = slice_between("function readLeaveInputs", "/* =========================================================================\n   6. 이벤트") \
    .split("function renderLeave")[0]
logic2 = slice_between("function readYearEndInputs", "function renderYearEnd").split("function renderYearEnd")[0]

prog = constants + "\n" + logic + "\n" + logic2 + """
globalThis.__leave = (salary, nontax, days, hours, mhours, deps) => {
  const annualTaxable = Math.max(0, salary - nontax*12);
  const monthlyOrdinary = annualTaxable/12;
  const hourly = monthlyOrdinary/mhours;
  const daily = hourly*hours;
  const allowance = daily*days;
  const before = baselineTax(annualTaxable, deps, 0);
  const after = baselineTax(annualTaxable + allowance, deps, 0, allowance*RATE.np);
  const it = Math.max(0, after.total-before.total);
  const local = it*0.1, ins = allowance*SOCIAL_TOTAL;
  return {hourly, daily, allowance, ins, it, local, net: allowance-ins-it-local};
};
globalThis.__ye = (gross, deps, credit, check, rent, rentOk, pension) => computeYearEnd({
  gross, deps, cardCredit: credit, cardCheck: check, rentEligible: rentOk,
  rent, pension, withheldMode:'auto', withheldInput:0, inclLocal:true
});
globalThis.__cards = cardDeduction;
"""
ctx.eval(prog)

def close(a, b, tol=1.0):
    return abs(a-b) <= tol

cases_leave = [
    # salary, nontax, days, hours, monthlyHours, deps, expected allowance
    (40_000_000, 200_000, 5, 8, 209, 1, 599_681),
    (50_000_000, 200_000, 10, 8, 209, 2, 1_518_341),
    (30_000_000, 200_000, 15, 8, 209, 1, 1_320_574),
    (36_000_000, 0, 8, 8, 209, 1, 918_660),
]
ok = True
for c in cases_leave:
    r = ctx.eval("JSON.stringify(__leave(%d,%d,%d,%d,%d,%d))" % c[:6])
    r = json.loads(r)
    passed = close(r['allowance'], c[6], 2)
    ok &= passed
    print(("✓" if passed else "✗"), f"연차 {c[0]:,} / {c[2]}일 → 세전 {r['allowance']:,.0f} (기대 {c[6]:,}) 세후 {r['net']:,.0f}")

cases_ye = [
    # gross, deps, card, check, rent, rentOk, pension, expected finalTax, expected refund(국세)
    (40_000_000, 1, 12_000_000, 4_000_000, 0, False, 3_000_000, 1_053_500, 675_000),
    (40_000_000, 1, 0, 0, 0, False, 0, 1_728_500, 0),
    (50_000_000, 2, 15_000_000, 5_000_000, 8_400_000, True, 6_000_000, 327_000, 2_479_250),
    (35_000_000, 1, 3_000_000, 2_000_000, 0, False, 0, 1_086_625, 0),
]
for c in cases_ye:
    r = json.loads(ctx.eval("JSON.stringify(__ye(%d,%d,%d,%d,%d,%s,%d))" % c[:5] + (str(c[5]).lower(), c[6]) if False else "JSON.stringify(__ye(%d,%d,%d,%d,%d,%s,%d))" % (c[0],c[1],c[2],c[3],c[4],str(c[5]).lower(),c[6])))
    passed = close(r['finalTax'], c[7], 2) and close(r['diff'], c[8], 2)
    ok &= passed
    print(("✓" if passed else "✗"), f"연말 {c[0]:,} → 결정세액 {r['finalTax']:,.0f} (기대 {c[7]:,}) 환급 {r['diff']:,.0f} (기대 {c[8]:,})")

# 카드 공제 경계
card = json.loads(ctx.eval("JSON.stringify(__cards(40000000, 10000000, 2000000))"))
print(("✓" if close(card['deduction'], 600_000, 1) else "✗"), f"카드 문턱 공제 {card['deduction']:,.0f} (기대 600,000)")
ok &= close(card['deduction'], 600_000, 1)

print("\n결과:", "전체 통과" if ok else "실패 있음")
sys.exit(0 if ok else 1)
