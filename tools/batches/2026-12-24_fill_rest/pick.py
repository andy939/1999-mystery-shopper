"""補剩餘：沒有對話題的 FAQ 各 1 題 L1；累計前 1500 名仍缺的 L2~L4。依局處＋標題排序，讓相近 FAQ 落在同一批"""
import json,re,collections as C,os
W='tools/work/x1224b'; NB=16
b=json.load(open('cstest.json',encoding='utf-8')); m=json.load(open('data/index.json',encoding='utf-8'))
F=[]
for o in m['orgs']:
    a=json.load(open('data/'+o['f']+'.json',encoding='utf-8'))
    for r,x in zip(o['items'],a): F.append(dict(sid=r[4],org=o['o'],unit=m['units'][r[1]],q=r[0],d=r[2],h=r[3] or 0,a=x or ''))
F.sort(key=lambda f:-f['h']); S=C.defaultdict(set);Q=C.defaultdict(list)
for q in b:
    for f in q['faqs']:
        S[f].add(q['lv'])
        if q['lv']!='L0': Q[f].append(q['q'])
P=[];cnt=C.Counter();bl=0
for i,f in enumerate(F):
    s=f['sid']; L=len(re.sub(r'https?://\S+|\s','',f['a'])); need=[]
    if not(S[s]-{'L0'}): need=['L1']
    if i<1500: need+=[l for l in('L2','L3','L4') if l not in S[s] and (L>=12 or l=='L2')]
    if need:
        blank=L<8; bl+=blank
        P.append(dict(rank=i+1,**{k:f[k] for k in('sid','org','unit','q','d')},a=f['a'][:3000],blank=blank,has=Q[s],need=need)); cnt.update(need)
print('FAQ',len(P),'題',sum(cnt.values()),cnt,'空白/僅連結',bl)
P.sort(key=lambda x:(x['org'],x['q'])); n=-(-len(P)//NB)
for k in range(NB):
    g=[dict(n=j,**x) for j,x in enumerate(P[k*n:k*n+n],1)]
    json.dump(g,open(f'{W}/in_{k:02d}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1); print(k,len(g),sum(len(x['need']) for x in g),os.path.getsize(f'{W}/in_{k:02d}.json'),end=' | ')
