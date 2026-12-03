# 今の動画の声（間を入れた声）を今の道具で作業場に作り直し、2行を足した新しい声と照らす（2026-12-02）
#   使い方：py 照らす_声.py <作業フォルダ> <今の道具.py> <今の時間割.json> <新しい声.wav> <ずれの秒> <足した所の始まりの秒> <作業場>
#   今の道具は写しを作業場で動かす（本物のフォルダには何も書かない）。作り直した時間割が手元の今の時間割と1字も同じかも見る
import os, subprocess, sys, filecmp
import numpy as np
d, old, tl, new_wav, sh, t_ins, work = sys.argv[1:8]
sh, t_ins = float(sh), float(t_ins)
FF = r"C:\Users\vioma\OneDrive\デスクトップ\Claudcode\王ディオ\_ffmpeg\ffmpeg.exe"
d = os.path.abspath(d); os.makedirs(work, exist_ok=True)
s = open(os.path.join(d, old), encoding='utf-8').read()
reps = [("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = r'{d}'; OUTD = r'{work}'")]
for a in ["tmp = os.path.join(HERE, OUT_TL + '.tmp')", "os.replace(tmp, os.path.join(HERE, OUT_TL))", "out = os.path.join(HERE, OUT_WAV)",
          "tmpw = os.path.join(HERE, OUT_WAV.replace('.wav', '.tmp.wav'))"]:
    reps.append((a, a.replace('HERE', 'OUTD', 1)))
for a, b in reps:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
p = os.path.join(work, 'old_builder.py')
open(p, 'w', encoding='utf-8').write(s)
for f in os.listdir(work):
    if f.endswith('.wav') or f.endswith('.json'):
        os.remove(os.path.join(work, f))
r = subprocess.run([sys.executable, '-X', 'utf8', p], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert r.returncode == 0, r.stderr[-800:]
tl_w = [f for f in os.listdir(work) if f.endswith('.json')][0]
wav_w = [f for f in os.listdir(work) if f.endswith('.wav')][0]
print('作り直した時間割が手元と同じ', filecmp.cmp(os.path.join(work, tl_w), os.path.join(d, tl), shallow=False))


def dec(path):
    return np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', path, '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)


a = dec(os.path.join(work, wav_w)); b = dec(os.path.join(d, new_wav)); SR = 48000
print('長さ', round(len(a) / SR, 3), '→', round(len(b) / SR, 3))
n = int((t_ins - 0.8) * SR)
print('前の%.1f秒 最大の差' % (n / SR), float(np.max(np.abs(a[:n] - b[:n]))))
k = int(round(sh * SR)); s0 = int((t_ins + 8) * SR); m = min(len(a) - s0, len(b) - s0 - k)
print('後ろ（%.2f秒ずらす）%.0f秒ぶん 最大の差' % (sh, m / SR), float(np.max(np.abs(a[s0:s0 + m] - b[s0 + k:s0 + k + m]))))
