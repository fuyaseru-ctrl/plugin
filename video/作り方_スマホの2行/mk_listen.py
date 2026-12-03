# 9本に足すスマホの2行を、耳で1回に確かめるページを作る（2026-12-02）
#   声ごとに ①足す2行だけ ②元の動画の声の「入力欄の左の＋から選んで、何も打たずに、送信の矢印を押すだけ」から続けて
#   ②の間＝元の通し読みの「押すだけ」→次の行の間と同じ長さ（上ヒゲ build_timeline_v2 と同じ考え）・大きさ＝前の2行と1dB以上違えば合わせる
import json, os, re, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FF = os.path.join(ROOT, '_ffmpeg', 'ffmpeg.exe')
SR = 44100
PRE = 0.12
# [声, 使う動画, 元の声のフォルダ（王ディオからの道）, 足す声のフォルダ]
ROWS = [
    ('Otani', '踏み上げ狙い・会話引継ぎ（上ヒゲでOK済みの同じ録音）', '作業_プラグイン動画_踏み上げ_20261201/声_Otani_案2', '作業_プラグイン動画_上ヒゲ_20261201/追加読み_スマホ/Otani_1'),
    ('Hanano', '新NISA枠の相談室・年末の節税売り・株のイベント予定表・塩漬け株の対処法', '作業_プラグイン動画_新NISA_20261128/声_Hanano_案1', '作業_プラグイン動画_スマホの2行_20261202/Hanano_1'),
    ('Kozy', '今日の相場環境', '作業_プラグイン動画_相場環境_20261123/声_Kozy_案2', '作業_プラグイン動画_スマホの2行_20261202/Kozy_1'),
    ('Satomi', '大株主の動き', '作業_プラグイン動画_大株主_20261123/声_Satomi_案1', '作業_プラグイン動画_スマホの2行_20261202/Satomi_1'),
    ('Hatake', '逆指値かんたん設定', '作業_プラグイン動画_逆指値_20261124/声_Hatake_案1', '作業_プラグイン動画_スマホの2行_20261202/Hatake_1'),
]


def decode(path):
    raw = subprocess.run([FF, '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32)


def load(d):
    J = json.load(open(os.path.join(ROOT, d, '時刻.json'), encoding='utf-8'))
    x = decode(os.path.join(ROOT, d, '声.mp3'))
    hop = int(SR * 0.01)
    db = np.array([10 * np.log10(np.mean(x[i:i + 2 * hop] ** 2) + 1e-12) for i in range(0, len(x) - 2 * hop, hop)])
    ref = np.percentile(db[db > -70], 90)
    return dict(S=J['captions'], x=x, loud=db >= ref - 35, dur=len(x) / SR)


def run_at(V, tt):
    Q = ~V['loud']; c = int(tt / .01); runs = []
    for j in range(max(0, c - 80), min(len(Q), c + 30)):
        if not Q[j]: continue
        lo = hi = j
        while lo > 0 and Q[lo - 1]: lo -= 1
        while hi < len(Q) - 1 and Q[hi + 1]: hi += 1
        if (lo, hi) not in runs and (hi + 1 - lo) * .01 >= .2: runs.append((lo, hi))
    assert runs, ('文の間の無音が見つからない', tt)
    lo, hi = min(runs, key=lambda r: 0 if r[0] <= c <= r[1] else min(abs(r[0] - c), abs(r[1] - c)))
    return lo * .01, (hi + 1) * .01


def edge(V):
    idx = np.nonzero(V['loud'])[0]
    return idx[0] * .01, (idx[-1] + 2) * .01


def lufs_arr(a):
    p = os.path.join(HERE, '_tmp_l.wav'); wav(p, a)
    r = subprocess.run([FF, '-hide_banner', '-nostats', '-i', p, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    os.remove(p)
    return float(json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr)[-1])['input_i'])


def wav(p, a):
    subprocess.run([FF, '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', p], input=a.astype(np.float32).tobytes(), check=True)


def mp3(p, a):
    subprocess.run([FF, '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '160k', p], input=a.astype(np.float32).tobytes(), check=True)


OUT = os.path.join(HERE, '聞く'); os.makedirs(OUT, exist_ok=True)
info = []
for name, uses, src, ins in ROWS:
    A, N = load(src), load(ins)
    S = A['S']
    i = [k for k, c in enumerate(S) if '送信の矢印を押すだけ' in c['text']]
    assert len(i) == 1 and '入力欄の左の' in S[i[0] - 1]['text'], (name, [c['text'] for c in S[:12]])
    i = i[0]
    lo0, hi0 = run_at(A, S[i - 1]['start']); a = max(hi0 - PRE, (lo0 + hi0) / 2)
    # 「押すだけ」→次の行の間（元の通し読み）。★相場環境・大株主は「押すだけ」の後が章の変わり目（間は道具が別に足す）
    #   ＝同じ声の文の終わりの間（「とてもかんたんです。」→「入力欄の左の」）を使う
    end_say, _ = run_at(A, S[i + 1]['start'])            # 「押すだけ」の言葉が終わる所
    glo, ghi = run_at(A, S[i - 1]['start'] if name in ('Kozy', 'Satomi') else S[i + 1]['start'])
    gap = ghi - glo
    n0, n1 = edge(N)
    prev = A['x'][int(a * SR):int(end_say * SR)]
    assert len(prev) > SR * 4, (name, '前の文が短すぎる', len(prev) / SR)
    line = N['x'][int(max(0, n0 - .02) * SR):int(min(N['dur'], n1 + .15) * SR)]
    dl = lufs_arr(prev) - lufs_arr(line)
    g = 10 ** (dl / 20) if abs(dl) >= 1 else 1.0
    line_g = line * g
    joined = np.concatenate([prev, np.zeros(int(gap * SR), np.float32), line_g, np.zeros(int(.3 * SR), np.float32)])
    mp3(os.path.join(OUT, f'{name}_2行だけ.mp3'), np.concatenate([line_g, np.zeros(int(.2 * SR), np.float32)]))
    mp3(os.path.join(OUT, f'{name}_つないで.mp3'), joined)
    info.append(dict(name=name, uses=uses, gap=round(gap, 2), dl=round(dl, 2), gain=round(20 * np.log10(g), 2), sec=round(len(line) / SR, 2), joined=round(len(joined) / SR, 2)))
    print(name, '間', round(gap, 2), '秒・大きさの差', round(dl, 2), 'dB → 足す', round(20 * np.log10(g), 2), 'dB・2行', round(len(line) / SR, 2), '秒・つないで', round(len(joined) / SR, 2), '秒')

def uses_html(u):
    # 名前ごとに折り返す（区切りの・は前の名前にくっつける・かっこの中は1かたまり）
    main, _, note = u.partition('（')
    xs = main.split('・')
    h = ''.join('<span class=u>' + x + ('・' if k < len(xs) - 1 else '') + '</span>' for k, x in enumerate(xs))
    return h + ('<span class=u>（' + note + '</span>' if note else '')


rows = ''.join(f'''
<section class="row"><h2>{r["name"]}</h2><p class="uses">使う動画：{uses_html(r['uses'])}</p>
<div class="btns"><button data-a="聞く/{r["name"]}_2行だけ.mp3">▶ 足す2行だけ</button><button class="sub" data-a="聞く/{r["name"]}_つないで.mp3">▶ 前の文から続けて</button></div></section>''' for r in info)
html = f'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>スマホの2行 声の確かめ</title>
<style>
:root{{--bg:#f6f4f1;--fg:#222;--sub:#6b6460;--card:#fff;--btn:#1f4e8c;--btn2:#e9eef6;}}
body{{margin:0;background:var(--bg);color:var(--fg);font-family:"Noto Sans JP","Hiragino Sans","Yu Gothic UI",sans-serif;line-height:1.7;word-break:auto-phrase}}
.u{{display:inline-block}}
main{{max-width:720px;margin:0 auto;padding:20px 16px 48px}}
h1{{font-size:22px;margin:0 0 6px}} .lead{{color:var(--sub);font-size:16px;margin:0 0 6px}}
.txt{{background:var(--card);border-radius:12px;padding:12px 14px;font-size:18px;margin:10px 0 18px}}
.row{{background:var(--card);border-radius:14px;padding:14px 16px;margin:12px 0;box-shadow:0 2px 8px rgba(0,0,0,.05)}}
.row h2{{font-size:20px;margin:0}} .uses{{color:var(--sub);font-size:15px;margin:2px 0 10px}}
.btns{{display:flex;gap:10px;flex-wrap:wrap}}
button{{font:inherit;font-size:17px;font-weight:bold;border:0;border-radius:10px;padding:12px 16px;background:var(--btn);color:#fff;cursor:pointer;min-width:150px}}
button.sub{{background:var(--btn2);color:var(--btn)}} button.on{{outline:3px solid #c41818}}
</style></head><body><main>
<h1>スマホの2行　声の確かめ</h1>
<p class="lead"><span class=u>もう出している</span><span class=u>説明動画9本に</span><span class=u>足す文です。</span><span class=u>声ごとに</span><span class=u>聞いてください。</span></p>
<div class="txt"><span class=u>スマホのアプリでは、</span><br><span class=u>「＋」の中の</span><span class=u>「プラグイン」から</span><span class=u>選びます。</span></div>
{rows}
</main><audio id="au"></audio>
<script>
const au=document.getElementById('au');let cur=null;
document.querySelectorAll('button[data-a]').forEach(b=>b.onclick=()=>{{if(cur)cur.classList.remove('on');au.src=b.dataset.a+'?v='+Date.now();au.play();cur=b;b.classList.add('on');}});
au.onended=()=>{{if(cur)cur.classList.remove('on');}};
</script></body></html>'''
with open(os.path.join(HERE, '聞く.html.tmp'), 'w', encoding='utf-8', newline='\n') as f:
    f.write(html)
os.replace(os.path.join(HERE, '聞く.html.tmp'), os.path.join(HERE, '聞く.html'))
s = json.dumps(info, ensure_ascii=False, indent=1)
with open(os.path.join(HERE, '聞く', '記録.json'), 'w', encoding='utf-8') as f:
    f.write(s)
