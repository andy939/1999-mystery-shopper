"""補漏：日均點閱前 1000 名沒有題目的 FAQ＋累計前 1500 名答覆短但有內容、仍缺 L1/L2 的 FAQ → in_15、in_16"""
import json,re,glob,os,collections as C,datetime as D
W='tools/work/x1224'
b=json.load(open('cstest.json',encoding='utf-8')); m=json.load(open('data/index.json',encoding='utf-8'))
F=[]
for o in m['orgs']:
    a=json.load(open('data/'+o['f']+'.json',encoding='utf-8'))
    for r,x in zip(o['items'],a): F.append(dict(sid=r[4],org=o['o'],unit=m['units'][r[1]],q=r[0],d=r[2],h=r[3] or 0,a=x or ''))
F.sort(key=lambda f:-f['h']); S=C.defaultdict(set); Q=C.defaultdict(list)
for q in b:
    for f in q['faqs']:
        S[f].add(q['lv'])
        if q['lv']!='L0': Q[f].append(q['q'])
done={x['sid'] for k in range(15) for x in json.load(open(f'{W}/in_{k:02d}.json',encoding='utf-8'))}
T=D.date(2026,12,24)
def rate(f):
    try: return f['h']/max(14,(T-D.date.fromisoformat(f['d'])).days)
    except Exception: return 0
for i,f in enumerate(F): f['rank']=i+1
top={f['sid'] for f in sorted(F,key=rate,reverse=True)[:1000]}
P=[];cnt=C.Counter()
for f in F:
    s=f['sid']; L=len(re.sub(r'https?://\S+|\s','',f['a']))
    if s in done: continue
    none=not(S[s]-{'L0'})
    if L<10:
        if f['rank']<=1500 and none or s in top and none: print('空白/僅連結',f['rank'],f['org'],f['q'])
        continue
    if none and (s in top or f['rank']<=3000): need=['L1','L2']+([] if L<60 else ['L3','L4'])
    elif f['rank']<=1500: need=[l for l in('L1','L2') if l not in S[s]]
    else: need=[]
    if need: P.append(dict(rank=f['rank'],**{k:f[k] for k in('sid','org','unit','q','d')},a=f['a'][:10000],has=Q[s],need=need)); cnt.update(need)
print(len(P),sum(cnt.values()),cnt)
for k in range(2):
    g=[dict(n=n,**x) for n,x in enumerate(P[k::2],1)]
    json.dump(g,open(f'{W}/in_{15+k}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1); print(15+k,len(g),sum(len(x['need']) for x in g))
