from r33 import *
import sys
def lev(x): return x
def R(nome,a,i,c,bl,**k):
    w=ri.quote(a,i,c,bl); x=val(nome,w,**k); m=w.abs().sum(axis=1); print(f"      leva voluta media {m.mean():.2f}, giorni oltre 5: {100*(m>5).mean():.0f}%"); return x
if __name__=="__main__":
    for f in (.5,.75,1,1.5):
        R(f"Tb+R+.5C x{f}",.18*f,.33*f,.17*f,.072*f)
    for f in (.5,1): R(f"T+R+.5C x{f}",.33*f,.33*f,.17*f,0)
    for f in (.5,1): R(f"T+R x{f}",.38*f,.38*f,0,0); R(f"Tb+R x{f}",.2*f,.38*f,0,.08*f); R(f"1.3Tb+R+.6C x{f}",.22*f,.30*f,.18*f,.09*f)
