# 暴落リバウンドの表紙 v1 を 1280x720 にする＋見比べ（上＝ランチャーの本番の表紙 v2〔12/6 本人の決めで OK〕・下＝暴落リバウンド）とスマホ幅の見え方（2026-12-07・ランチャーの compose_cover_v2.py の写し）
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
REF = os.path.join('..', '作業_プラグイン動画_ランチャー_20261205', '表紙_v2.jpg')


def save(im, path, **kw):
    assert not os.path.exists(path), 'もうある＝上書きしない: ' + path
    tmp = path + '.tmp.jpg'
    im.save(tmp, 'JPEG', **kw)
    os.replace(tmp, path)


new = Image.open('cover_v1.png').convert('RGB').resize((1280, 720), Image.LANCZOS)
save(new, '表紙.jpg', quality=92)
old = Image.open(REF).convert('RGB')
assert old.size == (1280, 720), old.size

font = ImageFont.truetype(r'C:\Windows\Fonts\YuGothB.ttc', 44)
small = ImageFont.truetype(r'C:\Windows\Fonts\YuGothB.ttc', 30)
LH = 80
rows = [('ランチャーの表紙（OK済みの形）', old, (40, 40, 40)), ('暴落リバウンドの表紙', new, (196, 24, 24))]
canvas = Image.new('RGB', (1280, len(rows) * (720 + LH)), (255, 255, 255))
d = ImageDraw.Draw(canvas)
y = 0
for label, im, color in rows:
    d.text((24, y + 16), label, font=font, fill=color)
    y += LH
    canvas.paste(im, (0, y))
    y += 720
save(canvas, os.path.join('確かめ_表紙', '見比べ_PC.jpg'), quality=88)
W = 390
H = round(720 * W / 1280)
ph = Image.new('RGB', (W * 2 + 60, H + 70), (255, 255, 255))
d = ImageDraw.Draw(ph)
for i, (label, im, color) in enumerate(rows):
    x = 20 + i * (W + 20)
    d.text((x, 14), label.split('（')[0].replace('の表紙', ''), font=small, fill=color)
    ph.paste(im.resize((W, H), Image.LANCZOS), (x, 56))
save(ph, os.path.join('確かめ_表紙', '見比べ_スマホ幅.jpg'), quality=90)
print('できた 表紙.jpg', new.size, '／見比べ 2枚')
