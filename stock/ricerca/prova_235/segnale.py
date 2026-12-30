"""Prova 235: il segnale (premio del contratto VIX meno previsione ARMA(2,2) del logaritmo del VIX).
Uso: python3 -m stock.ricerca.prova_235.segnale   (scrive segnale.csv e stime.csv nella cartella della prova)"""
from __future__ import annotations
import os
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels
from statsmodels.tsa.statespace.sarimax import SARIMAX
from .dati import DATI, FESTE, FINE

QUI = Path(__file__).resolve().parent


def carica():
    spy = pd.read_csv(DATI.parent / "SPY.csv", parse_dates=["Date"]).set_index("Date").loc[:FINE]
    vix = pd.read_csv(DATI / "VIX.csv", parse_dates=["DATE"]).set_index("DATE")["CLOSE"].loc[:FINE]
    vix = vix[(vix.index < spy.index[0]) | vix.index.isin(spy.index)]
    vx = pd.read_csv(DATI / "VX.csv.gz", parse_dates=["Trade Date", "scadenza"])
    return spy, vix, vx


def stima(y: np.ndarray, inizio=None):
    """y = log VIX. Costante come media del processo (si toglie mu dentro il modello)."""
    m = SARIMAX(y, order=(2, 0, 2), trend="c")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = m.fit(start_params=inizio, disp=False, maxiter=500)
        if not r.mle_retvals["converged"]:
            r2 = m.fit(start_params=r.params, disp=False, maxiter=1000, method="powell")
            r2 = m.fit(start_params=r2.params, disp=False, maxiter=500)
            r = r2 if r2.llf >= r.llf else r
    return r


# punti di partenza fissi [costante, ar1, ar2, ma1, ma2, varianza]: la verosimiglianza ha piu' massimi locali
PARTENZE = [None, [0.028, 1.27, -0.28, -0.37, -0.06, 0.004], [0.013, 1.60, -0.60, -0.70, -0.02, 0.004], [0.0044, 1.77, -0.775, -0.88, 0.015, 0.004],
            [0.0015, 1.92, -0.921, -1.05, 0.10, 0.004], [0.06, 0.98, 0.0, 0.0, 0.0, 0.004],
            [0.005, 1.714, -0.715, -0.821, -0.006, 0.004], [0.005, 1.74, -0.742, -0.846, -0.003, 0.004]]


def stima_massima(y: np.ndarray):
    """Il massimo fra le stime partite da tutti i punti di partenza; rende anche quanti arrivano entro 0,5 dal massimo."""
    tutte = []
    for s in PARTENZE:
        try:
            tutte.append(stima(y, s))
        except np.linalg.LinAlgError:        # quella partenza finisce fuori dalla zona stazionaria: si scarta
            pass
    tutte = [r for r in tutte if np.isfinite(r.llf)]
    meglio = max(tutte, key=lambda r: r.llf)
    with warnings.catch_warnings():                      # rifinitura con un secondo metodo (il fondo e' quasi piatto)
        warnings.simplefilter("ignore")
        try:
            m = SARIMAX(y, order=(2, 0, 2), trend="c")
            a = m.fit(start_params=meglio.params, disp=False, method="powell", maxiter=2000)
            b = m.fit(start_params=a.params, disp=False, maxiter=500)
            for r in (b,):
                if np.isfinite(r.llf) and r.llf > meglio.llf and r.mle_retvals["converged"]:
                    meglio = r
        except np.linalg.LinAlgError:
            pass
    return meglio, sum(r.llf > meglio.llf - 0.5 for r in tutte)


def stima_massima_breve(y: np.ndarray):
    r, arrivate = stima_massima(y)
    return np.asarray(r.params), int(arrivate), bool(r.mle_retvals["converged"]), float(r.llf)


def previsioni(r, y: np.ndarray, posizioni: list, passi: list):
    """Per ogni t (posizione in y) la previsione a h passi con i dati fino a t: media e varianza del logaritmo."""
    f = r.apply(y).filter_results
    T = f.transition[:, :, 0]; Z = f.design[0, :, 0]; R = f.selection[:, :, 0]; Q = f.state_cov[:, :, 0]
    c = f.state_intercept[:, 0]; d = f.obs_intercept[0, 0]; RQR = R @ Q @ R.T
    fuori = []
    for i, h in zip(posizioni, passi):
        a = f.filtered_state[:, i].copy(); P = f.filtered_state_cov[:, :, i].copy()
        for _ in range(h):
            a = T @ a + c; P = T @ P @ T.T + RQR
        fuori.append((float(Z @ a + d), float(Z @ P @ Z + f.obs_cov[0, 0, 0])))
    return fuori


def main():
    spy, vix, vx = carica()
    futuri = [g for g in pd.date_range("2025-01-01", "2025-02-28", freq="B") if g not in FESTE]
    sedute = spy.index.append(pd.DatetimeIndex(futuri))
    reg = vx.pivot_table(index="Trade Date", columns="scadenza", values="Settle")
    giorni = spy.index[(spy.index >= "2015-12-31") & (spy.index <= FINE)]
    righe = {}
    for t in giorni:
        for s in reg.columns:
            h = int(((sedute > t) & (sedute <= s)).sum())
            if s > t and h >= 10:
                F = reg.at[t, s]
                if not F > 0:
                    raise SystemExit(f"regolamento mancante {t.date()} scadenza {s.date()}")
                righe[t] = (s, h, float(F)); break
        else:
            raise SystemExit(f"nessun contratto il {t.date()}")
    lv = np.log(vix.to_numpy(float)); pos = {g: i for i, g in enumerate(vix.index)}
    out, stime = [], []
    mesi = list(pd.Series(giorni, index=giorni).groupby(giorni.to_period("M")))
    quanti = [int((vix.index < spy.index[spy.index.to_period("M") == m][0]).sum()) for m, _ in mesi]
    with ProcessPoolExecutor(os.cpu_count()) as ex:        # i mesi sono indipendenti
        risultati = list(ex.map(stima_massima_breve, [lv[:n] for n in quanti]))
    for (mese, gg), n, (parametri, arrivate, convergente, llf) in zip(mesi, quanti, risultati):
        r = SARIMAX(lv[:n], order=(2, 0, 2), trend="c").smooth(parametri)
        tt = list(gg.index)
        fine_mese = pos[tt[-1]] + 1
        prev = previsioni(r, lv[:fine_mese], [pos[t] for t in tt], [righe[t][1] for t in tt])
        stime.append({"mese": str(mese), "osservazioni": n, "convergenza": convergente, "verosimiglianza": llf, "partenze_al_massimo": int(arrivate),
                      **{k: float(v) for k, v in zip(r.model.param_names, r.params)}})
        for t, (media, var) in zip(tt, prev):
            s, h, F = righe[t]; prevista = float(np.exp(media + var / 2))
            out.append({"g": t.date(), "scadenza": s.date(), "h": h, "F": F, "VIX": float(vix[t]), "previsione": prevista, "p": F - prevista})
    pd.DataFrame(out).to_csv(QUI / "segnale.csv", index=False)
    st = pd.DataFrame(stime); st.to_csv(QUI / "stime.csv", index=False)
    # controllo: la previsione fatta a mano coincide con quella di statsmodels
    r = stima(lv[:5000]); a = r.get_forecast(20); b = previsioni(r, lv[:5000], [4999], [20])[0]
    assert abs(float(a.predicted_mean[-1]) - b[0]) < 1e-6 and abs(float(a.var_pred_mean[-1]) - b[1]) < 1e-6, (a.predicted_mean[-1], b)
    s = pd.DataFrame(out); s["g"] = pd.to_datetime(s["g"]); s = s[s.g >= "2016-01-01"]
    neg = (s.p < 0).to_numpy(); episodi = int((neg & ~np.r_[False, neg[:-1]]).sum())
    print("statsmodels", statsmodels.__version__, "| mesi", len(st), "non convergiti", int((~st.convergenza).sum()))
    print("giorni", len(s), "con p<0", int(neg.sum()), "episodi", episodi, "| p mediano", round(float(s.p.median()), 2))
    print("p<0 per anno", s[s.p < 0].groupby(s.g.dt.year).size().to_dict())


if __name__ == "__main__":
    main()
