# 2行を足した時間割を、今の動画の時間割と照らす（2026-12-02）
#   使い方：py 照らす.py <作業フォルダ> <今の時間割.json> <新しい時間割.json> <足した2行の最初の字幕の番号（0から）>
#   見る所＝足した所より前の字幕の時刻が同じか・後ろは字幕も目印も同じ秒数だけずれたか・文が同じか
import json, os, sys
d, a_, b_, I = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
a = json.load(open(os.path.join(d, a_), encoding='utf-8')); b = json.load(open(os.path.join(d, b_), encoding='utf-8'))
A, B = a['captions'], b['captions']
print('字幕', len(A), '→', len(B), ' 全体', a['total'], '→', b['total'], ' 差', round(b['total'] - a['total'], 3))
pre = all((x['start'], x['end']) == (y['start'], y['end']) for x, y in zip(A[:I - 1], B[:I - 1]))
print('足した所より前（1〜%d枚目）が同じ' % (I - 1), pre)
print('足した所の前の字幕', A[I - 1]['start'], A[I - 1]['end'], '→', B[I - 1]['start'], B[I - 1]['end'])
print('足した2行', [(c['text'], c['start'], c['end']) for c in B[I:I + 2]])
ds = sorted(set(round(y['start'] - x['start'], 3) for x, y in zip(A[I:], B[I + 2:])))
de = sorted(set(round(y['end'] - x['end'], 3) for x, y in zip(A[I:], B[I + 2:])))
print('後ろのずれ 始め', ds, ' 終わり', de)
same_txt = [x['text'] for x in A] == [y['text'] for k, y in enumerate(B) if k not in (I, I + 1)]
print('文が同じ', same_txt)
ma, mb = a['marks'], b['marks']
pre_m = {k: round(mb[k] - ma[k], 3) for k in ma if ma[k] < B[I]['start']}
post_m = sorted(set(round(mb[k] - ma[k], 3) for k in ma if ma[k] >= B[I]['start']))
print('目印 前', sorted(set(pre_m.values())), ' 後ろ', post_m, ' 新しい目印', {k: mb[k] for k in mb if k not in ma})
ok = pre and len(ds) == 1 and ds == de and same_txt and set(pre_m.values()) <= {0.0} and post_m == ds
print('照らし', '合う' if ok else '★合わない')
sys.exit(0 if ok else 1)
