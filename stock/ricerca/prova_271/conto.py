"""Prova 271: il conto da 10.000 $. Un solo simulatore per le versioni e per i 1.000 giri rimescolati (una riga per conto)."""
import glob
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca.prova_271.universo import barre, calendario, DATI, OUT, FINE

CAPITALE = 10_000.0
COMM, SEC, FINRA, FINRA_MAX = 0.0043, 20.60e-6, 0.000166, 8.30
DEBITO, PRESTITO = 0.0675, 0.03


def aste():
    P = []
    for c in ("aste500", "aste1500", "p025bis/aste", "p271/aste"):
        for f in sorted(glob.glob(str(DATI / c / "*.parquet"))):
            d = pd.read_parquet(f)
            if "simbolo" in d: d = d.rename(columns={"simbolo": "sim"})
            if not len(d) or "ap" not in d: continue
            d = d[["sim", "g", "ap"]].dropna(); d["g"] = pd.to_datetime(d.g); P.append(d[(d.g <= FINE) & (d.ap > 0)])
    return pd.concat(P).drop_duplicates(["sim", "g"], keep="last")


class Mercato:
    """Tavole giorni x titoli; l'ultima colonna è SPY (Yahoo, rendimento totale)."""
    def __init__(self, simboli):
        cal = calendario(); self.cal = cal; S = sorted(simboli); self.S = S + ["SPY"]; self.ix = {s: i for i, s in enumerate(self.S)}
        d = barre(); d = d[d.sim.isin(S) & d.g.isin(cal)]
        T = {k: d.pivot(index="g", columns="sim", values=k).reindex(index=cal, columns=S).to_numpy("float64") for k in ("c", "ca", "o")}
        a = aste(); a = a[a.sim.isin(S) & a.g.isin(cal)].pivot(index="g", columns="sim", values="ap").reindex(index=cal, columns=S).to_numpy("float64")
        y = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date").reindex(cal)
        sp = {"c": y.Close, "ca": y["Adj Close"], "o": y.Open}
        T = {k: np.column_stack([v, sp[k].to_numpy("float64")]) for k, v in T.items()}; a = np.column_stack([a, y.Open.to_numpy("float64")])
        c, ca, o = T["c"], T["ca"], T["o"]; self.barra = np.isfinite(c) & np.isfinite(ca)
        # prezzo di esecuzione grezzo: asta; se manca l'apertura della barra; se manca anche quella la chiusura
        self.senza_asta = self.barra & ~np.isfinite(a); self.senza_apertura = self.senza_asta & ~(o > 0); self.lontane = self.barra & (np.abs(a / o - 1) > 0.05)
        ap = np.where(np.isfinite(a), a, np.where(o > 0, o, c))
        k = ca / c
        ffill = lambda x: pd.DataFrame(x).ffill().to_numpy()
        self.chiusa = ffill(np.where(self.barra, ca, np.nan)); self.grezza = ffill(np.where(self.barra, c, np.nan))
        prima_c = np.vstack([np.full(len(self.S), np.nan), self.chiusa[:-1]]); prima_g = np.vstack([np.full(len(self.S), np.nan), self.grezza[:-1]])
        self.es = np.where(self.barra, ap * k, prima_c); self.es_g = np.where(self.barra, ap, prima_g)
        self.ultima = np.where(self.barra.any(0), len(cal) - 1 - np.argmax(self.barra[::-1], axis=0), -1)


def _oneri(tratto, grezzo):
    """tratto: dollari comprati (+) o venduti (-) per conto e titolo. Rende il costo per conto."""
    q = np.abs(tratto) / grezzo
    vend = tratto < -1e-9
    return (COMM * q + vend * (np.abs(tratto) * SEC + np.minimum(FINRA * q, FINRA_MAX))).sum(1)


def simula(mk, mesi, w_spy, w_lun, w_cor, prestito=PRESTITO, compensa=False):
    """mesi: lista di (indice del giorno d'ingresso, lunghi D x n, corti D x m) con indici di colonna. Rende serie D x giorni e conteggi."""
    D = mesi[0][1].shape[0]; N = len(mk.S); SPY = N - 1; T = len(mk.cal); inizio = mesi[0][0]
    q = np.zeros((D, N)); cassa = np.full(D, CAPITALE); E_prec = np.full(D, CAPITALE); R = np.zeros((D, T - inizio))
    ingressi = {m[0]: m for m in mesi}; chiuse = np.zeros(D, bool)
    st = {"posti_corti": 0, "corti_vuoti": 0, "peso_mancato": [], "non_aperti": 0, "forzate": 0, "uscite_a_meta_mese": 0, "costi": np.zeros(D), "debito": np.zeros(D), "prestito": np.zeros(D), "scambiato": np.zeros(D)}
    righe = np.arange(D)[:, None]
    for t in range(inizio, T):
        if t > inizio:
            giorni = (mk.cal[t] - mk.cal[t - 1]).days
            v = q * np.nan_to_num(mk.chiusa[t - 1]); lun = np.maximum(v, 0).sum(1); cor = np.maximum(-v, 0).sum(1)
            E = cassa + v.sum(1); base = np.maximum(lun - E - (cor if compensa else 0), 0)
            i_d = base * DEBITO / 360 * giorni; i_p = cor * prestito / 360 * giorni
            cassa -= i_d + i_p; st["debito"] += i_d / np.maximum(E, 1); st["prestito"] += i_p / np.maximum(E, 1)
        if t in ingressi:
            _, L, C = ingressi[t]
            es = np.nan_to_num(mk.es[t]); g = np.where(np.isfinite(mk.es_g[t]) & (mk.es_g[t] > 0), mk.es_g[t], 1.0)
            v = q * es; E = np.maximum(cassa + v.sum(1), 0)
            obiettivo = np.zeros((D, N)); ok = mk.barra[t]
            obiettivo[:, SPY] = w_spy * E
            nl, nc = L.shape[1], C.shape[1]
            obiettivo[righe, L] = (w_lun / nl * E)[:, None] * ok[L]
            st["non_aperti"] += int((~ok[L]).sum()) + (int((~ok[C]).sum()) if w_cor else 0)
            if w_cor:
                per = (w_cor / nc * E)[:, None]; n = np.floor(per / g[C]) * ok[C]
                obiettivo[righe, C] = -n * g[C]
                st["posti_corti"] += C.size; st["corti_vuoti"] += int((n == 0).sum())
                st.setdefault("vuoti_mese", {})[str(mk.cal[t])[:7]] = int((n[0] == 0).sum())
                st["peso_mancato"].append(float((w_cor - (n * g[C]).sum(1) / np.maximum(E, 1)).mean()))
            tratto = obiettivo - v; tratto[np.abs(tratto) < 1e-7] = 0
            costo = _oneri(tratto, g); cassa -= tratto.sum(1) + costo
            st["costi"] += costo / np.maximum(E, 1); st["scambiato"] += np.abs(tratto).sum(1) / np.maximum(E, 1)
            q = np.divide(obiettivo, es, out=np.zeros((D, N)), where=es > 0)
        P = np.nan_to_num(mk.chiusa[t]); G = np.where(np.isfinite(mk.grezza[t]) & (mk.grezza[t] > 0), mk.grezza[t], 1.0)
        # società sparite: fuori all'ultima chiusura
        morte = np.flatnonzero((mk.ultima == t) & (t < T - 1))
        if len(morte):
            tr = -q[:, morte] * P[morte]
            if np.any(tr):
                costo = _oneri(tr, G[morte]); cassa -= tr.sum(1) + costo; st["costi"] += costo / np.maximum(E_prec, 1); st["uscite_a_meta_mese"] += int((tr != 0).sum()); q[:, morte] = 0
        v = q * P; E = cassa + v.sum(1)
        # margine
        val_c = np.maximum(-v, 0); az = val_c / G
        req_c = np.where(q < 0, np.where(G < 5, np.maximum(2.5 * az, val_c), np.maximum(5 * az, 0.30 * val_c)), 0).sum(1)
        lun = np.maximum(v, 0); req = req_c + 0.25 * lun[:, :SPY].sum(1) + 0.30 * lun[:, SPY]
        sotto = (E < req) & (req > 0)
        if sotto.any():
            tr = np.where(sotto[:, None], -v, 0); costo = _oneri(tr, G); cassa -= tr.sum(1) + costo; q[sotto] = 0; st["forzate"] += int(sotto.sum()); E = cassa + (q * P).sum(1)
        E = np.maximum(E, 0)
        R[:, t - inizio] = E / np.maximum(E_prec, 1e-9) - 1; E_prec = E
    return R, st


def spy_confronto(mk, inizio):
    ca, o = mk.chiusa[:, -1], mk.es[:, -1]
    r = ca[inizio:] / ca[inizio - 1:-1] - 1; r[0] = ca[inizio] / o[inizio] - 1
    return pd.Series(r, index=mk.cal[inizio:])
