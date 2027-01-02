"""Alberi piccoli sopra i pezzi del segnale (movimenti senza padrone di tre giorni, resto del giorno, volatilità, giorno, dollaro): imparano su quattro anni, si guardano sul quinto. Meglio della somma semplice?"""
import numpy as np, pandas as pd
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor
from forex.ricerca.prova_084.cammina1 import *
from forex.ricerca.prova_084.casa1 import dentro_casa, mossa2

if __name__ == "__main__":
    b7 = Banco(P7); w = np.nan_to_num(tre_voti()); h = np.asarray(loc.hour + loc.minute / 60); H = dentro_casa(h); fa = ((h >= 15) & (h < 20))[:, None]; z2 = (segnale(b7, w, 48) + segnale(b7, w, 72)) / 2; z2[:, [2, 3]] = 0; z3 = -sum(b7.zeta(mossa2(b7, ~H * fa, o), 3) for o in (48, 72)) / 2; base = (z2 + z3) / 2
    Y = np.nan_to_num(np.clip(b7.R / b7.vol, -4, 4)); Y = Y - Y.sum(1, keepdims=True) / 8; X = pezzi(b7, [w, 1 - w]); vr = b7.vol / pd.DataFrame(b7.vol).rolling(250, min_periods=20).mean().to_numpy(); disp = np.repeat(np.abs(base).mean(1, keepdims=True), 7, 1); F = np.nan_to_num(np.concatenate([base[:, :, None], z2[:, :, None], z3[:, :, None], X, vr[:, :, None], disp[:, :, None]], 2)); s = np.sign(base); s[s == 0] = 1; segni = list(range(0, 9)); F[:, :, segni] *= s[:, :, None]; T = Y * s      # tutto girato nel verso del segnale
    scrivi("somma semplice (ricetta 1)", b7.conto(base, 1))
    for nome, mod in (("alberi in fila", lambda: HistGradientBoostingRegressor(max_iter=80, learning_rate=.03, max_leaf_nodes=6, min_samples_leaf=300, random_state=84)), ("alberi a caso", lambda: ExtraTreesRegressor(300, min_samples_leaf=150, max_features=.5, n_jobs=2, random_state=84))):
        p = np.zeros_like(Y)
        for a in range(2016, 2021): tr = ANNI != a; m = mod().fit(F[tr].reshape(-1, F.shape[2]), T[tr].ravel()); p[~tr] = m.predict(F[~tr].reshape(-1, F.shape[2])).reshape(-1, 7)
        q = p * s; q = q / np.sqrt((q ** 2).mean()) * .7; scrivi(f"{nome}, da soli", b7.conto(np.clip(q, -3, 3), 1)); scrivi(f"{nome}, danno solo il peso (0-2)", b7.conto(base * np.clip(p / p.mean(), 0, 2), 1)); scrivi(f"{nome}, a metà con la somma", b7.conto((base + np.clip(q, -3, 3)) / 2 * 1.2, 1))
