# 時間割（timeline_v3.json）と、間を入れた声（声_間入り_v3.wav）を作る＝ランチャーの説明動画 v3（2026-12-07・build_timeline_v2.py の写しを3つの声の元に作り替えた）
# ★v3＝打つ形（12/7 本人の選び＝原稿_案4）。「最初に1回だけ」「使い方」の2場面を新しく・まとめは打つ形の言い方に
# 声の元（どれも Hanano）：
#   A＝声_Hanano_案3（12/5 本人の選び）……はじめに・一覧が出る・押すだけで使える・スマホでもパソコンでも（原稿_案4 の字幕番号は案3 と同じ＝0〜7・21〜34）
#   B＝声_Hanano_案4_新しい場面（12/7 読んだ・フヤセル3か所は本人が聞いてOK）……最初に1回だけ・使い方・まとめ（B の字幕0〜6・7〜12・13〜18）
#   C＝試し読み_覚えました_v1\覚えました_1（12/7 本人の選び＝「覚えました」の聞き比べの1番）……B の字幕5・6（「覚えました」〜「準備は、おしまいです。」）を差し替え
# 声の大きさ＝B を A に（同じ文のまとめの4枚で比べる）、C を B に（同じ文の2枚で比べる）。1dB 以上違えばそろえる
# 切る所・間の決め方は v2 と同じ（章の間は STOP・同じ章の中は、その章の元の通し読みの同じ字幕の間と同じ長さ）
import json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FF = r"D:\ClaudeCode\Claudcode\王ディオ\_ffmpeg\ffmpeg.exe"
SR = 48000
SCRIPT = '原稿_案4.txt'
OUT_TL = 'timeline_v3.json'
OUT_WAV = '声_間入り_v3.wav'
STOP = 1.0
LEAD = 0.9
TAIL = 4.5
PRE, POST = 0.12, 0.2
MATCH_DB = 1.0
SRC = {'A': '声_Hanano_案3', 'B': '声_Hanano_案4_新しい場面', 'C': '試し読み_覚えました_v1/覚えました_1'}

chs, want = [], []
for raw in open(os.path.join(HERE, SCRIPT), encoding='utf-8').read().splitlines():
    s = raw.strip()
    m = re.match(r'#\s*【(.+?)】', s)
    if m:
        chs.append([m.group(1), len(want)]); continue
    if s and not s.startswith('#'):
        want.append(s.split('｜')[0].strip().rstrip('。、'))
NAMES = ['はじめに', '最初に1回だけ', '使い方', '一覧が出る', '押すだけで使える', 'スマホでもパソコンでも', 'まとめ']
assert [c[0] for c in chs] == NAMES, [c[0] for c in chs]
assert [c[1] for c in chs] == [0, 8, 15, 21, 27, 31, 35], [c[1] for c in chs]
assert len(want) == 41, len(want)

# 原稿の字幕 gi → (声の元, その声の何番目の字幕)。BASE＝章の元の通し読み（間の長さの手本）・USE＝実際に使う声
BASE = {}
for g in range(0, 8): BASE[g] = ('A', g)
for g in range(8, 21): BASE[g] = ('B', g - 8)
for g in range(21, 35): BASE[g] = ('A', g)
for g in range(35, 41): BASE[g] = ('B', g - 22)
USE = dict(BASE)
USE[13], USE[14] = ('C', 0), ('C', 1)


def decode(path):
    raw = subprocess.run([FF, '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32)


V = {}
for k, d in SRC.items():
    J = json.load(open(os.path.join(HERE, d, '時刻.json'), encoding='utf-8'))
    x = decode(os.path.join(HERE, d, '声.mp3'))
    hop = int(SR * 0.01)
    db = np.array([10 * np.log10(np.mean(x[i:i + 2 * hop] ** 2) + 1e-12) for i in range(0, len(x) - 2 * hop, hop)])
    ref = np.percentile(db[db > -70], 90)
    V[k] = dict(dir=d, S=J['captions'], AL=J['alignment'], dur=len(x) / SR, loud=db >= ref - 35, x=x)
# どの字幕も、使う声・手本の声の字幕の文が原稿と同じ
for g in range(len(want)):
    for k, i in (USE[g], BASE[g]):
        got = V[k]['S'][i]['text'].rstrip('。、')
        assert got == want[g], ('声の字幕が原稿と違う', g, k, i, got, want[g])
assert len(V['B']['S']) == 19 and len(V['C']['S']) == 2


def onset(k, t0, t1):
    L = V[k]['loud']; a, b = max(0, int(t0 / .01)), min(len(L) - 1, int(t1 / .01))
    idx = [i for i in range(a, b + 1) if L[i]]
    assert idx, ('言葉の出だしが見つからない', k, t0, t1)
    return idx[0] * .01


def offset(k, t0, t1):
    L = V[k]['loud']; a, b = max(0, int(t0 / .01)), min(len(L) - 1, int(t1 / .01))
    idx = [i for i in range(a, b + 1) if L[i]]
    assert idx, ('言葉の終わりが見つからない', k, t0, t1)
    return (idx[-1] + 2) * .01


def run_at(k, tt):
    """字幕の出だし tt のそばの、0.2秒以上続く無音のかたまり（始め・終わりの秒）"""
    Q = ~V[k]['loud']; c = int(tt / .01)
    runs = []
    for j in range(max(0, c - 80), min(len(Q), c + 30)):
        if not Q[j]: continue
        lo = hi = j
        while lo > 0 and Q[lo - 1]: lo -= 1
        while hi < len(Q) - 1 and Q[hi + 1]: hi += 1
        if (lo, hi) not in runs and (hi + 1 - lo) * .01 >= .2: runs.append((lo, hi))
    assert runs, ('文の間の無音が見つからない', k, tt)
    lo, hi = min(runs, key=lambda r: 0 if r[0] <= c <= r[1] else min(abs(r[0] - c), abs(r[1] - c)))
    return lo * .01, (hi + 1) * .01


def cut_of(k, sf, sl):
    S = V[k]['S']
    if sf > 0:
        lo, hi = run_at(k, S[sf]['start']); a = max(hi - PRE, (lo + hi) / 2)
    else:
        a = max(0, onset(k, max(0, S[sf]['start'] - .35), S[sf]['end']) - PRE)
    if sl + 1 < len(S):
        lo, hi = run_at(k, S[sl + 1]['start']); b = min(lo + POST, (lo + hi) / 2)
    else:
        b = min(V[k]['dur'], offset(k, S[sl]['start'], V[k]['dur']) + POST)
    return a, b


def speech_end(k, sl):
    S = V[k]['S']
    if sl + 1 < len(S):
        return run_at(k, S[sl + 1]['start'])[0]
    return offset(k, S[sl]['start'], V[k]['dur']) - .02


def speech_start(k, sf):
    S = V[k]['S']
    if sf > 0:
        return run_at(k, S[sf]['start'])[1]
    return onset(k, max(0, S[sf]['start'] - .35), S[sf]['end'])


def lufs(k, a, b):
    r = subprocess.run([FF, '-hide_banner', '-nostats', '-i', os.path.join(HERE, V[k]['dir'], '声.mp3'),
                        '-af', f'atrim=start={a:.3f}:end={b:.3f},loudnorm=print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    j = json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr)[-1])
    return float(j['input_i'])


# 章を「声の元が同じで、字幕が続いているまとまり（切れ端）」に分ける
PIECES = []   # (章の番号, 声, 声の中の最初の字幕, 原稿の最初の字幕, 原稿の最後の字幕)
for j, (nm, f) in enumerate(chs):
    l = (chs[j + 1][1] if j + 1 < len(chs) else len(want)) - 1
    runs = []
    for gi in range(f, l + 1):
        k, i = USE[gi]
        if runs and runs[-1][0] == k and runs[-1][3] + 1 == i:
            runs[-1][2] = gi; runs[-1][3] = i
        else:
            runs.append([k, gi, gi, i])
    for k, g0, g1, _i in runs:
        PIECES.append((j, k, USE[g0][1], g0, g1))

# 声の大きさ＝同じ文どうしで比べる（話している所だけ）
def level(k, i0, i1):
    return lufs(k, speech_start(k, i0), speech_end(k, i1))


dBA = [level('A', 35, 36) - level('B', 13, 14), level('A', 39, 40) - level('B', 17, 18)]
dB = round(sum(dBA) / len(dBA), 2)
dC = round(level('B', 5, 6) - level('C', 0, 1), 2)
GAIN = {'A': 0.0, 'B': dB if abs(dB) >= MATCH_DB else 0.0}
GAIN['C'] = round(GAIN['B'] + dC, 2) if abs(GAIN['B'] + dC) >= MATCH_DB else 0.0
print('大きさ：B は A より %+.2f dB（まとめの同じ文2か所 %s）→ %s' % (-dB, [round(-x, 2) for x in dBA], 'そろえる' if GAIN['B'] else 'そのまま'))
print('       C は B より %+.2f dB（「覚えました」〜「おしまいです」）→ C に %+.2f dB' % (-dC, GAIN['C']))

segs, chapters, caps, t = [], [], [], 0.0
prev = None
for n, (cj, k, sf, g0, g1) in enumerate(PIECES):
    sl = sf + (g1 - g0)
    a, b = cut_of(k, sf, sl)
    if prev is None:
        gap = LEAD
    elif prev[0] != cj:
        gap = round(STOP - PRE - POST, 3)
    else:
        bk, bi = BASE[g0]
        assert BASE[g0 - 1] == (bk, bi - 1), ('手本の声で字幕が続いていない', g0)
        lo, hi = run_at(bk, V[bk]['S'][bi]['start'])
        trail = prev[3] - speech_end(prev[1], prev[2])
        lead = speech_start(k, sf) - a
        gap = round(max(.05, (hi - lo) - max(0, trail) - max(0, lead)), 3)
    if prev is None or prev[0] != cj:
        if prev is not None:
            chapters[-1]['end_voice'] = round(t, 3)
        chapters.append(dict(name=NAMES[cj], first=g0, gap=gap, gap_start=round(t, 3), start=round(t + gap, 3), pieces=[]))
    t += gap
    o = t - a
    for i in range(g1 - g0 + 1):
        c = V[k]['S'][sf + i]
        caps.append(dict(i=g0 + i, text=want[g0 + i], start=round(max(c['start'], a) + o, 3), end=round(min(c['end'], b) + o, 3)))
    chapters[-1]['pieces'].append(dict(src=V[k]['dir'], first=g0, last=g1, start=round(t, 3), cut=[round(a, 3), round(b, 3)], gain=GAIN[k]))
    chapters[-1]['last'] = g1
    segs.append((k, gap, a, b, o, sf, g0, g1))
    t += b - a
    prev = (cj, k, sl, b)
total = t + TAIL
for p, q in zip(segs, segs[1:]):
    if p[0] == q[0]:
        assert p[3] <= q[2] + 1e-6 or p[5] > q[5], ('同じ声の切り出しが重なる', p[0], round(p[3], 3), round(q[2], 3))
for j in range(len(chapters)):
    chapters[j]['end'] = round(chapters[j + 1]['gap_start'], 3) if j + 1 < len(chapters) else round(total, 3)
assert [c['i'] for c in caps] == list(range(len(want))), [c['i'] for c in caps]
for c, d in zip(caps, caps[1:]):
    same = any(ch['first'] <= c['i'] and d['i'] <= ch['last'] for ch in chapters)
    if same and 0 < d['start'] - c['end'] < 1.8:
        c['end'] = d['start']


def word_at(word, gi):
    """字幕 gi（原稿の番号）の中で word を話し始める時刻（時間割の秒）"""
    k, _g, _a, _b, o, sf, g0, g1 = next(s for s in segs if s[6] <= gi <= s[7])
    S, AL = V[k]['S'], V[k]['AL']
    txt, st = ''.join(AL['characters']), AL['character_start_times_seconds']
    sk = sf + (gi - g0)
    s0 = S[sk]['start'] - .05
    i = txt.find(word)
    while i >= 0 and st[i] < s0:
        i = txt.find(word, i + 1)
    assert i >= 0 and st[i] < S[sk]['end'], (word, gi, S[sk]['text'])
    return round(st[i] + o, 3)


MARKS = {
    # はじめに（声 A・v2 と同じ）
    'q1': ('どれを', 3), 'q2': ('名前を探す', 4), 'omakase': ('おまかせ', 5), 'ichiran0': ('いちらんにして', 6), 'osu0': ('押すだけで', 7),
    # 最初に1回だけ（声 B・C）
    'hirakinao': ('ひらきなおします', 8), 'ikkai': ('いっかいだけ', 9), 'junbi': ('じゅんびをします', 9),
    'henji': ('へんじの', 10), 'shita': ('いちばんした', 10), 'utsudake': ('うつだけで', 11), 'oshite': ('をおして', 11),
    'detekita': ('でてきたぶん', 12), 'okuri1': ('おくります', 12), 'oboe': ('おぼえました', 13), 'oshimai': ('おしまいです', 14),
    # 使い方（声 B）
    'kantan': ('かんたん', 15), 'nyuryoku': ('にゅうりょくらん', 16), 'launcher': ('ランチャーと', 16), 'okuri2': ('おくります', 16),
    'botan': ('ボタンが', 17), 'hiraku': ('いちらんをひらく', 18), 'oshimasu': ('をおします', 18),
    'denai': ('でないとき', 19), 'annai': ('あんないページ', 20),
    # 一覧が出る（声 A・v2 と同じ）
    'byo': ('さんじゅうびょう', 21), 'ichiran': ('いちらんが出ます', 21), 'zura': ('ずらっと', 23), 'tsukau': ('つかうの', 24),
    'dake': ('ものだけが', 25), 'sagasa': ('探さなくて', 26),
    # 押すだけで使える（声 A）
    'tsukau2': ('つかうを', 27), 'moji': ('文字は', 28), 'matsu': ('少し待つと', 29), 'kotae': ('こたえます', 30),
    # スマホでもパソコンでも（声 A）
    'ichiran2': ('いちらんと', 31), 'sumaho2': ('スマホでも', 32), 'pc2': ('パソコンでも', 32), 'onaji': ('同じです', 32),
    'namae': ('名前を覚えて', 33), 'erabu2': ('えらぶだけ', 34),
    # まとめ（声 B）
    'takusan': ('たくさんあっても', 35), 'mayowa': ('迷いません', 36), 'utte': ('ランチャーと', 37), 'osudake': ('おすだけ', 38),
    'title2': ('ランチャーを', 39), 'iriguchi': ('いりぐちに', 40),
}
marks = {k: word_at(w, gi) for k, (w, gi) in MARKS.items()}
for k, (w, gi) in MARKS.items():
    c = caps[gi]
    assert c['start'] - .3 <= marks[k] <= c['end'], ('言葉の時刻が字幕の外', k, w, gi, marks[k], c['start'], c['end'])

tl = dict(total=round(total, 3), fps=30, script=SCRIPT, sources=SRC, gain=GAIN, chapters=chapters, captions=caps, marks=marks)
txt = json.dumps(tl, ensure_ascii=False, indent=1)
tmp = os.path.join(HERE, OUT_TL + '.tmp')
with open(tmp, 'w', encoding='utf-8', newline='\n') as fh:
    fh.write(txt)
os.replace(tmp, os.path.join(HERE, OUT_TL))
if '--時刻だけ' in sys.argv:
    print('時間割だけ作り直した', round(total, 2), '秒'); sys.exit(0)

ins, parts, labels = [], [], []
keys = list(SRC)
for k in keys:
    ins += ['-i', os.path.join(HERE, SRC[k], '声.mp3')]
idx = {k: i for i, k in enumerate(keys)}
for n, (k, gap, a, b, _o, _sf, _g0, _g1) in enumerate(segs):
    g = GAIN[k]
    parts.append(f"aevalsrc=0:d={gap:.3f}:s=48000,aformat=sample_fmts=fltp:channel_layouts=mono[g{n}]")
    parts.append(f"[{idx[k]}:a]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=sample_fmts=fltp:channel_layouts=mono"
                 + (f",volume={g:.2f}dB" if g else '') + f"[s{n}]")
    labels += [f"[g{n}]", f"[s{n}]"]
parts.append(f"aevalsrc=0:d={TAIL:.3f}:s=48000,aformat=sample_fmts=fltp:channel_layouts=mono[tail]")
labels.append('[tail]')
fc = ';'.join(parts) + ';' + ''.join(labels) + f"concat=n={len(labels)}:v=0:a=1[out]"
out = os.path.join(HERE, OUT_WAV)
assert not os.path.exists(out), f'{OUT_WAV} はもうある＝消さずに止めた（別の名前で作り直す）'
tmpw = os.path.join(HERE, OUT_WAV.replace('.wav', '.tmp.wav'))
if os.path.exists(tmpw):
    os.remove(tmpw)
r = subprocess.run([FF, '-v', 'error'] + ins + ['-filter_complex', fc, '-map', '[out]', tmpw], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert r.returncode == 0, r.stderr
os.replace(tmpw, out)
print('時間割', round(total, 2), '秒')
for c in chapters:
    print(' ', c['name'], '字幕', c['first'], '〜', c['last'], '扉', c['gap_start'], '話', c['start'], '〜', c['end'])
    for p in c['pieces']:
        print('     ', p['src'], '字幕', p['first'] + 1, '〜', p['last'] + 1, '話', p['start'], '大きさ', p['gain'], 'dB')
