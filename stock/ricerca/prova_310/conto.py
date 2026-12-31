"""Il conto della prova 310: scelta di alte e basse, giorno per giorno, spese. Le scelte di lettura stanno in AMBIGUITA.md."""
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_310.prepara import P, prezzi

VERSIONI = {"V1": dict(spy=0.0, alte=0.90, basse=0.90), "V2": dict(spy=0.0, alte=1.00, basse=0.0), "V3": dict(spy=1.0, alte=0.40, basse=0.40)}
N_ALTE, N_BASSE, CAPITALE = 40, 20, 10_000.0


class Dati:
    def __init__(self):
        cal = prezzi(); self.K = cal.index
        adj = cal["Adj Close"]
        C = pd.read_parquet(P / "chiusure.parquet"); R = pd.read_parquet(P / "grezze.parquet")
        S = pd.read_parquet(P / "serie.parquet").set_index("col")
        self.cols = list(C.columns) + ["SPY"]; self.n = len(self.cols); self.spy = self.n - 1
        self.C = np.column_stack([C.to_numpy(float), adj.to_numpy(float)])
        self.R = np.column_stack([R.to_numpy(float), cal.Close.to_numpy(float)])
        self.ultimo = np.array([self.K.get_loc(S.ultimo[c]) for c in C.columns] + [len(self.K) - 1])
        self.indice = {c: i for i, c in enumerate(self.cols)}
        self.U = pd.read_parquet(P / "universo.parquet")
        cento = pd.read_parquet(P / "cento.parquet")
        self.cento = {a: {self.indice[c] for c in x.col[x.cento]} for a, x in cento.groupby("anno")}
        self.contanti = contanti_giornalieri(self.K)
        r = adj.pct_change().fillna(0.0); r.iloc[0] = -0.0002; self.r_spy = r
        self.gruppi = {a: x.reset_index(drop=True) for a, x in self.U.groupby("anno")}
        controlla_serie(self.r_spy)


def classifica(u, misura):
    """u: universo di un anno; misura: vettore. Rende il posto nel settore da 0 a 1."""
    g = pd.Series(misura).groupby(u.settore.to_numpy())
    return ((g.rank(method="average") - 1) / (g.transform("size") - 1)).to_numpy()


def scegli(D, u, misura, quota_bassa):
    posto = classifica(u, misura)
    col = np.array([D.indice[c] for c in u.col])
    alte = col[np.lexsort((-misura, -posto))[:N_ALTE]]
    ordine = np.lexsort((-u.dol.to_numpy(), misura, posto))
    ok = ordine[u.c_r.to_numpy()[ordine] <= quota_bassa][:N_BASSE]
    return alte, col[ok]


def simula(D, v, misure=None, prestito=0.03, dettagli=False):
    """v: nome della versione; misure: dict anno -> vettore della misura (per il rimescolamento)."""
    q = VERSIONI[v]; K = D.K; T = len(K); spy = D.spy
    entrate = {K.get_loc(x.entrata.iloc[0]): a for a, x in D.gruppi.items()}
    L = np.zeros(D.n); S = np.zeros(D.n)                      # valori di mercato di comprati e venduti
    E = CAPITALE; cento = set(); serie = np.zeros(T)
    stat = dict(ordini=0, comprate=0, vendute=0, tasse=0.0, scarto=0.0, prestito=0.0, debito=0.0, interessi=0.0, uscite=0, forzate=0)
    venduto_vero, alte_fatte, basse_fatte, per_titolo = [], [], [], {}

    def scambia(t, i, delta):
        """delta: variazione di posizione in dollari, positiva = acquisto. Rende la spesa."""
        val = abs(delta)
        if val < 1e-9:
            return 0.0
        azioni = val / D.R[t, i]
        scarto = val * (0.0002 if i == spy or i in cento else 0.0005)
        tasse = azioni * (0.0043 + 0.000003)
        if delta < 0:
            tasse += val * 20.60e-6 + min(azioni * 0.000166, 8.30)
        stat["scarto"] += scarto; stat["tasse"] += tasse; stat["ordini"] += 1
        return scarto + tasse

    for t in range(T):
        E0 = E; spese = 0.0
        if t:
            g = (K[t] - K[t - 1]).days
            c = D.contanti.iat[t] * max(0.0, E - L.sum())
            d = 0.0675 * g / 360 * max(0.0, L.sum() - E)
            b = prestito * g / 360 * S.sum()
            vivi = (L > 0) | (S > 0)
            r = np.zeros(D.n); r[vivi] = D.C[t, vivi] / D.C[t - 1, vivi] - 1
            guadagno = L * r - S * r
            if dettagli:
                for i in np.nonzero(vivi)[0]:
                    per_titolo[(K[t].year, i)] = per_titolo.get((K[t].year, i), 0.0) + guadagno[i] / E
            E += guadagno.sum() + c - d - b
            L *= 1 + r; S *= 1 + r
            stat["interessi"] += c; stat["debito"] += d; stat["prestito"] += b
        # uscite dalla borsa: chiuse all'ultima chiusura con scambi
        for i in np.nonzero(((L > 0) | (S > 0)) & (D.ultimo <= t) & (D.ultimo < T - 1))[0]:
            soldi = L[i]
            spese += scambia(t, i, S[i] - L[i]); L[i] = S[i] = 0.0; stat["uscite"] += 1
            if v != "V1" and soldi > 0:
                spese += scambia(t, spy, soldi); L[spy] += soldi
        E -= spese
        if t in entrate:
            a = entrate[t]; u = D.gruppi[a]; cento = D.cento[a]
            m = u.misura.to_numpy() if misure is None else misure[a]
            alte, basse = scegli(D, u, m, q["basse"] * E / N_BASSE if q["basse"] else 0.0)
            nL = np.zeros(D.n); nS = np.zeros(D.n)
            alte = [i for i in alte if D.ultimo[i] > t or D.ultimo[i] == T - 1]
            for i in alte:
                nL[i] = q["alte"] * E / N_ALTE
            if q["basse"]:
                for i in basse:
                    if not (D.ultimo[i] > t or D.ultimo[i] == T - 1):
                        continue
                    n = np.floor(q["basse"] * E / N_BASSE / D.R[t, i])
                    nS[i] = n * D.R[t, i]
                venduto_vero.append(nS.sum() / (q["basse"] * E)); basse_fatte.append(int((nS > 0).sum()))
            nL[spy] = q["spy"] * E
            alte_fatte.append(len(alte))
            stat["comprate"] += len(alte); stat["vendute"] += int((nS > 0).sum())
            netto = (nL - L) - (nS - S)
            sp = sum(scambia(t, i, netto[i]) for i in np.nonzero(np.abs(netto) > 1e-9)[0])
            E -= sp; L, S = nL, nS
        # margine di fine giorno
        if S.any() or L.sum() > E:
            iS = np.nonzero(S)[0]; p = D.R[t, iS]; n = S[iS] / p
            chiesto = 0.25 * (L.sum() - L[spy]) + 0.30 * L[spy] + np.where(p < 5, np.maximum(2.5 * n, S[iS]), np.maximum(5 * n, 0.3 * S[iS])).sum()
            if E < chiesto:
                k = max(0.0, E / chiesto); netto = (k - 1) * L - (k - 1) * S
                E -= sum(scambia(t, i, netto[i]) for i in np.nonzero(np.abs(netto) > 1e-9)[0]); L = L * k; S = S * k; stat["forzate"] += 1
        assert E > 0, (v, K[t])
        serie[t] = E / E0 - 1
    x = pd.Series(serie, index=K)
    controlla_serie(x)
    stat["venduto_vero"] = float(np.mean(venduto_vero)) if venduto_vero else 0.0
    stat["venduto_minimo"] = float(np.min(venduto_vero)) if venduto_vero else 0.0
    stat["basse_medie"] = float(np.mean(basse_fatte)) if basse_fatte else 0.0
    stat["alte_medie"] = float(np.mean(alte_fatte)); stat["finale"] = E
    if dettagli:
        stat["per_titolo"] = per_titolo
    return x, stat


def riassunto(x):
    eq = np.cumprod(1 + x.to_numpy())
    picco = np.maximum.accumulate(np.maximum(eq, 1.0))
    return float(eq[-1] ** (252 / len(x)) - 1), float((eq / picco - 1).min())
