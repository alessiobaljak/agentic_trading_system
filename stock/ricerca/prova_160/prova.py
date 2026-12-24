"""Prova 160: opzioni sullo SPY vendute e chiuse nel giorno della scadenza. Uso: python3 -m stock.ricerca.prova_160.prova 2024-02-01 2024-12-31 sviluppo"""
import itertools, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_160 import motore as M
from stock.ricerca.vault import FINE_SVILUPPO, aperta, PeriodoChiuso

RIS = Path(__file__).with_name("risultati")
ORE = {"9:45": 585, "10:30": 630, "12:00": 720, "14:00": 840}
STR, KK, STOP, PRESA = ("PS", "CS", "IC"), (0.7, 1.0, 1.3), (None, 2.0, 3.0), (None, 0.5)
VERS = [(a, b, c, d, e) for a in STR for b in ORE for c in KK for d in STOP for e in PRESA]
V0 = ("IC", "10:30", 1.0, 2.0, 0.5)


def nome(v): return f"{v[0]}|{v[1]}|k{v[2]}|stop{v[3]}|presa{v[4]}"


def un_giorno(arg):
    sim, g, s, fine, scarto = arg
    d = M.Giorno(M.CART / sim / f"A_{g:%Y-%m-%d}.parquet", s); esce = fine - 10; out = {}
    for st, ora, k in itertools.product(STR, ORE, KK):
        m = ORE[ora]; i = m - M.M0
        if m > fine - 60: continue
        mv = d.mossa(m)
        if not np.isfinite(mv): continue
        g_ = M.gambe(st, s[i], k * mv, 5)
        if not all(d.vero(t, kk, m) for t, kk, _ in g_): continue
        vw = sum(-sg * d.serie(t, kk, "vw") for t, kk, sg in g_); c = sum(-sg * d.serie(t, kk, "c") for t, kk, sg in g_)   # costo di ricomprare la struttura
        lati = 2 if st == "IC" else 1; premio = vw[i] - 2 * lati * scarto
        if premio <= 0.02: continue
        n = M.contratti(5, premio); u = esce - M.M0; finestra = c[i + 1:u]
        for stop, presa in itertools.product(STOP, PRESA):
            j = u
            hit = np.zeros(len(finestra), bool)
            if stop: hit |= finestra >= stop * vw[i]
            if presa: hit |= finestra <= presa * vw[i]
            if hit.any(): j = min(i + 1 + int(np.argmax(hit)) + 1, u)
            chiudi = np.clip(vw[j], 0, 5 * 1.0 if lati == 1 else 5.0) + 2 * lati * scarto
            out[(st, ora, k, stop, presa)] = n * (100 * (premio - chiudi) - 4 * lati * M.TASSA)
    return g, out


def calcola(sim, inizio, fine, scarto=0.01):
    if pd.Timestamp(fine) > FINE_SVILUPPO and not aperta(160): raise PeriodoChiuso("160 non aperta")
    p, f = M.spy_minuti(sim); p = p.loc[inizio:fine]
    A = [(sim, g, p.loc[g].to_numpy(), int(f[g]), scarto) for g in p.index if (M.CART / sim / f"A_{g:%Y-%m-%d}.parquet").exists()]
    with ProcessPoolExecutor(2) as ex: R = dict(ex.map(un_giorno, A, chunksize=8))
    return pd.DataFrame({nome(v): pd.Series({g: R[g].get(v, np.nan) for g in R}) for v in VERS}).sort_index()


def tabella(D):
    """Guadagni in dollari al giorno su 10.000 $; NaN = nessuna operazione."""
    r = []
    for c in D:
        x = D[c].dropna(); 
        if len(x) < 20: continue
        t = x.mean() / x.std() * np.sqrt(len(x)); mesi = x.groupby(x.index.to_period("M")).sum()
        r.append(dict(versione=c, n=len(x), media=x.mean(), t=t, buoni=100 * (x > 0).mean(), peggiore=x.min(), somma=x.sum(), mesi_buoni=100 * (mesi > 0).mean(), discesa=(x.cumsum() - x.cumsum().cummax().clip(lower=0)).min()))
    return pd.DataFrame(r).set_index("versione")


def scegli(T):
    ok = T[(T.media > 0) & (T.t >= 1)]
    return None if ok.empty else ok.sort_values(["buoni", "t"], ascending=False).index[0]


if __name__ == "__main__":
    i, f, et = sys.argv[1:4]; sim = sys.argv[4] if len(sys.argv) > 4 else "SPY"; pd.set_option("display.width", 200)
    for sc in (0.01, 0.02):
        D = calcola(sim, i, f, sc); T = tabella(D); D.to_csv(RIS / f"serie_{sim}_{et}_{sc}.csv"); T.to_csv(RIS / f"tabella_{sim}_{et}_{sc}.csv")
        print(f"\n== {sim} {et} scarto {sc}: versioni {len(T)}, positive {(T.media>0).sum()}, mediana $/giorno {T.media.median():.2f}, t mediano {T.t.median():.2f}")
        print("V0", T.loc[nome(V0)].round(2).to_dict()); print("V1", scegli(T)); print(T.sort_values("t", ascending=False).head(6).round(2)); print(T.sort_values("buoni", ascending=False).head(4).round(2))
        if sc == 0.01:
            for j, l in enumerate(("struttura", "ora", "k", "stop", "presa")): print(l, T.groupby([x.split("|")[j] for x in T.index])[["media", "t", "buoni"]].mean().round(2).to_dict("index"))
