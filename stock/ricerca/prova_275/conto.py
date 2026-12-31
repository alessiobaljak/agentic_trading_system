"""Prova 275: il conto da 10.000 $ (adattato da prova_271/conto.py: in più lo scarto denaro-lettera). Un simulatore solo per le versioni e per i 100 giri rimescolati."""
from pathlib import Path
import numpy as np, pandas as pd

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
G = D / "p275"
CAPITALE = 10_000.0
COMM, SEC, FINRA, FINRA_MAX = 0.0043, 20.60e-6, 0.000166, 8.30
SCARTO_LARGO, SCARTO_STRETTO = 0.0005, 0.0002
DEBITO, PRESTITO = 0.0675, 0.03


class Mercato:
    """Tavole giorni x titoli; l'ultima colonna è SPY (Yahoo, rendimento totale)."""
    def __init__(self, colonne):
        z = np.load(G / "tavole.npz")
        cal = pd.DatetimeIndex(z["giorni"]); self.cal = cal
        col = pd.Index(z["col"].astype(object)); j = col.get_indexer(colonne); assert (j >= 0).all()
        self.S = list(colonne) + ["SPY"]; self.ix = {s: i for i, s in enumerate(self.S)}
        y = pd.read_csv(D / "SPY.csv", parse_dates=["Date"]).set_index("Date").reindex(cal)
        ca = np.column_stack([z["c"][:, j], y["Adj Close"].to_numpy()])
        c = np.column_stack([z["r"][:, j], y.Close.to_numpy()])
        oa = np.column_stack([z["o"][:, j], (y.Open * y["Adj Close"] / y.Close).to_numpy()])
        self.barra = np.isfinite(c) & np.isfinite(ca) & (c > 0) & (ca > 0)
        self.senza_apertura = self.barra & ~(oa > 0)
        apre = np.where(oa > 0, oa, ca)                                   # apertura corretta
        apre_g = apre * c / ca                                            # apertura grezza, per le quote e le commissioni
        ffill = lambda x: pd.DataFrame(x).ffill().to_numpy()
        self.chiusa = ffill(np.where(self.barra, ca, np.nan)); self.grezza = ffill(np.where(self.barra, c, np.nan))
        prima = lambda x: np.vstack([np.full(x.shape[1], np.nan), x[:-1]])
        self.es = np.where(self.barra, apre, prima(self.chiusa)); self.es_g = np.where(self.barra, apre_g, prima(self.grezza))
        self.ultima = np.where(self.barra.any(0), len(cal) - 1 - np.argmax(self.barra[::-1], axis=0), -1)


def _oneri(tratto, grezzo, scarto):
    """tratto: dollari comprati (+) o venduti (-) per conto e titolo. Rende il costo per conto."""
    a = np.abs(tratto); q = a / grezzo
    vend = tratto < -1e-9
    return (a * scarto + COMM * q + vend * (a * SEC + np.minimum(FINRA * q, FINRA_MAX))).sum(1)


def simula(mk, mesi, w_spy, w_lun, w_cor, prestito=PRESTITO, compensa=False):
    """mesi: lista di (indice del giorno d'ingresso, lunghi D x n, corti D x m, scarto per titolo). Rende serie D x giorni e conteggi."""
    Dn = mesi[0][1].shape[0]; N = len(mk.S); SPY = N - 1; T = len(mk.cal); inizio = mesi[0][0]
    q = np.zeros((Dn, N)); cassa = np.full(Dn, CAPITALE); E_prec = np.full(Dn, CAPITALE); R = np.zeros((Dn, T - inizio))
    ingressi = {m[0]: m for m in mesi}
    st = {"posti_corti": 0, "corti_vuoti": 0, "peso_mancato": [], "non_aperti": 0, "forzate": 0, "uscite_a_meta_mese": 0,
          "costi": np.zeros(Dn), "debito": np.zeros(Dn), "prestito": np.zeros(Dn), "scambiato": np.zeros(Dn), "corti": []}
    righe = np.arange(Dn)[:, None]; scarto = None
    for t in range(inizio, T):
        if t > inizio:
            giorni = (mk.cal[t] - mk.cal[t - 1]).days
            v = q * np.nan_to_num(mk.chiusa[t - 1]); lun = np.maximum(v, 0).sum(1); cor = np.maximum(-v, 0).sum(1)
            E = cassa + v.sum(1); base = np.maximum(lun - E - (cor if compensa else 0), 0)
            i_d = base * DEBITO / 360 * giorni; i_p = cor * prestito / 360 * giorni
            cassa -= i_d + i_p; st["debito"] += i_d / np.maximum(E, 1); st["prestito"] += i_p / np.maximum(E, 1)
        if t in ingressi:
            _, L, C, scarto = ingressi[t]
            es = np.nan_to_num(mk.es[t]); g = np.where(np.isfinite(mk.es_g[t]) & (mk.es_g[t] > 0), mk.es_g[t], 1.0)
            v = q * es; E = np.maximum(cassa + v.sum(1), 0)
            obiettivo = np.zeros((Dn, N)); ok = mk.barra[t]
            obiettivo[:, SPY] = w_spy * E
            nl, nc = L.shape[1], C.shape[1]
            obiettivo[righe, L] = (w_lun / nl * E)[:, None] * ok[L]
            st["non_aperti"] += int((~ok[L]).sum()) + (int((~ok[C]).sum()) if w_cor else 0)
            if w_cor:
                per = (w_cor / nc * E)[:, None]; n = np.floor(per / g[C]) * ok[C]
                obiettivo[righe, C] = -n * g[C]
                st["posti_corti"] += C.size; st["corti_vuoti"] += int((n == 0).sum())
                st["peso_mancato"].append(float((w_cor - (n * g[C]).sum(1) / np.maximum(E, 1)).mean()))
                st["corti"].append([mk.S[k] for k, a in zip(C[0], n[0]) if a > 0])
            tratto = obiettivo - v; tratto[np.abs(tratto) < 1e-7] = 0
            costo = _oneri(tratto, g, scarto); cassa -= tratto.sum(1) + costo
            st["costi"] += costo / np.maximum(E, 1); st["scambiato"] += np.abs(tratto).sum(1) / np.maximum(E, 1)
            q = np.divide(obiettivo, es, out=np.zeros((Dn, N)), where=es > 0)
        P = np.nan_to_num(mk.chiusa[t]); Gr = np.where(np.isfinite(mk.grezza[t]) & (mk.grezza[t] > 0), mk.grezza[t], 1.0)
        # società sparite: fuori all'ultima chiusura con scambi
        morte = np.flatnonzero((mk.ultima == t) & (t < T - 1))
        if len(morte):
            tr = -q[:, morte] * P[morte]
            if np.any(tr):
                costo = _oneri(tr, Gr[morte], scarto[morte]); cassa -= tr.sum(1) + costo; st["costi"] += costo / np.maximum(E_prec, 1)
                st["uscite_a_meta_mese"] += int((tr != 0).sum()); q[:, morte] = 0
        v = q * P; E = cassa + v.sum(1)
        # margine
        val_c = np.maximum(-v, 0); az = val_c / Gr
        req_c = np.where(q < 0, np.where(Gr < 5, np.maximum(2.5 * az, val_c), np.maximum(5 * az, 0.30 * val_c)), 0).sum(1)
        lun = np.maximum(v, 0); req = req_c + 0.25 * lun[:, :SPY].sum(1) + 0.30 * lun[:, SPY]
        sotto = (E < req) & (req > 0)
        if sotto.any():
            tr = np.where(sotto[:, None], -v, 0); costo = _oneri(tr, Gr, scarto); cassa -= tr.sum(1) + costo; q[sotto] = 0
            st["forzate"] += int(sotto.sum()); E = cassa + (q * P).sum(1)
        E = np.maximum(E, 0)
        R[:, t - inizio] = E / np.maximum(E_prec, 1e-9) - 1; E_prec = E
    return R, st


def spy_confronto(mk, inizio):
    ca, o = mk.chiusa[:, -1], mk.es[:, -1]
    r = ca[inizio:] / ca[inizio - 1:-1] - 1; r[0] = ca[inizio] / o[inizio] - 1
    return pd.Series(r, index=mk.cal[inizio:])
