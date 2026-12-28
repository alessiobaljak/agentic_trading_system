"""Prova 206: le tavole sedute x titoli (eventi e società da cui pescare a caso), con le correzioni dei prezzi (AMBIGUITA.md 11 bis, 12, 14). Solo fino al 31/12/2024."""
import glob, re
from multiprocessing import Pool
import numpy as np, pandas as pd
from stock.ricerca import vault, rettifiche
from stock.ricerca.prova_184.scarica import moduli
from stock.ricerca.prova_206 import eventi as V

FILE = V.D / "tavole.npz"
RINOMINATI = {"CLI": ("VRE", "2021-12-10"), "CPSI": ("TBRG", "2024-03-04")}      # il simbolo cambia: la serie continua con il nuovo
SPOSTATE = [("FF", "2024-03-25", "2024-04-10")]                                  # dividendo straordinario tolto da Alpaca alla data di registrazione invece che allo stacco
FINTI_SCORPORI = [("LGND", "OABI", 4.90007, "2022-11-02")]                        # scorporo non corretto: si aggiunge il valore della società staccata
CANCELLATI = "DF MDR MNK VAL TLRD BGG LCI IVC LYLT CONN DBD LL TUP BBBY BIG EBIX EGRX".split()       # spariti senza un compratore (serie_interrotte.csv, 8-K 1.03, azioni societarie)


def _uno(s):
    cal = V.calendario(); a, g = V.leggi(s, "all"), V.leggi(s, "raw")
    if a is None or g is None or len(a) == 0 or len(g) == 0: return s, None
    a, g = a.reindex(cal), g.reindex(cal)
    return s, (a.Close.to_numpy("float64"), g.Close.to_numpy("float64"), g.Volume.to_numpy("float64"))


def costruisci():
    cal = V.calendario(); e = pd.read_csv(V.RIS / "eventi_prezzi.csv")
    casa = {re.search(r"alpaca_(.+)_1Day_2015-01-01_2024-12-31_all", f).group(1) for f in glob.glob(str(V.DATI / "alpaca_*_1Day_2015-01-01_2024-12-31_all.csv.gz"))}
    nomi = sorted(((casa & set(moduli().sim)) | set(e[e.stato == "ok"].esce)) - {"SPY", "IWM"})
    C, G, Q, col = [], [], [], []
    with Pool(3) as p:
        for s, x in p.imap(_uno, nomi, chunksize=25):
            if x is None: continue
            col.append(s); C.append(x[0]); G.append(x[1]); Q.append(x[2])
    C, G, Q = (pd.DataFrame(np.array(x).T, index=cal, columns=col) for x in (C, G, Q))
    V.scarica("IWM")
    spy = V.leggi("SPY", "all").Close.reindex(cal); iwm = V.leggi("IWM", "all").Close.reindex(cal)
    for s, (t, giorno) in RINOMINATI.items():
        V.scarica(t); n = V.leggi(t, "all").reindex(cal); g = V.leggi(t, "raw").reindex(cal); d = pd.Timestamp(giorno)
        dopo = n.Close[cal >= d]; primo = dopo.first_valid_index(); ult = C.loc[C.index < d, s].last_valid_index()
        f = (C.at[ult, s] / G.at[ult, s]) / (dopo[primo] / g.Close[primo])
        C.loc[cal >= d, s] = dopo * f; G.loc[cal >= d, s] = g.Close[cal >= d]; Q.loc[cal >= d, s] = g.Volume[cal >= d]
    for s, da, a in SPOSTATE:
        da, a = pd.Timestamp(da), pd.Timestamp(a); pre = C.loc[C.index < da, s].last_valid_index()
        f = (C.at[pre, s] / G.at[pre, s]) / (C.at[da, s] / G.at[da, s]); C.loc[(cal >= da) & (cal < a), s] *= f
    for s, t, rapporto, giorno in FINTI_SCORPORI:
        V.scarica(t); k = V.leggi(t, "raw").Close.reindex(cal).ffill(); d = pd.Timestamp(giorno)
        fattore = C.at[d, s] / G.at[d, s]; C.loc[cal >= d, s] += rapporto * k[cal >= d] * fattore
    r_spy = spy.pct_change()
    C = rettifiche.correggi(C, mercato=r_spy)                                     # l'elenco comune
    R = []
    for s in col:                                                                 # gli stessi giorni sospetti anche dove l'elenco comune non è arrivato
        j = pd.concat([C[s], G[s]], axis=1, keys=["a", "r"]).dropna()
        for giorno, corr, grezzo, fattore in rettifiche.sospetti(j.a, j.r):
            d = pd.Timestamp(giorno); prima = C.loc[C.index < d, s].dropna()
            C.loc[C.index < d, s] *= C.at[d, s] / (1 + r_spy[d]) / prima.iloc[-1]; R.append((s, giorno, corr, grezzo, fattore))
    if "BHVN" in col:                                                             # comprata in contanti, poi il simbolo è di un'altra società
        d = cal.searchsorted(pd.Timestamp("2022-10-04")); C.iloc[d:d + 12, C.columns.get_loc("BHVN")] = np.nan
    pd.DataFrame(R, columns=["simbolo", "giorno", "corretto", "grezzo", "fattore"]).to_csv(V.RIS / "giorni_neutralizzati.csv", index=False)
    assert cal.max() <= vault.FINE_SVILUPPO
    np.savez(FILE, C=C.to_numpy("float32"), G=G.to_numpy("float32"), Q=Q.to_numpy("float32"), col=np.array(col), cal=cal.values, spy=spy.to_numpy("float64"), iwm=iwm.to_numpy("float64"))
    print("titoli", len(col), "sedute", len(cal), cal[0].date(), cal[-1].date(), "| giorni neutralizzati in più", len(R), "| IWM buchi dal 2016", int(iwm[cal >= "2016-01-01"].isna().sum()), flush=True)


if __name__ == "__main__": costruisci()
