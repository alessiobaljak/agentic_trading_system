"""Prova 199 (REGOLE.md): la notte con 10 titoli per lato, entrata a mercato alle 15:58 e uscita al mattino con ordine limite. Uso: python3 -m stock.ricerca.prova_199.prova [bis]"""
from pathlib import Path
import math, sys
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_194.prova import ann, dis
QUI = Path(__file__).parent; RIS = QUI / "risultati"; D = Q.DATI / "p199"; K, N, ENTRA, CENT, SERA = 1e4, 10, 3e-4, .01, 5e-4
VERS = {"V0": (0.0, 630), "V1": (0.0, 958), "V2": (-1e-3, 630), "V3": (1e-3, 630)}


def uscita(b, ap, sec, lato, delta, T, supera, mezza, arrivo=None):
    """Prezzo d'uscita di una posizione. b: barre del titolo in ordine di minuto (m, h, l, c, vw). lato +1: si vende; -1: si ricompra. Rende prezzo, minuto, eseguito col limite.
    arrivo: mezza forbice all'invio (199 bis): se il denaro (o la lettera) stimato e' gia' migliore del limite si esegue subito a quel prezzo; None = 199, mai meglio del limite."""
    m = b[:, 0]; m0 = max(571, int(sec // 60) + 1); L = ap * (1 + delta * lato)
    if m0 >= T: return ap, m0, False                                  # asta uscita dopo l'ora T: si esce li'
    if arrivo is not None:
        k = np.flatnonzero(m < m0)
        if len(k):
            q = float(b[k[-1], 3]) * (1 - lato * arrivo)
            if (q - L) * lato >= 0: return q, m0, True
    r = (m >= m0) & (m < T); ok = r & ((b[:, 1] >= max(L * (1 + supera), L + CENT)) if lato > 0 else (b[:, 2] <= min(L * (1 - supera), L - CENT)))
    if ok.any(): return L, int(m[ok.argmax()]), True
    dopo = np.flatnonzero(m >= T); k = dopo[0] if len(dopo) else len(m) - 1; return float(b[k, 4]) * (1 - lato * mezza), int(m[k]), False


def notti(et):
    """Una riga per posizione, con le barre: lista di (riga, barre, ap, sec) o barre None se mancano."""
    f = pd.read_parquet(Q.DATI / f"p199_scelte_{et}.parquet").sort_values(["g", "lato", "sim"]).reset_index(drop=True); B = [None] * len(f); ap, sec = np.full(len(f), np.nan), np.full(len(f), np.nan)
    for g, x in f.groupby("g"):
        b = pd.read_parquet(D / f"{g:%Y%m%d}.parquet"); a = pd.read_parquet(D / f"{g:%Y%m%d}.aste").set_index("sim"); G = {s: y[["m", "h", "l", "c", "vw"]].to_numpy("float64") for s, y in b.sort_values("m").groupby("sim", observed=True)}
        for i, s in zip(x.index, x.sim):
            if s in G and s in a.index: B[i], ap[i], sec[i] = G[s], a.ap[s], a.sec[s]
    return f, B, ap, sec


def esci(f, B, ap, sec, delta, T, supera=5e-4, mezza=0.0, lati=None, arrivo=None):
    lati = f.lato.to_numpy() if lati is None else lati; p, mi, ok = np.empty(len(f)), np.empty(len(f)), np.zeros(len(f), bool)
    for i, b in enumerate(B):
        if b is None: p[i], mi[i] = (1 - .01 * lati[i]), np.nan; continue
        q, mi[i], ok[i] = uscita(b, ap[i], sec[i], lati[i], delta, T, supera, mezza, arrivo); p[i] = q / ap[i]
    return p, mi, ok                                                    # p: prezzo d'uscita diviso prezzo ufficiale d'apertura


def pl(f, p, lati=None, entra=ENTRA):
    """Guadagno di ogni posizione in dollari."""
    lati = f.lato.to_numpy() if lati is None else lati; fetta = K / 2 / N; q = np.floor(fetta / (f.P1.to_numpy() * 1.01)); v = q * f.ch.to_numpy(); y = f.y.fillna(0).to_numpy()
    return v * (lati * ((1 + y) * p - 1) - Q.SEC - np.where(lati < 0, Q.PRESTITO / 360 * f.giorni.to_numpy(), 0) - entra)


def serie(f, x, cal): c = pd.Series(np.asarray(contanti_giornalieri(cal)), index=cal).ffill().fillna(0); return pd.Series(x).groupby(f.g.to_numpy()).sum().reindex(cal).fillna(0) / K + .5 * c


def main(bis=False):
    global RIS
    ARR, NV = (.00294, 16) if bis else (None, 12); RIS = RIS / "bis" if bis else RIS; RIS.mkdir(exist_ok=True)
    pd.set_option("display.width", 250, "display.max_columns", 40); fo = pd.read_parquet(Q.DATI / "p199_forbice.parquet"); M = float(fo.groupby("g").mezza.mean().mean()); print(f"mezza forbice alle 10:30: {100*M:.3f}%")
    spy = pd.concat([pd.read_parquet(Q.DATI / f"p172_{e}.parquet", columns=["g", "spy_cc"]) for e in ("sviluppo", "chiuso")]).drop_duplicates("g").set_index("g").spy_cc; S, W, P, T, A = {}, {}, {}, {}, {}
    for et in ("sviluppo", "chiuso"):
        f, B, ap, sec = notti(et); w = spy.reindex(np.sort(f.g.unique())).dropna(); W[et] = w; P[et] = (f, B, ap, sec); print(et, "posizioni", len(f), "senza barre", sum(b is None for b in B), "asta dopo le 9:31", round(float(np.nanmean(sec >= 571 * 60)), 3))
        S[et, "prezzo ufficiale"] = serie(f, pl(f, np.ones(len(f))), w.index)
        for v, (d, t) in VERS.items():
            mz = M if t == 630 else SERA; p, mi, ok = esci(f, B, ap, sec, d, t, mezza=mz, arrivo=ARR); S[et, v] = serie(f, pl(f, p), w.index); A[et, v] = (p, mi, ok); e = f.lato.to_numpy() * (p - 1) * 100
            T[et, v] = {"eseguiti %": 100 * ok.mean(), "minuti mediani": np.nanmedian(mi[ok]) - 570, "eseguiti: contro apertura %": e[ok].mean(), "non eseguiti %": e[~ok].mean(), "tutti %": e.mean(), "comprati %": e[f.lato > 0].mean(), "venduti %": e[f.lato < 0].mean()}
            p, _, _ = esci(f, B, ap, sec, d, t, mezza=1.5 * mz, arrivo=ARR and 1.5 * ARR); S[et, v + " spese peggiori"] = serie(f, pl(f, p, entra=5e-4), w.index); p, _, _ = esci(f, B, ap, sec, d, t, supera=1e-3, mezza=mz, arrivo=ARR); S[et, v + " esecuzione severa"] = serie(f, pl(f, p), w.index)
    anni = lambda x: {str(y): 100 * ((1 + s).prod() - 1) for y, s in x.groupby(x.index.year)}; R = {k: {"annuo": ann(x), "discesa": dis(x), **anni(x)} for k, x in S.items()}; R.update({(et, "SPY"): {"annuo": ann(w), "discesa": dis(w), **anni(w)} for et, w in W.items()})
    R = pd.DataFrame(R).T.sort_index(); R.to_csv(RIS / "tabella.csv"); print(R.round(1).to_string()); T = pd.DataFrame(T).T; T.to_csv(RIS / "uscite.csv"); print(T.round(3).to_string()); pd.concat(S).to_frame("rendimento").to_csv(RIS / "serie.csv.gz")
    w, w2 = W["sviluppo"], W["chiuso"]; con = pd.Series(np.asarray(contanti_giornalieri(w.index)), index=w.index).ffill().fillna(0); nn = ~w.index.year.isin([2020, 2021]); sh = [E.misure(S["sviluppo", v] - con)["sharpe"] for v in VERS]; shd = [E.misure(S["sviluppo", v] - w)["sharpe"] for v in VERS]; Le = {}
    uno = lambda x, x2: ann(x) > ann(w) and dis(x) >= dis(w) and ann(x2) > ann(w2) and dis(x2) >= dis(w2)
    for v in VERS:
        x, x2 = S["sviluppo", v], S["chiuso", v]; ex = E.esame(x, confronto=w, contanti=con, sharpe_versioni=sh, n_versioni=NV); m, iv = ex["misure"], ex["in_vigore"]; dentro = [s for s in sh if abs(s * math.sqrt(len(x) / 252)) <= E.SOGLIA_T]; dentro = dentro if len(dentro) >= 2 else sh
        pa = E.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=ex["confronto_spy"]["misure"]["sharpe"] + C.soglia_sharpe(dentro, NV)); pb = E.esame(x - w, sharpe_versioni=shd, n_versioni=NV)["esame"]["sconto"]["probabilita"]; su = sum((1 + x[x.index.year == y]).prod() > (1 + w[w.index.year == y]).prod() for y in range(2018, 2025))
        Le[v] = {"1": uno(x, x2), "2": f"{ann(x[nn]):.1f} contro {ann(w[nn]):.1f}: {ann(x[nn]) > ann(w[nn])}", "3": f"{su} su 7: {su >= 4}", "4": f"{pa:.3f} e {pb:.3f}: {pa >= .8 and pb >= .8}", "5": uno(S["sviluppo", v + " spese peggiori"], S["chiuso", v + " spese peggiori"]), "6": uno(S["sviluppo", v + " esecuzione severa"], S["chiuso", v + " esecuzione severa"]), "esame intero": str(ex["esame"]["motivi"])}
    rng = np.random.default_rng(199); L, G = {}, {}
    for et in W:                                                        # lati mescolati: 10 comprati a caso fra i 20 della notte
        f, B, ap, sec = P[et]; su, giu = (pl(f, esci(f, B, ap, sec, 0.0, 630, mezza=M, lati=np.full(len(f), s), arrivo=ARR)[0], np.full(len(f), s)) for s in (1, -1)); gr = pd.factorize(f.g)[0]; q = []
        for _ in range(200): r = rng.random(len(f)); o = np.lexsort((r, gr)); pos = np.empty(len(f), int); pos[o] = np.arange(len(f)) - np.searchsorted(gr[o], gr[o]); n = np.bincount(gr)[gr]; q.append(serie(f, np.where(pos < n / 2, su, giu), W[et].index))
        G[et] = q
    passa = sum(uno(a, b) for a, b in zip(G["sviluppo"], G["chiuso"])); q = np.array([ann(a) for a in G["sviluppo"]]); Le["V0"]["7"] = f"passano {passa} su 200; 95° centile {np.quantile(q, .95):.1f}, mediana {np.median(q):.1f}: {passa <= 10 and ann(S['sviluppo', 'V0']) > np.quantile(q, .95)}"
    pd.DataFrame(Le).T.to_csv(RIS / "lettura.csv"); [print(v, k, "->", y) for v, z in Le.items() for k, y in z.items()]


if __name__ == "__main__": main(bis="bis" in sys.argv)
