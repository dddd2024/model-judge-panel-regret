"""Render Figure 1 from archived block statistics, with no panel recomputation.
From the release root run python plot_figure.py [contrasts.csv] [Figure_1.pdf]."""
import os,sys,csv
os.environ.setdefault('SOURCE_DATE_EPOCH','1797638400')
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from pathlib import Path
import matplotlib.font_manager as fm
font='Arial' if 'Arial' in {f.name for f in fm.fontManager.ttflist} else 'DejaVu Sans'
ink='#142336';blue='#17599C';rust='#A43E00'
mpl.rcParams.update({'font.family':font,'font.size':9.5,'pdf.fonttype':42,'ps.fonttype':42,
 'text.color':ink,'xtick.color':ink,'ytick.color':ink,'axes.labelcolor':ink,'axes.linewidth':0.6,
 'mathtext.fontset':'stixsans','axes.unicode_minus':True,'svg.fonttype':'none'})
names={'livebench-math':'Math','livebench-reasoning':'Reasoning','livecodebench':'Code','mmlu-pro':'MMLU-Pro','hep-python':'HEP Python'}
with open(sys.argv[1] if len(sys.argv)>1 else 'contrasts.csv',newline='') as f:rows=list(csv.DictReader(f))
target=Path(sys.argv[2] if len(sys.argv)>2 else 'Figure_1.pdf')
fig=plt.figure(figsize=(156/25.4,116/25.4))
for group,letter,source,n,y,dy in [('A','a','JudgeBench',9,.388,.486),('B','b','RewardBench',3,.153,.162)]:
    g=[r for r in rows if r['group']==group and r['point']=='0']
    assert len(g)==n
    ax=fig.add_axes([.253,y,.606,dy])
    fig.text(.02,y+dy+.020,letter,fontsize=11,weight='bold',va='bottom')
    fig.text(.062,y+dy+.020,source,fontsize=10.5,weight='bold',va='bottom')
    fig.text(.931,y+dy+.020,'Observed',ha='center',va='bottom',fontsize=8.6,weight='bold',color=rust)
    for j,r in enumerate(g):
        l,h,d=map(int,(r['loD'],r['hiD'],r['d450']))
        assert l<=d<=h and l!=h
        if j%2==0:ax.axhspan(j-.50,j+.50,color='#F1F5F9',lw=0,zorder=0)
        ax.plot([l,h],[j,j],color=blue,lw=1.2,marker='|',ms=6.6,mew=1.1,zorder=3)
        ax.plot(d,j,color=rust,marker='D',ms=5.3,lw=0,mec='white',mew=.65,zorder=4)
        ax.text(1.117,j,('%+d'%d).replace('-','−'),transform=ax.get_yaxis_transform(),ha='center',va='center',fontsize=9.1,color=rust)
    ax.set_ylim(n-.50,-.50)
    ax.set_xlim(-25,50)
    ax.set_yticks(range(n),[names[r['domain']]+'  '+('%02d'%int(r['block'])) for r in g])
    ax.set_xticks([-20,-10,0,10,20,30,40,50])
    ax.tick_params(axis='y',length=0,pad=6,labelsize=9.0)
    ax.tick_params(axis='x',length=2.5,width=.65,pad=3.2,labelsize=8.8)
    for x in [-20,-10,10,20,30,40,50]:ax.axvline(x,color='#C7D2DE',lw=.45,zorder=1)
    ax.axvline(0,ls=(0,(3,2.2)),lw=.88,color=ink,zorder=2)
    for s in ('left','right','top'):ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color(ink)
    if group=='A':ax.tick_params(axis='x',length=0,labelbottom=False);ax.spines['bottom'].set_visible(False)
    else:ax.set_xlabel('Change in paired variance (P − U), in units of 1/450 squared errors',labelpad=6,fontsize=9.2)
fig.savefig(target,metadata={'Title':'Paired variance at fixed error margins','Creator':'Matplotlib','Author':os.environ.get('PANEL_PDF_AUTHOR','dddd2024')})
plt.close(fig)
