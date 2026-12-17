"""Prova 88, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: V3 (IEF lungo dalla chiusura di T-3 alla chiusura di T0, contanti il resto).
Importa prova.py SENZA modificarlo: cambia solo la fine dei dati (copie Yahoo di IEF, TLT, SPY fino all'11/12/2026 in dati/chiuso_g1_alias/) e i contanti (chiuso_g1.contanti).
Scelta fatta PRIMA di vedere i numeri: dicembre 2026 (dati all'11) non ha ancora il suo ultimo giorno di borsa, quindi la finestra di dicembre non e' un evento (come nelle prove 45 e 85);
i giorni dall'1 all'11 dicembre restano in serie in contanti. Tipo E come in CHIUSO_TUTTE.md: la serie di prova.py e' sul conto (contanti dentro quando fuori), quindi si passa alla misura la serie GIA' oltre i contanti (x - contanti del giorno, la stessa formula di prova.py);
annuo, discesa e anni sul conto restano quelli di x (E: conto = serie + contanti).
Lancio: python3 -m stock.ricerca.prova_088.chiuso_2025_2026"""
from __future__ import annotations

import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo_b as gb

NOME = "V3"
VERSIONE = "V3 (IEF negli ultimi 3 giorni del mese)"


def main() -> None:
    gb.apri(88)                                   # prima di leggere qualunque dato dal 2025 (e prima di importare prova.py)
    from stock.ricerca.prova_088 import prova as P
    g.alias("p28_yahoo_IEF.csv", "IEF", "AdjClose")
    g.alias("p28_yahoo_TLT.csv", "TLT", "AdjClose")
    g.alias("SPY.csv", "SPY", "Adj Close")
    P.DATI = g.ALIAS
    P.contanti_giornalieri = g.contanti
    cal, rr, rc = P.carica()
    n = len(cal)
    c = g.contanti(cal)
    fin = [(a, b) for a, b in P.finestre(NOME, cal) if b < n - 1]       # esclude dicembre 2026 (T0 = ultima riga = 11/12, mese non finito)
    pos = P.posizione(fin, n)
    s = P.simula(pos, rr["IEF"], c)
    x = s["x"]
    vecchia = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["V3_sul_conto"].dropna()
    com = vecchia.index.intersection(x.index)
    dif = (vecchia[com] - x[com]).abs()
    posiz = pd.Series(pos[1:] != 0, index=x.index)
    n_fin = sum(1 for a, b in fin if cal[b] >= g.INI)
    nota = (f"dati Yahoo (IEF, TLT, SPY) fino all'11/12/2026; confronto con la serie salvata sul 2002-2024: {len(com)} giorni, scarto massimo {dif.max():.2e}, giorni con scarto sopra 1e-6: {int((dif > 1e-6).sum())}; "
            f"finestre con fine nel 2025-2026: {n_fin} (dicembre 2026 escluso: mese non finito); tipo E applicato alla serie oltre i contanti (x - contanti)")
    riga = gb.misura(x - c.reindex(x.index), 88, VERSIONE, P.QUI, "E", spy=g.spy_rend(), nota=nota, pos=posiz)
    g.scrivi_md(riga, P.QUI, "Codice della prova importato (`carica`, `finestre`, `posizione`, `simula`, variante 3): IEF comprato alla chiusura di T-3 (tre giorni di borsa prima dell'ultimo del mese) e venduto alla chiusura di T0, "
                "contanti DTB3 il resto del tempo; costi 0,01% per lato + tassa SEC sulle vendite. Tipo E sulla serie gia' oltre i contanti (serie sul conto - contanti di ogni giorno). Dicembre 2026 non e' un evento (mese non finito).")
    print({k: riga[k] for k in ("giorni", "sharpe_oltre_contanti", "annuo_conto", "discesa_max", "anno_2025", "anno_2026", "spy_sharpe_oltre_contanti", "spy_anno_2025", "spy_anno_2026", "giorni_con_posizione")})
    print(nota)


if __name__ == "__main__":
    main()
