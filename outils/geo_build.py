import json,math,sys,gzip,collections
from shapely.geometry import shape,mapping
from shapely.ops import unary_union,transform
from shapely import set_precision
G,DATA,OUT=sys.argv[1:4]
data=json.load(open(DATA,encoding='utf-8')); match=json.load(open(G+'/match.json',encoding='utf-8'))
a3=json.load(open(G+'/ADM3.geojson',encoding='utf-8'))['features']
k=math.cos(math.radians(6.5))
allg=unary_union([shape(f['geometry']) for f in a3]); minx,miny,maxx,maxy=allg.bounds
W=1000; sc=W/((maxx-minx)*k); H=round((maxy-miny)*sc)
proj=lambda x,y,z=None:((x-minx)*k*sc,(maxy-y)*sc)
info={}
for x in data:
    key=x['region']+'|'+x['commune'].upper()
    i=info.setdefault(key,{'r':x['region'],'d':x['departement'],'n':x['commune'],'l':0,'c':0,'p':[]})
    i['l']+=1;i['c']+=len(x['candidats']);i['p'].append(x['parti'])
def path(g,tol):
    g=transform(proj,g).simplify(tol,preserve_topology=True)
    polys=[g] if g.geom_type=='Polygon' else list(g.geoms)
    out=''
    for p in polys:
        if p.area<2: continue
        for ring in [p.exterior]+list(p.interiors):
            pts=[(round(a),round(b)) for a,b in ring.coords[:-1]]
            ded=[pts[0]]+[q for j,q in enumerate(pts[1:]) if q!=pts[j]]
            if len(ded)<3: continue
            out+='M'+'L'.join(f'{a} {b}' for a,b in ded)+'Z'
    return out
geo={}
for key,idx in match.items(): geo[key]=shape(a3[idx]['geometry'])
communes=[]
for key,g in geo.items():
    i=info[key]; c=transform(proj,g).representative_point()
    communes.append({'id':key,'n':i['n'],'r':i['r'],'d':i['d'],'l':i['l'],'c':i['c'],'p':sorted(set(i['p'])),'x':round(c.x),'y':round(c.y),'path':path(g,1.6)})
# commune with no list
for j,f in enumerate(a3):
    if j not in match.values():
        g=shape(f['geometry']);c=transform(proj,g).representative_point()
        communes.append({'id':'SUD-OUEST|KOMBO-ITINDI','n':'Kombo-Itindi','r':'SUD-OUEST','d':'NDIAN','l':0,'c':0,'p':[],'x':round(c.x),'y':round(c.y),'path':path(g,1.6)})
byR=collections.defaultdict(list);byD=collections.defaultdict(list)
for key,g in geo.items(): byR[info[key]['r']].append(g);byD[(info[key]['r'],info[key]['d'])].append(g)
regions=[{'id':r,'path':path(unary_union(v).buffer(0.0005),1.2)} for r,v in byR.items()]
depts=[{'id':d,'r':r,'path':path(unary_union(v).buffer(0.0005),1.2)} for (r,d),v in byD.items()]
out={'w':W,'h':H,'src':'geoBoundaries CMR ADM3 (ODbL 1.0), www.geoboundaries.org','regions':regions,'depts':depts,'communes':communes,'outline':path(allg.buffer(0.001),1.2)}
s=json.dumps(out,ensure_ascii=False,separators=(',',':')).encode()
open(OUT,'wb').write(s)
print('size KB',len(s)//1024,'gz',len(gzip.compress(s,9))//1024,'W,H',W,H,'depts',len(depts),'communes',len(communes))
