"""Show pointwise changes in mean absolute RGB error at two fixed cameras."""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize
import numpy as np
from PIL import Image

out=Path(__file__).resolve().parent
raw=out.parent/'evidence/peer/fixed_views'
fig,axes=plt.subplots(2,3,figsize=(7.05,4.0))
fig.subplots_adjust(left=.06,right=.985,top=.89,bottom=.12,wspace=.055,hspace=.15)
palette=LinearSegmentedColormap.from_list('difference',['#b24e13','#f6f4ef','#007575'])
scale=Normalize(-8,8,clip=True)
for row,(scene,file) in enumerate([('Dl3dv-2','frame_00153.png'),('Waymo-405841','000192.png')]):
    imgs=[np.asarray(Image.open(raw/scene/s/file).convert('RGB'),dtype=float)
          for s in ('reference','depth2','seeded2','generated2')]
    ref=imgs[0]
    err=[np.mean(np.abs(im-ref),axis=2) for im in imgs[1:]]
    axes[row,0].imshow(ref.astype('uint8'))
    for ax,a,b in zip(axes[row,1:],err[:-1],err[1:]):
        ax.imshow(a-b,cmap=palette,norm=scale,interpolation='nearest')
    for ax in axes[row]:ax.axis('off')
    axes[row,0].text(-.02,.5,'Garden' if row==0 else 'Road',transform=axes[row,0].transAxes,
                     ha='right',va='center',rotation=90,fontsize=8)
for ax,title in zip(axes[0],['Held-out photograph','Effect of inserting points','Effect of generated views']):
    ax.set_title(title,fontsize=8.5,fontweight='bold',loc='center',pad=5)
cb=fig.colorbar(ScalarMappable(norm=scale,cmap=palette),cax=fig.add_axes([.30,.071,.56,.023]),
                orientation='horizontal',ticks=[-8,0,8],extend='both')
cb.ax.tick_params(labelsize=7,length=2);cb.outline.set_visible(False)
fig.text(.58,.002,'Decrease in per-pixel RGB error (0–255 scale)',ha='center',fontsize=7)
for ext in ('png','pdf'): fig.savefig(out/f'pixel-changes.{ext}',dpi=350,facecolor='white')
