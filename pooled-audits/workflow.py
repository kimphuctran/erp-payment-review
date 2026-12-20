"""Figure 4, a decision record with exact pooled verification and a bounded success gap."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'font.size':10})
fig,ax=plt.subplots(figsize=(8,3.54))
ax.set(xlim=(0,8),ylim=(0,3.54));ax.set_axis_off()
blue='#16384d'; green='#006761'; line='#9ab4bf';grey='#456272'
def text(x,y,t,k=10,color=blue,ha='left'):
    ax.text(x,y,t,fontsize=k,ha=ha,color=color,va='center')
def box(x,y,w,h,fc,ec=line):
    ax.add_patch(Rectangle((x,y),w,h,facecolor=fc,edgecolor=ec,lw=.8))
def arrow(x,y,a,b):
    ax.annotate('',xy=(a,b),xytext=(x,y),arrowprops=dict(arrowstyle='-|>',lw=1.1,color=grey,shrinkA=0,shrinkB=1))
for i,(t,l) in enumerate([('ERP queue','Freeze the list'),('Audit records','Set risk bounds'),('List optimizer','Compare exchanges'),('Payment officer','Review and sign')]):
    x=.05+2.06*i;box(x,2.52,1.71,.8,'#edf4f7')
    text(x+.855,3.05,t,10.6,blue,'center');text(x+.855,2.76,l,9,grey,'center')
    if i<3:arrow(x+1.72,2.92,x+2.04,2.92)
box(.05,.46,7.89,1.85,'white')
box(.05,1.85,7.89,.46,blue,blue)
text(.2,2.08,'Review record   /   Replace the critical payment with the ordinary payment',10.2,'white')
for k,(x,t,val) in enumerate([(.22,'Review saving','€260'),(2.07,'Worst protection','−€460'),(4.12,'Worst net gain','−€200'),(6.11,'Loss limit','€0')]):
    text(x,1.59,t,9.3,grey);text(x,1.25,val,13.3,blue)
    if k:ax.plot([x-.17,x-.17],[1.08,1.7],lw=.65,color=line)
box(.05,.46,7.89,.51,'#e3f2ef')
text(.2,.72,'Retain the incumbent',10.4,green);text(2.42,.72,'At equal success rates the exchange already adds €70 of risk.',9.2)
ax.plot([7.03,7.03,1.05],[.45,.16,.16],lw=.9,c=grey);arrow(1.05,.16,1.05,.45)
ax.text(4.09,.17,'Independent adjudication for later audits',fontsize=9,color=grey,ha='center',va='center',bbox=dict(facecolor='white',edgecolor='none',pad=2))
arrow(7.03,2.52,7.03,2.31)
fig.savefig(Path(__file__).with_name('workflow.pdf'),bbox_inches='tight',pad_inches=.05,metadata={'CreationDate':None,'ModDate':None})
