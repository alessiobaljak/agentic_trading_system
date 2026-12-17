"""Prova 51, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: 12_C_H10_spy (segnale C = media a 20 giorni del rapporto
volume venduto allo scoperto / volume totale (FINRA) meno la media a 120 giorni di 20 giorni prima; si vende il 10% di azioni con punteggio piu' alto e si compra SPY
(forma «spy»), tenuta 10 giorni). Importa prova.py SENZA modificarlo; cambia solo la fine dei dati: file FINRA riscaricati con il codice di scarica.py
(`prova_051/chiuso_scarica.py`, dati/chiuso_p51_finra/, universo esteso), barre Alpaca dell'universo esteso (chiuso_gruppo1) e SPY Alpaca.
Lancio: python3 -m stock.ricerca.prova_051.chiuso_2025_2026"""
from __future__ import annotations

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import chiuso_gruppo_b as gb
from stock.ricerca.dati_comuni import DATI

VERSIONE = "12_C_H10_spy"


def main() -> None:
    gb.apri(51)                                   # prima di leggere qualunque dato dal 2025
    cg.attiva()
    from stock.ricerca.prova_018 import fabbrica as fb
    from stock.ricerca.prova_051 import prova as p
    p.FINRA = DATI / "chiuso_p51_finra"
    pann = fb.Pannello.da_dati()
    spy = pd.Series(pann.spy, index=pann.date).pct_change()
    spy_ret = spy.fillna(0.0)
    Q, info = p.matrice_q(pann)
    cal = pann.date[pann.date >= "2018-08-01"]
    mancanti = [str(d.date()) for d in cal if not (p.FINRA / f"{d:%Y%m%d}.csv.gz").exists()]
    quota_mancanti = len(mancanti) / len(cal)
    mancanti_chiuso = [m for m in mancanti if m >= "2025-01-01"]
    amm = pann.ammessi[pann.date >= "2018-08-01"].sum()
    quota_trovate = int((pann.ammessi & np.isfinite(Q)).sum()) / max(1, int(amm))
    assert quota_mancanti <= 0.03, f"giorni mancanti {quota_mancanti:.1%} sopra il 3%"
    score = p.segnale_per_apertura(p.punteggio(Q, "C"))
    Pa, Pb, prima = p.lati(score, pann)
    r = p.simula_forma(Pa, Pb, prima, 10, "spy", pann, spy_ret)
    x = r["netta"]
    vecchia = pd.read_csv(p.RIS / "serie_nette.csv.gz", index_col=0, parse_dates=True)[VERSIONE].dropna()
    com = vecchia.index.intersection(x.index)
    dif = (vecchia[com] - x[com]).abs()
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    pos = pd.Series(r["esposizione"]).reindex(xc.index) if isinstance(r["esposizione"], pd.Series) else pd.Series(r["esposizione"], index=x.index).reindex(xc.index)
    costo = float(pd.Series(r["costi"]).reindex(xc.index).mean() * 1e4) if isinstance(r["costi"], pd.Series) else float("nan")
    riga = gb.misura(xc, 51, VERSIONE, p.QUI, "E", spy=spy, pos=pos,
                     nota=f"dati FINRA (cdn.finra.org), Alpaca e Yahoo scaricati il 17/12/2026; confronto con la serie salvata sul 2019-2024: {len(com)} giorni, scarto massimo {dif.max():.2e}, "
                          f"giorni con scarto sopra 1e-4: {int((dif > 1e-4).sum())}, correlazione {float(np.corrcoef(vecchia[com], x[com])[0, 1]):.4f}; giorni FINRA mancanti {len(mancanti)} su {len(cal)} "
                          f"({quota_mancanti:.2%}), nel periodo chiuso {len(mancanti_chiuso)}; azioni-giorno ammesse con volume trovato {quota_trovate:.1%}; costo medio {costo:.2f} punti base al giorno")
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`matrice_q`, `punteggio` C, `segnale_per_apertura`, `lati`, `simula_forma`; solo la variante 12): Q = ShortVolume/TotalVolume FINRA; "
                "punteggio C = media a 20 giorni di Q meno la media a 120 giorni di 20 giorni prima; il decimo di azioni (500 piu' scambiate del mese prima) con punteggio piu' alto si vende, "
                "si compra SPY per lo stesso valore, tenuta 10 giorni (coorti sovrapposte); costi 0,05% per lato sulle azioni, 0,01% sullo SPY, tassa SEC, prestito. "
                "Tipo E: lunga sullo SPY e corta sulle azioni per lo stesso valore (in pari), quindi oltre i contanti = serie; conto = serie + contanti. "
                "`prova_076/universo.csv` dice E anche per questa; la lettura C0 e' scritta accanto nel csv (colonne *_lettura_alt).")
    print({k: riga[k] for k in ("sharpe_oltre_contanti", "anno_2025", "anno_2026", "spy_sharpe_oltre_contanti", "spy_anno_2025", "spy_anno_2026", "giorni_con_posizione", "sharpe_lettura_alt", "nota")})


if __name__ == "__main__":
    main()
