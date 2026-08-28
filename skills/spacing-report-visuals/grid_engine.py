import json, glob, os

CANVAS_W, CANVAS_H = 1920, 1080
GAP = 10; MARGIN = 10
HEADER_Y = 67; HEADER_MAXH = 100   # title band = short visuals at the top
CTRL_MAX = 120                     # small control images/buttons (data-label / narrative toggles)
SCALE_MIN, SCALE_MAX = 0.80, 1.25  # only scale to fit if the factor is gentle
SKIP = set()  # optional: page folder slugs to leave untouched

def cluster(vals, tol=40):
    vals = sorted(set(round(v) for v in vals))
    out=[]; cur=[vals[0]]
    for v in vals[1:]:
        if v-cur[-1] <= tol: cur.append(v)
        else: out.append(cur); cur=[v]
    out.append(cur)
    return [min(c) for c in out]

def nearest(reps, val): return min(range(len(reps)), key=lambda i: abs(reps[i]-val))
def span_end(reps, start, extent_end, tol=25):
    e=start
    for k in range(start+1, len(reps)):
        if reps[k] < extent_end - tol: e=k
        else: break
    return e

done=[]; manual=[]
for pagedir in sorted(glob.glob('*/')):
    pid=pagedir.rstrip('/')
    pj=pid+'/page.json'
    if pid in SKIP or not os.path.exists(pj): continue
    dn=json.load(open(pj)).get('displayName','?')
    V=[]
    for vj in glob.glob(pid+'/visuals/*/visual.json'):
        d=json.load(open(vj)); p=d.get('position',{}); s=json.dumps(d)
        vt=d.get('visual',{}).get('visualType','group' if 'visualGroup' in s else '?')
        hidden = '"isHidden":true' in s.replace(' ','')
        V.append(dict(vj=vj,d=d,p=p,vt=vt,hidden=hidden,
                      x=p.get('x',0),y=p.get('y',0),w=p.get('width',0),h=p.get('height',0)))
    header=[v for v in V if v['y']<HEADER_Y and v['h']<HEADER_MAXH]   # short top-band only
    hb=max([v['y']+v['h'] for v in header], default=0)
    is_ctrl=lambda v: (v['w']<CTRL_MAX and v['h']<CTRL_MAX)
    content=[v for v in V if v not in header and not v['hidden'] and v['vt']!='aiNarratives' and not is_ctrl(v)]
    # include HIDDEN narratives: the bookmark toggle brings them to front, so they must be
    # repositioned to match the charts they cover or they render misaligned when toggled on.
    overlays=[v for v in V if v['vt']=='aiNarratives']
    if len(content) < 1:
        manual.append((pid,dn,'no content')); continue
    cl=cluster([v['x'] for v in content]); rt=cluster([v['y'] for v in content])
    N,Mr=len(cl),len(rt)
    for v in content:
        v['sc']=nearest(cl,v['x']); v['sr']=nearest(rt,v['y'])
        v['ec']=span_end(cl,v['sc'],v['x']+v['w']); v['er']=span_end(rt,v['sr'],v['y']+v['h'])
    colW=[max([v['w'] for v in content if v['sc']==i and v['ec']==i], default=0) for i in range(N)]
    rowH=[max([v['h'] for v in content if v['sr']==j and v['er']==j], default=0) for j in range(Mr)]
    if min(colW)<=0 or min(rowH)<=0:
        manual.append((pid,dn,f'{N}x{Mr}: a col/row has only spanning visuals')); continue
    top0=hb+GAP
    fw=(CANVAS_W-2*MARGIN-(N-1)*GAP)/sum(colW)
    fh=(CANVAS_H-top0-MARGIN-(Mr-1)*GAP)/sum(rowH)
    if SCALE_MIN<=fw<=SCALE_MAX: colW=[w*fw for w in colW]
    if SCALE_MIN<=fh<=SCALE_MAX: rowH=[h*fh for h in rowH]
    colX=[0]*N; colX[0]=MARGIN
    for i in range(1,N): colX[i]=colX[i-1]+colW[i-1]+GAP
    rowY=[0]*Mr; rowY[0]=top0
    for j in range(1,Mr): rowY[j]=rowY[j-1]+rowH[j-1]+GAP
    placed=[]; collide=0
    for v in content:
        for (a,b,c,e) in placed:
            if not (v['ec']<a or b<v['sc'] or v['er']<c or e<v['sr']): collide+=1
        placed.append((v['sc'],v['ec'],v['sr'],v['er']))
    if collide:
        manual.append((pid,dn,f'{N}x{Mr} grid, {collide} cell collisions')); continue
    for v in content:
        v['new']=(colX[v['sc']], rowY[v['sr']],
                  colX[v['ec']]+colW[v['ec']]-colX[v['sc']],
                  rowY[v['er']]+rowH[v['er']]-rowY[v['sr']])
    for ov in overlays:
        cov=[v for v in content if not (ov['x']+ov['w']<=v['x'] or v['x']+v['w']<=ov['x'] or ov['y']+ov['h']<=v['y'] or v['y']+v['h']<=ov['y'])]
        if cov:
            nx=min(v['new'][0] for v in cov); ny=min(v['new'][1] for v in cov)
            ov['new']=(nx,ny,max(v['new'][0]+v['new'][2] for v in cov)-nx, max(v['new'][1]+v['new'][3] for v in cov)-ny)
        else: ov['new']=None
    for v in content+overlays:
        if v.get('new'):
            x,y,w,h=v['new']; v['p']['x'],v['p']['y'],v['p']['width'],v['p']['height']=round(x,2),round(y,2),round(w,2),round(h,2)
            json.dump(v['d'],open(v['vj'],'w'),indent=2)
    novl=len([o for o in overlays if o.get('new')])
    done.append((pid,dn,f'{N}x{Mr}, {len(content)} visuals +{novl} overlay (scaleW={fw:.2f} scaleH={fh:.2f})'))

print('=== AUTO-APPLIED (preserve-proportions, 10px gaps) ===')
for p,n,info in done: print(f'  {n}: {info}')
print('=== NEEDS MANUAL (untouched) ===')
for p,n,info in manual: print(f'  {n}: {info}  [{p}]')
