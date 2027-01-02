"""Primo giro del motore intero e confronto con il banco veloce."""
import sys, time, numpy as np, pandas as pd
from forex.ricerca.prova_084.motore84 import conto
from forex.ricerca.prova_084.segnale84 import quote
from forex.ricerca.prova_084.serate import misura
from forex.ricerca import esame


def scheda(nome, r):
    x = r["serie"]; n = esame.giorni_efficaci(x.to_numpy()); sh = esame.sharpe(x); k = (1 + x).cumprod(); a = (1 + x).groupby(x.index.year).prod() - 1; g = r["giorni"]; o = r["ordini"]; giri = o["quota"].sum() / 2
    print(f"{nome:34s} anno={100 * (k.iloc[-1] ** (260 / len(x)) - 1):5.1f} t={sh * np.sqrt(n / 260):5.2f} sharpe={sh:4.2f} disc={100 * (k / k.cummax().clip(lower=1) - 1).min():6.1f} {[round(100 * v, 1) for v in a]} leva={g['leva'].mean():.2f}/{g['leva'].max():.2f} lordo pb={1e4 * g['lordo'].sum() / giri:.1f} spese pb={1e4 * (g['differenza'] + g['scarto'] - g['interessi']).sum() / giri:.1f} ordini={len(o)} mesi={esame.mesi_in_guadagno(x):.0f} peggio={100 * r['minimi'].min() if r['minimi'] is not None else 0:.1f}", flush=True); return x


if __name__ == "__main__":
    V5 = ["EUR", "GBP", "JPY", "CHF", "CAD"]; V7 = ["EUR", "GBP", "AUD", "NZD", "JPY", "CHF", "CAD"]; t = time.time()
    for rischio in (.0075, .01, .0125, .015, .02, .03): scheda(f"5 valute rischio {rischio}", conto(quote(V5, rischio), V5, 19, 4.9, dentro=True))
    for rischio in (.01, .015, .02): scheda(f"7 valute rischio {rischio}", conto(quote(V7, rischio), V7, 19, 4.9, dentro=True))
    scheda("5 valute .0125 spese doppie", conto(quote(V5, .0125), V5, 19, 4.9, mult=2)); scheda("5 valute .0125 senza lotti", conto(quote(V5, .0125), V5, 19, 4.9, lotto=0)); print(round(time.time() - t), "s")
