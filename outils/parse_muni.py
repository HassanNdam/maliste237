import fitz, json, re, sys
d=fitz.open(sys.argv[1])
rows=[]; cur=None
for pi in range(d.page_count):
    pg=d[pi]; lines=[]
    for b in pg.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            t=re.sub(r'\s+',' ',' '.join(s['text'] for s in l['spans'])).strip()
            if t: lines.append((l['bbox'][0],(l['bbox'][1]+l['bbox'][3])/2,t))
    if not lines: continue
    reg=None; segs=[]; labels=[]
    lines.sort(key=lambda z:(z[1],z[0]))
    for x,y,t in lines:
        if y<30 and re.match(r'^\d+\.\s',t): reg=t; continue
        if y<54 or y>392: continue
        if x>=350:
            m=re.match(r'^(\d+)\.\s*(.*)$',t)
            if m:
                n=int(m.group(1))
                if not segs or n==1 or n!=segs[-1]['last']+1: segs.append({'c':[], 'y0':y,'y1':y,'first':n,'last':n-1})
                s=segs[-1]; s['c'].append(m.group(2).strip()); s['last']=n; s['y1']=y
            elif segs: segs[-1]['c'][-1]+=' '+t
        else: labels.append((x,y,t))
    for s in segs: s.update(dept=[],com=[],party=[],seats=None)
    for x,y,t in labels:
        if not segs: continue
        s=min(segs,key=lambda s:0 if s['y0']-4<=y<=s['y1']+4 else min(abs(y-s['y0']),abs(y-s['y1'])))
        if x>=275: s['party'].append(t)
        elif x>=155:
            m=re.match(r'^\((\d+)\s*si',t)
            if m: s['seats']=int(m.group(1))
            else: s['com'].append(t)
        else: s['dept'].append(t)
    for s in segs:
        if s['first']!=1 and cur:
            cur['candidats']+=s['c']; cur['pages'].append(pi+1); continue
        cur={'region':reg,'departement':' '.join(s['dept']),'commune':' '.join(s['com']),'sieges':s['seats'],'parti':' '.join(s['party']),'candidats':s['c'],'pages':[pi+1]}
        rows.append(cur)
json.dump(rows,open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False,indent=0)
