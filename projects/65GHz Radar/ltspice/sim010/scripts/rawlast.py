import numpy as np,re,sys
b=open(sys.argv[1],'rb').read()
i=b.find('Binary:\n'.encode('utf-16-le')); h=b[:i].decode('utf-16-le')
nv=int(re.search(r'No. Variables:\s*(\d+)',h).group(1)); names=re.findall(r'^\t\d+\t(\S+)',h,re.M)
d=b[i+len('Binary:\n'.encode('utf-16-le')):]
rec=8+4*(nv-1); n=len(d)//rec
dt=np.dtype([('t','<f8')]+[(f'v{k}','<f4') for k in range(nv-1)])
a=np.frombuffer(d[:n*rec],dtype=dt); t=np.abs(a['t']); print(n,t[-1])
tw=float(sys.argv[2]) if len(sys.argv)>2 else t[-1]-1e-6
m=t>tw
for k,nm in enumerate(names[1:]):
  v=a[f'v{k}'][m]
  if v.size: print(nm, v.min(), v.max(), "MOVING" if v.max()-v.min()>1e-5*max(1,abs(v.max())) else "")
