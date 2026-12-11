import numpy as np, json, sys
x0,ytop,res=516140,2160015,0.1
A=np.load("nd01_batan1.npy")
def win(M,cx,cy,h):
    j=int((cx-x0)/res); i=int((ytop-cy)/res); n=int(h/res); return M[i-n:i+n,j-n:j+n]
def shift(fl,h=15,search=6.0):
    B=np.load(f"nd01_{fl}.npy"); pts=[]
    for cx in np.arange(516170,516540,20):
        for cy in np.arange(2159780,2159995,20):
            a=win(A,cx,cy,h)
            if np.isnan(a).mean()>0.1 or np.nanstd(a)<0.05: continue
            # search window in B larger by 'search'
            b=win(B,cx,cy,h+search)
            if b.shape[0]!=2*int((h+search)/res) or np.isnan(b).mean()>0.3: continue
            a0=np.nan_to_num(a-np.nanmean(a)); b0=np.nan_to_num(b-np.nanmean(b))
            # FFT cross-correlation of a (template) inside b
            P=np.zeros_like(b0); P[:a0.shape[0],:a0.shape[1]]=a0
            C=np.real(np.fft.ifft2(np.conj(np.fft.fft2(P))*np.fft.fft2(b0)))
            n=int(search/res)*2; C=C[:n+1,:n+1]; i,j=np.unravel_index(C.argmax(),C.shape)
            sub=b0[i:i+a0.shape[0],j:j+a0.shape[1]]; r=np.corrcoef(a0.ravel(),sub.ravel())[0,1]
            dE=(j-int(search/res))*res; dN=-(i-int(search/res))*res
            # second-best peak away from best (ambiguity check)
            C2=C.copy(); C2[max(0,i-8):i+9,max(0,j-8):j+9]=-np.inf; ratio=C2.max()/C.max()
            pts.append((cx,cy,dE,dN,r,ratio))
    return np.array(pts)
