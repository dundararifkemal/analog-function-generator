"""Human-readable wired signal path; native label schematic is in kicad/."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle
R=Path(__file__).resolve().parents[1]
fig,ax=plt.subplots(figsize=(19,10.5),facecolor='white');ax.set(xlim=(0,120),ylim=(0,63),aspect='equal');ax.axis('off');ink='#222222';wire='#087c34';accent='#9d2626'
def line(*pts,**kwargs):
    x,y=zip(*pts);ax.plot(x,y,color=kwargs.get('color',wire),lw=kwargs.get('lw',1.35),solid_capstyle='round')
def text(x,y,t,sz=9,ha='center',**kw):ax.text(x,y,t,fontsize=sz,ha=ha,va=kw.get('va','center'),color=kw.get('color',ink),fontweight=kw.get('weight','normal'))
def dot(x,y):ax.add_patch(Circle((x,y),.19,fc=wire,ec=wire))
def res(x1,y1,x2,y2,label):
    dx=x2-x1;dy=y2-y1;L=np.hypot(dx,dy);u=np.array([dx,dy])/L;v=np.array([-u[1],u[0]]);a=np.array([x1,y1]);b=np.array([x2,y2]);c=(a+b)/2;h=min(1.7,L/3);r=.40
    line(tuple(a),tuple(c-u*h));line(tuple(c+u*h),tuple(b));ax.add_patch(Polygon([c-u*h-v*r,c+u*h-v*r,c+u*h+v*r,c-u*h+v*r],closed=True,fc='#fff',ec=accent,lw=1.2));pos=c+v*1.05
    if abs(dx)<.001: text(c[0]-1.2,c[1],label,8,ha="right")
    else: text(*pos,label,8,ha="center")
def cap(x1,y1,x2,y2,label,side=1):
    a=np.array([x1,y1]);b=np.array([x2,y2]);u=(b-a)/np.linalg.norm(b-a);v=np.array([-u[1],u[0]]);c=(a+b)/2
    for k in [-1,1]:line(tuple(c+k*u*.3-v*.95),tuple(c+k*u*.3+v*.95))
    line(tuple(a),tuple(c-u*.3));line(tuple(c+u*.3),tuple(b));
    if abs(b[0]-a[0])<.001: text(c[0]-1.45,c[1],label,8,ha="right")
    else: text(*(c+side*v*1.55),label,8)
def gnd(x,y):
    line((x,y),(x,y-.5));line((x-.8,y-.5),(x+.8,y-.5));line((x-.52,y-.85),(x+.52,y-.85));line((x-.25,y-1.2),(x+.25,y-1.2))
def op(x,y,ref):
    ax.add_patch(Polygon([(x,y+3),(x,y-3),(x+6,y)],closed=True,fc='#fff8df',ec=accent,lw=1.35));text(x+.75,y+1.35,'−',11);text(x+.75,y-1.35,'+',11);text(x+2.8,y,ref+'\nUA741',8)
    line((x+2.1,y+1.95),(x+2.1,y+3.1));text(x+2.1,y+3.7,'+12V',7);line((x+2.1,y-1.95),(x+2.1,y-3.1));text(x+2.1,y-3.7,'−12V',7)
    return (x,y+1.35),(x,y-1.35),(x+6,y)
def out(x,y,label,ref):
    line((x,y),(x,y+4.2));res(x,y+4.2,x+4.5,y+4.2,ref+' 100Ω');ax.add_patch(Circle((x+4.5,y+4.2),.25,fc='white',ec=wire));text(x+2.6,y+6.0,label,8,color=accent,weight='bold');dot(x,y+4.2)
# Native KiCad source uses net labels; this drawing shows the connected signal path.
text(2,61,'ANALOG FUNCTION GENERATOR',19,'left',weight='bold');text(2,58.7,'REV D  |  +/-12 V  |  Schmitt-integrator oscillator and diode sine shaper',10,'left');line((2,57.5),(118,57.5),color=accent,lw=1)
for x,t in [(2,'01  Schmitt trigger'),(32,'02  Timing integrator'),(65,'03  Sine shaper'),(95,'04  Amplitude buffer')]:text(x,55.8,t,10,'left',weight='bold')
# Oscillator U1 and U2; feedback from both square and triangle to U1 plus.
y=32;op(13,y,'U1');line((13,33.35),(8,33.35),(8,30.5));gnd(8,30.5)
line((13,30.65),(10.5,30.65),(10.5,15));dot(10.5,23);dot(10.5,30.65)
line((19,y),(22,y));dot(22,y);line((22,y),(22,23));res(10.5,23,22,23,'R2 100k');dot(22,23)
# Output branches along top of diagram, before/after feedback network.
line((22,32),(22,49));res(22,49,27.5,49,'R8 100Ω');text(27.8,51,'J2 SQUARE',8,color=accent,weight='bold');ax.add_patch(Circle((27.5,49),.22,fc='white',ec=wire))
# Timing resistor and potentiometer into integrator inverting input.
line((22,32),(24,32),(24,33.35));res(24,33.35,32,33.35,'RV1 100k');res(32,33.35,40,33.35,'R1 33k');line((28,30.7),(28,32.9),color=accent);line((27.7,32.2),(28,32.9),(28.3,32.2),color=accent);line((28,30.7),(24,30.7),(24,33.35));dot(24,33.35);dot(40,33.35);line((40,33.35),(44,33.35));op(44,y,'U2');line((44,30.65),(42,30.65),(42,27.3));gnd(42,27.3)
line((50,32),(54,32));dot(54,32);line((40,33.35),(40,46));line((54,32),(54,46));cap(40,41,54,41,'C1 100n');res(40,46,54,46,'R12 10M');dot(40,41);dot(54,41)
line((54,46),(54,49));res(54,49,59.5,49,'R9 100Ω');text(59.5,51,'J3 TRIANGLE',8,color=accent,weight='bold');ax.add_patch(Circle((59.5,49),.22,fc='white',ec=wire))
line((54,32),(54,15));res(10.5,15,54,15,'R3 10k  •  triangle feedback');dot(54,32)
# Shaping network: matched antiparallel diodes across shape/DREF.
line((54,32),(56,32),(56,30.65));res(56,30.65,64,30.65,'R4 10k');dot(64,30.65);line((64,30.65),(75,30.65));op(75,y,'U3');line((64,30.65),(64,18))
def diode(x1,y,x2,rev,lab):
    mid=(x1+x2)/2;sg=-1 if rev else 1
    a=mid-1.0*sg;b=mid+1.0*sg
    line((x1,y),(min(a,b),y));line((max(a,b),y),(x2,y));ax.add_patch(Polygon([(a,y-1),(a,y+1),(b,y)],closed=True,fc='white',ec=accent,lw=1.4));line((b,y-1),(b,y+1),color=accent);text(mid,y+1.65,lab,8)
diode(64,23,72,True,'D1 1N4148');diode(64,18,72,False,'D2 1N4148');line((72,23),(72,14));dot(64,23);dot(72,18);res(72,14,72,8.5,'R5 5.6k');gnd(72,8.5)
# U3 non-inverting gain 4.3.
line((75,33.35),(71.5,33.35),(71.5,44));dot(71.5,44);res(63,44,71.5,44,'R6 10k');line((63,44),(63,40.5));gnd(63,40.5);line((81,32),(85,32));line((85,32),(85,44));res(71.5,44,85,44,'R7 33k');dot(85,32)
line((85,44),(85,49));res(85,49,90.5,49,'R10 100Ω');text(90.5,51,'J4 SINE',8,color=accent,weight='bold');ax.add_patch(Circle((90.5,49),.22,fc='white',ec=wire))
# Divider and follower.
line((85,32),(91,32),(91,25));res(91,25,91,17,'RV2 5k');gnd(91,17);line((95,21),(91.5,21),color=accent);line((92.2,21.4),(91.5,21),(92.2,20.6),color=accent);line((95,21),(97,21),(97,30.65),(101,30.65));op(101,y,'U4');line((107,32),(111,32),(111,44),(98,44),(98,33.35),(101,33.35));dot(111,32)
line((111,44),(111,49));res(111,49,117,49,'R11 100Ω');text(116,51,'J5 ADJ',8,color=accent,weight='bold');ax.add_patch(Circle((117,49),.22,fc='white',ec=wire))
# Notes separated from signal path.
line((2,6.7),(118,6.7),color=accent,lw=1);text(2,5.2,'J1: +12 V / GND / -12 V   |   J2–J5: signal / GND   |   J6: FREQ_R / SQ / SQ   |   J7: GND / WIPER / SINE',9,'left');text(2,3.4,'C4, C6, C8, C10: +12 V to GND (100 nF each)  |  C5, C7, C9, C11: -12 V to GND (100 nF each)',9,'left');text(2,1.8,'C12/C13: 1 µF rail bypass  |  UA741 pins 1, 5, 8 unused  |  High-impedance loads only  |  Source review, not native CAD screenshot',8,'left')
fig.savefig(R/'docs'/'schematic-wired.png',dpi=185,bbox_inches='tight',pad_inches=.2);fig.savefig(R/'docs'/'schematic-wired.svg',bbox_inches='tight',pad_inches=.2);plt.close(fig)
