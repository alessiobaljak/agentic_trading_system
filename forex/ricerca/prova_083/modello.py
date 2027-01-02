"""Prova 83: motore delle attese. Il profilo dentro il mese e il mese dell'anno si imparano dai cambi della Banca centrale europea (dal 1999) usando solo gli anni gia' finiti;
la decisione guarda i prossimi 30 giorni di calendario (che si conoscono), gli interessi di oggi e le spese di oggi, e sceglie fra comprare, vendere e stare fermi."""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar
NCAS = 22


def lavorativi(inizio="1999-01-04", fine=None) -> pd.DatetimeIndex:
    fine = fine or (ar.FINE + pd.Timedelta(days=75)); g = pd.bdate_range(inizio, fine); return g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]


def casella(g: pd.DatetimeIndex) -> np.ndarray:
    """0-10 = dall'undicesimo all'ultimo giorno del mese contando dalla fine, 11-21 = dal primo all'undicesimo (o oltre) contando dall'inizio."""
    s = pd.Series(1, g); m = [g.year, g.month]; da = s.groupby(m).cumsum().to_numpy(); n = s.groupby(m).transform("sum").to_numpy(); fi = da - n - 1
    return np.where(fi >= -11, fi + 11, np.minimum(da, 11) + 10)


def cambi(g) -> pd.DataFrame:
    """Valore di ogni valuta in euro (logaritmo), un prezzo al giorno alle 14:15 di Francoforte."""
    l = -np.log(ar.cambi_bce()); l["EUR"] = 0.0; return l.reindex(g[g <= ar.FINE], method="ffill")


def unita(coppie, g=None):
    """Rendimenti in unita' di volatilita' passata, per coppia (verso della coppia: sale se sale la prima valuta)."""
    g = lavorativi() if g is None else g; l = cambi(g); r = pd.DataFrame({p: l[p[:3]] - l[p[3:]] for p in coppie}).diff().clip(-.04, .04)
    v = np.sqrt((r ** 2).ewm(span=120, min_periods=60).mean()).shift(1).clip(lower=.0008); return (r / v).clip(-4, 4), v


def profilo(z, cas, ncas, anni, nucleo, ritira=0.0, dal=1999, vita=None):
    """Attesa per casella (in volatilita' al giorno) per ogni anno, imparata solo dagli anni prima. nucleo = pesi delle caselle vicine; ritira = giorni finti a zero; vita = anni di mezza vita."""
    out = {}
    for y in anni:
        k = np.asarray((z.index.year < y) & (z.index.year >= dal)); x = z[k]; x = (x - x.mean()).to_numpy(); q = cas[:len(z)][k]; w = np.ones(len(x)) if not vita else .5 ** ((y - 1 - z.index.year[k].to_numpy()) / vita)
        ok = ~np.isnan(x); S = np.zeros((ncas, x.shape[1])); N = S.copy()
        for j in range(ncas): m = q == j; S[j] = np.nansum(x[m] * w[m, None], 0); N[j] = (ok[m] * w[m, None]).sum(0)
        R = len(nucleo) // 2; Sl = sum(nucleo[d + R] * np.roll(S, -d, 0) for d in range(-R, R + 1)); Nl = sum(nucleo[d + R] * np.roll(N, -d, 0) for d in range(-R, R + 1))
        mu = Sl / np.maximum(Nl + ritira, 1); mu[:, ok.sum(0) < 750] = 0; out[y] = mu
    return out


def decidi(att, costo, interessi_l, interessi_s, pos0, orizzonte):
    """att[h, a] attese di prezzo dei prossimi giorni (frazione), costo per ogni cambio di una unita', interessi per verso; restituisce la posizione migliore adesso (-1, 0, 1)."""
    st = np.array([-1, 0, 1]); V = np.zeros((3, att.shape[1]))
    for h in range(orizzonte - 1, -1, -1):
        g = np.stack([-att[h] + interessi_s, np.zeros(att.shape[1]), att[h] + interessi_l]); U = g + V                    # tenere lo stato s nel giorno h
        if h == 0: break
        V = np.max(U[:, None, :] - np.abs(st[:, None] - st[None, :])[:, :, None] * costo[None, None, :], axis=0)
    U = U - np.abs(st[:, None] - pos0[None, :]) * costo[None, :]; return st[np.argmax(U, axis=0)], np.max(U, axis=0) - U[1]
