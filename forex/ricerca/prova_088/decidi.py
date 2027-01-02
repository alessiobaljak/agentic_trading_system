"""Le posizioni volute di ogni mese per le versioni A, B, C e per le coppie da sole. Nessun guadagno: solo segnali e disponibilita' dei prezzi."""
import numpy as np, pandas as pd
from forex.ricerca import spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_088 import segnali as S, conto as K

VERSIONI = {"A": (S.BASE, False), "B": (S.BASE, True), "C": (S.BASE + S.EXTRA, False)}

def disponibile(ora):
    """[decisione, coppia] vero se c'e' un prezzo in uno dei quattro giorni di scambio ammessi."""
    ha = (ora[TUTTE].to_numpy() > 0)
    return {d: pd.Series(ha[i:i + 4].any(axis=0), TUTTE) for d in S.decisioni() for i in [K.CAL.searchsorted(d, side="right")]}

def una(dec, valute, solo_tassi, dati_, prec, disp, registra=None, mu_dato=None):
    giorni, f, p, t = dati_
    z, mom, y = S.mensile(giorni, f, p)
    return passo(dec, valute, solo_tassi, giorni, t, z, mom, y, prec, disp, registra, mu_dato)

def passo(dec, valute, solo_tassi, giorni, t, z, mom, y, prec, disp, registra=None, mu_dato=None, rischi=None):
    mu, peso = S.attesi(dec, valute, giorni, z, mom, y, t, solo_tassi) if mu_dato is None else (mu_dato, np.zeros(2))
    s, Km, b = rischi[dec] if rischi is not None else S.rischio(dec, valute, giorni)
    coppie = S.coppie_di(valute); A = S.matrice(valute, coppie); m, k = S.margini_costi(coppie)
    x, note = S.posizioni(mu[valute].to_numpy(), s, Km, A, m, k, prec, S.tetti_di(valute), registra)
    manca = (~disp[dec][coppie].to_numpy()) & (x != prec)
    x = np.where(manca, prec, x)
    note.update(peso_z=peso[0], peso_tendenza=peso[1], coefficiente_movimento=b, coppie_mancate=int(manca.sum()))
    return x, mu, note

def tutte():
    K_ora = pd.read_parquet(K.C + "ora.parquet"); disp = disponibile(K_ora); giorni, f, p, t = S.carica(); z, mom, y = S.mensile(giorni, f, p)
    for nome, (valute, solo) in VERSIONI.items():
        coppie = S.coppie_di(valute); prec = np.zeros(len(coppie)); X, note, MU = [], [], []
        for dec in S.decisioni():
            prec, mu, n = passo(dec, valute, solo, giorni, t, z, mom, y, prec, disp)
            X.append(prec); note.append(n); MU.append(mu)
        pd.DataFrame(X, S.decisioni(), coppie).to_csv(K.C + f"pesi_{nome}.csv"); pd.DataFrame(note, S.decisioni()).to_csv(K.C + f"note_{nome}.csv")
        pd.DataFrame(MU, S.decisioni()).to_csv(K.C + f"attesi_{nome}.csv")
    mu = pd.read_csv(K.C + "attesi_A.csv", index_col=0, parse_dates=True); mu["USD"] = 0.0; sole = {}
    for c in TUTTE:
        d = mu[c[:3]] - mu[c[3:]]; m = max(spese.MARGINE.get(c[:3], spese.MARGINE_BASE), spese.MARGINE.get(c[3:], spese.MARGINE_BASE))
        sole[c] = np.where(d > m, 1.0, np.where(d < -m, -1.0, 0.0))
    pd.DataFrame(sole, mu.index).to_csv(K.C + "pesi_sole.csv")

if __name__ == "__main__":
    tutte()
