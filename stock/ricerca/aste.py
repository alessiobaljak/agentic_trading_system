"""Pannelli con i prezzi UFFICIALI delle aste (dati/aste500, scaricati da scarica_aste.py): notte e giorno veri per chi usa ordini d'asta.
notte[g] = asta d'apertura di g / asta di chiusura della seduta prima - 1, corretta per dividendi e frazionamenti; giorno[g] = chiusura / apertura dello stesso giorno - 1."""
import glob
from pathlib import Path
import numpy as np, pandas as pd
DATI = Path(__file__).with_name("dati")


def leggi(cartelle):
    d = pd.concat([pd.read_parquet(f) for c in cartelle for f in glob.glob(str(DATI / c / "*.parquet"))]).drop_duplicates(["sim", "g"], keep="last")
    return {k: d.pivot(index="g", columns="sim", values=k) for k in ("ap", "ch")}


def pannelli(P, cartelle=("aste500",), grezze=None):
    """P: barre giornaliere aggiustate (Open, Close; giorni x titoli, come prova_006.carica). Dove manca l'asta si usa la barra e si conta."""
    A = leggi(cartelle); O, C = P["Open"], P["Close"]; ap, ch = (A[k].reindex(index=C.index, columns=C.columns) for k in ("ap", "ch"))
    f = C / ch; k = f / f.shift(1); k = k.where((k - 1).abs() > 3e-4, 1.0)             # DIFETTO NOTO (revisore 24/12/2026, Alto 4): usa barra e asta di chiusura di oggi, che alle 15:45 non si conoscono
    if grezze is not None:                                                                 # modo giusto: chiusura aggiustata / non aggiustata della stessa barra; il fattore di oggi si conosce dal mattino
        f = (C / grezze.reindex(index=C.index, columns=C.columns)).ffill(limit=5); k = (f / f.shift(1)); k = k.where((k - 1).abs() > 2e-5, 1.0).fillna(1.0)
    notte = ap * k / ch.shift(1) - 1; giorno = ch / ap - 1; nb = O.where(O > 0) / C.shift(1) - 1; gb = C / O.where(O > 0) - 1
    strano = (notte - nb).abs() > 0.05                                                    # differenza oltre 5%: si conta, si usa la barra (con le chiusure non aggiustate: si usa l'asta)
    if grezze is not None: print("notti asta lontane dalla barra oltre 5% (si usa l'asta)", int(strano.sum().sum())); strano = strano & False
    quota = {"notte senza asta": float((notte.isna() & nb.notna()).sum().sum() / nb.notna().sum().sum()), "notte lontana dalla barra oltre 5%": int(strano.sum().sum())}
    return dict(notte=notte.where(notte.notna() & ~strano, nb), giorno=giorno.where(giorno.notna() & (((giorno - gb).abs() < 0.05) | (grezze is not None)), gb), notte_barre=nb, giorno_barre=gb, ap=ap, ch=ch, k=k, conteggi=quota)


def leggi_grezze(cartelle):
    d = pd.concat([pd.read_parquet(f) for c in cartelle for f in glob.glob(str(DATI / c / "*.parquet"))]).drop_duplicates(["simbolo", "ora"], keep="last"); d["ora"] = pd.to_datetime(d["ora"])
    return d.pivot(index="ora", columns="simbolo", values="Craw")
