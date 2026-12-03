# もう出している説明動画に「スマホのアプリでは、＋の中のプラグインから選びます」の2行を足した、時間割と間を入れた声を作る（2026-12-02）
#   今の動画を作った道具（build_timeline_v?.py＝章ごとに切る形）から、決まり（SR・声の元 SRC・章だけ読み直した声 OWN・章の名前 NAMES・
#   STOP・LEAD・TAIL・PRE・POST・言葉の目印 MARKS）を読み取り、同じやり方で切って、足した2行だけを間に入れる
#   ＝上ヒゲ銘柄・踏み上げ狙い・会話引継ぎの build_timeline_v2.py（本人 OK）と同じ考え：
#     足した2行の前の間＝元の通し読みの「押すだけ」→次の行の間と同じ長さ／後ろの間はそれに AFTER_INS（0.8秒）をのばす（スマホの絵を見る間）
#     足した声の大きさ＝前後の字幕の平均と 1dB 以上違えば合わせる／字幕の間を詰めるのは足した2行の前後だけ
#   ★作った後に 照らす.py で今の時間割と照らす（前は同じ・後ろは字幕も目印も同じ秒数だけずれる）＝合わなければ使わない
#   使い方：py 足す_時間割.py <作業フォルダ> <今の道具.py> <新しい原稿.txt> <足した2行の最初の字幕の番号（0から）> <足す声のフォルダ>
#            <新しい時間割.json> <新しい声.wav> [--前の間 次の行|文の終わり] [--時刻だけ]
#   --前の間 文の終わり＝「押すだけ」の後が章の変わり目の動画（相場環境・大株主）＝同じ声の「とてもかんたんです。」→次の行の間を使う
#   足した2行の目印＝sp_sumaho・sp_plus・sp_plugin・sp_erabi（今の目印と名前がぶつからない）
import argparse, ast, json, os, re, subprocess, sys
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('folder'); ap.add_argument('old'); ap.add_argument('script'); ap.add_argument('ins', type=int); ap.add_argument('insdir')
ap.add_argument('out_tl'); ap.add_argument('out_wav')
ap.add_argument('--前の間', dest='gapref', choices=['次の行', '文の終わり'], default='次の行')
ap.add_argument('--時刻だけ', dest='only_tl', action='store_true')
ap.add_argument('--今の大きさ合わせ', dest='gain', help='今の道具の GAIN がその場で測って決める形の時に、今の値を JSON で渡す（今の時間割の loud の記録から・合わせ無しなら空の {}）')
A_ = ap.parse_args()
HERE = os.path.abspath(A_.folder)
FF = r"C:\Users\vioma\OneDrive\デスクトップ\Claudcode\王ディオ\_ffmpeg\ffmpeg.exe"
OLD = open(os.path.join(HERE, A_.old), encoding='utf-8').read()


def lit(name, default=None):
    """今の道具の「name = …」（1行か、{ … } / [ … ] のかたまり）を読む"""
    m = re.search(r'^' + re.escape(name) + r'\s*=\s*', OLD, re.M)
    if not m:
        assert default is not None, ('今の道具に無い', name)
        return default
    i = m.end()
    if OLD[i] in '{[':
        depth, j = 0, i
        while True:
            ch = OLD[j]
            if ch in '{[': depth += 1
            elif ch in '}]':
                depth -= 1
                if depth == 0: break
            j += 1
        src = OLD[i:j + 1]
    else:
        src = OLD[i:].split('\n', 1)[0].split('#')[0].strip()
    return eval(src, {'os': os, '__builtins__': {}})   # os.path.join(…) の書き方も読む（今の道具は自分たちで書いた物だけ）


SR = lit('SR')
SRC = dict(lit('SRC'))
OWN = dict(lit('OWN', {}))
NAMES = lit('NAMES')
STOP, LEAD, TAIL = lit('STOP'), lit('LEAD'), lit('TAIL')
mpp = re.search(r'^PRE, POST\s*=\s*([\d.]+),\s*([\d.]+)', OLD, re.M)
PRE, POST = float(mpp.group(1)), float(mpp.group(2))
OLD_MARKS = lit('MARKS')
# 読み直した章の声の大きさ合わせ（節税売り・予定表・塩漬けの今の道具にある）＝決まった値なら読む・その場で測る形（予定表）なら --今の大きさ合わせ で渡す
if A_.gain is not None:
    OLD_GAIN = {k: v for k, v in json.loads(A_.gain).items() if v}
else:
    try:
        OLD_GAIN = dict(lit('GAIN', {}))
    except Exception as err:
        sys.exit('今の道具の GAIN が決まった値でない（' + type(err).__name__ + '）＝ --今の大きさ合わせ で今の値を渡す（今の時間割の loud の記録を見る）')
assert 'INS' not in SRC
INS_AT, INS_N, AFTER_INS, MATCH_DB = A_.ins, 2, 0.8, 1.0
SRC['INS'] = A_.insdir
print('今の道具の決まり', dict(SR=SR, SRC=SRC, OWN=OWN, GAIN=OLD_GAIN, STOP=STOP, LEAD=LEAD, TAIL=TAIL, PRE=PRE, POST=POST, 目印=len(OLD_MARKS)))

chs, want = [], []
for raw in open(os.path.join(HERE, A_.script), encoding='utf-8').read().splitlines():
    s = raw.strip()
    m = re.match(r'#\s*【(.+?)】', s)
    if m:
        chs.append([m.group(1), len(want)]); continue
    if s and not s.startswith('#'):
        want.append(s.split('｜')[0].strip().rstrip('。、'))
assert [c[0] for c in chs] == NAMES, [c[0] for c in chs]
assert want[INS_AT:INS_AT + 2] == ['スマホのアプリでは', '「＋」の中の「プラグイン」から選びます'], want[INS_AT - 1:INS_AT + 3]
assert '送信の矢印を押すだけ' in want[INS_AT - 1], want[INS_AT - 1]


def apos(gi):
    """新しい原稿の字幕 gi が、通し読み（A）の何番目か（足した行は None）"""
    return gi if gi < INS_AT else (None if gi < INS_AT + INS_N else gi - INS_N)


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
    V[k] = dict(dir=d, S=J['captions'], AL=J['alignment'], dur=len(x) / SR, loud=db >= ref - 35)

# 字幕の文が原稿と同じか（章ごと＝読み直した章はその声・ほかは通し読み・足した2行は足す声）
for j, (nm, f) in enumerate(chs):
    l = (chs[j + 1][1] if j + 1 < len(chs) else len(want)) - 1
    if nm in OWN:
        got = [c['text'].rstrip('。、') for c in V[OWN[nm]]['S']]
        assert got == want[f:l + 1], ('読み直しの章の字幕が原稿と違う', nm)
    else:
        for gi in range(f, l + 1):
            got = V['A']['S'][apos(gi)]['text'] if apos(gi) is not None else V['INS']['S'][gi - INS_AT]['text']
            assert got.rstrip('。、') == want[gi], ('字幕が原稿と違う', gi, got, want[gi])
assert NAMES[[j for j, (nm, f) in enumerate(chs) if f <= INS_AT][-1]] not in OWN, '足す所が読み直しの章の中'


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
    return float(json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr)[-1])['input_i'])


# 章を「声の元が同じ字幕のまとまり（切れ端）」に分ける
PIECES = []   # (章の番号, 声, 声の中の最初の字幕, 原稿の最初の字幕, 原稿の最後の字幕)
for j, (nm, f) in enumerate(chs):
    l = (chs[j + 1][1] if j + 1 < len(chs) else len(want)) - 1
    if nm in OWN:
        PIECES.append((j, OWN[nm], 0, f, l)); continue
    runs = []
    for gi in range(f, l + 1):
        k = 'A' if apos(gi) is not None else 'INS'
        if runs and runs[-1][0] == k:
            runs[-1][2] = gi
        else:
            runs.append([k, gi, gi])
    for k, g0, g1 in runs:
        PIECES.append((j, k, apos(g0) if k == 'A' else g0 - INS_AT, g0, g1))

# 足した声の大きさ＝前後の字幕（通し読みの INS_AT-1・INS_AT 番目）の平均と比べる
def span_for_loud(k, i):
    """大きさを測る所（字幕 i の言葉の始め〜終わり）。読点だけで次の行につながり区切りの無音が無い時は、字幕の時刻で測る（予定表の「今日から2週間の予定と、」）"""
    try:
        return speech_start(k, i), speech_end(k, i)
    except AssertionError:
        S = V[k]['S']; print('  大きさを測る所の区切りが無い＝字幕の時刻で測る', k, i, S[i]['text'])
        return S[i]['start'], S[i]['end']


la = (lufs('A', *span_for_loud('A', INS_AT - 1)) + lufs('A', *span_for_loud('A', INS_AT))) / 2
lr = lufs('INS', speech_start('INS', 0), speech_end('INS', INS_N - 1))
d = round(la - lr, 2)
GAIN = dict(OLD_GAIN); GAIN['INS'] = d if abs(d) >= MATCH_DB else 0.0
print('声の大きさ合わせ', GAIN)
print(f'足した2行 前後の平均 {la:.1f} LUFS・足した声 {lr:.1f} LUFS → 差 {d:+.2f} dB → ' + ('そろえる' if GAIN['INS'] else 'そのまま'))

# 足した2行の前の間＝通し読みの、どこの間と同じにするか
GAP_REF = INS_AT if A_.gapref == '次の行' else INS_AT - 2   # 文の終わり＝「とてもかんたんです。」→「入力欄の左の」
if A_.gapref == '文の終わり':
    assert 'かんたんです' in V['A']['S'][INS_AT - 3]['text'] and '入力欄の左の' in V['A']['S'][INS_AT - 2]['text'], [c['text'] for c in V['A']['S'][INS_AT - 3:INS_AT]]
print('足した2行の前の間の元＝通し読みの', GAP_REF, '番目の字幕の前の間（', V['A']['S'][GAP_REF]['text'], '）')

segs, chapters, caps, t = [], [], [], 0.0
prev = None   # 直前の切れ端（章の番号, 声, 最後の字幕, 切り出しの終わり）
for n, (cj, k, sf, g0, g1) in enumerate(PIECES):
    sl = sf + (g1 - g0)
    a, b = cut_of(k, sf, sl)
    if prev is None:
        gap = LEAD
    elif prev[0] != cj:
        gap = round(STOP - PRE - POST + (AFTER_INS if prev[1] == 'INS' else 0), 3)   # 章の変わり目（足した2行で章が終わる時＝相場環境・大株主は、スマホの絵を見る間をのばす）
    else:
        # 同じ章の中＝元の通し読みの、この2つの字幕の間の無音と同じ長さにする
        ref = apos(g0) if apos(g0) is not None else GAP_REF
        lo, hi = run_at('A', V['A']['S'][ref]['start'])
        trail = prev[3] - speech_end(prev[1], prev[2])
        lead = speech_start(k, sf) - a
        gap = round(max(.05, (hi - lo) - max(0, trail) - max(0, lead)) + (AFTER_INS if prev[1] == 'INS' else 0), 3)
    if prev is None or prev[0] != cj:
        chapters.append(dict(name=NAMES[cj], first=g0, gap=gap, gap_start=round(t, 3), start=round(t + gap, 3), src=V[k]['dir'], pieces=[]))
    t += gap
    o = t - a
    for i in range(g1 - g0 + 1):
        c = V[k]['S'][sf + i]
        caps.append(dict(i=g0 + i, text=want[g0 + i], start=round(max(c['start'], a) + o, 3), end=round(min(c['end'], b) + o, 3)))
    chapters[-1]['pieces'].append(dict(src=V[k]['dir'], first=g0, last=g1, start=round(t, 3), cut=[round(a, 3), round(b, 3)], gain=GAIN.get(k, 0.0)))
    chapters[-1]['last'] = g1
    segs.append((k, gap, a, b, o, sf, g0, g1))
    t += b - a
    prev = (cj, k, sl, b)
total = t + TAIL
for p, q in zip(segs, segs[1:]):
    if p[0] == q[0]:
        assert p[3] <= q[2] + 1e-6, ('同じ声の切り出しが重なる', p[0], round(p[3], 3), round(q[2], 3))
for j in range(len(chapters)):
    chapters[j]['end'] = round(chapters[j + 1]['gap_start'], 3) if j + 1 < len(chapters) else round(total, 3)
assert [c['i'] for c in caps] == list(range(len(want))), [c['i'] for c in caps]
for c, d2 in zip(caps, caps[1:]):
    same = any(ch['first'] <= c['i'] and d2['i'] <= ch['last'] for ch in chapters)
    if same and INS_AT - 1 <= c['i'] <= INS_AT + INS_N - 1 and 0 < d2['start'] - c['end'] < 1.8:
        c['end'] = d2['start']


def word_at(word, gi):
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


MARKS = {k: (w, gi + 2 if gi >= INS_AT else gi) for k, (w, gi) in OLD_MARKS.items()}
for k in ('sp_sumaho', 'sp_plus', 'sp_plugin', 'sp_erabi'):
    assert k not in MARKS, ('目印の名前がぶつかる', k)
MARKS.update({'sp_sumaho': ('スマホ', INS_AT), 'sp_plus': ('プラス', INS_AT + 1), 'sp_plugin': ('プラグイン', INS_AT + 1), 'sp_erabi': ('選びます', INS_AT + 1)})
marks = {k: word_at(w, gi) for k, (w, gi) in MARKS.items()}
for k in ('sp_sumaho', 'sp_plus', 'sp_plugin', 'sp_erabi'):
    c = caps[MARKS[k][1]]
    assert c['start'] - .3 <= marks[k] <= c['end'], ('足した目印が字幕の外', k, marks[k], c)

tl = dict(total=round(total, 3), fps=30, script=A_.script, inserted={str(INS_AT + 1): V['INS']['dir'], str(INS_AT + 2): V['INS']['dir']},
          made_by='作業_プラグイン動画_スマホの2行_20261202/足す_時間割.py（今の道具 ' + A_.old + ' の決まりで）', chapters=chapters, captions=caps, marks=marks)
txt = json.dumps(tl, ensure_ascii=False, indent=1)
assert not os.path.exists(os.path.join(HERE, A_.out_tl)) or A_.only_tl, A_.out_tl + ' はもうある'
with open(os.path.join(HERE, A_.out_tl + '.tmp'), 'w', encoding='utf-8', newline='\n') as fh:
    fh.write(txt)
os.replace(os.path.join(HERE, A_.out_tl + '.tmp'), os.path.join(HERE, A_.out_tl))
print('時間割', round(total, 2), '秒 →', A_.out_tl)
if A_.only_tl:
    sys.exit(0)

# 声：間（無音）＋切り出し、を順につなぐ（モノラル）
ins, parts, labels = [], [], []
keys = list(SRC)
for k in keys:
    ins += ['-i', os.path.join(HERE, SRC[k], '声.mp3')]
idx = {k: i for i, k in enumerate(keys)}
for n, (k, gap, a, b, _o, _sf, _g0, _g1) in enumerate(segs):
    g = GAIN.get(k, 0.0)
    parts.append(f"aevalsrc=0:d={gap:.3f}:s={SR},aformat=sample_fmts=fltp:channel_layouts=mono[g{n}]")
    # 大きさ合わせは今の道具と同じ順（aresample の後・aformat の前）＝今の声と1字も違わない
    parts.append(f"[{idx[k]}:a]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS,aresample={SR}" + (f",volume={g}dB" if g else '')
                 + f",aformat=sample_fmts=fltp:channel_layouts=mono[s{n}]")
    labels += [f"[g{n}]", f"[s{n}]"]
parts.append(f"aevalsrc=0:d={TAIL:.3f}:s={SR},aformat=sample_fmts=fltp:channel_layouts=mono[tail]")
labels.append('[tail]')
fc = ';'.join(parts) + ';' + ''.join(labels) + f"concat=n={len(labels)}:v=0:a=1[out]"
out = os.path.join(HERE, A_.out_wav)
assert not os.path.exists(out), f'{A_.out_wav} はもうある＝消さずに止めた（別の名前で作り直す）'
tmpw = out.replace('.wav', '.tmp.wav')
if os.path.exists(tmpw):
    os.remove(tmpw)
r = subprocess.run([FF, '-v', 'error'] + ins + ['-filter_complex', fc, '-map', '[out]', tmpw], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert r.returncode == 0, r.stderr
os.replace(tmpw, out)
print('声', A_.out_wav)
for c in chapters:
    print(' ', c['name'], '字幕', c['first'], '〜', c['last'], '扉', c['gap_start'], '話', c['start'], '〜', c['end'])
