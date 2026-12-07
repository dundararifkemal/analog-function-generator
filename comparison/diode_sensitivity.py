"""Static shaper sensitivity with illustrative mismatched diode saturation currents.
Uses nominal simulated triangle and the same load approximation. No vendor claims.
"""
from pathlib import Path
import csv, importlib.util, numpy as np
ROOT=Path(__file__).resolve().parents[1]
rows=[]
for variant in ['01-ua741','02-tl071']:
    spec=importlib.util.spec_from_file_location('model',ROOT/variant/'simulation/simulate.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    _,v,_=m.transient();factor=100000/100100;tri=v[1]/factor
    for ratio in [.5,1,2]:
        vd=np.linspace(-2,2,100001); vt=8.617333262e-5*298.15;Is=2.52e-9; n=1.73
        I=Is*(np.expm1(vd/(n*vt))-ratio*np.expm1(-vd/(n*vt)))
        sh=np.interp(tri,vd+15600*I,vd+5600*I); sine=np.clip(4.3*sh,-10,10)*factor
        thd=m.thd(sine);dc=float(np.mean(sine));pp=float(np.ptp(sine))
        rows.append(dict(variant=variant,diode_Is_ratio=ratio,sine_vpp=pp,sine_thd_pct=thd,sine_dc_v=dc,passed=bool(thd<15 and abs(dc)<.5 and pp>1)))
with (ROOT/'comparison/diode-sensitivity.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(rows)
