from pathlib import Path
import numpy as np,io,sys
root=Path('/hpc/home/aiaa3201_001')
case=root/'aiaa3201_phase3_geometry_20261117/runs/final_v1/Dl3dv-2'
def xyz(p):
 f=p.open('rb');header=[]
 while True:
  line=f.readline().decode().strip()
  if line=='end_header': break
  header.append(line)
 props=[line.split() for line in header if line.startswith('property ')]
 types={'float':'<f4','double':'<f8','int':'<i4','int64':'<i8','long':'<i8','uint':'<u4','uchar':'u1','short':'<i2','ushort':'<u2','longlong':'<i8','int32':'<i4','uint32':'<u4','float32':'<f4','uint8':'u1','int8':'i1'}
 n=int(next(l for l in header if l.startswith('element vertex')).split()[-1])
 data=np.fromfile(f,dtype=np.dtype([(a[2],types[a[1]]) for a in props]),count=n)
 return np.column_stack([data[k] for k in 'xyz'])
a=xyz(root/'xingjian/project4/runs/part3_Dl3dv-2_base_20261114/sparse/continued/hierarchy.ply')
b=xyz(case/'seeded_seed1/hierarchy.ply')
from scipy.spatial import cKDTree
dist,_=cKDTree(a).query(b); fresh=b[dist>1e-7]
assert a.shape==(38269,3) and fresh.shape==(4096,3),(a.shape,fresh.shape)
name='frame_00002.png';depth=np.load(case/'priors/priors.npz')[name]
img=(root/'xingjian/project4/runs/part2_Dl3dv-2_split_v1/sparse/images'/name).read_bytes()
buf=io.BytesIO();np.savez_compressed(buf,original=a,new=fresh,invdepth=depth,photo=np.frombuffer(img,dtype=np.uint8))
sys.stdout.buffer.write(buf.getvalue())
