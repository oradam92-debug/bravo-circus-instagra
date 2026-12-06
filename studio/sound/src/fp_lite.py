import numpy as np, librosa
SR=48000
def feat(x):
    y=librosa.resample(x.mean(1).astype(np.float32),orig_sr=SR,target_sr=16000)
    S=librosa.feature.melspectrogram(y=y,sr=16000,n_fft=1024,hop_length=320,n_mels=40,fmin=60,fmax=7000)
    F=np.log(S+1e-6); return (F-F.mean(0))/(F.std(0)+1e-6)
RF={}
def match(x,refs):
    out=[]
    F=feat(x); w=50
    for name,r in refs.items():
        if name not in RF: RF[name]=feat(r)
    res=[]
    for s in range(0,max(1,F.shape[1]-w+1),25):
        q=F[:,s:s+w]; best=(0,None,None)
        for name,Rf in RF.items():
            from numpy.lib.stride_tricks import sliding_window_view
            V=sliding_window_view(Rf,w,axis=1)  # 40 x K x w
            sc=np.einsum('ij,ikj->k',q,V)/q.size; k=int(sc.argmax())
            if sc[k]>best[0]: best=(float(sc[k]),name,k)
        res.append((s/50,best[0],best[1],best[2]/50-s/50))
    return res
