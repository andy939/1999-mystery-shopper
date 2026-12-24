import json,collections as C,os,re
W='tools/work/x1224'; NB=15
b=json.load(open('cstest.json',encoding='utf-8')); m=json.load(open('data/index.json',encoding='utf-8'))
rm=open('tools/removed.json',encoding='utf-8').read(); print('前綴 XA 已用過?', '"XA' in rm or any(q['id'].startswith('XA') for q in b))
F=[]
for o in m['orgs']:
    a=json.load(open('data/'+o['f']+'.json',encoding='utf-8'))
    for r,x in zip(o['items'],a): F.append(dict(sid=r[4],org=o['o'],unit=m['units'][r[1]],q=r[0],d=r[2],h=r[3] or 0,a=x or ''))
F.sort(key=lambda f:-f['h']); S=C.defaultdict(set); Q=C.defaultdict(list)
for q in b:
    for f in q['faqs']:
        S[f].add(q['lv'])
        if q['lv']!='L0': Q[f].append(q['q'])
P=[];cnt=C.Counter()
for i,f in enumerate(F):
    if len(re.sub(r'https?://\S+|\s','',f['a']))<40 or i>=3000: continue
    miss=[l for l in('L1','L2','L3','L4') if l not in S[f['sid']]]
    if i<1000: need=miss
    elif i<1500: need=miss
    elif not (S[f['sid']]-{'L0'}): need=['L1','L2','L3' if i%2 else 'L4']
    else: need=[]
    if need: P.append(dict(rank=i+1,**{k:f[k] for k in('sid','org','unit','q','d')},a=f['a'][:3000],has=Q[f['sid']],need=need)); cnt.update(need)
print('FAQ',len(P),'題',sum(cnt.values()),cnt)
for k in range(NB):
    g=P[k::NB]
    for n,x in enumerate(g,1): x['n']=n
    g=[dict(n=x['n'],**{k2:v for k2,v in x.items() if k2!='n'}) for x in g]
    json.dump(g,open(f'{W}/in_{k:02d}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print(k,len(g),sum(len(x['need']) for x in g),os.path.getsize(f'{W}/in_{k:02d}.json'),end=' | ')
