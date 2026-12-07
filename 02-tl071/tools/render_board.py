"""Render actual serialized PCB coordinates, not native KiCad or 3D view."""
from check_sources import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle
from pathlib import Path
nmap={v[1]:v[2] for v in allof(pcb,'net')}
for selected,name in [(None,'combined'),('F.Cu','front'),('B.Cu','back')]:
 fig,ax=plt.subplots(figsize=(12,8.8),facecolor='#242424');ax.set_facecolor('#242424');ax.add_patch(Rectangle((0,0),100,70,facecolor='#152d25',edgecolor='#f7d65c',linewidth=1.5))
 ax.set(xlim=(-2,102),ylim=(72,-2),aspect='equal',xlabel='mm',ylabel='mm');ax.set_title('Analog function generator  /  '+{'combined':'Two-layer routing','front':'Front copper','back':'Back copper'}[name]+'\n100 × 70 mm • 1.00 / 0.70 mm traces • Rev D',loc='left',fontweight='bold',color='#f4f4f4');ax.tick_params(colors='white');ax.xaxis.label.set_color('white');ax.yaxis.label.set_color('white');fig.tight_layout();fig.canvas.draw();scale=ax.bbox.width/104*72/fig.dpi
 for s in allof(pcb,'segment'):
  layer=one(s,'layer')[1]
  if selected and layer!=selected:continue
  a,b=[tuple(map(float,one(s,k)[1:])) for k in ('start','end')];w=float(one(s,'width')[1]);ax.plot([a[0],b[0]],[a[1],b[1]],color={'F.Cu':'#ff4747','B.Cu':'#398dff'}[layer],lw=w*scale,alpha=.95,solid_capstyle='round',zorder=2)
 for fp in allof(pcb,'footprint'):
  x,y=at(fp);ref=next(v[2] for v in allof(fp,'fp_text') if v[1]=='reference');value=next(v[2] for v in allof(fp,'fp_text') if v[1]=='value');
  for rr in allof(fp,'fp_rect'):
   if one(rr,'layer')[1]!='F.Fab':continue
   a,b=map(float,one(rr,'start')[1:]);c,d=map(float,one(rr,'end')[1:]);ax.add_patch(Rectangle((x+a,y+b),c-a,d-b,fc='none',ec='#e9ecec',lw=.65,zorder=3));ax.text(x+(a+c)/2,y+b-.38,ref,ha='center',va='bottom',fontsize=6.8,color='white',zorder=5)
   if ref.startswith('J'):
    edge=y+(d-.8 if ref in ['J1','J6','J7'] else b+.8);ax.plot([x+a,x+c],[edge,edge],color='white',lw=1.3,zorder=6)
  for p in allof(fp,'pad'):
   dx,dy=at(p);sx,sy=map(float,one(p,'size')[1:]);dr=float(one(p,'drill')[1]);ax.add_patch(Circle((x+dx,y+dy),sx/2,fc='#c4b96d' if p[2]!='np_thru_hole' else 'white',ec='#e5d8a3',lw=.45,zorder=4));ax.add_patch(Circle((x+dx,y+dy),dr/2,fc='#191919',ec='none',zorder=5))
 fig.savefig(R/'docs'/f'pcb-{name}.png',dpi=180);plt.close(fig)
