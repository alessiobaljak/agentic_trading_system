"""Quanto avrebbe speso F5 dal 2021 a oggi aspettando il prezzo (ordine limite per un'ora, poi a mercato) contro comprando subito a mercato (il proprietario,
22 dicembre 2026: «stavamo parlando di spese aspettando prezzo vs comprando subito», «dal 2021 ad oggi»).

È una misura dell'esecuzione di una strategia già in corso, non una prova nuova: gli stessi pesi e la stessa regola della prova 56 (`cinquantaseiesima.costo_limite`, il
metodo del bot), al 300% su tutto il periodo, con le candele a 1 ora dell'archivio di Binance; anche il 2025-2026 per la richiesta del proprietario (F5 su quel periodo
è già stata aperta: prove 223, 278 e 283). Uso: python3 -m research.miglioramenti.misure_f5.f5_limite_o_mercato
"""
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import cinquantaseiesima as cs
from research.programma6 import cinquantunesima as cu
from research.programma6 import esecuzione as es
from research.programma6 import ottava as ot
from research.programma6 import seconda as sc
from research.programma6 import sesta as se
from research.programma6 import terza as te
from research.programma6 import ventiquattresima as vq

QUI = Path(__file__).resolve().parent
LEVA = 1.5                                        # i pesi della ricerca sono al 200%


def una(x):
    s, a_mercato, righe = x
    b, out = es.ore_di(s), []
    if not b.empty:
        b = b[~b.index.duplicated()]
    for lun, dw in righe:
        ora = lun * 24
        c, preso, dato = a_mercato, None, False
        if not b.empty and ora in b.index and ora + 1 in b.index and np.isfinite(b.loc[[ora, ora + 1], ["open", "high", "low"]].to_numpy()).all():
            c, preso = cs.costo_limite(b.at[ora, "open"], b.at[ora, "high"], b.at[ora, "low"], b.at[ora + 1, "open"], dw > 0, a_mercato)
            dato = True
        out.append((lun, s, dw, a_mercato, c, preso, dato))
    return out


def main():
    pan = sc.pannello()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    W = LEVA * vq.pesi_banda(np.where(np.isfinite(sig), -se.funding_7(pan, lun), np.nan), ps["U"], sig)
    D, costo = cu.variazioni(W, ps["R"]), sc.costi_moneta(ps["simboli"])
    lavori = []
    for j in np.flatnonzero(np.abs(D).sum(axis=0) > 0):
        r = [(int(ps["lunedi"][w]), float(D[w, j])) for w in np.flatnonzero(np.abs(D[:, j]) > 1e-9) if ps["lunedi"][w] >= se.INIZIO]
        if r:
            lavori.append((ps["simboli"][j], float(costo[j]), r))
    with ProcessPoolExecutor() as ex:
        righe = [y for x in ex.map(una, lavori, chunksize=4) for y in x]
    d = pd.DataFrame(righe, columns=["lunedi", "moneta", "variazione", "u_mercato", "u_limite", "preso", "dato"])
    d["mercato"], d["limite"] = d.variazione.abs() * d.u_mercato, d.variazione.abs() * d.u_limite
    d["data"] = pd.to_datetime(d.lunedi, unit="D")
    sett = d.groupby("data")[["mercato", "limite"]].sum()
    sett.to_csv(QUI / "f5_limite_o_mercato_settimane.csv")
    con = d[d.dato]
    anni = d.groupby(d.data.dt.year)[["mercato", "limite"]].sum()
    diff = sett.mercato - sett.limite                       # positivo = aspettare fa risparmiare
    out = {"dal": str(sett.index[0].date()), "al": str(sett.index[-1].date()), "lunedi": len(sett), "ordini": len(d), "senza_candele": int((~d.dato).sum()),
           "eseguiti_al_limite": float((con.preso == True).mean()),                                                                   # noqa: E712
           "somma_mercato": float(sett.mercato.sum()), "somma_limite": float(sett.limite.sum()),
           "lunedi_in_cui_aspettare_conviene": int((diff > 0).sum()), "peggiori": {str(k.date()): float(v) for k, v in diff.nsmallest(8).items()},
           "migliori": {str(k.date()): float(v) for k, v in diff.nlargest(5).items()}, "anni": {int(a): {"mercato": float(x.mercato), "limite": float(x.limite)} for a, x in anni.iterrows()},
           "saldo_mercato_su_limite": float(np.prod(1 - diff)), "t": float(diff.mean() / diff.std() * np.sqrt(len(diff))),
           "presi_costo": float(con[con.preso == True].limite.sum()), "mancati_costo": float(con[con.preso == False].limite.sum()),     # noqa: E712
           "mancati_a_mercato_subito": float(con[con.preso == False].mercato.sum())}                                                     # noqa: E712
    (QUI / "f5_limite_o_mercato.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    print(sett.tail(6).mul(100).round(3).to_string())


if __name__ == "__main__":
    main()
