"""Independent structural cross-check of serialized KiCad files; not native ERC/DRC."""
from pathlib import Path
import re,json,math
from shapely.geometry import LineString,Point
R=Path(__file__).resolve().parents[1]; K=R/'kicad'; expected=json.loads((R/'analysis/design-netlist.json').read_text())
def parse(path):
    tok=re.findall(r'"(?:\\.|[^"\\])*"|\(|\)|[^\s()]+',path.read_text());stack=[];root=None
    for t in tok:
        if t=='(':
            a=[]
            if stack:stack[-1].append(a)
            else:assert root is None;root=a
            stack.append(a)
        elif t==')':assert stack;stack.pop()
        else:stack[-1].append(json.loads(t) if t.startswith('"') else t)
    assert not stack and root;return root
def allof(node,k):return [v for v in node if isinstance(v,list) and v and v[0]==k]
def one(node,k):return allof(node,k)[0]
def at(node):return tuple(map(float,one(node,'at')[1:3]))
def xy(v):return tuple(round(float(x),3) for x in v)
sch=parse(K/'FunctionGen.kicad_sch');pcb=parse(K/'FunctionGen.kicad_pcb')
lib={v[1]:v for v in allof(one(sch,'lib_symbols'),'symbol')}
labels={xy(one(v,'at')[1:3]):v[1] for v in allof(sch,'label')}; wires=[]
for v in allof(sch,'wire'):
    p,q=one(v,'pts')[1:];wires.append((xy(p[1:]),xy(q[1:])))
wiremap={p:q for p,q in wires}|{q:p for p,q in wires}
assert len(wiremap)==len(wires)*2,'unexpected shared endpoint in label-only design'
NC={xy(one(v,'at')[1:3]) for v in allof(sch,'no_connect')}
recovered={}; refs={}
for s in allof(sch,'symbol'):
    ref=next(p[2] for p in allof(s,'property') if p[1]=='Reference')
    if ref.startswith('#'):continue
    refs[ref]=one(s,'uuid')[1];sx,sy=at(s);pins=[]
    for sub in allof(lib[one(s,'lib_id')[1]],'symbol'):pins+=allof(sub,'pin')
    recovered[ref]={}
    for p in pins:
        num=one(p,'number')[1];dx,dy=at(p);loc=xy((sx+dx,sy-dy))
        recovered[ref][num]='' if loc in NC else labels[wiremap[loc]]
assert recovered=={r:p['nets'] for r,p in expected.items()},'schematic nets mismatch'
assert len(NC)==12
pads={}; net_by_id={v[1]:v[2].lstrip('/') for v in allof(pcb,'net')}; pcbrefs={}
for fp in allof(pcb,'footprint'):
    ref=next(v[2] for v in allof(fp,'fp_text') if v[1]=='reference')
    if ref.startswith('H'):continue
    assert one(fp,'path')[1].endswith('/'+refs[ref]);pcbrefs[ref]={};x,y=at(fp)
    for p in allof(fp,'pad'):
        num=p[1];nn=allof(p,'net');n=net_by_id[nn[0][1]] if nn else '';pcbrefs[ref][num]=n;dx,dy=at(p)
        if n:pads.setdefault(n,[]).append(Point(x+dx,y+dy))
assert recovered==pcbrefs,'PCB nets mismatch'
for n,pp in pads.items():
    seg=[]
    for s in allof(pcb,'segment'):
        if net_by_id[one(s,'net')[1]]==n:seg.append((one(s,'layer')[1],LineString([tuple(map(float,one(s,'start')[1:])),tuple(map(float,one(s,'end')[1:]))])))
    nodes=seg+[('P',p) for p in pp];reached={0};progress=True
    while progress:
        progress=False
        for i in list(reached):
            for j,(l,g) in enumerate(nodes):
                if j in reached:continue
                m,h=nodes[i]
                if (l==m or 'P' in (l,m)) and g.distance(h)<1e-5:reached.add(j);progress=True
    assert len(nodes)==len(reached),n
# Parse all library sources independently.
for p in list(K.glob('*.kicad_sym'))+list((K/'FunctionGen.pretty').glob('*.kicad_mod')):parse(p)
print(f'PASS: {len(recovered)} schematic components match PCB references and all physical pin nets.')
print(f'PASS: {len(pads)} serialized PCB nets connected; {len(NC)} intentionally unconnected op-amp pins.')
print('PASS: S-expression structure of schematic, PCB, and local libraries; no native KiCad import claimed.')
