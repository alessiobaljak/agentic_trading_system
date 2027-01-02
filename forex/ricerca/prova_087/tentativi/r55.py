# niente futuro nella ricetta che impara: taglio flussi, cambi e prezzi a una data
from conti import *
from forex.ricerca.prova_087 import ricette as ri, impara as im, flussi as fl
V=im.previsioni(); W=ri.voluto(1); f0,b0,o0=fl.fondo,b.bce,pr.ore
for t in ("2017-03-10","2018-09-28","2020-03-16"):
    t=pd.Timestamp(t); lim=b.noto_dal([t])[0]; fl.fondo=lambda n,_t=t: f0(n)[:_t]; b.bce=lambda _t=t: b0()[:_t]; pr.ore=lambda c,_l=lim: o0(c)[:_l]; s.giorni_di_borsa.cache_clear()
    v=im.previsioni(); w=ri.voluto(1); print("taglio",t.date(),"previsioni, differenza massima fino al",lim.date(),f"{(v[:lim]-V[:lim]).abs().max().max():.1e}","quote",f"{(w[:lim]-W[:lim]).abs().max().max():.1e}","| dopo",round((v[lim:]-V[lim:]).abs().max().max(),2))
fl.fondo,b.bce,pr.ore=f0,b0,o0
