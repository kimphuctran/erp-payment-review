"""Figure 1. Polygon and decision boundaries for the one-slot example."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.spatial import ConvexHull
import numpy as np
from route import poly
navy='#18364c'; teal='#006c69'; red='#b44324'; grey='#536874'
plt.rcParams.update({'font.size':9.,'text.color':navy,'xtick.color':grey,'ytick.color':grey,'axes.labelcolor':navy,
'axes.spines.right':False,'axes.spines.top':False,'axes.edgecolor':'#8095a1',
'font.family':'DejaVu Sans','pdf.fonttype':42,'axes.titleweight':'bold','axes.titlesize':10.1,'axes.titlecolor':navy})
fig,(a,b)=plt.subplots(1,2,figsize=(7.1,2.78),gridspec_kw={'wspace':.44})
for ax in (a,b):
    ax.tick_params(length=0,pad=4)
    ax.set_axisbelow(True)
    ax.grid(color='#e5ebee',lw=.6)
a.set_title('A   Feasible success rates',loc='left',pad=10)
points=poly(.6,.8,.40,.25)
a.fill(*points[ConvexHull(points).vertices].T,facecolor='#d4ece8',edgecolor=teal,linewidth=1.3)
a.plot([.6,.8],[1,.4],color=navy,lw=2,marker='o',ms=4)
a.text(.49,.985,r'$t^+$')
a.text(.827,.35,r'$t^-$')
a.annotate(r'$r=.70$',(.652,.844),(.842,.88),fontsize=8.5,arrowprops={'arrowstyle':'->','color':navy,'lw':.8})
a.annotate(r'$\mathcal{Q}$',(.584,.70),(.495,.66),color=teal,fontsize=11,arrowprops={'arrowstyle':'-','color':teal,'lw':1.})
a.set(xlim=(.4,1),ylim=(.15,1.05),xticks=[.4,.5,.6,.7,.8,.9,1],yticks=[.2,.4,.6,.8,1],xlabel=r'Ordinary suppliers, $q_o$',ylabel=r'Critical suppliers, $q_c$')
b.set_title('B   Effect of one exchange',loc='left',pad=10)
t=np.linspace(-.4,.4,100)
b.axhline(0,color=grey,lw=1)
b.plot(t,190-975*t,color=teal,lw=2.2,label=r'Net gain $G$')
b.plot(t,-70-975*t,color=red,lw=2,ls='--',label=r'Protection $H$')
for x,v,dy,cl in [(-70/975,'−.072',-155,red),(190/975,'.195',100,teal)]:
    b.scatter(x,0,color=cl,s=24,zorder=3)
    b.text(x,dy,v,ha='center',color=cl)
b.legend(loc='upper right',fontsize=8,frameon=False,borderaxespad=.15)
b.set(xlim=(-.405,.405),ylim=(-520,630),xticks=[-.4,-.2,0,.2,.4],yticks=np.arange(-400,601,200),xlabel=r'Success gap, $t=q_c-q_o$',ylabel='Expected benefit (€)')
fig.savefig(Path(__file__).with_name('geometry.pdf'),bbox_inches='tight',pad_inches=.05,metadata={'CreationDate':None,'ModDate':None})
plt.close(fig)
