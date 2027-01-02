"""予想の参考データ（直接対決・平均得失点・ホーム/アウェー・得点上位の選手）を公式サイトから作る。 python3 -I info.py [--write] [--force]
保存先は results/bpremier/info。.github/workflows/bpremier-form.yml が1時間ごとに動かす。
順位表が最後のリーグ戦の日まで進み、その日の採点が画面に出たあとだけ書く（先に結果が分からないように）。中身が変わらなければ半日に1回だけ作り直す"""
import re,sys,json,html,time,datetime,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
B='https://www.bleague.jp';DB='https://quiz-as-20efb-default-rtdb.asia-southeast1.firebasedatabase.app/results/bpremier/info'
def get(u):
    for n in range(3):
        try:return urllib.request.urlopen(u,timeout=25).read().decode('utf-8','replace')
        except Exception:
            if n==2:raise
            time.sleep(3)
text=lambda s:[t.strip() for t in html.unescape(re.sub(r'<[^>]+>','\n',re.sub(r'<(script|style).*?</\1>','',s,flags=re.S))).split('\n') if t.strip()]
norm=lambda s:re.sub(r'[\s・･.]','',s)
many=lambda f,l:list(ThreadPoolExecutor(4).map(f,l))
now=time.time()
src=get('https://lal2323f-crypto.github.io/kyprojects/bpremier/')
rost={t:{norm(x.split(' ',1)[1]):x.split(' ',1)[1] for x in b.split(',')} for t,b in re.findall(r"\n '([^']+)':\['#[0-9a-f]{6}','(\d[^']+)'",src)}
foreign={norm(n) for n in re.search(r"FOREIGN='(.*?)'",src)[1].split(',')}
games=[(a,f'{a[:4]}-{a[4:6]}-{a[6:8]}',t,h,w) for a,t,h,w in re.findall(r"\['(\d{8}\w*)','([\d:]+)','([^']+)','([^']+)','[^']+'\]",src)]
at=lambda g:datetime.datetime.fromisoformat(f'{g[1]}T{g[2]}:00+09:00').timestamp()
assert len(rost)==26 and games
# 1. 順位表：平均得点・失点、ホームとアウェーの勝敗
x=text(get(B+'/standings/?tab=1&year=2027&event=2'));asof='-'.join(next(filter(None,(re.match(r'(\d{4})年(\d\d)月(\d\d)日 全試合終了時点',t) for t in x))).groups())
T={}
for i,t in enumerate(x):
    if t in rost and t not in T and re.fullmatch(r'\d+',x[i+1]) and re.fullmatch(r'\d+',x[i+2]):
        w,l=int(x[i+1]),int(x[i+2]);j=next(j for j in range(i+4,i+9) if re.fullmatch(r'\d{3,}',x[j]));pf,pa=int(x[j]),int(x[j+1]);hm,aw=[list(map(int,x[j+k].split('-'))) for k in(3,4)]
        assert pf-pa==int(x[j+2].replace(',','')) and hm[0]+aw[0]==w and hm[1]+aw[1]==l,t
        T[t]={'n':w+l,'f':round(pf/(w+l),1),'a':round(pa/(w+l),1),'h':hm,'w':aw}
assert set(T)==set(rost),'順位表のチームがそろわない'
# 始まった試合日のうち最後の日まで順位表が進んでいて、その日の採点（最後の試合の3時間後）が出たあとか
days=sorted({g[1] for g in games});begun=[d for d in days if min(at(g) for g in games if g[1]==d)<=now]
if begun and (asof<begun[-1] or now<max(at(g) for g in games if g[1]==begun[-1])+10800):sys.exit(print(f'順位表は{asof}時点。{begun[-1]}の採点と順位表がそろうまで待つ'))
old=json.loads(get(DB+'.json') or 'null');o=json.loads(old['v']) if old else {}
todo=[g for g in games if g[1]>asof];ids={g[0] for g in todo}
if o.get('asof')==asof and set(o.get('g',{}))==ids and all({k:o['t'][t][k] for k in T[t]}==T[t] for t in T) and now-o['up']/1000<43200 and '--force' not in sys.argv:sys.exit(print(asof,'時点で変わりなし'))
# 2. 直接対決
club={}
for v,n in re.findall(r'<option[^>]*value="(\d+)"[^>]*>\s*([^<\s]+)',get(B+'/record/?club1=692&club2=0')):club.setdefault(n,v)
def duel(g):
    gid,day,_,h,a=g;s='|'.join(text(get(f'{B}/record/?club1={club[h]}&club2={club[a]}')))
    m=re.search(r'検索\|'+re.escape(h)+r'\|'+re.escape(a)+r'\|(\d+)\|勝\|(\d+)\|勝',s);al=[int(m[1]),int(m[2])] if m else [0,0]
    L=[]
    for h1,p,d,q in re.findall(r'(HOME|AWAY)\|(?:WIN|LOSE)\|(\d+)\|(\d{4}\.\d\d\.\d\d)\|(?:HOME|AWAY)\|(?:WIN|LOSE)\|(\d+)',s):L.append([d.replace('.','-'),1 if h1=='HOME' else 0,int(p),int(q)]) # [日付, 今回のホーム側がホームだったか, ホーム側の得点, アウェー側の得点]
    S={y:[0,0] for y in('2026-27','2025-26')}
    for b in re.split(r'(?=\d{4}-\d\dシーズン)',s)[1:]:
        if b[:7] in S:
            for p,q in re.findall(r'\|(\d+)\|勝\|(\d+)\|勝',b):S[b[:7]][0]+=int(p);S[b[:7]][1]+=int(q)
    assert sum(al)>=len(L) and [sum(p>q for d,_,p,q in L if d>='2026-09'),sum(p<q for d,_,p,q in L if d>='2026-09')]==S['2026-27'],(h,a,al,S,L)
    return gid,{'all':al,'now':S['2026-27'],'last':S['2025-26'],'l':sorted(L,reverse=True)[:5]}
G=dict(many(duel,todo))
# 3. 得点上位の選手：今季の平均得点。名簿にいる選手だけ
P={t:{} for t in T};i=0
for _ in range(20):
    j=json.loads(get(f'{B}/stats/?data_format=json&year=2027&tab=1&target=player-b1&value=PPG&o=desc&e=2&index={i}'))
    for r in j['topics']:
        c=text(r);n,t=norm(c[1]),next((z for z in c[2:7] if z in rost),None)
        if t and n in rost[t]:
            k=c.index(t);P[t][n]=[rost[t][n],int(c[k+1]),float(c[k+5])]
    i=j.get('index')
    if not i:break
# 直近5試合の得点
R={t:[] for t in T};seen=set();e=datetime.date.fromisoformat(asof)
for n in range(60):
    if all(len(q)>4 for q in R.values()):break
    c=e-datetime.timedelta(n)
    for b in re.split(r'<li class="list-item" id="',get(f'{B}/schedule/?tab=1&year={c.year}&event=2&mon={c.month}&day={c.day}'))[1:]:
        k=b[:b.index('"')];a=re.findall(r'class="team-name">([^<]+)<',b)[:2]
        if k in seen or len(a)<2 or 'FINAL' not in b:continue
        seen.add(k)
        for t in a:
            if t in R and len(R[t])<5:R[t].append(k)
J=json.JSONDecoder()
def box(k):
    s=get(f'{B}/game_detail/?ScheduleKey={k}&tab=4');g=lambda n:J.raw_decode(s,re.search(r'"%s"\s*:\s*'%n,s).end())[0]
    return k,{norm(r['PlayerNameJ']):r['Point'] for n in('HomeBoxscores','AwayBoxscores') for r in g(n) if r['PeriodCategory']==18 and r['PlayerNameJ'] and re.search('[1-9]',r.get('PlayTime') or '')}
X=dict(many(box,sorted({k for q in R.values() for k in q})))
for t in T:
    o5=sorted(P[t].items(),key=lambda q:-q[1][2]);on=[n for n,_ in o5 if any(X[k].get(n) is not None for k in R[t])] # 直近5試合に出た選手
    top=[n for n,_ in o5[:3]]+on[:3]+[n for n in on if n not in foreign][:3]
    T[t]['p']=[[v[0],v[2],v[1],int(n in foreign),[X[k].get(n) for k in R[t][::-1]]] for n,v in o5 if n in top] # [名前, 平均得点, 試合数, 外国籍等, 直近5試合の得点（古い順、出場なしは null）]
    assert len(T[t]['p'])>=3 and len(R[t])==5 and any(z is not None for z in sum((q[4] for q in T[t]['p']),[])),t
v=json.dumps({'asof':asof,'up':int(now*1000),'t':T,'g':G},ensure_ascii=False,separators=(',',':'))
print(asof,'時点',len(G),'試合',len(X),'試合分の記録',len(v.encode()),'バイト')
if '--show' in sys.argv:print(json.dumps({'g':{k:G[k] for k in list(G)[:3]},'t':{t:T[t] for t in('名古屋D','三河','A千葉')}},ensure_ascii=False))
if '--write' in sys.argv:urllib.request.urlopen(urllib.request.Request(DB+'.json',method='PUT',headers={'Content-Type':'application/json'},data=json.dumps({'v':v,'ts':{'.sv':'timestamp'}}).encode()),timeout=20).read();print('保存した')
