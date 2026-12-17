"""Prova 81, periodo chiuso 2025-2026 (17 dicembre 2026). Versione fissata: V5_carry_grande (lunghe le 2 valute col tasso piu' alto, vendute le 2 col piu' basso, solo con 2 punti di differenza).
Importa prova.py e scarica.py SENZA modificarli: sposta solo la fine dei dati (vault, URL di FRED, secondo estremo di Yahoo) all'11 dicembre 2026 e la cartella dei file
(dati/chiuso_c_alias: fondi, dividendi e tassi scaricati di nuovo con le stesse fonti: Yahoo «Mozilla/5.0» e FRED con curl). Contanti: DTB3 (chiuso_g1.contanti).
La serie si rifa dall'inizio (aprile 2007) e si misura dal 2/1/2025. Lancio: python3 -m stock.ricerca.prova_081.chiuso_2025_2026"""
from __future__ import annotations

import subprocess
import time

import numpy as np
import pandas as pd
import requests

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo_b as b
from stock.ricerca.chiuso_gruppo_c import alias_base, scrivi_md_finale
from stock.ricerca.prova_081 import prova as P
from stock.ricerca.prova_081 import scarica as S

NUM = 5
VERSIONE = "V5_carry_grande"


def _yahoo_est(s: str):
    """Identica a scarica._yahoo tranne il secondo estremo: 12 dicembre 2026."""
    p1 = int(pd.Timestamp("2006-01-01", tz="UTC").timestamp())
    p2 = int(pd.Timestamp("2026-12-12", tz="UTC").timestamp())
    r = requests.get(S.URL_YAHOO.format(s=s), params={"period1": p1, "period2": p2, "interval": "1d", "events": "div,splits"}, headers=S.AGENTE, timeout=60)
    r.raise_for_status()
    res = r.json()["chart"]["result"][0]
    q, adj = res["indicators"]["quote"][0], res["indicators"]["adjclose"][0]["adjclose"]
    tz = res["meta"]["exchangeTimezoneName"]
    ora = pd.to_datetime(res["timestamp"], unit="s", utc=True).tz_convert(tz).tz_localize(None).normalize()
    d = pd.DataFrame({"Open": q["open"], "High": q["high"], "Low": q["low"], "Close": q["close"], "AdjClose": adj, "Volume": q["volume"]}, index=ora)
    d.index.name = "Date"
    d = d[~d.index.duplicated()].dropna(subset=["Close"]).sort_index()
    dv = res.get("events", {}).get("dividends", {})
    div = pd.Series({pd.to_datetime(v["date"], unit="s", utc=True).tz_convert(tz).tz_localize(None).normalize(): v["amount"] for v in dv.values()}, dtype=float).sort_index()
    div.index.name = "Date"
    return d, div


def _scarica_tutto() -> None:
    """Fondi e dividendi: scarica._yahoo (cambiato solo il secondo estremo). Tassi e VIX: FRED con curl, stessa fonte della prova, con l'aiuto gia' scritto
    chiuso_gruppo_b.fred_curl (curl --http1.1 con nuovi tentativi: il curl semplice della prova cade su FRED con «HTTP/2 stream not closed cleanly»);
    stesso formato di file di scarica.fred (indice Date, una colonna col nome della serie, dal 2005-01-01)."""
    for s in S.FONDI:
        S.fondo(s)
    for s in list(S.TASSI.values()) + [x for x in S.ALTRE if x != "DTB3"]:
        b.fred_curl(s, S.DATI / f"p81_fred_{s}.csv", inizio="2005-01-01", nome_colonna=s)


def main() -> None:
    al = alias_base()
    S.DATI = al; P.DATI = al
    S._yahoo = _yahoo_est
    S.URL_FRED = S.URL_FRED.replace("coed=2024-12-31", "coed=2026-12-11")
    P.contanti_giornalieri = g.contanti
    _scarica_tutto()
    M, cal, tassi, vix, gcl, reb = P.preparazione()
    W = P.pesi_variante(NUM, tassi, vix, cal, gcl)
    xs, D = P.simula(M, W, reb, dettaglio=True)
    idx = cal[reb[0]:]
    x = pd.Series(np.asarray(xs)[:, 0], index=idx)
    vecchia = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)[f"V{NUM}"].dropna()
    com = vecchia.index.intersection(x.index); com = com[com <= "2024-12-30"]
    scarto = float((vecchia[com] - x[com]).abs().max()); corr = float(np.corrcoef(vecchia[com], x[com])[0, 1])
    posiz = pd.Series(np.abs(D['pnl']).sum(axis=1) > 0, index=idx)   # giorni con almeno una gamba aperta (guadagno o perdita sul prezzo diversi da zero)
    nota = (f"serie rifatta dal 2007 e misurata dal 2/1/2025; scarto massimo dalla serie salvata sul 2007-2024 {scarto:.2e} (correlazione {corr:.5f}); ultimi tassi disponibili: "
            + ", ".join(f"{c} {tassi[c].dropna().index[-1].date()}" for c in tassi.columns) + "; tipo C1 (interessi dentro; tolti i contanti di ogni giorno)")
    riga = b.misura(x, 81, VERSIONE, P.QUI, "C1", spy=g.spy_rend(), nota=nota, pos=posiz)
    scrivi_md_finale(riga, P.QUI, "Codice della prova importato (`prova.preparazione`, `pesi_variante`, `simula`): ogni mese la classifica dei sei tassi a 3 mesi (AUD, GBP, CAD, EUR, CHF, JPY), lunghe le 2 col tasso piu' alto e vendute le 2 col piu' basso, "
                     "solo se la differenza supera 2 punti; fondi CurrencyShares; ordine all'apertura del primo giorno dopo; costi e prestito come nella prova. Dati scaricati di nuovo con le stesse fonti fino all'11/12/2026.")
    print({k: riga[k] for k in ("giorni", "sharpe_oltre_contanti", "annuo_conto", "discesa_max", "giorni_in_guadagno", "giorni_con_posizione", "anno_2025", "anno_2026")})
    print(nota)


if __name__ == "__main__":
    main()
