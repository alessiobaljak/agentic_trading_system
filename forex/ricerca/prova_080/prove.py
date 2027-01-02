"""Prova 080: confronta varianti delle ricette sullo stesso motore di ricette.py (prezzi gia letti tenuti in un file di passaggio). Le varianti si passano da fuori come dizionari."""
import copy, pickle
from forex.ricerca.prova_080 import ricette as R
from forex.ricerca.prova_080.ricette import *
from forex.ricerca import esame as es
FD = ar.DATI / "p080" / f"prezzi_ricette5_{DECISIONE}.pkl"
def dati(rifai=False):
    if rifai or not FD.exists(): pickle.dump(leggi(ORE, [SEGNALE[0], SEGNALE[1]]), open(FD, "wb"))
    return pickle.load(open(FD, "rb"))
def voto(s, n_versioni=1):
    x = s.netto; v = x.to_numpy(); sh = es.sharpe(v); ne = es.giorni_efficaci(v); c = np.cumprod(1 + v); m = (1 + x).groupby([x.index.year, x.index.month]).prod() - 1
    return dict(anno=round((c[-1] ** (260 / len(v)) - 1) * 100, 1), sharpe=round(sh, 2), lordo=round(es.sharpe(s.lordo.to_numpy()), 2), t=round(sh * (ne / 260) ** .5, 2), dd=round((c / np.maximum(1, np.maximum.accumulate(c)) - 1).min() * 100, 1), anni=[round(float(a) * 100, 1) for a in ((1 + x).groupby(x.index.year).prod() - 1)], mesi=round(float((m > 0).mean() * 100)), leva=round(s.leva.mean(), 2), levamax=round(s.leva.max(), 2), costi=round(s.costi.mean() * 26000, 1), notti=round(s.notti.mean() * 26000, 1))
def prova(nome, r, dd, **k): s, op, pe, W, pc = calcola(r, dd, **k); print(f"{nome:34s}", voto(s), flush=True); return s, op, pe, W, pc
