"""公式サイトの結果をアプリへ入れる。 python3 -I results.py 2027-01-01 [--write]
手入力の結果は上書きしない。自動で入れた結果は、公式の記録が直っていれば --write で直す"""
import re,sys,json,html,urllib.request,time
DB='https://quiz-as-20efb-default-rtdb.asia-southeast1.firebasedatabase.app/results/bpremier'
day=sys.argv[1];write='--write' in sys.argv;y,m,d=map(int,day.split('-'))
get=lambda u:urllib.request.urlopen(u,timeout=25).read().decode('utf-8','replace')
src=get('https://lal2323f-crypto.github.io/kyprojects/bpremier/')
norm=lambda s:re.sub(r'[\s・･.]','',s)
roster={norm(n):n for b in re.findall(r"\['#[0-9a-f]{6}','(\d[^']+)'\]",src) for n in [x.split(' ',1)[1] for x in b.split(',')]}
games={(h,a):i for i,t,h,a,p in re.findall(r"\['(\d+\w?)','([\d:]+)','([^']+)','([^']+)','([^']+)'\]",re.search(r"'%s':\[(.*?)\],?\n? *(?:'2027-|\})"%day,src,re.S).group(1)+']')} if "'%s':["%day in src else {}
have=json.loads(get(DB+'.json')) or {}
keys=sorted(set(re.findall(r'ScheduleKey=(\d+)',get(f'https://www.bleague.jp/schedule/?tab=1&year={y}&event=2&mon={m}&day={d}'))))
D=json.JSONDecoder();seen=set()
for k in keys:
    s=get(f'https://www.bleague.jp/game_detail/?ScheduleKey={k}&tab=4');time.sleep(1)
    g=lambda n:D.raw_decode(s,re.search(r'"%s"\s*:\s*'%n,s).end())[0]
    try:G=g('Game')
    except Exception:print(k,'まだ試合のデータがない');continue
    dt=time.strftime('%Y-%m-%d',time.gmtime(int(G['GameDateTime'])+32400))
    if dt!=day:continue
    h,a=G['HomeTeamShortNameJ'],G['AwayTeamShortNameJ'];gid=games.get((h,a));seen.add((h,a));t=f'{h} vs {a} [{gid}]'
    if not G.get('GameEndedFlg'):print(t,'まだ終わっていない');continue
    try:R=[r for n in('HomeBoxscores','AwayBoxscores') for r in g(n) if r['PeriodCategory']==18 and r['PlayerNameJ'] and isinstance(r['Point'],int)]
    except Exception as e:print(t,'スタッツなし',e);continue
    hs,as_=G['HomeTeamScore'],G['AwayTeamScore'];tot=sum(r['Point'] for r in R)
    if not R or tot!=hs+as_:print(t,f'!! 得点の合計が合わない {tot} != {hs}+{as_}');continue
    top=max(r['Point'] for r in R);ps=[roster.get(norm(r['PlayerNameJ']),r['PlayerNameJ']) for r in R if r['Point']==top]
    miss=[f"{r['TeamNameJ']}:{r['PlayerNo']} {r['PlayerNameJ']}({r['Point']}点 {r['PlayTime']})" for r in R if norm(r['PlayerNameJ']) not in roster]
    z=[roster.get(norm(r['PlayerNameJ']),r['PlayerNameJ']) for r in R if r['Point']==0 and re.search('[1-9]',r.get('PlayTime') or '')] # 1秒以上出場して0点
    rec={'h':hs,'a':as_,'s':ps,'p':top};print(t,f'{hs}-{as_}',ps,top,'確定' if G.get('RecordFixedFlg') else '未確定','名簿にない名前:'+'、'.join(miss) if miss else '','3人以上同点' if len(ps)>2 else '')
    print('   出場して0点：','、'.join(z) or 'なし')
    if not gid:continue
    old=have.get('r_'+gid)
    if old:
        fix=old.get('by')=='auto' and {**json.loads(old['v']),'s':sorted(json.loads(old['v'])['s']),'z':sorted(json.loads(old['v']).get('z') or [])}!={**rec,'s':sorted(ps),'z':sorted(z)};print('   既に結果あり',old['v'],'by',old.get('by'),'一致' if (lambda o:{k:sorted(o[k]) if k=='s' else o[k] for k in rec})(json.loads(old['v']))=={**rec,'s':sorted(ps)} else '!! 違う')
        if not fix:continue
        print('   公式の記録が変わった。--write で直す')
    if write and len(ps)<=5:
        q=urllib.request.Request(DB+f'/r_{gid}.json',method='PUT',headers={'Content-Type':'application/json'},data=json.dumps({'v':json.dumps({**rec,'z':z},ensure_ascii=False),'by':'auto','ts':{'.sv':'timestamp'}}).encode());urllib.request.urlopen(q,timeout=20).read();print('   アプリに入れた')
for k in set(games)-seen:print('!! 公式に見つからない',k)
