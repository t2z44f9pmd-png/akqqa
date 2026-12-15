#!/usr/bin/env python3
"""OG(공유 미리보기) 이미지 생성 — 1200x630 PNG. 사이트 디자인 색만 사용합니다."""
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
REG = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf"

def font(sz):
    return ImageFont.truetype(REG, sz)

img = Image.new("RGB", (W, H), "#0b1633")
d = ImageDraw.Draw(img)

# 세로 그라데이션 배경
top = (9, 20, 48)
bot = (18, 38, 92)
for y in range(H):
    t = y / (H - 1)
    d.line([(0, y), (W, y)], fill=(
        int(top[0] + (bot[0] - top[0]) * t),
        int(top[1] + (bot[1] - top[1]) * t),
        int(top[2] + (bot[2] - top[2]) * t),
    ))

# 오른쪽 위 파란 글로우 (부드러운 원)
glow = Image.new("RGB", (W, H), (0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([W - 520, -300, W + 260, 480], fill=(47, 107, 255))
glow = glow.filter(__import__("PIL.ImageFilter", fromlist=["ImageFilter"]).GaussianBlur(160))
img = Image.blend(img, Image.blend(img, glow, 0.55), 0.55)
d = ImageDraw.Draw(img)

# 왼쪽 아래 옅은 글로우
glow2 = Image.new("RGB", (W, H), (0, 0, 0))
g2 = ImageDraw.Draw(glow2)
g2.ellipse([-320, H - 220, 460, H + 260], fill=(30, 58, 138))
glow2 = glow2.filter(__import__("PIL.ImageFilter", fromlist=["ImageFilter"]).GaussianBlur(140))
img = Image.blend(img, glow2, 0.45)
d = ImageDraw.Draw(img)

X = 88

# 상단 배지: 직장인 계산기
badge_f = font(30)
label = "직장인 계산기"
tw = d.textlength(label, font=badge_f)
pad_x, pad_y = 22, 12
bx0, by0 = X, 74
bx1, by1 = bx0 + tw + pad_x * 2, by0 + 30 + pad_y * 2 - 8
d.rounded_rectangle([bx0, by0, bx1, by1], radius=14, fill=(26, 45, 92), outline=(96, 132, 214), width=2)
d.text((bx0 + pad_x, by0 + pad_y - 4), label, font=badge_f, fill=(206, 222, 255))

# 제목
h1 = font(96)
d.text((X, 168), "연차수당 · 연말정산", font=h1, fill=(255, 255, 255), stroke_width=2, stroke_fill=(255, 255, 255))
d.text((X, 282), "계산기", font=h1, fill=(255, 255, 255), stroke_width=2, stroke_fill=(255, 255, 255))

# 구분선
d.rounded_rectangle([X, 434, X + 120, 442], radius=4, fill=(108, 147, 255))

# 부제
sub = font(34)
d.text((X, 476), "2026년 근로소득 세율·4대보험 요율 반영", font=sub, fill=(186, 203, 233))
d.text((X, 524), "무료 · 회원가입 없음 · 입력값은 브라우저에만", font=sub, fill=(150, 171, 209))

img.save("og-image.png", "PNG", optimize=True)
print("saved og-image.png", img.size)
