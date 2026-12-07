"""Independent audit of the serialized PCB (not a substitute for native DRC)."""
import json, math, csv
from itertools import combinations
from collections import defaultdict
from pathlib import Path
import networkx as nx
from shapely.geometry import Point, LineString, box
from check_sources import pcb,allof,one,at
R=Path(__file__).resolve().parents[1]; A=R/'analysis'
expected=lambda n: 1.0 if n in ('GND','+12V','-12V') else .70
netmap={v[1]:v[2].lstrip('/') for v in allof(pcb,'net')}
edge=one(pcb,'gr_rect'); x0,y0=map(float,one(edge,'start')[1:]); W,H=map(float,one(edge,'end')[1:]); bd=box(x0,y0,W,H)
pads=[]; holes=[]; bodies=[]; courtyard=[]; silk=[]
for fp in allof(pcb,'footprint'):
    ref=next(v[2] for v in allof(fp,'fp_text') if v[1]=='reference'); x,y=at(fp)
    for p in allof(fp,'pad'):
        dx,dy=at(p);w,h=map(float,one(p,'size')[1:]); assert abs(w-h)<1e-9 and p[3]=='circle'
        pt=Point(x+dx,y+dy); n=allof(p,'net');net=netmap[n[0][1]] if n else ''
        if p[2]=='np_thru_hole':holes.append((ref,pt,w/2));continue
        pads.append((ref,p[1],net,pt,w/2))
    for rr in allof(fp,'fp_rect'):
        layer=one(rr,'layer')[1]; a,b=map(float,one(rr,'start')[1:]);c,d=map(float,one(rr,'end')[1:]);r=box(x+a,y+b,x+c,y+d)
        if layer=='F.CrtYd':courtyard.append((ref,r))
        elif layer=='F.Fab':bodies.append((ref,r))
        elif layer=='F.SilkS':silk.append((ref,r.boundary,float(one(one(rr,'stroke'),'width')[1])/2))
    for rr in allof(fp,'fp_line'):
        if one(rr,'layer')[1]=='F.SilkS':
            a,b=map(float,one(rr,'start')[1:]);c,d=map(float,one(rr,'end')[1:]);silk.append((ref,LineString([(x+a,y+b),(x+c,y+d)]),float(one(one(rr,'stroke'),'width')[1])/2))
tracks=[]; widths=defaultdict(set); lengths=defaultdict(float);graphs=defaultdict(nx.Graph)
for s in allof(pcb,'segment'):
    a,b=[tuple(map(float,one(s,k)[1:])) for k in ('start','end')];w=float(one(s,'width')[1]);l=one(s,'layer')[1];n=netmap[one(s,'net')[1]]
    line=LineString([a,b]);assert math.isclose(w,expected(n),abs_tol=1e-9);widths[n].add(w);lengths[n]+=line.length;tracks.append((n,l,line,w/2));
    dx,dy=abs(b[0]-a[0]),abs(b[1]-a[1]);assert min(dx,dy)<1e-6 or abs(dx-dy)<1e-6,'not octilinear'
    # graph on native serialized centerline nodes (generator splits branches).
    graphs[n].add_edge((l,*a),(l,*b))
assert not allof(pcb,'via')
for r,i,n,p,rad in pads:
    if n:graphs[n].add_edge(('F.Cu',p.x,p.y),('B.Cu',p.x,p.y))
# Pad positions are decimals; normalize to 4 digits for connectivity graph.
cycles=0
for n,g in graphs.items():
    g=nx.relabel_nodes(g,{u:(u[0],round(u[1],4),round(u[2],4)) for u in g});assert nx.is_connected(g),n;cycles+=g.number_of_edges()-g.number_of_nodes()+1
assert cycles==0
mins={}; counts={}
def record(k,d):mins[k]=min(mins.get(k,float('inf')),d);counts[k]=counts.get(k,0)+1
for (r,i,n,p,rad),(s,j,m,q,rr) in combinations(pads,2):
    if n and n==m:continue
    record('pad_pad',p.distance(q)-rad-rr)
for n,l,g,w in tracks:
    record('copper_edge',g.distance(bd.boundary)-w)
    for r,i,m,p,rad in pads:
        if n!=m:record('track_pad',g.distance(p)-w-rad)
    for r,p,rad in holes:record('screw_reserve_to_copper',g.distance(p)-w-3.3)
for (n,l,g,w),(m,ll,h,v) in combinations(tracks,2):
    if l==ll and n!=m:record('track_track',g.distance(h)-w-v)
for r,i,n,p,rad in pads:
    record('copper_edge',p.distance(bd.boundary)-rad)
    for s,q,rr in holes:record('screw_reserve_to_copper',p.distance(q)-rad-3.3)
for r,g in bodies:
    for s,p,rad in holes:record('screw_reserve_to_body',g.distance(p)-3.3)
for (r,g),(s,h) in combinations(courtyard,2):record('courtyard_gap',g.distance(h))
for r,g,w in silk:
    for s,i,n,p,rad in pads:record('silk_outline_to_pad',g.distance(p)-w-rad)
assert all(mins[k]>=.60 for k in ('pad_pad','track_pad','track_track'))
assert mins['copper_edge']>=1.5 and mins['courtyard_gap']>=1.5
print("layout minima", mins)
assert mins['screw_reserve_to_copper']>=.5 and mins['screw_reserve_to_body']>=.5
# Approximate DC copper resistance at 20 C using 35um copper. Total length times
# hypothetical 50mA is an upper bound for a branch path, not a thermal validation.
with (A/'net-widths.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['net','constant_width_mm','total_length_mm','segment_count','copper_resistance_sum_ohm_20C_35um','hypothetical_50mA_drop_upper_bound_mV'])
    for n in sorted(lengths):
        width=expected(n);res=.01724*(lengths[n]/1000)/(width*.035);w.writerow([n,width,round(lengths[n],3),sum(t[0]==n for t in tracks),round(res,6),round(res*50,3)])
report={'minimum_gaps_mm':{k:round(v,4) for k,v in mins.items()},'comparisons':counts,'nets_with_single_width':len(widths),'tracks':len(tracks),'centerline_cycle_rank':cycles,'board_mm':[W,H],'via_count':0,'washer_reserve_radius_mm':3.3,'note':'Nominal geometry; text silkscreen, actual parts and native DRC are pending. Resistance assumption: 35um Cu, 20 C, hypothetical 50mA; no thermal validation.'}
(A/'layout-audit.json').write_text(json.dumps(report,indent=2));print('PASS: serialized layout; constant width on all networks; octilinear routes; zero centerline cycles; nominal clearance and mounting hardware envelope.');print(json.dumps(report,indent=2))
