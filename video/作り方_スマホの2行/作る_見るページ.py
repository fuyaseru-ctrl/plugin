# 2行を足した下書きを本人に見せるページ（下書き_見る_vN.html）と、今の動画との見比べの絵を作る（2026-12-02・踏み上げ狙いの 下書き_見る_v3.html と同じ形）
#   使い方：py 作る_見るページ.py <作業フォルダ> <名前（【】の中）> <今の時間割.json> <新しい時間割.json> <今の動画.mp4> <新しい下書き.mp4> <足した2行の最初の字幕の番号>
#   出す物＝下書き_見る_vN.html（N＝新しい下書きの番号）・見せる_下書き_vN\見比べ_今と_vN.jpg（上＝今の動画の「押すだけ」・中と下＝新しい下書きのスマホの場面）
import json, os, re, subprocess, sys
d, name, tl_old, tl_new, mp4_old, mp4_new, I = sys.argv[1:8]
I = int(I)
# --並べ直した <今の動画の秒>＝字幕を18%に上げて絵を詰め直した動画（相場環境・大株主・逆指値）。見比べに、その秒の場面の今と新しい物を足し、説明の文を変える
RE = float(sys.argv[sys.argv.index('--並べ直した') + 1]) if '--並べ直した' in sys.argv else None
os.chdir(d)
FF = r"C:\Users\vioma\OneDrive\デスクトップ\Claudcode\王ディオ\_ffmpeg\ffmpeg.exe"
N = re.search(r'_v(\d+)\.mp4$', mp4_new).group(1)
page = f'下書き_見る_v{N}.html'
assert not os.path.exists(page), 'もうある＝上書きしない: ' + page
a = json.load(open(tl_old, encoding='utf-8')); b = json.load(open(tl_new, encoding='utf-8'))
c, m = b['captions'], b['marks']
fm = lambda t: f"{int(t // 60)}分{int(t % 60):02d}秒"   # 動画の表示（切り捨て）にそろえる
# 見比べの絵
cd = f'見せる_下書き_v{N}'
os.makedirs(cd, exist_ok=True)
t_old = round(a['captions'][I - 1]['end'] - 1.0, 2)
plug = [v for k, v in m.items() if k in ('sp_plugin', 'plugin')][0]
erabi = [v for k, v in m.items() if k in ('sp_erabi', 'erabi')][0]
t1, t2 = round(plug + .75, 2), round(erabi + 1.3, 2)
for src, t, out in [(mp4_old, t_old, '今.png'), (mp4_new, t1, 'v_1.png'), (mp4_new, t2, 'v_2.png')]:
    subprocess.run([FF, '-v', 'error', '-y', '-ss', str(t), '-i', src, '-frames:v', '1', os.path.join(cd, out)], check=True)
jpg = os.path.join(cd, f'見比べ_今と_v{N}.jpg')
shot = [os.path.join(cd, x) for x in ('今.png', 'v_1.png', 'v_2.png')]
if RE is not None:
    dl = b['total'] - a['total']
    for src, t, out in [(mp4_old, RE, '今_中ほど.png'), (mp4_new, round(RE + dl, 2), 'v_中ほど.png')]:
        subprocess.run([FF, '-v', 'error', '-y', '-ss', str(t), '-i', src, '-frames:v', '1', os.path.join(cd, out)], check=True)
    shot += [os.path.join(cd, '今_中ほど.png'), os.path.join(cd, 'v_中ほど.png')]
args = []
for x in shot:
    args += ['-i', x]
fc = ''.join(f'[{k}]scale=1280:720[s{k}];' for k in range(len(shot))) + ''.join(f'[s{k}]' for k in range(len(shot))) + f'vstack=inputs={len(shot)}'
subprocess.run([FF, '-v', 'error', '-y'] + args + ['-filter_complex', fc, '-q:v', '3', jpg], check=True)
sp = [dict(label='スマホのアプリでは（足した2行）', a=round(c[I]['start'] - .1, 2), b=round(c[I + 1]['end'] + .1, 2), n=2),
      dict(label='前の文から続けて', a=round(c[I - 2]['start'] - .1, 2), b=round(c[I + 2]['end'], 2), n=1)]
shift = round(b['total'] - a['total'], 1)
if RE is None:
    NOTE = f'<p class="note">上＝今出している動画（足す前）、下＝今回の下書き v{N}（スマホの場面）。足した所より前は1コマも変えていません。後ろは約{shift:g}秒うしろにずれるだけです。</p>'
else:
    NOTE = (f'<p class="note">上から ①今出している動画（足す前）②③今回の下書き v{N}（スマホの場面）④今出している動画の中ほど ⑤今回の下書きの同じ場面。'
            '<b>字幕を下から18%の高さに上げ、パソコンの画面の絵を少し小さくして上に詰めました</b>（一時停止中も字幕が操作バーに隠れない）。声・話す中身・順番は同じで、後ろは約' + f'{shift:g}' + '秒うしろにずれます。</p>')
html = f'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name}の下書き</title>
<!-- 本人に見せるページ（2026-12-02）＝{name}の下書き_v{N}.mp4（スマホの2行を足した形）・足した所だけ聞くボタン（{tl_new} の秒）・今出している動画との見比べ。手元の住所（127.0.0.1）で開く・作業_プラグイン動画_スマホの2行_20261202\\作る_見るページ.py で作った -->
<style>
:root{{--bg:#f6efe4;--ink:#2a2420;--red:#c8102e;--sub:#6b5f55;--line:#e4d8c6}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.7 "BIZ UDPGothic","Yu Gothic UI",sans-serif;word-break:auto-phrase}}
main{{max-width:1100px;margin:0 auto;padding:20px 16px 60px}}
.top{{background:var(--red);color:#fff;border-radius:14px;padding:16px 18px}}
.top p{{margin:0;font-size:15px;opacity:.9}}
.top h1{{margin:4px 0 0;font-size:24px;line-height:1.45}}
.u{{display:inline-block}}
h2{{font-size:20px;margin:26px 2px 8px}}
.note{{font-size:15px;color:var(--sub);margin:8px 2px}}
video{{display:block;width:100%;height:auto;border-radius:10px;background:#000;margin-top:16px}}
.spots{{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px}}
.spots button{{font:inherit;font-size:18px;font-weight:bold;min-height:56px;padding:8px 12px;border:2px solid var(--red);border-radius:12px;background:#fff;color:var(--ink);cursor:pointer;text-align:left;line-height:1.4}}
.spots button small{{display:block;font-size:14px;font-weight:normal;color:var(--sub)}}
.spots button.new{{background:#fff4f4}}
.spots button.add{{background:#ffe3e3;border-width:4px}}
.spots button.on{{background:var(--red);color:#fff}}
.spots button.on small{{color:#fff}}
img{{display:block;width:100%;height:auto;border-radius:10px;border:1px solid var(--line);background:#fff}}
</style>
</head>
<body><main>
<div class="top"><p><span class="u">説明動画の下書き v{N}</span><span class="u">（{fm(b['total'])}・今は{fm(a['total'])}）</span></p><h1>フヤセルAI【{name}】でできること</h1></div>
<video id="v" src="{mp4_new}" controls preload="auto" playsinline></video>
<h2>足した所だけ聞く</h2>
<p class="note">押すと、その所から鳴って、終わりで止まります。<b>太い赤の枠が、今回足したスマホの2行</b>です（声は聞き比べでOKをいただいた物）。</p>
<div class="spots" id="spots"></div>
<h2>今の動画との見比べ</h2>
{NOTE}
<img src="{cd}/見比べ_今と_v{N}.jpg" alt="今の動画と下書きの見比べ">
</main>
<script>
const SPOTS = [
''' + ''.join(f'  {{ label: "{x["label"]}", a: {x["a"]}, b: {x["b"]}, n: {x["n"]} }},\n' for x in sp) + '''];
const v = document.getElementById('v'), box = document.getElementById('spots');
let stopAt = null, cur = null;
const fmt = s => Math.floor(s / 60) + '分' + String(Math.floor(s % 60)).padStart(2, '0') + '秒';
SPOTS.forEach(s => {
  const b = document.createElement('button');
  if (s.n) b.className = s.n === 2 ? 'add' : 'new';
  b.innerHTML = s.label + '<small>' + fmt(s.a) + 'あたり</small>';
  b.onclick = () => { if (cur) cur.classList.remove('on'); cur = b; b.classList.add('on'); stopAt = s.b; v.currentTime = s.a; v.play(); };
  box.appendChild(b);
});
v.addEventListener('timeupdate', () => { if (stopAt !== null && v.currentTime >= stopAt) { v.pause(); stopAt = null; if (cur) cur.classList.remove('on'); } });
v.addEventListener('seeking', () => { if (stopAt !== null && (v.currentTime < SPOTS.find(s => s.b === stopAt)?.a - .5)) stopAt = null; });
</script>
</body>
</html>
'''
with open(page + '.tmp', 'w', encoding='utf-8', newline='\n') as f:
    f.write(html)
os.replace(page + '.tmp', page)
print('作った', page, jpg, '見比べの秒', t_old, t1, t2, sp)
