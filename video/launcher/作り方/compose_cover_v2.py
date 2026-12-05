# ランチャーの表紙 v2（行間 約1.5倍＝案A・2026-12-06 本人の選び）を 1280x720 にする＋見比べ（上＝今の表紙 v1・下＝v2）とスマホ幅の見え方
# 元＝cover_v2a.png（shoot_cover_v2.js の案A＝t1 66 / t2 52 / bar 64）。表紙.jpg（v1）は上書きしない＝OKの後に古い版の置き場へ
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)


def save(im, path, **kw):
    assert not os.path.exists(path), 'もうある＝上書きしない: ' + path
    tmp = path + '.tmp.jpg'
    im.save(tmp, 'JPEG', **kw)
    os.replace(tmp, path)


new = Image.open('cover_v2a.png').convert('RGB').resize((1280, 720), Image.LANCZOS)
save(new, '表紙_v2.jpg', quality=92)
old = Image.open('表紙.jpg').convert('RGB')
assert old.size == (1280, 720), old.size

font = ImageFont.truetype(r'C:\Windows\Fonts\YuGothB.ttc', 44)
small = ImageFont.truetype(r'C:\Windows\Fonts\YuGothB.ttc', 30)
LH = 80
rows = [('前の表紙（行間 そのまま）', old, (40, 40, 40)), ('新しい表紙（行間 約1.5倍）', new, (196, 24, 24))]
canvas = Image.new('RGB', (1280, len(rows) * (720 + LH)), (255, 255, 255))
d = ImageDraw.Draw(canvas)
y = 0
for label, im, color in rows:
    d.text((24, y + 16), label, font=font, fill=color)
    y += LH
    canvas.paste(im, (0, y))
    y += 720
save(canvas, os.path.join('確かめ_表紙', '見比べ_v2_PC.jpg'), quality=88)
W = 390
H = round(720 * W / 1280)
ph = Image.new('RGB', (W * 2 + 60, H + 70), (255, 255, 255))
d = ImageDraw.Draw(ph)
for i, (label, im, color) in enumerate(rows):
    x = 20 + i * (W + 20)
    d.text((x, 14), label.split('（')[0], font=small, fill=color)
    ph.paste(im.resize((W, H), Image.LANCZOS), (x, 56))
save(ph, os.path.join('確かめ_表紙', '見比べ_v2_スマホ幅.jpg'), quality=90)
print('できた 表紙_v2.jpg', new.size, '／見比べ 2枚')
