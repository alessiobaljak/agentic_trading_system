"""Prova 96, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: V4 (soglia: volatilita' a 21 giorni dello SPY sopra l'80 percentile dei 1.000 giorni prima = contanti, altrimenti SPY).
Importa prova.py SENZA modificarlo (carica, apertura_corretta, segnale_soglia, PESO, posizioni, serie_conto): cambia solo la fine dei dati (copie Yahoo di SPY e TLT fino all'11/12/2026 in dati/chiuso_g1_alias/)
e i contanti (chiuso_g1.contanti). I segnali sono quelli di fine mese da dicembre 2015 a novembre 2026 (il segnale di dicembre 2024 vale per il 2025, come scritto nel codice della prova; dicembre 2026
non ha ancora il suo ultimo giorno di borsa e non e' un segnale: scelta fatta prima dei numeri). La serie si rifa dal 4/1/2016 e si misura dal 2/1/2025. Serie sul conto con i contanti dentro: oltre i contanti = serie - contanti.
Lancio: python3 -m stock.ricerca.prova_096.chiuso_2025_2026"""
from __future__ import annotations

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo_b as gb

NOME = "V4"
VERSIONE = "V4 (soglia di volatilita' senza modello)"


def main() -> None:
    gb.apri(96)                                   # prima di leggere qualunque dato dal 2025 (e prima di importare prova.py)
    from stock.ricerca.prova_096 import prova as P
    g.alias("SPY.csv", "SPY", "Adj Close")
    g.alias("p61_yahoo_TLT.csv", "TLT", "AdjClose")
    P.DATI = g.ALIAS
    P.contanti_giornalieri = g.contanti
    spy, tlt = P.carica()
    cal = spy.index
    r = spy["Adj Close"].pct_change().to_numpy(float)
    tl = tlt.reindex(cal)
    assert not tl["AdjClose"].reindex(cal[cal >= "2015-01-01"]).isna().any(), "TLT ha giorni mancanti"
    adjs = spy["Adj Close"]
    aS, aT = P.apertura_corretta(spy, "Adj Close"), P.apertura_corretta(tl, "AdjClose")
    rn = np.column_stack([(aS / adjs.shift(1) - 1).to_numpy(), (aT / tl["AdjClose"].shift(1) - 1).to_numpy()])
    ri = np.column_stack([(adjs / aS - 1).to_numpy(), (tl["AdjClose"] / aT - 1).to_numpy()])
    c_all = g.contanti(cal)
    per = cal.to_period("M")
    T0 = [int(np.flatnonzero(per == m)[-1]) for m in pd.unique(per) if pd.Period(P.PRIMO_SEGNALE, "M") <= m <= pd.Period("2026-11", "M")]
    j0 = int(np.flatnonzero(cal >= P.INIZIO)[0])
    assert T0[0] == j0 - 1 and cal[T0[0]] == pd.Timestamp("2015-12-31")
    seg = {t0: P.segnale_soglia(r, t0) for t0 in T0}
    p = P.posizioni(cal, seg, P.PESO[NOME])[j0:]
    idx = cal[j0:]
    xv, costo, ordini = P.serie_conto(p, rn[j0:], ri[j0:], c_all.to_numpy(float)[j0:], np.zeros(2))
    x = pd.Series(xv, index=idx)
    vecchia = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)[NOME].dropna()
    com = vecchia.index.intersection(x.index)
    dif = (vecchia[com] - x[com]).abs()
    posiz = pd.Series(p[:, 0] != 0, index=idx)
    nota = (f"dati Yahoo (SPY, TLT) fino all'11/12/2026; confronto con la serie salvata sul 2016-2024: {len(com)} giorni, scarto massimo {dif.max():.2e}, giorni con scarto sopra 1e-6: {int((dif > 1e-6).sum())}; "
            f"segnali di fine mese: {len(T0)} (dicembre 2015 - novembre 2026); cambi di posizione nel 2025-2026: {int(ordini[idx >= g.INI].sum())}; tipo C0 (contanti dentro, tolti ogni giorno)")
    riga = gb.misura(x, 96, VERSIONE, P.QUI, "C0", spy=g.spy_rend(), nota=nota, pos=posiz)
    g.scrivi_md(riga, P.QUI, "Codice della prova importato (`carica`, `segnale_soglia`, `PESO`, `posizioni`, `serie_conto`, variante 4): ultimo giorno di borsa del mese, dopo la chiusura, volatilita' a 21 giorni dello SPY contro "
                "l'80 percentile dei 1.000 giorni prima; sopra = contanti, sotto = SPY; il cambio conta se lo stesso peso esce 2 giorni di fila; ordine all'apertura del giorno dopo; commissione 0,05% + scarto 0,01% sullo SPY, "
                "solo quando la posizione cambia; contanti DTB3 sulla parte non investita. Dicembre 2026 non e' un segnale (mese non finito). Giorni con posizione = giorni con lo SPY in portafoglio.")
    print({k: riga[k] for k in ("giorni", "sharpe_oltre_contanti", "annuo_conto", "discesa_max", "anno_2025", "anno_2026", "spy_sharpe_oltre_contanti", "spy_anno_2025", "spy_anno_2026", "giorni_con_posizione")})
    print(nota)


if __name__ == "__main__":
    main()
