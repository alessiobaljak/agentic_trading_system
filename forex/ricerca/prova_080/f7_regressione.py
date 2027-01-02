"""Famiglia 7: previsione del tratto dall'ora e (Londra) all'ora u con i movimenti passati della valuta e del dollaro, l'abitudine di quel tratto e il tasso; ogni anno imparata solo sugli anni prima."""
import sys
from forex.ricerca.prova_080.f6_valute_fix import *
TAS = ar.tassi().reindex(GG, method="ffill"); CAR = np.stack([(TAS[v] - TAS["USD"]).to_numpy() for v in VAL], 1)
LS = {}
def lv(m, dg=0):
    """Logaritmo del prezzo noto all'ora m di Londra, valute contro dollaro."""
    if (m, dg) not in LS: LS[(m, dg)] = np.log(valute_p(prendi(S, posto("LO", m, dg))))
    return LS[(m, dg)]
def valute_p(M): return np.stack([M[..., j] ** s for j, s in KV], -1)
GIORN = np.diff(lv(960), axis=0, prepend=np.nan); VOL = pd.DataFrame(GIORN).rolling(60, min_periods=40).std().shift(1).to_numpy()
VOL = np.where(VOL > 0, VOL, np.nan)


def fattori(e, u, dgu, solo=None):
    """e, u: ore di Londra in minuti. Torna dizionario nome -> matrice giorni x valute, tutto noto all'ora e."""
    t = lambda m: lv(m % 1440, m // 1440); F = {}; tagli = [e, e - 30, e - 120, e - 360, e - 1440]
    for a, b, n in zip(tagli[1:], tagli[:-1], ("30m", "2h", "6h", "24h")):
        r = (t(b) - t(a)) / VOL; m = np.nanmean(r, 1, keepdims=True); F["r" + n] = r - m; F["d" + n] = np.repeat(m, 9, 1)
    p = lv(e % 1440, e // 1440); r5 = (pd.DataFrame(p).shift(1) - pd.DataFrame(p).shift(6)).to_numpy() / VOL / 2.2; m = np.nanmean(r5, 1, keepdims=True); F["r5g"] = r5 - m; F["d5g"] = np.repeat(m, 9, 1)
    y = (lv(u, dgu) - lv(e)) / VOL; ab = pd.DataFrame(y).shift(1 + dgu)
    F["ab1"] = ab.rolling(500, min_periods=200).mean().to_numpy() * 10; F["ab2"] = ab.rolling(20, min_periods=15).mean().to_numpy() * 2
    F["tasso"] = CAR * 20
    return F, y


def impara(F, y, anni, lam=300., nomi=None, storia=99, pesi=None):
    nomi = nomi or list(F); X = np.stack([np.clip(F[n], -4, 4) for n in nomi], 2); pred = np.full(y.shape, np.nan); coef = {}
    for a in anni:
        tr = (GA < a) & (GA >= a - storia); q = np.isfinite(X[tr]).all(2) & np.isfinite(y[tr]); A_, b_ = X[tr][q], np.clip(y[tr][q], -4, 4)
        s = A_.std(0) + 1e-9; A_ = A_ / s; w = np.linalg.solve(A_.T @ A_ + lam * np.eye(A_.shape[1]), A_.T @ b_); te = GA == a; pred[te] = X[te] / s @ w; coef[a] = w
    return pred, coef


def scambia(pred, e, u, dgu, soglia=1.0, forma="segno", tetto=2.0):
    ff, cl, cv = esito("LO", e, u, dgu); pb = pred * VOL; c = np.stack([np.where(pred[:, i] * s > 0, cl[:, j], cv[:, j]) for i, (j, s) in enumerate(KV)], 1)
    forza = np.abs(pb) / c; W = np.sign(pred) * (forza > soglia) * (1 if forma == "segno" else np.clip(forza - soglia, 0, tetto)) / 9
    return conto(a_coppie(np.nan_to_num(W)), ff, cl, cv)


if __name__ == "__main__":
    righe = []
    for e in range(60, 1290, 60):
        for d in (120, 240, 420, 600, 960, 1020):
            u = e + d; dg, um = u // 1440, u % 1440
            if 1265 <= e < 1410 or 1265 <= um < 1410: continue
            F, y = fattori(e, um, dg); pred, co = impara(F, y, range(2016, 2021))
            x = pred[IN]; yy = y[IN]; q = np.isfinite(x) & np.isfinite(yy); ic = np.corrcoef(x[q], yy[q])[0, 1]
            for so in (0.5, 1.0, 1.5):
                v = voto(*scambia(pred, e, um, dg, so)); righe.append(dict(e=e / 60, u=um / 60, d=d / 60, ic=round(ic, 4), t_ic=round(ic * q.sum() ** .5 / 2, 1), so=so, **v))
    t = pd.DataFrame(righe); t.to_csv(DOVE / "f7.csv", index=False); print(t.sort_values("sh_netto", ascending=False).head(30).to_string(index=False)); print(t[t.so == 1].sort_values("ic", ascending=False).head(15).to_string(index=False))
    F, y = fattori(960, 540, 1); pred, co = impara(F, y, range(2016, 2021)); print(pd.DataFrame(co, index=list(F)).round(3).to_string())
