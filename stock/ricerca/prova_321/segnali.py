"""Prova 321: i due gruppi di ogni giorno, all'ora della decisione (10:55 per A e C, 15:45 per B). Nessun rendimento qui."""
import pandas as pd
from stock.ricerca.prova_321.comune import *

ORE = {"A": dict(scatto="10:55", ultima=10 * 60 + 50, esegue=10 * 60 + 55), "B": dict(scatto="15:45", ultima=15 * 60 + 40, esegue=15 * 60 + 45)}


def stato_elenco(g, prima):
    """Chi è nell'elenco: nuovi = {simbolo: ora} scattati oggi in seduta; vecchi = ereditati (data precedente o riga di prima dell'apertura)."""
    e = leggi_elenco(g)
    ap = g + pd.Timedelta("09:30:00")
    nuovi = e[(e.t.dt.normalize() == g) & (e.t >= ap)].groupby("sym").t.min().to_dict()
    vecchi = set(e.sym[e.t < ap])
    if prima is not None:
        z = leggi_elenco(prima)
        if z is not None:
            vecchi |= set(z.sym[(z.t.dt.normalize() == prima) & (z.t >= prima + pd.Timedelta("09:30:00"))])
    return nuovi, vecchi


def gruppi(versione, g, cand, barre, nuovi, vecchi):
    """cand: righe del giorno (sym, pc, med); barre: 5 minuti del giorno (sym, m, o, h, l, c). Rende DataFrame sym, gruppo, med, pc, minimo (calo), scelto."""
    v = ORE[versione]
    ora = g + pd.Timedelta(v["scatto"] + ":00")
    fino = barre[(barre.m >= 570) & (barre.m <= v["ultima"])].groupby("sym").l.min()
    esec = barre[(barre.m >= 570) & (barre.m <= v["esegue"])].groupby("sym").l.min()
    R = []
    for x in cand.itertuples():
        if x.sym not in fino.index:
            continue
        calo = fino[x.sym] / x.pc - 1
        scattato = x.sym in nuovi and nuovi[x.sym] <= ora
        if scattato and x.sym not in vecchi and calo >= -0.13 - 1e-9:
            R.append((x.sym, "protetto", x.med, x.pc, calo, False))
        elif not scattato and x.sym not in vecchi and -0.10 + 1e-9 < calo <= -0.07 + 1e-9:
            R.append((x.sym, "sfiorato", x.med, x.pc, calo, bool(esec[x.sym] / x.pc - 1 <= -0.10 + 1e-9)))
    return pd.DataFrame(R, columns=["sym", "gruppo", "med", "pc", "calo", "salta"])


def scelti(G):
    """Almeno 2 per gruppo, altrimenti niente; al massimo 10, per mediana del controvalore."""
    if G.empty or (G.gruppo == "protetto").sum() < 2 or (G.gruppo == "sfiorato").sum() < 2:
        return G.iloc[0:0]
    return G.sort_values(["med", "sym"], ascending=[False, True]).groupby("gruppo").head(10)
