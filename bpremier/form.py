"""公式の順位表から、連勝・連敗、直近5試合、勝敗、地区の順位をアプリへ入れる。 python3 -I form.py 2027-01-03 [--write]
引数は試合日。その日の試合が始まる前の状態を f_<試合日> に入れる（同じ日の分は上書きする）
日付の代わりに --auto なら、順位表の時点の次のリーグ戦の日に入れる（.github/workflows/bpremier-form.yml が1時間ごとに動かす）。
ts=最後に確認した時刻、v.up=中身を最後に変えた時刻。どちらもアプリに出る"""
import re,sys,json,html,time,urllib.request,datetime
DB='https://quiz-as-20efb-default-rtdb.asia-southeast1.firebasedatabase.app/results/bpremier'
auto='--auto' in sys.argv;day='' if auto else sys.argv[1]
if day:datetime.date.fromisoformat(day)
get=lambda u:urllib.request.urlopen(u,timeout=25).read().decode('utf-8','replace')
src=get('https://lal2323f-crypto.github.io/kyprojects/bpremier/');teams=re.findall(r"\n '([^']+)':\['#[0-9a-f]{6}','\d",src)
s=re.sub(r'<(script|style).*?</\1>','',get(f'https://www.bleague.jp/standings/?tab=1&year=2027&event=2'),flags=re.S)
x=[t.strip() for t in html.unescape(re.sub(r'<[^>]+>','\n',s)).split('\n') if t.strip()]
m=next(filter(None,(re.match(r'(\d{4})年(\d\d)月(\d\d)日 全試合終了時点',t) for t in x)));asof='-'.join(m.groups())
if auto: # 天皇杯（行の最後に番号がある）は除く
    L=sorted({f'{a}-{b}-{c}' for a,b,c in re.findall(r"\['(\d{4})(\d\d)(\d\d)\w*','[\d:]+','[^']+','[^']+','[^']+'\]",src)});day=next((x for x in L if x>asof),'')
    if not day:print(asof,'終了時点。この先の試合がアプリにない');sys.exit()
    print('入れる試合日',day)
T={};area=''
for i,t in enumerate(x):
    if re.fullmatch('[東西]地区',t):area=t[0]
    if t in teams and t not in T and re.fullmatch(r'\d+',x[i+1]) and re.fullmatch(r'\d+',x[i+2]):
        for j in range(i+3,i+16):
            k=re.fullmatch(r'([WL])(\d+)',x[j])
            if k:
                a,b=map(int,x[j-1].split('-'));T[t]=[int(k[2])*(1 if k[1]=='W' else -1),a,b,int(x[i+1]),int(x[i+2]),area,int(x[i-2])];break
# 直近5試合の並び。試合のない日のページには次の試合日が出るので、さかのぼりながら見た試合は飛ばす
Q={t:'' for t in T};seen=set();e=datetime.date.fromisoformat(asof)
for n in range(45):
    if all(len(q)>4 for q in Q.values()):break
    c=e-datetime.timedelta(n);h=get(f'https://www.bleague.jp/schedule/?tab=1&year={c.year}&event=2&mon={c.month}&day={c.day}')
    for b in re.split(r'<li class="list-item" id="',h)[1:]:
        k=b[:b.index('"')];a=re.findall(r'class="team-name">([^<]+)<',b)[:2];p=re.findall(r'class="number (?:home|away)-score[^"]*"><span>(\d+)<',b)[:2]
        if k in seen or len(a)<2 or len(p)<2 or 'FINAL' not in b:continue
        seen.add(k)
        for t,w in((a[0],int(p[0])>int(p[1])),(a[1],int(p[1])>int(p[0]))):
            if t in Q and len(Q[t])<5:Q[t]=('W' if w else 'L')+Q[t]
for t,v in T.items():v.append(Q[t])
print('　'.join(f'{v[5]}{v[6]}位{t}{v[3]}-{v[4]}' for t,v in sorted(T.items(),key=lambda q:(q[1][5],q[1][6]))));print(asof,'終了時点',len(T),'チーム');print('、'.join(f'{t}{abs(v[0])}連{"勝" if v[0]>0 else "敗"}' for t,v in sorted(T.items(),key=lambda q:-abs(q[1][0])) if abs(v[0])>1))
bad=len(teams)!=26 or set(T)!=set(teams) or sum(v[3] for v in T.values())!=sum(v[4] for v in T.values()) or asof>=day
bad=bad or any((v[0]>0 and v[1]<min(5,v[0])) or (v[0]<0 and v[2]<min(5,-v[0])) for v in T.values())
bad=bad or any((k:=sorted(v[6] for v in T.values() if v[5]==a))[:1]!=[1] or len(k)!=13 or any(n>i+1 for i,n in enumerate(k)) for a in '東西') # 両地区とも13チーム（同じ順位は可）
for t,v in T.items():
    q=v[7];n=min(5,abs(v[0]))
    if len(q)!=5 or q.count('W')!=v[1] or q[-n:]!=('W' if v[0]>0 else 'L')*n or (n<5 and abs(v[0])==n and q[-n-1]==q[-1]):bad=True;print('!! 直近5試合が順位表と合わない',t,v)
if bad:sys.exit('!! 読み取りが合わないか、その日の試合がもう入っている。書き込まない')
if '--write' in sys.argv:
    old=json.loads(get(f'{DB}/f_{day}.json') or 'null');o=json.loads(old['v']) if old else {};same=o.get('asof')==asof and o.get('t')==T
    if o.get('asof','')>asof:sys.exit('!! アプリの分のほうが新しい。書き込まない')
    if o and not same:print('変わったところ：',o['asof'],'→',asof,'、'.join(f'{t} {o["t"].get(t)}→{v}' for t,v in T.items() if o['t'].get(t)!=v) if o['asof']==asof else '')
    up=(o.get('up') or old['ts']) if same else int(time.time()*1000)
    q=urllib.request.Request(f'{DB}/f_{day}.json',method='PUT',headers={'Content-Type':'application/json'},data=json.dumps({'v':json.dumps({'asof':asof,'t':T,'up':up},ensure_ascii=False),'ts':{'.sv':'timestamp'}}).encode());urllib.request.urlopen(q,timeout=20).read();print('アプリに入れた','（中身は前と同じ）' if same else '')
