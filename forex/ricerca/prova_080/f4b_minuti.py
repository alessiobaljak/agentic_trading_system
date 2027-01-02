"""Famiglia 4b: il ritorno dopo il cambio di Londra minuto per minuto, e diviso fra chi compra e chi vende (per scoprire un difetto del prezzo di vendita)."""
from forex.ricerca.prova_080.motore import *
import os
f = DOVE / "min_lon.npz"; MIN = list(range(900, 1081))
if not f.exists():
    out = np.full((len(GG), len(MIN), 48), np.nan, "f4"); ist = np.stack([(GG + pd.Timedelta(minutes=m)).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None).to_numpy("datetime64[ns]") for m in MIN], 1)
    for j, c in enumerate(TUTTE):
        d = ar.minuti(c, ar.STORIA)["o"]; d.index = d.index.as_unit("ns"); out[:, :, j] = d.reindex(ist.ravel()).ffill(limit=3).to_numpy().reshape(ist.shape)
    np.savez(f, X=out)
X = np.load(f)["X"]; L = np.log(X); k = lambda m: m - 900
zz = zeta(L[:, k(960)] - L[:, k(930)]); q = IN
for nome, J in (("g7", [ix[c] for c in PRINCIPALI]), ("v28", i28)):
    s = -np.sign(zz[q][:, J]) * (np.abs(zz[q][:, J]) >= 1)
    for lato in (1, -1):
        m_ = s == lato; print(nome, "compra" if lato > 0 else "vende", m_.sum(), {m: round(float(np.nanmean((lato * (L[q, k(m)] - L[q, k(960)])[:, J])[m_]) * 1e4), 2) for m in (955, 957, 958, 959, 961, 962, 963, 964, 965, 967, 970, 975, 980, 990, 1005, 1020, 1050, 1080)})
# segnale misurato fino a minuto x, entrata a minuto x+1, uscita alle 9 del giorno dopo
for x in (950, 955, 957, 958, 959, 960, 961, 962, 963, 965):
    zz = zeta(L[:, k(x)] - L[:, k(930)]); ff, cl, cv = esito("LO", 960, 540, 1); U = np.log(1 + ff) + np.log(prendi(P, posto("LO", 960))) ; y = U - L[:, k(x + 1)]; r = []
    for nome, J in (("g7", [ix[c] for c in PRINCIPALI]), ("v28", i28)):
        M = np.zeros(48); M[J] = 1
        for so in (1, 2): w = -np.sign(zz) * (np.abs(zz) >= so) * M / len(J); v = voto(*conto(w, y, cl, cv)); r.append((nome, so, v["lordo_bp"], v["netto_bp"], v["sh_netto"]))
    print(x, r)
