"""Recreate manuscript figures from experiment tables."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter
out=Path(__file__).parent
def read(n):
    with (out/'results'/n).open() as f:return list(csv.DictReader(f))
s=read('summary.csv');g=read('sensitivity.csv');a=read('audit_summary.csv')
navy='#102746';blue='#1854CC';green='#057C76';gray='#697993';orange='#BB4B19'
plt.rcParams.update({'text.color':navy,'xtick.color':gray,'ytick.color':gray,'axes.labelcolor':navy,
    'font.size':9.2,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
    'axes.edgecolor':'#ccd5e5','axes.linewidth':.6,'pdf.fonttype':42})
def axis(ax):
    ax.grid(axis='y',color='#dfe6ef',lw=.6);ax.set_axisbelow(True)
    ax.tick_params(length=0,pad=5)
def save(fig,file):
    fig.savefig(out/file,bbox_inches='tight',pad_inches=.05);plt.close(fig)
def cols(data,key):return np.array([float(i[key]) for i in data])
def error(ax,X,data,color,lab,offset=0):
    y=cols(data,'gain');lo=cols(data,'gain_lo');hi=cols(data,'gain_hi')
    ax.errorbar(np.asarray(X)+offset,y,yerr=[y-lo,hi-y],color=color,lw=1.65,
                marker='o',ms=4,capsize=3,capthick=1,elinewidth=1,label=lab)
fig,ax=plt.subplots(1,2,figsize=(7.1,2.52),gridspec_kw={'wspace':.32})
for z in ax:axis(z)
x=cols(g,'gamma')
ax[0].plot(x,cols(g,'gain'),'-o',label='Simulator gain',color=blue,ms=3)
ax[0].plot(x,cols(g,'cert'),'--s',label='Model floor',color=green,ms=3)
ax[0].set_ylabel('Euros per batch');ax[0].legend(frameon=False,fontsize=8.5)
ax[1].plot(x,cols(g,'changed')*100,'-o',color=blue,ms=3)
ax[1].set_ylabel('Batches revised (%)')
for z in ax:
    z.axvline(1,lw=.9,ls=':',color=gray);z.set_xticks([0,1,2,4,6,8])
    z.set_xlabel('Deviation budget Γ',labelpad=7);z.set_ylim(bottom=0)
save(fig,'frontier.pdf')
fig,ax=plt.subplots(1,2,figsize=(7.1,2.75),gridspec_kw={'wspace':.33})
for z in ax:axis(z);z.axhline(0,lw=.9,color=gray)
for i,(key,name,col) in enumerate([('nominal','Nominal',orange),('joint','Joint',blue),('box','Box',green)]):
    ss=[row for row in s if row['policy']==key]
    error(ax[0],[0,1,2],ss,col,name,(i-1)*.025)
ax[0].set_ylabel('Euros saved per batch');ax[0].set_xticks([0,1,2],['Stable','Equal','Reversed'])
ax[0].set_xlim(-.15,2.23);ax[0].set_ylim(-560,345)
ax[0].legend(loc='lower left',frameon=False,fontsize=8)
for i,(key,name,col) in enumerate([('stable','Stable',green),('flat','Equal',gray),('reversed','Reversed',blue)]):
    ss=[row for row in a if row['scenario']==key and row['gamma']=='1']
    error(ax[1],[0,1,2,3],ss,col,name,(i-1)*.045)
ax[1].set_xticks([0,1,2,3],['Frozen','16','64','256'])
ax[1].set_ylim(-260,255);ax[1].set_xlim(-.2,3.2)
ax[1].legend(frameon=False,fontsize=8,loc='lower right')
ax[0].set_xlabel('Verification regime',labelpad=7)
ax[1].set_xlabel('Audited positives per group',labelpad=7)
ax[0].set_title('Frozen estimates',loc='left',size=10,weight='bold',pad=10)
ax[1].set_title('Joint rule after updating',loc='left',size=10,weight='bold',pad=10)
save(fig,'drift.pdf')
