"""Prova 161: opzioni sullo SPY vendute alle 15:55 della seduta prima della scadenza, ricomprate la mattina. Uso: python3 -m stock.ricerca.prova_161.prova 2024-02-01 2024-12-31 sviluppo"""
import itertools, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_160 import motore as M
from stock.ricerca.prova_160.prova import tabella, scegli
from stock.ricerca.vault import FINE_SVILUPPO, aperta, PeriodoChiuso

RIS = Path(__file__).with_name("risultati")
LATI, KK, ALI, USC = ("PS", "CS", "IC"), (0, 0.5, 1.0, 1.5), (5, 10), {"9:35": 575, "10:00": 600, "11:00": 660, "15:50": 950}
VERS = [(a, b, c, d) for a in LATI for b in KK for c in ALI for d in USC]
V0 = ("IC", 1.0, 10, "10:00")


def nome(v): return f"{v[0]}|k{v[1]}|ali{v[2]}|esce{v[3]}"


def un_giorno(arg):
    sim, g, s_ieri, s, fine_ieri, fine, scarto = arg; out = {}
    c = M.CART / sim
    ie = M.Giorno(c / f"B_{g:%Y-%m-%d}.parquet", s_ieri); og = M.Giorno(c / f"A_{g:%Y-%m-%d}.parquet", s)
    m = 955                                     # nelle sedute corte i dati della parte B non ci sono: salta
    if fine_ieri != 960 or ie.vw["P"] is None or ie.vw["C"] is None: return g, out
    i = m - M.M0; mv = ie.mossa(m)
    if not np.isfinite(mv): return g, out
    for st, k, ala in itertools.product(LATI, KK, ALI):
        g_ = M.gambe(st, s_ieri[i], k * mv, ala)
        if not all(ie.vero(t, kk, m) for t, kk, _ in g_): continue
        lati = 2 if st == "IC" else 1
        premio = sum(-sg * ie.serie(t, kk, "vw")[i] for t, kk, sg in g_) - 2 * lati * scarto
        if premio <= 0.02: continue
        n = M.contratti(ala, premio); vw = sum(-sg * og.serie(t, kk, "vw", 0.02) for t, kk, sg in g_)
        for u, mu in USC.items():
            j = min(mu, fine - 10) - M.M0
            chiudi = np.clip(vw[j], 0, ala) + 2 * lati * scarto
            out[(st, k, ala, u)] = n * (100 * (premio - chiudi) - 4 * lati * M.TASSA)
    return g, out


def calcola(sim, inizio, fine, scarto=0.01):
    if pd.Timestamp(fine) > FINE_SVILUPPO and not aperta(161): raise PeriodoChiuso("161 non aperta")
    p, f = M.spy_minuti(sim); G = p.index; c = M.CART / sim
    A = [(sim, g, p.loc[G[n - 1]].to_numpy(), p.loc[g].to_numpy(), int(f[G[n - 1]]), int(f[g]), scarto) for n, g in enumerate(G)
         if n and pd.Timestamp(inizio) <= g <= pd.Timestamp(fine) and (c / f"A_{g:%Y-%m-%d}.parquet").exists() and (c / f"B_{g:%Y-%m-%d}.parquet").exists()]
    with ProcessPoolExecutor(2) as ex: R = dict(ex.map(un_giorno, A, chunksize=8))
    return pd.DataFrame({nome(v): pd.Series({g: R[g].get(v, np.nan) for g in R}) for v in VERS}).sort_index()


if __name__ == "__main__":
    i, f, et = sys.argv[1:4]; sim = sys.argv[4] if len(sys.argv) > 4 else "SPY"; pd.set_option("display.width", 220, "display.max_columns", 20)
    for sc in (0.01, 0.02):
        D = calcola(sim, i, f, sc); T = tabella(D); D.to_csv(RIS / f"serie_{sim}_{et}_{sc}.csv"); T.to_csv(RIS / f"tabella_{sim}_{et}_{sc}.csv")
        print(f"\n== {sim} {et} scarto {sc}: versioni {len(T)}, positive {(T.media>0).sum()}, mediana $/giorno {T.media.median():.2f}, t mediano {T.t.median():.2f}")
        print("V0", T.loc[nome(V0)].round(2).to_dict()); print("V1", scegli(T)); print(T.sort_values("t", ascending=False).head(6).round(2)); print(T.sort_values("buoni", ascending=False).head(4).round(2))
        if sc == 0.01:
            for j, l in enumerate(("lati", "k", "ali", "uscita")): print(l, T.groupby([x.split("|")[j] for x in T.index])[["media", "t", "buoni"]].mean().round(2).to_dict("index"))
            x = D[nome(V0)].dropna(); print("fine settimana V0:", x[x.index.dayofweek == 0].mean().round(2), "altri giorni:", x[x.index.dayofweek != 0].mean().round(2))
