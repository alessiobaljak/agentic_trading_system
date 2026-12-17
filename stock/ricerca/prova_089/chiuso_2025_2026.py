"""Prova 89, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: V2 (QQQ, rottura dell'area di rumore, lungo e corto, stop su banda e VWAP).
Importa prova.py SENZA modificarlo (carica_minuti, validita, matrice_sigma, esegui, serie_netta): cambia solo la fine dei dati.
Minuti di QQQ da Alpaca (stessi blocchi di 3 mesi della prova, seduta 09:30-15:59, gia' scaricati in dati/alpaca_QQQ_1Min_*): dal 2016 all'11/12/2026 con `dc.barre_alpaca` (la fine dei dati si sposta con vault.FINE_SVILUPPO).
La serie si rifa dal 1/2/2016 e si misura dal 2/1/2025; SPY tenuto = Yahoo (chiuso_g1.spy_rend); contanti = chiuso_g1.contanti.
Tipo E (in giornata, chiusa ogni sera: serie gia' oltre i contanti). I giorni che la prova esclude (mezze sedute, minuti mancanti) non hanno rendimento: la misura principale e' sui giorni della serie, con lo SPY sugli stessi giorni
(come nella prova); accanto, scritta prima di vedere i numeri, la stessa misura sui 488 giorni con zero nei giorni esclusi e lo SPY su tutti i 488.
Lancio: python3 -m stock.ricerca.prova_089.chiuso_2025_2026"""
from __future__ import annotations

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo_b as gb
from stock.ricerca import chiuso_gruppo1 as cg

VERSIONE = "V2 (QQQ, area di rumore, lungo e corto, stop su banda e VWAP)"


def blocchi_nuovi():
    for a in range(2016, 2027):
        for m in (1, 4, 7, 10):
            ini = pd.Timestamp(a, m, 1)
            fin = min(ini + pd.DateOffset(months=3), pd.Timestamp("2026-12-12"))
            if ini < fin:
                yield ini.strftime("%Y-%m-%d"), fin.strftime("%Y-%m-%d")


def main() -> None:
    gb.apri(89)                                   # prima di leggere qualunque dato dal 2025 (e prima di importare prova.py)
    cg.attiva()                                   # dc.barre_alpaca esteso (cache dei blocchi gia' scaricati) e fine dei dati all'11/12/2026
    from stock.ricerca.prova_089 import prova as P
    P.blocchi = blocchi_nuovi
    d = P.carica_minuti("QQQ")
    t = P.validita(d)
    sig = P.matrice_sigma(d, t["valido"].to_numpy())
    giorni, ops = P.esegui(d, t, sig, P.Param(), inizio=P.INIZIO, fine="2026-12-11")
    x = P.serie_netta(giorni, ops)
    sh_sv = pd.read_csv(P.QUI / "varianti.csv")
    sh_sv = float(sh_sv.loc[sh_sv["variante"] == "V2", "sharpe_oltre_contanti"].iloc[0])
    c_all = g.contanti(x.index)
    vecchio_sh = P.E.sharpe(x[x.index <= "2024-12-31"])
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    posiz = pd.Series(False, index=x.index)
    posiz.loc[ops["data"].to_numpy()] = True
    # accanto: tutti i 488 giorni di borsa (giorni esclusi dalla prova = zero, in contanti), SPY su tutti
    spy = g.spy_rend()
    cal = spy.index[(spy.index >= g.INI) & (spy.index <= g.FIN)]
    x488 = xc.reindex(cal).fillna(0.0)
    c488 = g.contanti(cal)
    m488 = g._m(x488, c488, "E")
    s488 = g._m(spy.reindex(cal), c488, "C0")
    escl = [str(v.date()) for v in cal.difference(xc.index)]
    nota = (f"minuti Alpaca QQQ fino all'11/12/2026; serie rifatta dal 2016: Sharpe sul 2016-2024 {vecchio_sh:.3f} contro {sh_sv:.3f} di varianti.csv (la serie giornaliera di V2 non era salvata); "
            f"giorni della serie nel periodo: {len(xc)} su {len(cal)} (esclusi: {', '.join(escl) if escl else 'nessuno'}); operazioni nel periodo: {int((ops['data'] >= g.INI).sum())}; "
            f"accanto, su tutti i {len(cal)} giorni con zero nei giorni esclusi: Sharpe {m488['sharpe_oltre_contanti']:.3f}, 2025 {m488['anno_2025']*100:.1f}%, 2026 {m488['anno_2026']*100:.1f}%, discesa {m488['discesa_max']*100:.1f}%; "
            f"SPY su tutti i {len(cal)} giorni: Sharpe {s488['sharpe_oltre_contanti']:.3f}, 2025 {s488['anno_2025']*100:.1f}%, 2026 {s488['anno_2026']*100:.1f}%")
    riga = gb.misura(xc, 89, VERSIONE, P.QUI, "E", spy=spy, nota=nota, pos=posiz)
    for k, v in (("sharpe_488", m488["sharpe_oltre_contanti"]), ("anno_2025_488", m488["anno_2025"]), ("anno_2026_488", m488["anno_2026"]), ("discesa_488", m488["discesa_max"]),
                 ("spy_sharpe_488", s488["sharpe_oltre_contanti"]), ("spy_anno_2025_488", s488["anno_2025"]), ("spy_anno_2026_488", s488["anno_2026"]), ("giorni_488", len(cal))):
        riga[k] = v
    pd.DataFrame([riga]).to_csv(P.QUI / "risultati" / "chiuso_2025_2026.csv", index=False)
    g.scrivi_md(riga, P.QUI, "Codice della prova importato (`carica_minuti`, `validita`, `matrice_sigma`, `esegui`, `serie_netta`, variante 2 = QQQ): banda di rumore a 14 giorni, controllo ogni 30 minuti 10:00-15:30, "
                "ordine all'apertura della barra del controllo, stop su banda e VWAP, uscita alle 15:59; costi 0,01% per lato + tassa SEC. Tipo E (in giornata). SPY 'tenuto' = sugli stessi giorni della serie (come la prova). "
                f"Accanto sui {len(cal)} giorni (zero nei giorni esclusi): Sharpe {m488['sharpe_oltre_contanti']:.2f}, 2025 {m488['anno_2025']*100:.1f}%, 2026 {m488['anno_2026']*100:.1f}%; SPY {s488['sharpe_oltre_contanti']:.2f}, {s488['anno_2025']*100:.1f}%, {s488['anno_2026']*100:.1f}%.")
    print({k: riga[k] for k in ("giorni", "sharpe_oltre_contanti", "annuo_conto", "discesa_max", "anno_2025", "anno_2026", "spy_sharpe_oltre_contanti", "spy_anno_2025", "spy_anno_2026", "giorni_con_posizione", "sharpe_488", "spy_sharpe_488")})
    print(nota)


if __name__ == "__main__":
    main()
