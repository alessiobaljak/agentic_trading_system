"""Famiglia 14: a ogni minuto del giorno (Londra), seguito o ritorno del movimento degli ultimi k minuti nei prossimi h; soglia in ampiezza normale di quell'ora."""
import sys
from forex.ricerca.prova_080.motore import *
M = np.load(DOVE / "min1.npy", mmap_mode="r")
if __name__ == "__main__":
    J = [ix[c] for c in PRINCIPALI + ["EURGBP", "EURJPY", "EURCHF", "GBPJPY", "AUDJPY", "EURAUD", "EURCAD", "GBPAUD", "USDNOK", "USDSEK", "EURNOK", "EURSEK"]]
    L = np.log(np.asarray(M[IN][:, :, J])); A = GA[IN]; righe = []; nyoff = mny[np.nan_to_num(posto("LO", 720)).astype(int)][IN]
    for m in range(3, 1260, 1):
        for k in (3, 10, 30):
            if m < k: continue
            r = L[:, m] - L[:, m - k]; s = np.nanstd(r, 0); z = r / s; w = np.clip(z, -3, 3) * (np.abs(z) > 1)
            for h in (5, 15, 60):
                f = (L[:, min(m + 1 + h, 1439)] - L[:, m + 1]); x = w * f; x[~np.isfinite(x) | (np.abs(f) > .05)] = 0; d = x.sum(1); t = d.sum() / np.sqrt((d ** 2).sum()); n = (w != 0) & np.isfinite(w); bp = (np.sign(w) * f)[n & np.isfinite(f)].mean() * 1e4
                righe.append((m, k, h, t, bp, *[d[A == y].sum() / np.abs(w[A == y][np.isfinite(w[A == y])]).sum() * 1e4 for y in range(2016, 2021)]))
    t = pd.DataFrame(righe, columns="m k h t bp a16 a17 a18 a19 a20".split()); t["ora"] = [f"{x // 60:02d}:{x % 60:02d}" for x in t.m]; t.to_csv(DOVE / "f14.csv", index=False)
    for h in (5, 15, 60):
        q = t[t.h == h]; print("RITORNO", h); print(q.sort_values("t").head(18)[["ora", "k", "t", "bp", "a16", "a17", "a18", "a19", "a20"]].round(2).to_string(index=False)); print("SEGUE", h); print(q.sort_values("t").tail(12)[["ora", "k", "t", "bp", "a16", "a17", "a18", "a19", "a20"]].round(2).to_string(index=False))
