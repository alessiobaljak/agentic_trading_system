"""Domanda 2: che istante è «l'apertura del minuto» nei due archivi, contro gli scambi veri.  python3 -m forex.revisioni.repro.p001_etichette CARTELLA_HISTDATA CARTELLA_DUKASCOPY"""
import sys
import forex.revisioni.repro.p001_scambi as Z
from forex.revisioni.repro.p001_base import *
S = list(scadenze()); H, F = hist(), fxcm(); h, k = Z.raccogli("hist", S), Z.raccogli("duka", S); pb = lambda a, b: (a / b - 1) * 1e4
print("FXCM: primo e ultimo istante", F.index[0], F.index[-1])
for o in ("08:00", "09:55", "11:00"):
    i = [utc(g, o) for g in S]; a = H.o.reindex(i).to_numpy(); r = {}
    for n, z in (("primo scambio dopo l'ora", h[f"b{o}_primo"]), ("ultimo prima", h[f"b{o}_0.0"]), ("60 s dopo", h[f"b{o}_60.0"])): d = pb(a, z.to_numpy()); r[n] = (round(float(np.nanmedian(np.abs(d))), 3), round(float(np.nanmean(np.abs(d) < .05)), 2))
    print(o, "apertura HistData contro gli scambi HistData (mediana assoluta pb, quota identica):", r)
    for n, x, c in (("vendita", F.BidOpen, "b"), ("acquisto", F.AskOpen, "a")):
        d = pb(x.reindex(i).to_numpy(), k[f"{c}{o}_0.0"].to_numpy()); e = pb(x.reindex(i).to_numpy(), k[f"{c}{o}_60.0"].to_numpy()); u = pd.Series(d, index=pd.DatetimeIndex(S)).dropna()
        print("   FXCM apertura,", n, "meno Dukascopy all'ora esatta, pb: media %.2f mediana %.2f errore %.2f, assoluta %.2f (60 s dopo: %.2f) |" % (u.mean(), u.median(), u.std() / len(u) ** .5, u.abs().median(), np.nanmedian(np.abs(e))), u.groupby(u.index.year).mean().round(2).to_dict())
