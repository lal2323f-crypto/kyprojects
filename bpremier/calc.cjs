// アプリが結果から計算した順位などを、form.py と同じ並びで出す（公式の順位表との照らし合わせ用）。 node --use-env-proxy calc.cjs 2027-01-03
const day=process.argv[2],D='https://quiz-as-20efb-default-rtdb.asia-southeast1.firebasedatabase.app/results/bpremier';
(async()=>{const s=await(await fetch('https://lal2323f-crypto.github.io/kyprojects/bpremier/')).text(),d=await(await fetch(D+'.json')).json();
const games=[...s.matchAll(/\['(2027\d{6}\w*)','([\d:]+)','([^']+)','([^']+)','[^']+'\]/g)].map(m=>({id:m[1],day:m[1].replace(/^(\d{4})(\d\d)(\d\d).*/,'$1-$2-$3'),h:m[3],a:m[4]}));
const res={},forms={};for(const g of games)if(d['r_'+g.id])res[g.id]=JSON.parse(d['r_'+g.id].v);
const last=Object.keys(d).filter(k=>k.startsWith('f_')&&JSON.parse(d[k].v).asof<[...new Set(games.map(g=>g.day))].filter(x=>x<day).pop()&&k.slice(2)<=day).sort().pop();
if(!last)return console.log('計算のもとがない');forms[last.slice(2)]=JSON.parse(d[last].v);
const f=new Function('forms','DAYS','of','res','dayDone','const now=()=>Infinity,autoAt=()=>0;'+s.slice(s.indexOf('const leagueDays='),s.indexOf('const useBonus='))+';return formOf')(forms,Object.fromEntries(games.map(g=>[g.day,1])),x=>games.filter(g=>g.day===x),res,x=>games.filter(g=>g.day===x).every(g=>res[g.id]))(day);
console.log(Object.entries(f.t).sort(([,p],[,q])=>p[5]<q[5]?-1:p[5]>q[5]?1:p[6]-q[6]).map(([t,v])=>`${v[5]}${v[6]}位${t}${v[3]}-${v[4]}`).join('　'));console.log(f.asof,'終了時点',f.calc?'（計算）':'');
console.log(Object.entries(f.t).filter(([,v])=>Math.abs(v[0])>1).sort((p,q)=>Math.abs(q[1][0])-Math.abs(p[1][0])).map(([t,v])=>`${t}${Math.abs(v[0])}連${v[0]>0?'勝':'敗'}`).join('、'));
const o=d['f_'+day]&&JSON.parse(d['f_'+day].v);if(o&&o.asof===f.asof){const x=Object.keys(f.t).filter(t=>JSON.stringify(f.t[t])!==JSON.stringify(o.t[t]));console.log(x.length?'公式と違うチーム：'+x.map(t=>`${t} 計算${f.t[t]} 公式${o.t[t]}`).join(' / '):'公式と全チーム一致')}
})()
