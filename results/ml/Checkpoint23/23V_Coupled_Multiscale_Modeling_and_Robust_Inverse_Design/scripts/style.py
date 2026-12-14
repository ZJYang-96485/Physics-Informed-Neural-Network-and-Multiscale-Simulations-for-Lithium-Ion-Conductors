from common import *
import matplotlib
matplotlib.use('Agg')
from src.cathode_transport.fields.visual import *
from src.cathode_transport.fields.storage import read
from matplotlib.ticker import AutoMinorLocator
import string
P=U/'figures'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':ink,'axes.labelcolor':ink,'axes.edgecolor':ink,'xtick.color':ink,'ytick.color':ink,'axes.linewidth':.85,'xtick.direction':'in','ytick.direction':'in','xtick.top':True,'ytick.right':True,'legend.frameon':False,'legend.fontsize':9,'svg.fonttype':'none','pdf.fonttype':42,'savefig.facecolor':'white','svg.hashsalt':'23u'})
def load(s):return read(F/(s+'.npz'))
def csv(s):return pd.read_csv(D/(s+'.csv'))
def layout(title,sub,cols=3,rows=1,w=11,h=None):
 h=h or (4.65 if rows==1 else 8.85)
 fig=plt.figure(figsize=(w,h))
 fig.text(.036,1-.16/h,title,va='top',weight='bold',size=15)
 fig.text(.036,1-.475/h,sub,va='top',size=9.6,color=grey)
 axes=[]
 H=(h-.97)/rows
 for i in range(rows*cols):
  j,r=i%cols,i//cols;left=.02+j*.96/cols;top=1-(.84+H*r)/h
  ax=fig.add_axes([left+.009,top-(H-.81)/h,.96/cols-.018,(H-1.04)/h])
  axes.append(ax)
  fig.text(left+.01,top,string.ascii_lowercase[i],size=12.5,weight='bold',va='center',color=teal)
  ax.labelxy=(left+.04,top);ax.plotbounds=[left+.077,top-(H-.56)/h,.96/cols-.105,(H-.94)/h]
 return fig,axes
def title(ax,s):
 ax.figure.text(*ax.labelxy,s,weight='bold',size=10.6,va='center')
def chart(ax):
 ax.set_position(ax.plotbounds)
 ax.spines[['right','top']].set_visible(False)
 ax.tick_params(which="both",top=False,right=False,direction='out',labelsize=9)
 ax.yaxis.set_minor_locator(AutoMinorLocator(2))
def save(f,folder,stem):
 p=P/folder;p.mkdir(exist_ok=True)
 for ext in ('pdf','svg','png'):f.savefig(p/(stem+'.'+ext),dpi=320)
 plt.close(f);print(stem,flush=True)
def plane(ax,d,val,cmap,lim,label):
 pos=ax.get_position();ax.set_position([pos.x0+.018,pos.y0+.017,pos.width-.025,pos.height-.028])
 section(ax,d,val,cmap,lim);ax.set_xlabel('');ax.set_ylabel('');ax.set_xticks([]);ax.set_yticks([])
 bar(ax,cmap,lim,label)
def annotate(ax,s):
 ax.text(.5,-.085,s,va='center',ha='center',fontsize=9.5,transform=ax.transAxes)
