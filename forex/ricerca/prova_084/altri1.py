"""Che cosa si aggiunge al segnale principale: candidati alle 19 di New York sulle sette valute, lordo e netto, da soli e in coda al principale."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_084.valute7 import *

if __name__ == "__main__":
    b7, b5 = Banco(P7), Banco(P5); w = morb(comp("EURUSD")); base = segnale(b7, w); lg = lambda r: r[1].mean() / r[1].std() * np.sqrt(len(GG)); R = np.nan_to_num(np.clip(b7.R / b7.vol, -5, 5)); cand = {}
    tutto = np.ones(len(G)); liq = 1 - w
    for o in (24, 72, 120, 240, 480, 1440): cand[f"tutto il movimento {o}h"] = -segnale(b7, tutto, o); cand[f"liquido {o}h"] = -segnale(b7, liq, o)
    for o in (24, 72, 240): m = b7.mossa(liq, o, False); cand[f"liquido contro dollaro {o}h"] = b7.zeta(m); cand[f"dollaro medio {o}h"] = np.repeat(b7.zeta(m.mean(1, keepdims=True)), 7, 1)
    T = ar.tassi().reindex(GG, method="ffill"); ca = (T[P7].to_numpy() - T[["USD"]].to_numpy()); ca = ca - ca.sum(1, keepdims=True) / 8; cand["interesse"] = ca / .01
    sp = ar.altri_minuti("SPXUSD")["c"]; s5 = np.log(sp).reindex(pd.DatetimeIndex(np.load(TMP / "g.npy").astype("datetime64[ns]")), method="ffill").to_numpy(); ris = np.array([0, 0, 1, 1, -1, -1, .5])
    for nome, a, c in (("borsa 24h", idx(19, -1), idx(19)), ("borsa 9.5-16", idx(9.5, -1), idx(16, -1)), ("borsa 16-19", idx(16, -1), idx(19))):
        o = np.isfinite(a) & np.isfinite(c); x = np.where(o, s5[np.where(o, c, 0).astype(int)] - s5[np.where(o, a, 0).astype(int)], 0); cand[nome + " su rischio"] = b7.zeta(x[:, None]) * ris
    for nome, ini, fine in (("15-16 Londra", 10, 11), ("prima del fixing 8-11", 8, 11), ("dopo il fixing 11-15", 11, 15), ("Asia 20-3", 20, 3), ("Londra 3-8", 3, 8), ("15-17", 15, 17)): h = np.asarray(loc.hour); pe = ((h >= ini) & (h < fine)) if ini < fine else ((h >= ini) | (h < fine)); [cand.update({f"{nome} {o}h": -segnale(b7, pe, o)}) for o in (24, 72)]
    for n, v in (("EURUSD", 0), ("GBPUSD", 1)):
        for c in ("fl", "sud", "sqn"):
            f = off(n)[c].fillna(0).to_numpy()
            for o in (24, 120): cs = np.cumsum(f); k = np.maximum(b7.k, 12 * o); x = np.zeros((len(GG), 7)); x[:, v] = cs[k] - cs[k - 12 * o]; cand[f"offerte {n[:3]} {c} {o}h"] = b7.zeta(x)
    righe = []
    for n, z in cand.items():
        z = np.nan_to_num(z); r = b7.conto(z, 1); r5 = b7.conto(z, 5); a = (z * R).sum(1); q = (base * R)[:, COL].sum(1); righe.append((n, round(misura(r[0])["t"], 1), round(misura(r5[0])["t"], 1), round(lg(r), 1), round(lg(r5), 1), round(float(np.corrcoef(a, q)[0, 1]), 2), [round(float(a[ANNI == y].mean() / a[ANNI == y].std() * 16), 1) for y in range(2016, 2021)]))
    d = pd.DataFrame(righe, columns=["segnale", "netto1", "netto5", "lordo1", "lordo5", "legame", "sharpe lordo per anno"]); print(d.sort_values("lordo1", key=abs, ascending=False).to_string(index=False))
