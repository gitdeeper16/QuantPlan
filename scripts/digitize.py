import numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
import matplotlib; matplotlib.use("Agg")
from matplotlib import cm
A="/mnt/user-data/attachments/6b46bdc3-e52c-5770-8479-3aa65e1d4931/"
def load(n): return np.array(Image.open(A+n+"-image.png").convert("RGB")).astype(int)
def frame_lines(im,bbox,tol=40):
    x0,y0,x1,y1=bbox
    cyanish=(im[:,:,2]>170)&(im[:,:,0]<150)&(im[:,:,1]>170)
    sub=cyanish[y0-tol:y1+tol,x0-tol:x1+tol]
    cols=sub.sum(0);rows=sub.sum(1)
    xs=np.where(cols>0.6*(y1-y0))[0]+x0-tol;ys=np.where(rows>0.6*(x1-x0))[0]+y0-tol
    return xs.min(),xs.max(),ys.min(),ys.max()
def lut(name,vmin,vmax,n=512):
    v=np.linspace(0,1,n);c=(matplotlib.colormaps[name](v)[:,:3]*255);return c,np.linspace(vmin,vmax,n)
def grid_vals(im,fr,nr,nc,name,vmin,vmax,frac=0.4,flip=True):
    xa,xb,ya,yb=fr;c,vals=lut(name,vmin,vmax);out=np.zeros((nr,nc));err=np.zeros((nr,nc))
    cw=(xb-xa)/nc;ch=(yb-ya)/nr
    for i in range(nr):
        for j in range(nc):
            cx=xa+(j+.5)*cw;cy=ya+(i+.5)*ch
            patch=im[int(cy-ch*frac/2):int(cy+ch*frac/2)+1,int(cx-cw*frac/2):int(cx+cw*frac/2)+1].reshape(-1,3)
            med=np.median(patch,axis=0);d=((c-med)**2).sum(1);k=d.argmin();out[i,j]=vals[k];err[i,j]=d[k]**.5
    return (out[::-1] if flip else out),err
res={}
# ---- Fig 3 / 4
for key,fn,cmap,vmax in (("fig3","a05dedc2","RdBu_r",1.0),("fig4","6fce7958","viridis",0.5)):
    im=load(fn);H,W,_=im.shape
    cyanish=(im[:,:,2]>170)&(im[:,:,0]<150)&(im[:,:,1]>170)
    cols=cyanish.sum(0);rows=cyanish.sum(1)
    xs=np.where(cols>0.5*H*0.55)[0];ys=np.where(rows>0.5*W*0.5)[0]
    print(key,"cols",xs[:5],xs[-5:],"rows",ys[:5],ys[-5:])
    res[key]=(im,xs,ys)

order=["A10","A4","A7","A9","A1","A3","A5","A8","A6","A2"]
P,e3=grid_vals(res["fig3"][0],(202,2470,192,2460),10,10,"RdBu_r",0,1,flip=False)
F,e4=grid_vals(res["fig4"][0],(202,2470,192,2460),10,10,"viridis",0,0.5,flip=False)
np.set_printoptions(precision=3,suppress=True,linewidth=200)
print("fig3 max color err",e3.max());print(P)
print("fig4 max err",e4.max());print(F)
sym=np.abs(P+P.T-1);print("max |P+P^T-1| off diag",sym[~np.eye(10,dtype=bool)].max())
print("F vs min(P,1-P):",np.abs(F-np.minimum(P,1-P))[~np.eye(10,dtype=bool)].max(), "Fmax",F.max())
np.save("P.npy",P);np.save("F.npy",F)
