"""I quattro controlli della sezione 10, prima di ogni rendimento. Nessun conto della strategia viene calcolato."""
from __future__ import annotations
import sys
import warnings
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_085 import motore
from forex.ricerca.prova_085.segnali import IX, M, NOMI, U, VAL, carica, segnali, taglia_dati

SEME = 85


def niente_futuro(d, gg, P):
    rng = np.random.default_rng(SEME)
    possibili = gg[gg >= "2016-01-01"]
    date = sorted(possibili[rng.choice(len(possibili), 20, replace=False)])
    peggio, diversi = 0.0, []
    for T in date:
        g2, P2, I2, _ = segnali(taglia_dati(d, T), fine=T)
        n = len(g2)
        scarto = np.abs(P2 - P[:, :n]).max(axis=(1, 2))
        peggio = max(peggio, float(scarto.max()))
        diversi += [(str(T.date()), NOMI[k]) for k in np.flatnonzero(scarto > 1e-10)]
    print("1. niente futuro: date", [str(x.date()) for x in date])
    print("   differenza più grande", peggio, "segnali diversi:", diversi[:10], len(diversi))


def versi(gg, P):
    def p(nome, giorno, val):
        return float(P[NOMI.index(nome), gg.get_loc(pd.Timestamp(giorno)), IX[val]])

    a1 = P[NOMI.index("A1"), gg.get_loc(pd.Timestamp("2016-12-12"))][:9]
    print("2. A1 12-13 dic 2016: valute V9 tutte vendute (dollaro comprato)", bool((a1 < 0).all()), "somma", round(float(a1.sum()), 3))
    k = NOMI.index("A3")
    t = int(np.flatnonzero((P[k, :, IX["GBP"]] > 0) & (gg >= "2016-01-01"))[0])
    print("   A3 prima sorpresa al rialzo", str(gg[t].date()), "sterlina", round(float(P[k, t, IX["GBP"]]), 3))
    g = pd.read_csv(motore.RICERCA / "dati" / "p085" / "giappone.csv", parse_dates=["sabato"])
    s4 = g["netto"].rolling(4).sum()
    z = (s4 - s4.rolling(104).mean().shift(1)) / s4.rolling(104).std().shift(1)
    j = int(np.flatnonzero((z > 1.5) & (g["sabato"] >= "2016-01-01"))[0])
    uso = g["sabato"].iat[j] + pd.Timedelta(days=9)
    uso = gg[gg.searchsorted(uso)]
    print("   B4 settimana", str(g["sabato"].iat[j].date()), "z", round(float(z.iat[j]), 2), "dal", str(uso.date()), "yen", round(p("B4", uso, "JPY"), 3), "(negativo = USDJPY comprato)")
    n = pd.read_csv(motore.RICERCA / "dati" / "p085" / "norges.csv")
    q = n[(n.anno == 2022) & n.mese.isin([8, 9])]["q"].tolist()
    print("   D1 set 2022: Q", q, "corona", round(p("D1", "2022-09-01", "NOK"), 3), "(negativo = USDNOK comprato)")
    cambio = d_globale["bce"]["JPY"]
    prima = cambio[cambio.index < "2024-07-03"]
    print("   C7 luglio 2024: yen, cambio log oggi meno media di 5 anni fa", round(float(np.log(prima.iloc[-1]) - np.log(prima.iloc[-1431:-1170]).mean()), 3),
          "posizione nello yen", round(p("C7", "2024-07-03", "JPY"), 3))


def posizioni(gg, P, I, S):
    peggio = 0.0
    for k, nome in enumerate(NOMI):
        if nome == "A6":
            continue
        v = np.sqrt(np.einsum("ti,tij,tj->t", P[k], S, P[k]))
        att = v > 0
        atteso = np.abs(I[k]) * U[k] * M.get(nome, 1)
        peggio = max(peggio, float(np.abs(v[att] - atteso[att]).max()))
    sig = np.sqrt(np.einsum("tii->ti", S))
    k = NOMI.index("A6")
    pezzo = np.abs(P[k]) * sig / (U[k] / np.sqrt(3))
    print("3. oscillazione di un segnale contro |I|·u·m: scarto massimo", peggio, "| A6, pezzo diviso u/radice 3: massimo", round(float(pezzo.max()), 4))
    X = motore.obiettivi(P, S, np.ones(21))
    v = np.sqrt(np.einsum("ti,tij,tj->t", X, S, X))
    usd = -X.sum(1)
    print("   somma 14 + dollaro, massimo in valore assoluto", float(np.abs(X.sum(1) + usd).max()), "| tetti: valuta", round(float(np.abs(X).max()), 4),
          "oscillazione", round(float(v.max()), 4), "somma", round(float(np.abs(X).sum(1).max()), 4), "| dollaro massimo", round(float(np.abs(usd).max()), 3))


def ordini_a_mano():
    m = motore.Mondo()
    X = np.zeros((len(m.gg), 14))
    t = m.gg.get_loc(pd.Timestamp("2019-06-12"))          # un mercoledì: notte tripla
    X[t, IX["EUR"]] = 1.0
    X[t, IX["JPY"]] = 1.0
    r = motore.conto(m, X, registro=True)
    nostri = {(o[0], VAL[o[1]]): o for o in r["ordini"]}
    for coppia, val, lato in [("EURUSD", "EUR", 1), ("USDJPY", "JPY", -1)]:
        mm = dati.minuti(coppia, [2019])
        p = [mm.loc[mm.index >= pd.Timestamp(f"2019-06-{g} 14:30"), "o"].iloc[0] for g in (12, 13)]
        sera = mm.loc[mm.index < pd.Timestamp("2019-06-12 21:00"), "c"].iloc[-1]
        df = spese.differenza(coppia, [pd.Timestamp("2019-06-12 14:30"), pd.Timestamp("2019-06-13 14:30")])
        sc = spese.scarto(coppia)
        valuta = lambda x: x if coppia.endswith("USD") else 1 / x
        E = 10000.0
        q = E / valuta(p[0])
        # apertura: si compra la coppia (EURUSD) o la si vende (USDJPY, dollaro davanti)
        entra = p[0] * (1 + df[0]) * (1 + sc) if lato > 0 else 1 / (p[0] * (1 - sc))
        esce = p[1] * (1 - sc) if lato > 0 else 1 / (p[1] * (1 + df[1]) * (1 + sc))
        tasso = spese.notte(coppia, ["2019-06-12"], lato)[0]
        tt = spese.tassi().loc["2019-06-12"]
        a_mano = (lato * (tt[coppia[:3]] - tt[coppia[3:]]) - 0.0075) / 360 * 3
        o1, o2 = nostri[(t, val)], nostri[(t + 1, val)]
        print(f"4. {coppia}: entrata a mano {entra:.8f} motore {o1[3]:.8f} | uscita {esce:.8f} / {o2[3]:.8f} | unità {q:.2f} / {o1[2]:.2f}")
        print(f"   notte tripla: tasso notte() {tasso:.8f} a mano dai tassi {a_mano:.8f} | dollari a mano {tasso * q * valuta(sera):.4f}")
    gi = t - r["t0"]
    print("   interessi motore in dollari (EUR, JPY):", [round(float((r["incassi"][gi, IX[v]] + r["pagati"][gi, IX[v]]) * (10000 * np.prod(1 + r["netto"].to_numpy()[:gi]))), 4) for v in ("EUR", "JPY")],
          "| movimento del conto a fine, dollari:", round(float(10000 * (np.prod(1 + r["netto"].to_numpy()) - 1)), 4),
          "contro somma dei flussi", round(float(-sum(o[2] * o[3] for o in r["ordini"]) + 10000 * np.sum(r["incassi"] + r["pagati"])), 4))


if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    d_globale = carica()
    gg, P, I, S = segnali(d_globale)
    quali = sys.argv[1:] or ["1", "2", "3", "4"]
    if "1" in quali:
        niente_futuro(d_globale, gg, P)
    if "2" in quali:
        versi(gg, P)
    if "3" in quali:
        posizioni(gg, P, I, S)
    if "4" in quali:
        ordini_a_mano()
