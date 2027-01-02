"""I sette controlli del punto 13. Nessun rendimento delle versioni: prezzi a mano, segni, dimensioni, disponibilita' e segnali a caso."""
import sys
import numpy as np, pandas as pd
from scipy.optimize import minimize
from forex.ricerca import spese, dati
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_088 import segnali as S, conto as K, decidi as D

def pesi(v):
    return pd.read_csv(K.C + f"pesi_{v}.csv", index_col=0, parse_dates=True)

def uno():
    r = np.random.default_rng(88); giorni, f, p, t = S.carica(); disp = D.disponibile(pd.read_parquet(K.C + "ora.parquet"))
    dec = S.decisioni()
    for k in sorted(r.choice(np.arange(1, len(dec)), 3, replace=False)):
        d = dec[k]; tagliati = S.carica(fino=d)
        for v, (valute, solo) in D.VERSIONI.items():
            X = pesi(v); x, _, _ = D.una(d, valute, solo, tagliati, X.iloc[k - 1].to_numpy(), disp)
            print("c1", v, d.date(), "scarto massimo", float(np.abs(x - X.iloc[k].to_numpy()).max()), "| ultimo cambio", tagliati[0].index[-1].date(), "| ultimo mese dei prezzi", tagliati[2].index[-1])
    g = giorni.index; print("c1 tutte le decisioni sono l'ultimo giorno del mese con un cambio:", all(d == g[g.to_period("M") == d.to_period("M")][-1] for d in dec))

def generale(q):
    n = len(q["m"]); H = 3 * q["Q"]; c, m, k, x0 = q["mu_c"], q["m"], q["k"], q["x0"]
    def f(v):
        p, q_, u, w = np.split(v, 4); x = p - q_
        val = -(c @ x - m @ (p + q_) - k @ (u + w) - 0.5 * x @ H @ x); g = -(c - H @ x)
        return val, np.r_[g + m, -g + m, k, k]
    I = np.eye(n); J = np.hstack([I, -I, -I, I])
    ini = np.r_[np.maximum(x0, 0), np.maximum(-x0, 0), np.zeros(2 * n)]
    o = minimize(f, ini, jac=True, method="SLSQP", bounds=[(0, None)] * (4 * n), constraints={"type": "eq", "fun": lambda v: J @ v - x0, "jac": lambda v: J}, options=dict(ftol=1e-13, maxiter=2000))
    x = o.x[:n] - o.x[n:2 * n]
    return x, S.valore(x, c, m, k, x0, q["Q"]), o.success

def due():
    r = np.random.default_rng(88); giorni, f, p, t = S.carica(); disp = D.disponibile(pd.read_parquet(K.C + "ora.parquet")); dec = S.decisioni(); X = pesi("A")
    for k in sorted(r.choice(np.arange(1, len(dec)), 5, replace=False)):
        q = {}; D.una(dec[k], S.BASE, False, (giorni, f, p, t), X.iloc[k - 1].to_numpy(), disp, registra=q)
        mio = S.valore(q["x"], q["mu_c"], q["m"], q["k"], q["x0"], q["Q"]); xg, vg, ok = generale(q)
        print("c2", dec[k].date(), "valore mio", f"{mio:.9f}", "generale", f"{vg:.9f}", "generale meno mio", f"{vg - mio:.2e}", "giri", q["giri"], ok)

def tre():
    for v in "ABC":
        l = pesi(v).abs().sum(axis=1); l = l[l.index >= "2015-12-01"]
        print("c3", v, "valore medio", round(l.mean(), 2), "minimo per anno", round(l.groupby(l.index.year).mean().min(), 2), "massimo", round(l.max(), 2), "rapporto con 2,6:", round(l.mean() / 2.6, 2))

def quattro():
    d = pd.DatetimeIndex(["2016-03-08"]); r = spese.tassi().loc[d[0]]
    for c in ("USDMXN", "AUDUSD"):
        a, b = spese.notte(c, d, 1)[0] * 360, spese.notte(c, d, -1)[0] * 360
        print("c4", c, f"tasso prima {r[c[:3]]:.4f} seconda {r[c[3:]]:.4f} | comprata {a:+.5f} venduta {b:+.5f} l'anno")

def cinque(n=200):
    giorni, f, p, t = S.carica(); z, mom, y = S.mensile(giorni, f, p); disp = D.disponibile(pd.read_parquet(K.C + "ora.parquet")); dec = S.decisioni()
    M = K.Mercato(); coppie = S.coppie_di(S.BASE); ris = {d: S.rischio(d, S.BASE, giorni) for d in dec}; r = np.random.default_rng(88); senza, con = [], []
    for i in range(n):
        prec = np.zeros(len(coppie)); W = []
        for d in dec:
            mu = pd.Series(r.normal(0, 0.02, len(S.BASE)), S.BASE)
            prec, _, _ = D.passo(d, S.BASE, False, giorni, t, z, mom, y, prec, disp, mu_dato=mu, rischi=ris); W.append(prec)
        W = np.array(W)
        senza.append(M.conto(coppie, dec, W, 0, 0, 0)["serie"].mean() * 260); con.append(M.conto(coppie, dec, W)["serie"].mean() * 260)
    for nome, v in (("prima delle spese", senza), ("dopo le spese", con)):
        v = np.array(v); print(f"c5 {nome}: media l'anno {v.mean():+.5f} errore della media {v.std(ddof=1) / np.sqrt(n):.5f} dispersione {v.std(ddof=1):.4f} quota sopra zero {(v > 0).mean():.2f}")

def sei():
    M = K.Mercato(); coppie = S.coppie_di(S.BASE); dec = S.decisioni()[:3]; W = pesi("A").iloc[:3].to_numpy()
    x = M.conto(coppie, dec, W, ordini=True); L = x["ordini"]
    for verso in ("compra", "vende"):
        d, c, lato, quota, costo, te, j = next(o for o in L if o[2] == verso)
        ts = pd.Timestamp(te); m = dati.minuti(c, [2016]); o = m.loc[ts, "o"]; f = bool(K.forti([te])[0]); diff = spese.differenza(c, [ts], forti=[f])[0]; sc = spese.scarto(c) * (3 if f else 1)
        mano = -quota * ((diff if verso == "compra" else 0) + sc)
        print("c6", c, verso, "| Francoforte", ts.tz_localize("UTC").tz_convert("Europe/Berlin").strftime("%Y-%m-%d %H:%M"), f"| prezzo {o} conto {x['FILL'][d, j]} | differenza {diff:.6f} scarto {sc} quota {quota:.4f} | spesa a mano {mano:.4e} conto {costo:.4e}")
    d = next(i for i in range(len(K.CAL)) if K.CAL[i].dayofweek == 2 and np.abs(x["U"][i]).sum() > 0); g = K.CAL[d]
    j = int(np.argmax(np.abs(x["U"][d]))); c = coppie[j]; cvv = M.conv[c][d]; val = x["U"][d, j] * M.chiusa[c].iloc[d] * cvv / x["E"][d]; r = spese.tassi().loc[g]
    lato = np.sign(val); mg = max(spese.MARGINE.get(c[:3], .0075), spese.MARGINE.get(c[3:], .0075))
    mano = abs(val) * (lato * (r[c[:3]] - r[c[3:]]) - mg) / 360 * 3
    cto = sum(x["parti"][k][d, j] for k in ("incassati", "pagati", "margine"))
    print("c6 notte tripla", c, g.date(), g.day_name(), f"quota {val:+.4f} tassi {r[c[:3]]:.4f} {r[c[3:]]:.4f} margine {mg} | a mano {mano:.6e} conto {cto:.6e}")

def sette():
    ora = pd.read_parquet(K.C + "ora.parquet"); dec = S.decisioni(); inizio = K.locale(K.CAL, "16:35", "Europe/Berlin")
    for v in "ABC":
        X = pesi(v); out = []; prima = np.zeros(X.shape[1])
        for k, d in enumerate(dec):
            i = K.CAL.searchsorted(d, side="right"); x = X.iloc[k].to_numpy()
            for j in np.flatnonzero((np.abs(x - prima) > 0) & ((np.abs(x - prima) >= 0.02))):
                col = ora[X.columns[j]].to_numpy()[i:i + 4]; q = np.flatnonzero(col > 0)
                tipo = "mai" if not len(q) else "giorno dopo" if q[0] > 0 else "entro le 17:35" if col[0] > inizio[i] else "puntuale"
                out.append((K.CAL[i].year, tipo))
            prima = x
        o = pd.DataFrame(out, columns=["anno", "tipo"]); t = pd.crosstab(o.anno, o.tipo)
        print("c7", v, "ordini", len(o), o.tipo.value_counts().to_dict(), "| per anno slittati:", {a: int(r.drop("puntuale").sum()) for a, r in t.iterrows()})

if __name__ == "__main__":
    for nome in sys.argv[1:]: globals()[nome]()
