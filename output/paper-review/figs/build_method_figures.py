"""Build the two method plates from archived experiment outputs and a labeled schematic."""
from pathlib import Path
import csv
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Polygon, Ellipse
from PIL import Image

OUT = Path(__file__).resolve().parent
PROJECT = OUT.parents[2]
BASE = PROJECT / 'results/part3_geoquery_all_20261114'
INK, TEAL, ORANGE = '#18364b', '#086c71', '#cb591a'
plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'font.size':8})

def picture(fig, box, im):
    ax = fig.add_axes(box)
    ax.imshow(im)
    ax.axis('off')

def label(fig, x, y, text, size=8, color=INK, **opts):
    return fig.text(x,y,text,fontsize=size,color=color,va='center',**opts)

def arrow(fig, a, b, color=TEAL, style='-|>'):
    fig.add_artist(FancyArrowPatch(a,b,transform=fig.transFigure,arrowstyle=style,
                                  mutation_scale=8,lw=1,color=color))

def save(fig, name):
    fig.savefig(OUT/(name+'.pdf'), facecolor='white')
    fig.savefig(OUT/(name+'.png'), dpi=350, facecolor='white')
    plt.close(fig)

def overview():
    fig=plt.figure(figsize=(7.05,2.91))
    label(fig,.012,.946,'A   Virtual camera placement',9,weight='bold')
    label(fig,.385,.946,'B   Restore a view and update the scene',9,weight='bold')
    room=Image.open(PROJECT/'output/paper-figures/geoquery-v1/camera-schematic.png')
    picture(fig,[.012,.24,.34,.56],room)
    label(fig,.015,.17,'Training cameras',7,INK)
    label(fig,.168,.17,'Interpolated camera',7,ORANGE)
    label(fig,.015,.082,'Illustrative geometry (ImageGen)',6.4,'#596976')
    generation=Image.open(BASE/'Re10k-1_generation.jpg')
    for x,s in zip((.399,.594,.786),('3D render','GeoQuery output','Pixel weight')):
        label(fig,x,.83,s,7.4,TEAL,weight='bold')
    for row,bottom in enumerate((.47,.13)):
        label(fig,.37,bottom+.133,f'R{row+1}',7.5,weight='bold',ha='right')
        for col,(x0,x1) in enumerate(((37,270),(302,534),(567,799))):
            y=36 if row==0 else 295
            picture(fig,[.385+.193*col,bottom,.165,.285],generation.crop((x0,y,x1,y+232)))
    arrow(fig,(.546,.612),(.573,.612))
    arrow(fig,(.546,.269),(.573,.269))
    arrow(fig,(.755,.438),(.432,.438))
    label(fig,.588,.438,'  weighted 3D update  ',6.6,TEAL,ha='center',
          bbox=dict(facecolor='white',edgecolor='none',pad=0.5))
    arrow(fig,(.433,.435),(.433,.404))
    label(fig,.384,.041,'Round 2 starts from the updated Round 1 model.',7,TEAL)
    save(fig,'overview')

def seeding():
    fig=plt.figure(figsize=(7.05,2.06))
    label(fig,.01,.92,'A   Back-project a training pixel',8.4,weight='bold')
    label(fig,.387,.92,'B   Cross-view support',8.4,weight='bold')
    label(fig,.699,.92,'C   Retained centers',8.4,weight='bold')
    # Perspective rays are conceptual, not recovered camera positions.
    ax=fig.add_axes([.013,.31,.345,.46]);ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
    ax.plot([.12,.72],[.16,.78],c=TEAL,lw=1.6)
    ax.plot([.89,.72],[.14,.78],c=ORANGE,lw=1.4,ls='--')
    for x,y,c in ((.12,.16,TEAL),(.89,.14,ORANGE)):
        ax.add_patch(Polygon([[x-.05,y-.055],[x+.05,y-.055],[x+.05,y+.055],[x-.05,y+.055]],color=c))
    ax.add_patch(Ellipse((.72,.78),.095,.075,angle=25,fc=ORANGE))
    ax.text(.03,.02,'View A',fontsize=7,color=TEAL)
    ax.text(.75,.008,'View B',fontsize=7,color=ORANGE)
    ax.text(.10,.66,'Aligned depth',fontsize=7,color=TEAL)
    label(fig,.012,.19,'Use relative inverse depth to place',7)
    label(fig,.012,.096,'the candidate in scene coordinates.',7)
    label(fig,.388,.695,'Reproject into another view.',7.2)
    label(fig,.388,.514,'Depth disagreement < 15%',7.2,TEAL)
    label(fig,.388,.369,'Mean RGB error < 0.20',7.2,TEAL)
    label(fig,.388,.186,'Rank by error and opacity.',7)
    label(fig,.388,.094,'Remove spatial duplicates.',7)
    src=OUT.parent/'evidence/peer/geometry/seeding.csv'
    rows=[r for r in csv.DictReader(src.open()) if r['scene']=='Dl3dv-2' and r['branch']=='seeded']
    counts=[int(rows[0]['candidates']),int(rows[0]['cross_view_supported']),int(rows[0]['added'])]
    ax2=fig.add_axes([.705,.29,.26,.49]);ax2.set(xlim=(0,counts[0]),ylim=(-.45,2.55));ax2.axis('off')
    for j,(v,n,c) in enumerate(zip(counts,['Candidate pixels','Supported + high priority','Added Gaussians'],['#a4b7c4','#509a9a',ORANGE])):
        y=2-j;ax2.barh(y-.11,v,height=.16,color=c);ax2.text(0,y+.12,n,fontsize=6.2)
        ax2.text(counts[0],y+.12,f'{v:,}',fontsize=6.8,ha='right',weight='bold')
    label(fig,.704,.175,'Dl3dv-2, round 1.',7)
    label(fig,.704,.083,'4,096 additions per round (cap).',6.5)
    save(fig,'seeding')

def budget():
    src=PROJECT/'results/part2_re10k_budget_threshold_20261114'
    trace=list(csv.DictReader((src/'native_trace.csv').open()))
    stage={r['stage']:r for r in csv.DictReader((src/'stages.csv').open())}
    fig,axes=plt.subplots(1,2,figsize=(7.05,2.2))
    fig.subplots_adjust(left=.074,right=.975,bottom=.22,top=.82,wspace=.38)
    for arm,title,col in [('B','25 px',TEAL),('C','7.24 px',ORANGE)]:
        t=[r for r in trace if r['arm']==arm]
        axes[0].step([int(r['input_index'])+1 for r in t],[int(r['keyframes']) for r in t],
                     where='post',color=col,label=title,lw=1.6)
        axes[0].plot(142,int(t[-1]['keyframes']),'o',color=col,ms=3)
        first=stage['B30' if arm=='B' else 'C-native'];last=stage[arm+'2000']
        v=np.array([float(first['psnr']),float(last['psnr'])])
        axes[1].plot([0,1],v,'o-',color=col,ms=4,lw=1.6)
        for x,y in enumerate(v):
            axes[1].annotate(f'{y:.2f}',(x,y),xytext=(0,5 if arm=='B' or x==0 else -12),
                             textcoords='offset points',fontsize=7,ha='center',color=col)
    axes[0].set(xlabel='Input frame',ylabel='Registered keyframes',xlim=(1,147),ylim=(-.5,14.8),
                xticks=[1,50,87,142],yticks=[0,4,8,12])
    axes[0].legend(loc='upper left',frameon=False,fontsize=7)
    axes[1].set(xticks=[0,1],xticklabels=['Native budget*','2,000 updates'],xlim=(-.2,1.2),
                ylim=(12,15.2),ylabel='Held-out PSNR (dB)')
    for ax in axes:
        ax.tick_params(labelsize=7);ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y',lw=.4,color='#dae1e2')
    axes[0].set_title('A   Bootstrap timing',loc='left',fontsize=9,weight='bold')
    axes[1].set_title('B   Matched training budget',loc='left',fontsize=9,weight='bold')
    label(fig,.566,.032,'*30 updates at 25 px; 180 at 7.24 px.',6.6)
    save(fig,'budget')

def contributions():
    rows=list(csv.DictReader((OUT.parent/'evidence/peer/geometry/comparisons.csv').open()))
    fig,axes=plt.subplots(1,3,figsize=(7.05,2.25))
    fig.subplots_adjust(left=.15,right=.98,bottom=.16,top=.72,wspace=.19)
    scenes=['Re10k-1','Waymo-405841','Dl3dv-2']
    stages=[('depth2','plain2'),('seeded2','depth2'),('generated2','seeded2')]
    for ax,(metric,title,digits,sign) in zip(axes,[
            ('delta_psnr','PSNR (dB) ↑',3,1),('delta_ssim','SSIM ↑',4,1),
            ('delta_lpips_vgg','LPIPS ↓',4,-1)]):
        vals=np.asarray([[float(next(r[metric] for r in rows if r['scene']==s
                       and (r['stage'],r['reference'])==pair)) for pair in stages] for s in scenes])
        span=max(abs(vals.flatten()))
        from matplotlib.colors import LinearSegmentedColormap
        cmap=LinearSegmentedColormap.from_list('signed', ['#e9b9a0','#faf9f6','#69b4a7'])
        ax.imshow(vals*sign,cmap=cmap,vmin=-span,vmax=span,aspect='auto')
        for y,x in np.ndindex(vals.shape):
            ax.text(x,y,f'{vals[y,x]:+.{digits}f}',ha='center',va='center',fontsize=6.8,color=INK)
        ax.set_xticks(range(3),['Depth','Add pts','Gen.']);ax.tick_params(length=0,labelsize=7)
        ax.set_yticks(range(3),['Indoor','Road','Garden'] if ax==axes[0] else ['','',''])
        for spine in ax.spines.values():spine.set_visible(False)
        ax.set_title(title,loc='left',fontsize=8.6,weight='bold',color=INK)
    label(fig,.012,.942,'Incremental effects on unseen views',10,weight='bold')
    label(fig,.012,.028,'Round 2 differences: Depth − Plain,  Seeded − Depth,  Generated − Seeded.  Teal favors the added component.',6.7)
    save(fig,'contributions')

if __name__ == '__main__':
    overview()
    seeding()
    budget()
    contributions()
