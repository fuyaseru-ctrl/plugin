# 時間割（timeline_v1.json）と、間を入れた声（声_間入り_v1.wav）を作る＝配当・優待の権利取りの説明動画 v1（2026-12-09・暴落リバウンドの build_timeline_v1.py の写し）
# 声の元＝声_Hanano_案7（通し読み・12/9 本人の決め＝利回りは flash_2・札はカタカナのフダの v4 を、上がり下がりの道具で語だけ継いだ物）
#   ＝差し替えはもう声の中で済んでいる＝この道具では声の元は1つだけ（暴落リバウンドの「差し替え_v1.json」は無い）
# 字幕の文＝原稿_案1.txt（章の分け目は【】の見出し）
# 切る所＝章の頭の言葉の出だしの少し前〜章の終わりの言葉の後（無音を測って決める）→ 章の間はどこも同じ長さの間（STOP）
# 同じ章の中の字幕の間＝元の通し読みの間のまま（声は1本を章ごとに切り出してつなぐだけ）
import json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FF = r"D:\ClaudeCode\Claudcode\王ディオ\_ffmpeg\ffmpeg.exe"
SR = 48000
SCRIPT = '原稿_案1.txt'
OUT_TL = 'timeline_v1.json'
OUT_WAV = '声_間入り_v1.wav'
STOP = 1.0     # 章の変わり目で声が止まる長さ
LEAD = 0.9     # 最初の声の前
TAIL = 4.5     # 最後の声の後（終わりの画面と音楽が消える分）
PRE, POST = 0.12, 0.2   # 言葉の前後に残す余白
SRC = {'A': '声_Hanano_案7'}

chs, want = [], []
for raw in open(os.path.join(HERE, SCRIPT), encoding='utf-8').read().splitlines():
    s = raw.strip()
    m = re.match(r'#\s*【(.+?)】', s)
    if m:
        chs.append([m.group(1), len(want)]); continue
    if s and not s.startswith('#'):
        want.append(s.split('｜')[0].strip().rstrip('。、'))
NAMES = ['はじめに', '使い方', '権利取りとは', '答えの中身', '先回りが大事', '銘柄も聞ける', 'まとめ']
assert [c[0] for c in chs] == NAMES, [c[0] for c in chs]
assert [c[1] for c in chs] == [0, 7, 14, 20, 26, 36, 44], [c[1] for c in chs]
assert len(want) == 48, len(want)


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
# 通し読みの字幕が原稿と同じ
assert [c['text'].rstrip('。、') for c in V['A']['S']] == want, '通し読みの字幕が原稿と違う'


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
    for need in (.2, .12):
        for j in range(max(0, c - 80), min(len(Q), c + 30)):
            if not Q[j]: continue
            lo = hi = j
            while lo > 0 and Q[lo - 1]: lo -= 1
            while hi < len(Q) - 1 and Q[hi + 1]: hi += 1
            if (lo, hi) not in runs and (hi + 1 - lo) * .01 >= need: runs.append((lo, hi))
        if runs:
            break
    assert runs, ('文の間の無音が見つからない', k, tt)
    lo, hi = min(runs, key=lambda r: 0 if r[0] <= c <= r[1] else min(abs(r[0] - c), abs(r[1] - c)))
    return lo * .01, (hi + 1) * .01


def cut_of(k, sf, sl):
    """声 k の字幕 sf〜sl を切り出す所（始め・終わりの秒）"""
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


segs, chapters, caps, t = [], [], [], 0.0
for j, (nm, f) in enumerate(chs):
    l = (chs[j + 1][1] if j + 1 < len(chs) else len(want)) - 1
    a, b = cut_of('A', f, l)
    gap = LEAD if j == 0 else round(STOP - PRE - POST, 3)
    if chapters:
        chapters[-1]['end_voice'] = round(t, 3)
    chapters.append(dict(name=nm, first=f, last=l, gap=gap, gap_start=round(t, 3), start=round(t + gap, 3), cut=[round(a, 3), round(b, 3)]))
    t += gap
    o = t - a
    for gi in range(f, l + 1):
        c = V['A']['S'][gi]
        caps.append(dict(i=gi, text=want[gi], start=round(max(c['start'], a) + o, 3), end=round(min(c['end'], b) + o, 3)))
    segs.append(('A', gap, a, b, o, f, f, l))
    t += b - a
total = t + TAIL
for p, q in zip(segs, segs[1:]):
    assert p[3] <= q[2] + 1e-6, ('切り出しが重なる', round(p[3], 3), round(q[2], 3))
for j in range(len(chapters)):
    chapters[j]['end'] = round(chapters[j + 1]['gap_start'], 3) if j + 1 < len(chapters) else round(total, 3)
assert [c['i'] for c in caps] == list(range(len(want))), [c['i'] for c in caps]
# 同じ章の中で字幕の間が少しあく所は、前の字幕を次の字幕まで出したままにする（字幕がちらつかない）
for c, d in zip(caps, caps[1:]):
    same = any(ch['first'] <= c['i'] and d['i'] <= ch['last'] for ch in chapters)
    if same and 0 < d['start'] - c['end'] < 1.8:
        c['end'] = d['start']


def word_at(word, gi):
    """字幕 gi の中で word を話し始める時刻（時間割の秒）＝送った読みの文で探す"""
    k, _g, _a, _b, o, sf, g0, g1 = next(s for s in segs if s[6] <= gi <= s[7])
    S, AL = V[k]['S'], V[k]['AL']
    txt, st = ''.join(AL['characters']), AL['character_start_times_seconds']
    s0 = S[gi]['start'] - .05
    i = txt.find(word)
    while i >= 0 and st[i] < s0:
        i = txt.find(word, i + 1)
    assert i >= 0 and st[i] < S[gi]['end'], (word, gi, S[gi]['text'])
    return round(st[i] + o, 3)


MARKS = {   # 絵の動きの合図（読みの字で探す）
    # はじめに
    'gimon': ('そんな疑問', 4), 'kangae': ('けんりどりの考え方', 5), 'hizuke0': ('ひづけと', 6),
    # 使い方
    'plus': ('プラスから', 8), 'pick': ('選んで', 8), 'nani': ('何も打たずに', 9), 'arrow': ('矢印', 9), 'push': ('押すだけ', 9),
    'plus2': ('プラスの', 11), 'plugin': ('プラグイン', 11), 'erabi': ('選びます', 11),
    'tsugi': ('つぎの', 12), 'saki0': ('さきまわりで', 13),
    # 権利取りとは
    'morau': ('もらうには', 14), 'saishu': ('さいしゅうびの', 15), 'oobike': ('おおびけまで', 15), 'jouken': ('じょうけんです', 16),
    'konohi': ('このひに', 17), 'moraemasen': ('もらえません', 17), 'tsuginohi': ('つぎのひの', 18), 'asa': ('あさからは', 18),
    'daijoubu': ('だいじょうぶ', 18), 'futatsu': ('ふたつの', 19), 'machigae': ('まちがえない', 19),
    # 答えの中身
    'ketsuron': ('けつろんから', 20), 'chikai': ('ちかい', 21), 'kau1': ('かう、さいしゅうびと', 22), 'uttey1': ('うってよい日で', 22),
    'hyou0': ('ひょうに', 23), 'hyakkabu': ('ひゃっかぶで', 24), 'rimawari': ('りまわりも', 24), 'fuda': ('ふだで', 25),
    # 先回りが大事
    'ninki': ('にんきの', 26), 'kenri2': ('けんりの日の', 27), 'sukoshi': ('すこしまえから', 27), 'agari': ('あがりやすい', 27),
    'chokuzen': ('ちょくぜんに', 28), 'sage': ('さげで', 29), 'son': ('そんを', 29),
    'kouho': ('こうほごとに', 30), 'dankai': ('だんかいで', 31),
    'songiri': ('そんぎりの', 32), 'ichiwari': ('いちわりしたと', 32), 'kaumae': ('かうまえに', 33),
    'kyou': ('きょう、やること', 34), 'techou': ('てちょうに', 35), 'yaranai': ('やらないことを', 35),
    # 銘柄も聞ける
    'kininaru': ('気になる', 36), 'okurudake': ('送るだけ', 37),
    'kau3': ('かう、さいしゅうび', 38), 'uttey3': ('うってよい日', 38), 'moraeru': ('もらえるもの', 39), 'todoku': ('とどく', 39),
    'motte': ('もっている', 40), 'okureba': ('おくれば', 40), 'hyou2': ('ひょうにします', 41),
    'bango': ('番号', 42), 'okureba2': ('送れば', 42), 'tsuzuki': ('続きも', 43),
    # まとめ
    'itsumade': ('いつまでに', 44), 'hizuke2': ('ひづけを', 45), 'mikata': ('みかたに', 47),
}
marks = {k: word_at(w, gi) for k, (w, gi) in MARKS.items()}
# 言葉の時刻は、その字幕が出ている間にある（取り違えの点検）
for k, (w, gi) in MARKS.items():
    c = caps[gi]
    assert c['start'] - .3 <= marks[k] <= c['end'], ('言葉の時刻が字幕の外', k, w, gi, marks[k], c['start'], c['end'])

tl = dict(total=round(total, 3), fps=30, script=SCRIPT, sources=SRC, chapters=chapters, captions=caps, marks=marks)
txt = json.dumps(tl, ensure_ascii=False, indent=1)
tmp = os.path.join(HERE, OUT_TL + '.tmp')
with open(tmp, 'w', encoding='utf-8', newline='\n') as fh:
    fh.write(txt)
os.replace(tmp, os.path.join(HERE, OUT_TL))
if '--時刻だけ' in sys.argv:
    print('時間割だけ作り直した', round(total, 2), '秒'); sys.exit(0)

# 声：間（無音）＋章の切り出し、を順につなぐ（48kHz・モノラル）
# 同じ声を何度も切るので、切る前に読み込みを章の数に分ける（asplit）
parts = [f"[0:a]asplit={len(segs)}" + ''.join(f'[i{n}]' for n in range(len(segs)))]
labels = []
for n, (k, gap, a, b, _o, _sf, _g0, _g1) in enumerate(segs):
    parts.append(f"aevalsrc=0:d={gap:.3f}:s=48000,aformat=sample_fmts=fltp:channel_layouts=mono[g{n}]")
    parts.append(f"[i{n}]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=sample_fmts=fltp:channel_layouts=mono[s{n}]")
    labels += [f"[g{n}]", f"[s{n}]"]
parts.append(f"aevalsrc=0:d={TAIL:.3f}:s=48000,aformat=sample_fmts=fltp:channel_layouts=mono[tail]")
labels.append('[tail]')
fc = ';'.join(parts) + ';' + ''.join(labels) + f"concat=n={len(labels)}:v=0:a=1[out]"
out = os.path.join(HERE, OUT_WAV)
assert not os.path.exists(out), f'{OUT_WAV} はもうある＝消さずに止めた（別の名前で作り直す）'
tmpw = os.path.join(HERE, OUT_WAV.replace('.wav', '.tmp.wav'))
if os.path.exists(tmpw):
    os.remove(tmpw)
r = subprocess.run([FF, '-v', 'error', '-i', os.path.join(HERE, SRC['A'], '声.mp3'), '-filter_complex', fc, '-map', '[out]', tmpw],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
assert r.returncode == 0, r.stderr
os.replace(tmpw, out)
print('時間割', round(total, 2), '秒')
for c in chapters:
    print(' ', c['name'], '字幕', c['first'], '〜', c['last'], '扉', c['gap_start'], '話', c['start'], '〜', c['end'], '切り出し', c['cut'])
print('言葉の時刻', marks)
