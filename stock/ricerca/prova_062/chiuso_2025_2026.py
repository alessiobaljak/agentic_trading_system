"""Prova 62, periodo chiuso 2025-2026 (decisione del proprietario del 17 dicembre 2026): solo V2 (1,25 / 0,75), stesse funzioni di prova.py
(importate, non modificate). Cambia solo la fine dei dati: SPY da Yahoo (chiuso_yahoo_SPY.csv), tassi FRED p6c (fino all'11/12/2026), file FINRA
2025-2026 scaricati con scarica.py (stessa fonte). Lancio: python3 -m stock.ricerca.prova_062.chiuso_2025_2026"""
from __future__ import annotations

import pandas as pd

from stock.ricerca import chiuso_misure_a as A
from stock.ricerca import chiuso_misure_b as B
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_062 import prova as P
from stock.ricerca.prova_062 import scarica as S

PROVA, V = 62, 2


def prova_data_pulita(d, simboli, s):
    """Come scarica.prova_data (stessa fonte, stesse colonne, stessi tentativi), ma dal settembre 2026 FINRA mette le virgolette attorno a
    nomi e valori: si tolgono prima del filtro. Il formato dei file salvati e' lo stesso."""
    import io, time
    import requests
    esito, g = "mancante", d
    for k in range(3):
        if k:
            g = S.lavorativo_prima(g - pd.Timedelta(days=1))
        try:
            r = s.get(S.URL.format(f"{g:%Y%m%d}"), timeout=90)
        except requests.RequestException:
            esito = "errore"; time.sleep(5); continue
        time.sleep(S.PAUSA)
        if r.status_code == 200:
            x = pd.read_csv(io.StringIO(r.text), sep="|", dtype=str, keep_default_na=False, quoting=3)
            x.columns = [c.strip('"') for c in x.columns]
            for c in x.columns:
                x[c] = x[c].str.strip('"')
            x = x[x["symbolCode"].isin(simboli)][["symbolCode", "currentShortPositionQuantity", "averageDailyVolumeQuantity", "settlementDate"]]
            x["currentShortPositionQuantity"] = pd.to_numeric(x["currentShortPositionQuantity"]); x["averageDailyVolumeQuantity"] = pd.to_numeric(x["averageDailyVolumeQuantity"])
            x.insert(0, "data", g)
            vault.controlla_serie(x.set_index("data"))
            x.to_csv(S.file_data(g), index=False)
            return "ok", g
        esito = "mancante" if r.status_code in (403, 404) else "errore"
    return esito, None
QUI = P.QUI


def spy_df() -> pd.DataFrame:
    d = pd.read_csv(DATI / "chiuso_yahoo_SPY.csv", index_col=0, parse_dates=True).sort_index()
    d = d.rename(columns={"AdjClose": "Adj Close"})
    d["AdjOpen"] = d["Open"] * d["Adj Close"] / d["Close"]
    return d[d.index <= A.FINE]


def tasso(nome: str) -> pd.Series:
    d = pd.read_csv(DATI / f"p6c_fred_{nome}.csv", index_col=0, parse_dates=True).sort_index()
    d = d[d.index <= A.FINE]
    return d[nome].ffill() / 100.0


def main() -> None:
    A.apri(PROVA)                       # prima di ogni dato del 2025; sposta vault.FINE_SVILUPPO
    P.FINE = vault.FINE_SVILUPPO
    S.PRIMA, S.ULTIMA = pd.Timestamp("2025-01-01"), A.FINE
    S.prova_data = prova_data_pulita
    S.main()                            # scarica solo le date FINRA mancanti (2025-2026), stessa fonte e stessa pausa
    px = spy_df()
    dff, dtb3 = tasso("DFF"), tasso("DTB3")
    sig = P.segnale(px.index[px.index <= P.FINE])
    df, q = P.serie_variante(V, sig, px, dff, dtb3)
    spy = px["Adj Close"].pct_change()
    # controllo di lettura sul 2016-2024: serie salvata (2019-2024) contro ELENCO_PROVE.md (0,78 / +18,6% / -36,7% / 55,5% su 1502)
    sv = pd.read_csv(QUI / "risultati/rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["V2"]
    cs = B.controllo_sviluppo(sv, spy, "C", posizione=pd.Series(True, index=sv.index))
    print("sviluppo (lettura C)", round(cs["sharpe_oltre_contanti"], 2), round(cs["annuo_conto"] * 100, 1), round(cs["discesa_max"] * 100, 1),
          round(cs["giorni_in_guadagno"] * 100, 1), cs["giorni_con_posizione"])
    x = df["netto"]
    pos = df["peso"] > 0
    m = B.misura(x, spy, PROVA, "V2 (z<=0 -> 1,25; z>0 -> 0,75)", "C", posizione=pos)
    com = sv.index.intersection(x.index)
    scarto = float((sv.reindex(com) - x.reindex(com)).abs().max())
    B.salva(m, QUI, "Serie rifatta con `prova.serie_variante(2, ...)` (netto di costi e interessi; i contanti rendono gia' dentro la serie).",
            f"Controllo: sul 2019-2024 la serie rifatta differisce dalla salvata al massimo di {scarto:.5f} al giorno (SPY riscaricato con un'altra base di aggiustamento). "
            f"Lettura sul 2019-2024 con la stessa funzione: Sharpe {cs['sharpe_oltre_contanti']:.2f}, annuo {cs['annuo_conto']*100:.1f}%, discesa {cs['discesa_max']*100:.1f}%. "
            f"Giorni con posizione = giorni con quota sullo SPY > 0 (con V2 la quota e' sempre almeno 0,75: tutti i giorni dal primo ordine).")


if __name__ == "__main__":
    main()
