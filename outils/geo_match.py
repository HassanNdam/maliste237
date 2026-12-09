import json,re,unicodedata,collections,sys
from shapely.geometry import shape
from rapidfuzz import process,fuzz
G=sys.argv[1]; data=json.load(open(sys.argv[2],encoding='utf-8'))
def fix(s):
    try: return s.encode('latin1').decode('utf8')
    except: return s
def norm(s):
    s=unicodedata.normalize('NFKD',fix(s)).encode('ascii','ignore').decode().upper()
    s=re.sub(r"[-'’]",' ',s)
    s=re.sub(r'\b(1ER|1|PREMIER)\b','I',s);s=re.sub(r'\b2(E|EME)?\b','II',s);s=re.sub(r'\b3(E|EME)?\b','III',s);s=re.sub(r'\b4(E|EME)?\b','IV',s);s=re.sub(r'\b5(E|EME)?\b','V',s);s=re.sub(r'\b6(E|EME)?\b','VI',s);s=re.sub(r'\b7(E|EME)?\b','VII',s)
    return re.sub(r'\s+',' ',s).strip()
R={'Centre':'CENTRE','Far North':'EXTRÊME-NORD','North':'NORD','North-West':'NORD-OUEST','Adamaoua':'ADAMAOUA','East':'EST','South':'SUD','South-West':'SUD-OUEST','West':'OUEST','Littoral':'LITTORAL'}
a1=[(R[f['properties']['shapeName']],shape(f['geometry'])) for f in json.load(open(G+'/ADM1.geojson',encoding='utf-8'))['features']]
a3=json.load(open(G+'/ADM3.geojson',encoding='utf-8'))['features']
for f in a3:
    g=shape(f['geometry']);p=g.representative_point()
    f['reg']=min(a1,key=lambda r:r[1].distance(p))[0]; f['nm']=norm(f['properties']['shapeName'])
com={}
for x in data: com[(x['region'],x['commune'].upper())]=norm(x['commune'])
res={};used=collections.Counter()
for (reg,c),n in com.items():
    cands={i:f['nm'] for i,f in enumerate(a3) if f['reg']==reg}
    OV={'NORD MAKOMBE':'NDOBIAN','NONI':'NKOR'}
    if reg=='ADAMAOUA' and n=='MBE': cands={i:f['nm'] for i,f in enumerate(a3) if f['nm']=='MBE'}
    m=process.extractOne(OV.get(n,n),cands,scorer=fuzz.WRatio)
    res[(reg,c)]=(m[2],m[1],a3[m[2]]['nm']); used[m[2]]+=1
low=[(k,v) for k,v in res.items() if v[1]<90 or used[v[0]]>1]
print('matched',len(res),'doubtful',len(low))
for k,v in sorted(low,key=lambda kv:kv[1][1]): print(k,'->',v[2],round(v[1]),'x%d'%used[v[0]])
unused=[f['nm']+'/'+f['reg'] for i,f in enumerate(a3) if i not in used]; print('unused',len(unused),unused)
json.dump({f'{k[0]}|{k[1]}':v[0] for k,v in res.items()},open(G+'/match.json','w',encoding='utf-8'),ensure_ascii=False)
