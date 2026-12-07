"""Combined parameter corners and matched-frequency review of reduced-order models.
Not a device SPICE or hardware validation. Separate from single-factor sweeps.
"""
from pathlib import Path
import csv, importlib.util, numpy as np
from concurrent.futures import ProcessPoolExecutor
ROOT=Path(__file__).resolve().parents[1]
def run_variant(variant):
    spec=importlib.util.spec_from_file_location('model',ROOT/variant/'simulation/simulate.py'); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    ua=variant.startswith('01'); c=100e-9 if ua else 47e-9
    cases=[('combined_slow_low_supply',dict(pot=100000,rail=11.4,ct=c*1.05,rt=33330,rtri=10100,rfb=99000,os1=.006,os2=.006,load=10000,temp=50)),('combined_fast_high_supply',dict(pot=0,rail=12.6,ct=c*.95,rt=32670,rtri=9900,rfb=101000,os1=-.006,os2=-.006,load=10000,temp=0)),('high_frequency_slow_opamp',dict(pot=0,sr=.25e6 if ua else 5e6,gbw=.5e6 if ua else 1.5e6)),('matched_frequency_500Hz',dict(pot=14600 if ua else 73000))]
    rows=[]
    for name,kw in cases:
        try:
            t,v,raw=m.transient(**kw);r=m.metrics(t,v,raw)
            passed=(r['f_hz']>100 and r['period_spread_pct']<2 and 35<r['square_duty_pct']<65 and r['sine_vpp']>1 and r['sine_thd_pct']<15 and abs(r['sine_dc_v'])<.5)
            rows.append(dict(variant=variant,case=name,passed=passed,**r,error=''))
        except Exception as e: rows.append(dict(variant=variant,case=name,passed=False,error=str(e)))
        print(rows[-1],flush=True)
    return rows
if __name__=='__main__':
    with ProcessPoolExecutor(2) as ex: rows=sum(ex.map(run_variant,['01-ua741','02-tl071']),[])
    fields=list(dict.fromkeys(k for r in rows for k in r));
    with (ROOT/'comparison/extended-checks.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
