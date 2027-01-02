"""Revisione prova 87, ricetta 1: il programma CONGELATO con il futuro rovinato. Dopo un giorno T si sostituiscono a caso le quote dei fondi dal secondo giorno lavorativo prima di T escluso,
i prezzi delle 8:05 da T in poi e i cambi ufficiali da T in poi: le posizioni volute fino a T compreso devono restare identiche. Non scrive niente nella cartella della prova.
   FOREX_GIUDIZIO=87 python3 -m forex.revisioni.repro.p087_futuro"""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_087 import base, flussi, impara, prezzi, ricette, segnali

vero_fondo, vero_ore, vero_bce = flussi.fondo, prezzi.ore, ar.cambi_bce; r = np.random.default_rng(87)


def pulisci():
    for f in (segnali.giorni_di_borsa, base.bce, base.lavorativi, base.fondi): f.cache_clear()


def prova(T, limite):
    def fondo(n):
        d = vero_fondo(n).copy(); k = d.index > limite; d.loc[k, "quote"] = d.loc[k, "quote"].ffill().bfill() * np.exp(r.normal(0, .3, k.sum())); return d
    def ore(c): d = vero_ore(c).copy(); k = d.index >= T; d.loc[k] = d.loc[k] * np.exp(r.normal(0, .05, (k.sum(), 1))); return d
    def bce(): d = vero_bce().copy(); k = d.index >= T; d.loc[k] = d.loc[k] * np.exp(r.normal(0, .05, (k.sum(), d.shape[1]))); return d
    flussi.fondo, prezzi.ore, ar.cambi_bce = fondo, ore, bce; pulisci(); w = ricette.voluto(1); flussi.fondo, prezzi.ore, ar.cambi_bce = vero_fondo, vero_ore, vero_bce; pulisci(); return w


if __name__ == "__main__":
    w0 = ricette.voluto(1)
    for t in ("2018-06-13", "2020-12-31", "2021-01-04", "2021-09-08", "2022-03-10", "2022-12-29", "2023-11-15", "2024-04-03", "2024-12-27"):
        T = pd.Timestamp(t); g = base.lavorativi(); i = g.searchsorted(T, side="right") - 1; limite = g[i - 2] if g[i] == T else g[i - 2]                # ultimo giorno il cui dato e' gia' noto alle 8:05 di T
        ammessi = pd.bdate_range(limite, T); k = base.noto_dal(ammessi); limite = ammessi[np.asarray(k <= T)].max()
        w = prova(T, limite); d = (w - w0).abs().max(axis=1); primo = d.index[d > 1e-12]; print(t, "ultimo flusso noto", limite.date(), "| differenza fino a T", float(d[:T].max()), "| primo giorno che cambia", primo[0].date() if len(primo) else None, flush=True)
