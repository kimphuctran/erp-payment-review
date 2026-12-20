"""Vector figures. All plotted simulation estimates are read from the result tables."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import csv
import numpy as np
root=Path(__file__).resolve().parent
def read(n):
    with (root/'results'/n).open() as f:return list(csv.DictReader(f))
navy='#18364c'; teal='#006c69'; red='#b44324'; grey='#536874'
plt.rcParams.update({'font.size':9.,'text.color':navy,'xtick.color':grey,'ytick.color':grey,'axes.labelcolor':navy,
'axes.spines.right':False,'axes.spines.top':False,'axes.spines.left':False,'axes.edgecolor':'#8095a1',
'font.family':'DejaVu Sans','pdf.fonttype':42,'axes.titleweight':'bold','axes.titlesize':10.1,'axes.titlecolor':navy})
def save(fig,key):
    fig.savefig(root/(key+'.pdf'),bbox_inches='tight',pad_inches=.05,metadata={'CreationDate':None,'ModDate':None})
    plt.close(fig)
def style(ax):
    ax.tick_params(length=0,pad=5)
    ax.set_axisbelow(True)
    ax.grid(axis='y',color='#d6e0e5',lw=.6)
    ax.axhline(0,color=grey,lw=.8)
h=read('heterogeneity.csv')
get=lambda sc,m:next(x for x in h if x['scenario']==sc and x['method']==m)
fig,(a,b)=plt.subplots(1,2,figsize=(7.1,2.77),gridspec_kw={'wspace':.34})
t=np.linspace(-.4,.4,101)
style(a)
style(b)
b.set_xlim(-.44,.44)
b.set_xticks([-.4,-.2,0,.2,.4])
b.set_xlabel('Critical minus ordinary success rate')
a.set_title('A   Decisions in 4,000 batches',loc='left',pad=11)
k=['0.0','0.1','0.2','0.4','1.0']
tot=np.array([round(4000*float(get('critical',x)['changed'])) for x in k])
bad=np.array([round(4000*float(get('critical',x)['harm'])) for x in k])
z=np.arange(len(k))
a.bar(z,tot-bad,.64,color=teal,label='Nonnegative gain')
a.bar(z,bad,.64,bottom=tot-bad,color=red,label='Negative gain')
for j,v in enumerate(tot):a.text(j,v+11,str(v),ha='center',fontsize=8.5)
a.set_ylim(0,540)
a.set_xticks(z,['0','.10','.20','.40','1'])
a.set_xlabel('Largest permitted absolute gap')
a.legend(loc='upper right',frameon=False,fontsize=8.2)
b.set_title('B   Mean gain per batch (€)',loc='left',pad=11)
for m,col,ls in [('0.0',navy,'-'),('0.4',teal,'--')]:
    pts=np.array([float(get(k,m)['gain']) for k in ('ordinary','same','critical')])
    b.plot([-.4,0,.4],pts,ls,lw=2.1,c=col)
    b.plot([-.4,0,.4],pts,'o' if m=='0.0' else 's',c=col,ms=4)
b.text(-.04,40,'Assume equal rates',ha='left',color=navy,fontsize=8.5)
b.text(-.38,7,'Allow a gap of 0.40',color=teal,fontsize=8.5)
b.set_ylim(-7,60)
save(fig,'gap')
fig,(a,b)=plt.subplots(1,2,figsize=(7.1,2.84),gridspec_kw={'wspace':.24})
g=read('guard.csv')
for ax,design,lab in [(a,'generated','A   Generated amounts (€)'),(b,'payments','B   Public amounts (£)')]:
    style(ax)
    rows=[r for r in g if r['design']==design and r['setting']=='main']
    ax.set_title(lab,loc='left',pad=12);ax.set_xticks(range(4),['0','25','100','∞'])
    ax.set_xlabel('Limit on extra expected incident loss')
    ax.set_ylim(-45,179)
    for k,color,shift,lbl in [('cost',navy,-.18,'Review costs saved'),('avoided',teal,.18,'Incident loss prevented')]:
        v=np.array([float(r[k]) for r in rows])
        err=np.array([[float(r[k+suffix]) for r in rows] for suffix in ('_lo','_hi')])
        loc=np.arange(4)+shift
        ax.bar(loc,v,.32,color=[red if e<0 else color for e in v],label=lbl)
        ax.errorbar(loc,v,yerr=np.abs(err-v),fmt='none',ecolor='#152431',elinewidth=.8,capsize=2,capthick=.8)
from matplotlib.patches import Patch
fig.legend(handles=[Patch(color=c,label=t) for c,t in [(navy,'Review costs saved'),(teal,'Incident loss prevented'),(red,'Extra incident loss')]],loc='upper center',bbox_to_anchor=(.5,1.18),ncol=3,frameon=False,fontsize=8.7)
save(fig,'limits')
