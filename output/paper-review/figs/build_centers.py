"""Render actual insertion-stage centers and the aligned training-side depth prior."""
from pathlib import Path
from io import BytesIO
import numpy as np
from scipy.spatial import cKDTree
from PIL import Image
import matplotlib.pyplot as plt

figdir=Path(__file__).resolve().parent
project=figdir.parents[2]
data=np.load(project/'tmp/paper-fig-input/flower/centers.npz')
old,new=data['original'],data['new']
assert old.shape==(38269,3) and new.shape==(4096,3)
assert (cKDTree(old).query(new)[0]>1e-7).all()
center=np.median(old,axis=0)
near=np.linalg.norm(old-center,axis=1)
_,_,directions=np.linalg.svd((old-center)[near<np.quantile(near,.95)],full_matrices=False)
old2=(old-center)@directions[:2].T;new2=(new-center)@directions[:2].T
bounds=np.quantile(old2,[.02,.98],axis=0)
fig=plt.figure(figsize=(7.05,2.43))
grid=fig.add_gridspec(1,3,left=.01,right=.99,top=.79,bottom=.20,wspace=.15,width_ratios=(1,1,1.36))
photo=Image.open(BytesIO(data['photo'].tobytes()))
depth=data['invdepth'];valid=np.isfinite(depth)&(depth>0)
for idx,(im,kw,title) in enumerate([(photo,{},'A   Training photograph'),(np.ma.masked_where(~valid,depth),
        {'cmap':'viridis','vmin':np.quantile(depth[valid],.02),'vmax':np.quantile(depth[valid],.98)},'B   Relative inverse depth')]):
    ax=fig.add_subplot(grid[idx]);ax.imshow(im,**kw);ax.axis('off');ax.set_title(title,fontsize=8.4,loc='left',fontweight='bold')
ax=fig.add_subplot(grid[2])
ax.scatter(*old2.T,s=.18,color='#7a919d',alpha=.52,lw=0,rasterized=True)
ax.scatter(*new2.T,s=.55,color='#d96521',alpha=.78,lw=0,rasterized=True)
ax.set(xlim=bounds[:,0],ylim=bounds[:,1],aspect='equal');ax.axis('off')
ax.set_title('C   Centers after insertion',fontsize=8.4,loc='left',fontweight='bold')
fig.text(.012,.09,'Dl3dv-2  /  frame 00002',fontsize=7,color='#2e505c')
fig.text(.318,.09,'Brighter = nearer',fontsize=7,color='#2e505c')
fig.text(.613,.103,'38,269 existing centers',fontsize=7,color='#566e7d')
fig.text(.613,.045,'4,096 new centers',fontsize=7,color='#ad4f15')
for ext in ['pdf','png']:fig.savefig(figdir/f'centers.{ext}',dpi=350,facecolor='white')
