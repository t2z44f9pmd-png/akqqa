"""Verify the calculator math (Python mirror of index.html JS)."""

RATE = {"np":0.0475,"hi":0.03595,"ltc":0.004724,"ei":0.009}
SOCIAL = sum(RATE.values())
NP_CAP = 6_590_000
BASIC = 1_500_000
STD = 130_000
BRACKETS = [(14_000_000,0.06,0),(50_000_000,0.15,1_260_000),(88_000_000,0.24,5_760_000),
            (150_000_000,0.35,15_440_000),(300_000_000,0.38,19_940_000),
            (500_000_000,0.40,25_940_000),(1_000_000_000,0.42,35_940_000),(float('inf'),0.45,65_940_000)]

def calc_tax(base):
    if base <= 0: return 0
    for cap, rate, prog in BRACKETS:
        if base <= cap: return base*rate - prog
    return 0

def mrate(base):
    for cap, rate, _ in BRACKETS:
        if base <= cap: return rate
    return 0.45

def earned(g):
    if g <= 0: return 0
    if g <= 5_000_000: d = g*0.70
    elif g <= 15_000_000: d = 3_500_000 + (g-5_000_000)*0.40
    elif g <= 45_000_000: d = 7_500_000 + (g-15_000_000)*0.15
    elif g <= 100_000_000: d = 12_000_000 + (g-45_000_000)*0.05
    else: d = 14_750_000 + (g-100_000_000)*0.02
    return min(d, 20_000_000, g)

def cap(g):
    if g <= 33_000_000: return 740_000
    if g <= 70_000_000: return max(660_000, 740_000-(g-33_000_000)*0.008)
    if g <= 120_000_000: return max(500_000, 660_000-(g-70_000_000)*0.5)
    return max(200_000, 500_000-(g-120_000_000)*0.5)

def emp_credit(tax, g):
    if tax <= 0: return 0
    c = tax*0.55 if tax <= 1_300_000 else 715_000 + (tax-1_300_000)*0.30
    return min(c, cap(g), tax)

def pension_ded(g, nontax=0):
    m = max(0,(g-nontax*12)/12)
    return min(m, NP_CAP)*RATE["np"]*12

def baseline(g, deps, nontax=0, extra_pension=0):
    income = max(0, g-earned(g))
    base = max(0, income - BASIC*deps - (pension_ded(g,nontax)+extra_pension))
    tax = calc_tax(base)
    return {"base":base,"tax":tax,"credit":emp_credit(tax,g),"total":max(0,tax-emp_credit(tax,g)-STD)}

def card_ded(g, credit, check):
    th = g*0.25
    total = credit+check
    ded = 0
    if total > th:
        credit_over = max(0, credit-th)
        credit_in = credit-credit_over
        check_over = max(0, check-max(0, th-credit_in))
        ded = credit_over*0.15 + check_over*0.30
    limit = 3_000_000 if g <= 70_000_000 else 2_500_000
    return {"threshold":th,"total":total,"deduction":max(0,min(ded,limit)),"raw":ded,"limit":limit,"capped":ded>limit}

def leave(salary, nontax, days, hours, mhours, deps):
    taxable = max(0, salary-nontax*12)
    monthly = taxable/12
    hourly = monthly/mhours
    daily = hourly*hours
    allow = daily*days
    before = baseline(taxable, deps, 0)
    after = baseline(taxable+allow, deps, 0, allow*RATE["np"])
    it = max(0, after["total"]-before["total"])
    local = it*0.10
    ins = allow*SOCIAL
    return dict(hourly=hourly,daily=daily,allow=allow,ins=ins,it=it,local=local,
                net=allow-ins-it-local, eff=(allow-(allow-ins-it-local))/allow if allow else 0)

def yearend(gross, deps, credit, check, rent, rent_ok, pension, withheld=None):
    e = earned(gross); income = gross-e
    pd = pension_ded(gross)
    bd = BASIC*deps
    card = card_ded(gross, credit, check)
    dsum = bd+pd+card["deduction"]
    base = max(0, income-dsum)
    tax = calc_tax(base)
    ec = emp_credit(tax, gross)
    used = min(max(0,pension), 9_000_000)
    prate = 0.15 if gross <= 55_000_000 else 0.12
    pc = used*prate
    r_ok = rent_ok and gross <= 80_000_000 and rent > 0
    rbase = min(rent, 10_000_000) if r_ok else 0
    rrate = 0.17 if gross <= 55_000_000 else 0.15
    rraw = rbase*rrate
    use_rent = rraw > STD
    rc = rraw if use_rent else 0
    std = 0 if use_rent else STD
    credits = ec+pc+rc+std
    final = max(0, tax-credits)
    auto = baseline(gross, deps, 0)["total"]
    wh = auto if withheld is None else withheld
    diff = wh-final
    return dict(earned=e, income=income, pd=pd, bd=bd, card=card, dsum=dsum, base=base, tax=tax,
                ec=ec, pc=pc, rc=rc, std=std, final=final, wh=wh, diff=diff, local=diff*0.1,
                total=diff*1.1, marginal=mrate(base), prate=prate, rrate=rrate, rraw=rraw)

print("=== 연차수당 ===")
for args in [(40_000_000,200_000,5,8,209,1),(50_000_000,200_000,10,8,209,2),(30_000_000,200_000,15,8,209,1),(70_000_000,200_000,3,8,209,3)]:
    r = leave(*args)
    print(f"연봉 {args[0]:,} / {args[2]}일 → 시급 {r['hourly']:,.0f} 1일 {r['daily']:,.0f} 세전 {r['allow']:,.0f} 4대 {r['ins']:,.0f} 소득세 {r['it']:,.0f} 지방 {r['local']:,.0f} 세후 {r['net']:,.0f} (공제율 {r['eff']*100:.1f}%)")

print("\n=== 연말정산 ===")
cases = [
    (40_000_000,1,12_000_000,4_000_000,0,False,3_000_000),
    (40_000_000,1,0,0,0,False,0),
    (50_000_000,2,15_000_000,5_000_000,8_400_000,True,6_000_000),
    (35_000_000,1,3_000_000,2_000_000,0,False,0),
    (80_000_000,3,20_000_000,6_000_000,0,True,9_000_000),
    (120_000_000,1,30_000_000,10_000_000,0,False,9_000_000),
]
for c in cases:
    r = yearend(*c)
    print(f"총급여 {c[0]:,} deps{c[1]} 카드{c[2]:,}/{c[3]:,} 월세{c[4]:,}({c[5]}) 연금{c[6]:,}")
    print(f"   공제 {r['dsum']:,.0f} 과표 {r['base']:,.0f} 산출 {r['tax']:,.0f} 근소공제 {r['ec']:,.0f} 연금 {r['pc']:,.0f} 월세 {r['rc']:,.0f}(표준 {r['std']:,.0f}) 결정 {r['final']:,.0f}")
    print(f"   기납부(추정) {r['wh']:,.0f} → 환급 {r['diff']:,.0f} (지방포함 {r['total']:,.0f}) 카드공제 {r['card']['deduction']:,.0f}/{r['card']['limit']:,.0f}")

print("\n=== 직접입력 모드 ===")
r = yearend(40_000_000,1,12_000_000,4_000_000,0,False,3_000_000, withheld=1_200_000)
print(f"기납부 1,200,000 → 결정 {r['final']:,.0f} 환급 {r['diff']:,.0f}")

print("\n=== 카드 문턱/한도 ===")
for g,c,ch in [(40_000_000,10_000_000,2_000_000),(40_000_000,5_000_000,5_000_000),(70_000_000,40_000_000,10_000_000)]:
    d = card_ded(g,c,ch); print(f"{g:,} 카드{c:,}+체크{ch:,} 문턱{d['threshold']:,.0f} → 공제 {d['deduction']:,.0f} (raw {d['raw']:,.0f}, limit {d['limit']:,.0f})")
