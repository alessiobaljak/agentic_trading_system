"""Prova 266, primo passo: fondi con la storia intera, segnale S e giorni e cambi in ciascuno stato nel 2016-2024. Nessun rendimento di strategia."""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_266.scarica import FONDI
from stock.ricerca.prova_266.controllo_dati import leggi, DATI

QUI = Path(__file__).resolve().parent
FINESTRA, DIMEZZAMENTO, BREVE, LUNGA, SOGLIA = 500, 250, 15, 252, 1.0

def calendario():
    return leggi(DATI / "SPY.csv").loc["2010-01-01":"2024-12-31"].index

def universo():
    cal = calendario()
    serie = {s: leggi(DATI / "p266" / f"{s}.csv")["Adj Close"].reindex(cal) for s in FONDI}
    buoni = [s for s in FONDI if serie[s].notna().all()]
    return pd.DataFrame({s: serie[s] for s in buoni}), [s for s in FONDI if s not in buoni]

def calcola_segnale(prezzi):
    r = prezzi.pct_change().iloc[1:]
    X, n = r.to_numpy(float), prezzi.shape[1]
    k = int(round(n / 5))
    w = 0.5 ** (np.arange(FINESTRA - 1, -1, -1) / DIMEZZAMENTO)
    w /= w.sum()
    ar = np.full(len(r), np.nan)
    for i in range(FINESTRA - 1, len(r)):
        Y = X[i - FINESTRA + 1:i + 1]
        Y = Y - w @ Y
        val = np.linalg.eigvalsh((Y * w[:, None]).T @ Y)
        ar[i] = val[-k:].sum() / val.sum()
    ar = pd.Series(ar, index=r.index).dropna()
    s = (ar.rolling(BREVE).mean() - ar.rolling(LUNGA).mean()) / ar.rolling(LUNGA).std(ddof=1)
    return pd.DataFrame({"AR": ar, "S": s}), k

def stato(s):
    return np.where(s > SOGLIA, 1, np.where(s < -SOGLIA, -1, 0))

if __name__ == "__main__":
    prezzi, esclusi = universo()
    t, k = calcola_segnale(prezzi)
    t.to_csv(QUI / "segnale.csv")
    st = pd.Series(stato(t.S.dropna()), index=t.S.dropna().index)
    tenuto = st.shift(1).loc["2016-01-01":"2024-12-31"].astype(int)       # stato deciso alla chiusura del giorno prima
    prima = int(st.shift(2).loc[tenuto.index[0]])
    cambio = tenuto != tenuto.shift(1).fillna(prima)
    print("fondi:", prezzi.shape[1], "esclusi:", esclusi or "nessuno", "autovalori:", k, "| primo AR", t.index[0].date(), "primo S", st.index[0].date())
    print("giorni 2016-2024:", len(tenuto), "cambi in tutto:", int(cambio.sum()))
    for v, n in ((-1, "S<-1"), (0, "in mezzo"), (1, "S>+1")):
        print(f"{n}: giorni {int((tenuto == v).sum())} ({(tenuto == v).mean():.1%}), ingressi {int((cambio & (tenuto == v)).sum())}")
    a = tenuto.groupby(tenuto.index.year).value_counts().unstack(fill_value=0).rename(columns={-1: "basso", 0: "mezzo", 1: "alto"})
    a["cambi"] = cambio.groupby(cambio.index.year).sum()
    a.to_csv(QUI / "stati_per_anno.csv")
    print(a.T.to_string())
    print("AR 2016-2024: min %.3f mediana %.3f max %.3f" % tuple(t.AR.loc["2016":"2024"].quantile([0, .5, 1])))
