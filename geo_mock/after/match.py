import sys, json, re
sys.path.insert(0, '../src')
from exams_new import EXAMS
from engine2 import compose
from real import R
mocks = {}
for n in range(1, 8):
    items, secs = compose(EXAMS[n])
    rows = []
    for i in items:
        txt = (i.get('q', '') + ' ' + ' '.join(i.get('w', [])))
        rows.append(dict(loc=f'【{i["sec"]+1}】≪{i["no"]}≫', a=i['a'], txt=txt))
    lead = ' '.join(s.get('text', '') for s in secs)
    mocks[n] = (rows, lead)
QUIZ = ['ユール','ヴァルプルギス','ルレオ','ナルヴィク','アイスランド','フィーカ','ククサ','サウナ','172','セムラ','スンナ派','ヴードゥー教','ワルザザード','トラップ','デング熱','西アフリカ','北アフリカ','ヒツジ','小麦','8%','69%','85%','55%','61位','約200年','約51億トン','18才未満と85才以上','湖に飛び込む','0時','18時間','15分','ロウソク','ルーネベリタルト','6000年','豚肉']
out = {}
for (no, sec, what, src, ok, ex, sim) in R:
    res = {}
    for n, (rows, lead) in mocks.items():
        hit = [r for r in rows if any(k == r['a'] or (len(k) >= 2 and k in r['a']) for k in ex)]
        if hit: res[n] = ('◎', hit[0]['loc']); continue
        hit = [r for r in rows if any(k in r['txt'] or k in r['a'] for k in sim + ex)]
        if hit: res[n] = ('○', hit[0]['loc']); continue
        if any(k in lead for k in sim + ex): res[n] = ('○', '文中')
    q = [x for x in QUIZ if any(x == k or x in k for k in ex)]
    out[str(no)] = dict(res=res, quiz=('◎' if q else ''))
json.dump(out, open('match.json', 'w'), ensure_ascii=False, indent=0)
for (no, sec, what, src, ok, ex, sim) in R:
    r = out[str(no)]['res']
    print(no, what[:22], ' '.join(f'{n}{v[0]}{v[1]}' for n, v in sorted(r.items())), out[str(no)]['quiz'])
