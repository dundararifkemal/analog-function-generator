"""Nonlinear reduced-order circuit transient. Not a vendor SPICE simulation.
Schmitt op amp: finite open-loop gain, dominant pole, slew and output limits.
Integrator: capacitor KCL and finite-gain op amp. Shaper: matched Shockley diodes,
non-inverting amplifier and loaded divider. Output loads are resistive.
"""
from pathlib import Path
import numpy as np, csv, json
from scipy.integrate import solve_ivp
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[1]

def transient(pot=50000, pos=1, load=100000, rail=12, temp=25, rt=33000, ct=1.0000000000000001e-07, rfb=100000, rtri=10000, rshape=10000, rshunt=5600, rg=10000, rf=33000, os1=0.001, os2=0, seed=0.02, sr=500000.0, gbw=1000000.0, ib1=8e-08, ib2=8e-08, isat=2.52e-9, ideality=1.73, swing_margin=2.0):
    cap=ct; tim=rt+pot; A=1e5; K=2*np.pi*gbw; sat=rail-swing_margin
    def lim(v,e):
        return np.clip(K*(e-v/A),-sr,sr)-1e7*(v-np.clip(v,-sat,sat))
    def deriv(t,y):
        o1,o2,z=y; sq=np.clip(o1,-sat,sat); tri=np.clip(o2,-sat,sat); vm=tri-z
        th=(sq*rtri+tri*rfb)/(rfb+rtri)-ib1*(rtri*rfb)/(rfb+rtri)
        return [lim(o1,th+os1),lim(o2,-vm+os2),((vm-sq)/tim-z/1e7+ib2)/cap]
    f0=1/(4*(rtri/rfb)*tim*cap)
    # At least 24 ideal periods; discard startup and interpolate 8 complete periods.
    ts=np.linspace(0,24/f0,24*256+1)
    sol=solve_ivp(deriv,(ts[0],ts[-1]),[seed,0,0],method='Radau',rtol=2e-5,atol=2e-7,max_step=1/(f0*45),dense_output=True)
    if not sol.success: raise RuntimeError(sol.message)
    sq,tri,_=sol.sol(ts);sq=np.clip(sq,-sat,sat);tri=np.clip(tri,-sat,sat)
    rises=np.flatnonzero((sq[:-1]<0)&(sq[1:]>=0)); assert len(rises)>12, 'oscillator did not sustain'
    crossings=ts[rises]-sq[rises]*(ts[rises+1]-ts[rises])/(sq[rises+1]-sq[rises]); start,end=crossings[-9],crossings[-1]; f=8/(end-start)
    t=np.linspace(start,end,8192,endpoint=False);sq,tri,_=sol.sol(t);sq=np.clip(sq,-sat,sat);tri=np.clip(tri,-sat,sat)
    # Solve matched antiparallel diode KCL by monotone inverse interpolation.
    # Temperature model is an approximation, not vendor characterization.
    vt=8.617333262e-5*(temp+273.15); Is=isat*2**((temp-25)/10)
    vd=np.linspace(0, max(2,np.max(np.abs(tri))),50001); current=2*Is*np.sinh(vd/(ideality*vt)); shape=np.sign(tri)*np.interp(abs(tri),vd+(rshape+rshunt)*current,vd+rshunt*current)
    sine=np.clip((1+rf/rg)*shape,-sat,sat); adj=pos*sine; factor=load/(load+100)
    return t-t[0],np.array([sq,tri,sine,adj])*factor,dict(f_hz=f,ideal_f_hz=f0,period_spread_pct=float(np.ptp(np.diff(crossings[-9:]))/np.mean(np.diff(crossings[-9:]))*100))

def thd(x):
    a=np.abs(np.fft.rfft(x-np.mean(x))); return float(np.linalg.norm(a[16:161:8])/a[8]*100)

def metrics(t,v,m):
    m=dict(m);m.update({k+'_vpp':float(np.ptp(v[i])) for i,k in enumerate(('square','triangle','sine','adjusted'))});m['sine_thd_pct']=thd(v[2]);m['square_duty_pct']=float(np.mean(v[0]>0)*100);m['sine_dc_v']=float(np.mean(v[2]));return m

def run():
    out=R/'analysis'; docs=R/'docs'; rows=[]
    for pot in [0,25000,50000,75000,100000]:
        t,v,m=transient(pot=pot);m=metrics(t,v,m);rows.append({'pot_ohm':pot,**m});print('nominal',pot,m,flush=True)
        if pot in [0,50000,100000]:
            fig,axs=plt.subplots(4,1,figsize=(10,8),sharex=True,facecolor='white'); colors=['#39322C','#94735D','#1F2F3A','#736D66']; mask=t<3/m['f_hz']
            for i,(ax,name,col) in enumerate(zip(axs,['Square','Triangle','Sine approximation','Adjustable sine (100%)'],colors)):
                ax.plot(t[mask]*1000,v[i,mask],color=col,lw=1.5);ax.grid(alpha=.2);ax.set_ylabel('V');ax.set_title(name,loc='left',fontsize=10)
            axs[-1].set_xlabel('Time (ms)');fig.suptitle(f'Rev D UA741CP | {m["f_hz"]:.1f} Hz | nonlinear circuit model',fontweight='bold');fig.tight_layout();fig.savefig(docs/f'waveforms-{ {0:"high",50000:"mid",100000:"low"}[pot]}.png',dpi=160);plt.close(fig)
    with (out/'behavioral-sweep.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    # Model scenarios: independent corner sweeps, component tolerances, startup polarity,
    # supply and load.  No vendor model, no parasitic/load-induced op-amp saturation effects.
    cases=[('startup_negative',{'seed':-.02}),('startup_offset_only',{'seed':0}),('supply_low',{'rail':11.4}),('supply_high',{'rail':12.6}),('temp_0',{'temp':0}),('temp_50',{'temp':50}),('load_10k',{'load':10000}),('load_1M',{'load':1e6}),('offset_corner_pos',{'os1':.006,'os2':.006}),('offset_corner_neg',{'os1':-.006,'os2':-.006}),('timing_slow',{'rt':33330,'ct':105e-9,'rtri':10100,'rfb':99000}),('timing_fast',{'rt':32670,'ct':95e-9,'rtri':9900,'rfb':101000}),('slew_lower',{'sr':.25e6,'gbw':.5e6}),('shaper_corner',{'rshape':10100,'rshunt':5544,'rg':9900,'rf':33330}),('bias_current_corner',{'ib1':500e-9,'ib2':500e-9}),('amplitude_0',{'pos':0}),('amplitude_half',{'pos':.5}),('amplitude_full',{'pos':1})]
    results=[]
    for name,kw in cases:
        t,v,m=transient(**kw); m=metrics(t,v,m); passed=m['f_hz']>100 and m['period_spread_pct']<2 and 35<m['square_duty_pct']<65 and m['sine_vpp']>1 and m['sine_thd_pct']<15 and abs(m['sine_dc_v'])<.5 and abs(m['adjusted_vpp']-kw.get('pos',1)*m['sine_vpp'])<1e-7
        results.append({'case':name,'pass':bool(passed),**m}); print(name,passed,round(m['sine_thd_pct'],2),flush=True)
    with (out/'stress-tests.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(results[0]));w.writeheader();w.writerows(results)
    a=np.array([r['triangle_vpp'] for r in rows]);b=np.array([r['sine_vpp'] for r in rows]);summary={'nominal_cases':len(rows),'stress_cases':len(results),'stress_pass':sum(x['pass'] for x in results),'triangle_variation_pct':float(np.ptp(a)/np.mean(a)*100),'sine_variation_pct':float(np.ptp(b)/np.mean(b)*100),'nominal_max_thd_pct':max(r['sine_thd_pct'] for r in rows)}
    (out/'simulation-summary.json').write_text(json.dumps(summary,indent=2));print(summary)
    # Report failures rather than masking them. Full validation is pending.
    return summary
if __name__=='__main__': run()
