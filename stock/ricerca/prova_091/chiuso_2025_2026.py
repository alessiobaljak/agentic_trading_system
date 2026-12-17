"""Prova 91, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: V1 (colleghi dello stesso settore, SIC a 3 cifre, verso «con», soglia 5%, uscita prima dei conti del collega, max 25 giorni).
Importa prova.py SENZA modificarlo (Mondo, eventi, intervalli, simula): cambia solo la fine dei dati.
  * caricatori comuni estesi all'11/12/2026 con chiuso_gruppo1.attiva() (stesse fonti: Alpaca per universo e prezzi, prezzi in dati/chiuso_giornalieri_universo_500.csv.gz);
  * SPY Yahoo fino all'11/12/2026 e comunicati 8-K voce 2.02 fino all'11/12/2026 (dati/chiuso_p22_sec/, scaricati da prova_022/scarica_sec.py) in una cartella alias (dati/chiuso_p91_alias/, link ai file);
  * carica_comunicati: stessa funzione di prova.py con DUE sole differenze, il limite «filed > 2024-12-31» diventa «filed > 2026-12-11» (il filtro e' scritto dentro la funzione) e la cartella dei file;
  * contanti: chiuso_g1.contanti.
Scelta fatta PRIMA di vedere i numeri: la serie e' rifatta dal 2016 e misurata dal 2/1/2025; tipo E come in CHIUSO_TUTTE.md = serie sul conto meno i contanti di ogni giorno (in pari, gia' oltre i contanti).
Lancio: python3 -m stock.ricerca.prova_091.chiuso_2025_2026"""
from __future__ import annotations

import gzip
import json
import os

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import chiuso_gruppo_b as gb
from stock.ricerca import chiuso_misure_a as cm

VERSIONE = "V1 (con, soglia 5%, SIC a 3 cifre, uscita prima dei conti del collega)"


def alias_p91(dati) -> "os.PathLike":
    al = dati / "chiuso_p91_alias"
    al.mkdir(exist_ok=True)
    for nome, dest in (("SPY.csv", g.ALIAS / "SPY.csv"), ("giornalieri_universo_500.csv.gz", dati / "chiuso_giornalieri_universo_500.csv.gz"),
                       ("sec_sic.csv", dati / "sec_sic.csv"), ("p22_sec", dati / "chiuso_p22_sec")):
        link = al / nome
        if not link.exists():
            os.symlink(dest, link)
    return al


def main() -> None:
    gb.apri(91)                                   # prima di leggere qualunque dato dal 2025 (e prima di importare prova.py)
    cg.attiva()
    g.alias("SPY.csv", "SPY", "Adj Close")
    from stock.ricerca.prova_091 import prova as P
    P.DATI = alias_p91(P.dc.DATI)
    P.contanti_giornalieri = g.contanti

    def carica_comunicati(ciks: set) -> dict:       # identica a prova.carica_comunicati, salvo il limite 2024-12-31 -> 2026-12-11
        out = {}
        for cik in ciks:
            f = P.DATI / "p22_sec" / f"sub_{cik:010d}.json.gz"
            if not f.exists():
                continue
            righe = json.loads(gzip.open(f, "rt").read())
            lista = []
            for modulo, voci, filed, acc, _num in righe:
                if modulo != "8-K" or "2.02" not in voci.split(",") or filed > "2026-12-11":
                    continue
                lista.append((P.data_reazione(acc, filed), P.data_accettazione_ny(acc)))
            if lista:
                out[cik] = P.pulisci(lista)
        return out
    P.carica_comunicati = carica_comunicati

    M = P.Mondo()
    cal = M.cal
    c_all = g.contanti(cal)
    c = c_all.to_numpy(float)
    c_s = c_all.iloc[1:]
    ev5 = P.eventi(M, 0.05)
    ci, ei, xi, wi, info, _ = P.intervalli(M, ev5, "V1", False)
    s = P.simula(M, ci, ei, xi, wi, c)
    x = s["x"] - c_s                                 # in pari: oltre i contanti
    vecchia = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["oltre_contanti_V1"].dropna()
    com = vecchia.index.intersection(x.index)
    dif = (vecchia[com] - x[com]).abs()
    H = s["H"]
    posiz = pd.Series(np.abs(H[1:, :-1]).sum(1) > 1e-12, index=x.index)
    ev_chiuso = [e for e in ev5 if cal[e["R"]] >= g.INI]
    ev_con = sum(1 for k, e in enumerate(ev5) if cal[e["R"]] >= g.INI and info[k]["n"] > 0)
    nota = (f"dati Alpaca (universo e prezzi), Yahoo (SPY), SEC 8-K voce 2.02 fino all'11/12/2026; confronto con la serie salvata sul 2016-2024: {len(com)} giorni, scarto massimo {dif.max():.2e}, "
            f"giorni con scarto sopra 1e-6: {int((dif > 1e-6).sum())}, correlazione {np.corrcoef(vecchia[com], x[com])[0, 1]:.4f}, Sharpe salvata {cm.sharpe(vecchia[com]):.3f} / rifatta {cm.sharpe(x[com]):.3f} (prezzi Alpaca riscaricati nel 2026: 105 simboli in piu', 5 in meno, ritocchi di arrotondamento; prove esattamente riproducibili con i vecchi file: scarto 1e-16); eventi con |A|>=5% con reazione dal 2/1/2025: {len(ev_chiuso)}, con colleghi: {ev_con}; "
            f"ordini totali {s['ordini']}; giorni tetto {s['giorni_tetto']}")
    riga = gb.misura(x, 91, VERSIONE, P.QUI, "E", spy=g.spy_rend(), nota=nota, pos=posiz)
    g.scrivi_md(riga, P.QUI, "Codice della prova importato (`Mondo`, `eventi`, `intervalli`, `simula`, variante 1): quando una societa' dell'universo da' i conti e il suo rendimento contro lo SPY e' di almeno 5% (in valore assoluto), "
                "si entra all'apertura del giorno dopo sui colleghi dello stesso SIC a 3 cifre che non hanno ancora dato i conti (stesso verso), 5% del capitale per evento, coperto con lo SPY; "
                "uscita alla chiusura del giorno prima dei conti del collega (max 25 giorni); costi 0,01% per lato + scarto + tassa SEC, prestito 2% sui titoli e 1% sullo SPY. Tipo E: serie = sul conto - contanti. "
                "Il codice e' quello della prova, nessuna regola del bordo cambiata.")
    print({k: riga[k] for k in ("giorni", "sharpe_oltre_contanti", "annuo_conto", "discesa_max", "anno_2025", "anno_2026", "spy_sharpe_oltre_contanti", "spy_anno_2025", "spy_anno_2026", "giorni_con_posizione")})
    print(nota)


if __name__ == "__main__":
    main()
