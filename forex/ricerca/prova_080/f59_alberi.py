"""Famiglia 59: un modello ad alberi che impara da solo (movimenti da 5 minuti a 5 giorni, ora, giorno, fine mese, borsa, tasso) a ogni ora del giorno, imparato solo sugli anni prima; poi quote ottime e spese vere. Uso: f59 durata"""
import sys
from sklearn.ensemble import HistGradientBoostingRegressor
from forex.ricerca.prova_080.f34_abitudini_ottime import *
from forex.ricerca.prova_080.f38_fine_mese import borsa_mese
if __name__ == "__main__":
    h = int(sys.argv[1]); J = G10P; ORE_ = [e for e in list(range(60, 1260, 60)) + [962] if not (1245 < e + h < 1450)]; KK = (5, 15, 30, 60, 120, 240, 480, 1440); nj = len(J)
    usd = np.array([1.0 if TUTTE[j].endswith("USD") else -1.0 if TUTTE[j].startswith("USD") else 0.0 for j in J]); mt, fm = borsa_mese(); mt = np.nan_to_num(np.r_[np.nan, mt[:-1]]) / .02
    TAS = ar.tassi().reindex(GG, method="ffill"); car = np.stack([(TAS[TUTTE[j][:3]] - TAS[TUTTE[j][3:]]).to_numpy() for j in J], 1) * 20
    def blocco(e):
        b = lm(e - 1); X = []
        for k in KK: X.append(((b - (lm(e - 1 - k) if e - 1 - k >= -1440 else np.nan * b)) / VG)[:, J])
        X.append((((pd.DataFrame(b).shift(1) - pd.DataFrame(b).shift(5)).to_numpy()) / VG / 2)[:, J]); bas = X[2] @ usd / np.abs(usd).sum(); X.append(bas[:, None] * usd[None]); X.append(mt[:, None] * usd[None]); X.append(car); n = len(GG)
        X += [np.full((n, nj), e / 60.0), np.repeat(GG.dayofweek.to_numpy()[:, None], nj, 1).astype(float), np.repeat(np.minimum(fm, 10)[:, None], nj, 1).astype(float)]
        return np.stack(X, 2).astype("f4"), ((lm(e + h) - lm(e)) / VG)[:, J].astype("f4")
    dati_ = {e: blocco(e) for e in ORE_}; segno = np.ones(15, "f4"); segno[:12] = -1; pred = {e: np.full((len(GG), 48), np.nan) for e in ORE_}; dal = GG.to_numpy() >= np.datetime64("2015-02-16"); pesi = {}
    for a in range(2016, 2021):
        XX, YY = [], []
        for e in ORE_:
            x, y = dati_[e]; q = dal & (GA < a); x, y = x[q].reshape(-1, 15), np.clip(y[q].reshape(-1), -4, 4); ok = np.isfinite(y) & np.isfinite(x).all(1); XX.append(np.clip(x[ok], -12, 25)); YY.append(y[ok])
        x, y = np.concatenate(XX), np.concatenate(YY); rng = np.random.default_rng(a); gira = rng.random(len(y)) < .5; x[gira] *= segno[:]; x[gira, 12:] = np.abs(x[gira, 12:]); y = np.where(gira, -y, y)
        m = HistGradientBoostingRegressor(max_depth=5, learning_rate=.03, max_iter=150, min_samples_leaf=3000, l2_regularization=50., max_bins=64, random_state=0).fit(x, y)
        for e in ORE_:
            q = GA == a; z = dati_[e][0][q].reshape(-1, 15); ok = np.isfinite(z).all(1); v = np.full(len(z), np.nan); zz = np.clip(z[ok], -12, 25); zg = zz * segno; zg[:, 12:] = zz[:, 12:]; v[ok] = (m.predict(zz) - m.predict(zg)) / 2; p_ = pred[e][q]; p_[:, J] = v.reshape(-1, nj); pred[e][q] = p_
        print(a, len(y), "imparato", flush=True)
    righe = []
    for e in ORE_:
        y = dati_[e][1]; z = pred[e][:, J]; ok = IN[:, None] & np.isfinite(y) & np.isfinite(z); ic = np.corrcoef(z[ok], y[ok])[0, 1]; lo, ne, lev = tratto(np.nan_to_num(pred[e] * VG), e, e + h, J, av=10.); righe.append(dict(ora=f"{e // 60}:{e % 60:02d}", ic=round(float(ic), 3), **giudica(lo, ne, lev)))
    t = pd.DataFrame(righe); t.to_csv(DOVE / f"f59_{h}.csv", index=False); print(t.sort_values("sh_netto", ascending=False).to_string(index=False).replace("np.float64", ""))
