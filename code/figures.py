"""Figures from archived quantities only. python figures.py archive output_dir"""
import sys,json,os
from pathlib import Path
os.environ.setdefault('SOURCE_DATE_EPOCH','1797638400')
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib import font_manager as fm
import numpy as np
src,dst=map(Path,sys.argv[1:3])
def load(n):return json.loads((src/(n+'.json')).read_text())
ink='#142336';blue='#17599C';rust='#973300'
font='Arial' if 'Arial' in {f.name for f in fm.fontManager.ttflist} else 'DejaVu Sans'
mpl.rcParams.update({'path.simplify':False,'font.family':font,'font.size':9,'pdf.fonttype':42,'text.color':ink,'axes.labelcolor':ink,
  'xtick.color':ink,'ytick.color':ink,'axes.linewidth':.55,'lines.linewidth':1.2,'axes.edgecolor':ink})
def base(ax):
 ax.spines[['right','top','left']].set_visible(False)
 ax.tick_params(axis='both',length=2.5,width=.55,pad=3)
 ax.tick_params(axis='y',length=0)
def out(f,j,t):
 f.savefig(dst/('Figure_%d.pdf'%j),metadata={'Author':os.environ.get('PANEL_PDF_AUTHOR','dddd2024'),'Creator':'Matplotlib','Title':t})
 plt.close(f)
s=load('panel_stats');keys=['A','B','C','D1','E','F']
labs=['JudgeBench','Python','PRM Math','Precise IF','PRM Math*','Python*']
f=plt.figure(figsize=(156/25.4,86/25.4))
for j,tit,what in [(0,'Worst case','worst'),(1,'Recorded table','observed')]:
 ax=f.add_axes([.218+j*.405,.225,.35,.57]);base(ax)
 ax.set_axisbelow(True);ax.grid(axis='x',lw=.5,color='#C8D1DA')
 ax.set_yticks(range(6),labs if not j else ['']*6)
 ax.set_ylim(5.5,-.5);ax.set_xlim(-1,51);ax.set_xticks(range(0,51,10))
 for r,k in enumerate(keys):
  a,b=[1000*s[k]['policies'][p][what]['mean']for p in ['pure','full']]
  if r==4:ax.axhline(3.5,color='#7C8E9E',lw=.7,ls='--')
  ax.plot([a,b],[r-.11,r+.11],color='#62717D',lw=1,zorder=2)
  ax.plot(a,r-.11,mfc='white',mec=rust,mew=1.25,marker='s',ms=5,lw=0,zorder=3)
  ax.plot(b,r+.11,mfc=blue,mec='white',mew=.5,marker='o',ms=5.8,lw=0,zorder=4)
 ax.set_title(('a    ' if not j else 'b    ')+tit,fontsize=10.4,loc='left',fontweight='bold',pad=6)
f.legend([Line2D([],[],marker='s',mec=rust,mew=1.25,mfc='white',lw=0),Line2D([],[],marker='o',mec=blue,mfc=blue,lw=0)],['Deterministic minimax','Minimax lottery'],ncol=2,loc='upper center',bbox_to_anchor=(.55,1.005),frameon=False,fontsize=9.2,handletextpad=.15)
f.text(.58,.053,'Mean regret per block (thousandths of a squared error)',ha='center',fontsize=9.3)
out(f,1,'Regret with and without randomization')
f=plt.figure(figsize=(156/25.4,82/25.4))
for j,k in enumerate(['A','B']):
 ax=f.add_axes([.11+.492*j,.215,.367,.55]);base(ax)
 vals=np.asarray(sorted(load('sens_'+k+'_fixed')['replicates']['D']))
 from fractions import Fraction as F
 orig=float(F(s[k]['paired']))
 ax.set_axisbelow(True);ax.grid(axis='y',lw=.45,color='#c0ccd5')
 ax.axvline(0,color=ink,lw=.87,ls='--')
 ax.axvline(orig,color=rust,lw=1.5,ls=':')
 ax.step(np.r_[vals[0],vals],np.arange(0,len(vals)+1)/len(vals),where='post',color=blue,lw=1.45)
 ax.set_xlim([(-.34,.27),(-.195,.19)][j]);ax.set_ylim(-.025,1.025)
 ax.set_xticks([[-.3,-.2,-.1,0,.1,.2],[-.16,-.08,0,.08,.16]][j])
 ax.set_yticks([0,.25,.5,.75,1],['0','.25','.50','.75','1'])
 ax.tick_params(axis='x',labelsize=8.6)
 ax.set_title(('a    JudgeBench' if not j else 'b    Python'),fontsize=10.4,fontweight='bold',loc='left',pad=6)
 if not j:ax.set_ylabel('Cumulative fraction',labelpad=5)
f.legend([Line2D([],[],color=blue),Line2D([],[],color=rust,ls=':',lw=1.5),Line2D([],[],color=ink,lw=.87,ls='--')],['Repartitioned','Original partition','Zero'],loc='upper center',ncol=3,bbox_to_anchor=(.52,1),frameon=False,fontsize=9.2)
f.text(.525,.04,'Change in paired variance, P − U (squared errors)',ha='center',fontsize=9.4)
out(f,2,'Sensitivity to partitioning the same items')
