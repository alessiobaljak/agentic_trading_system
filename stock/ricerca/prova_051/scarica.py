"""Prova 51: scarica i file FINRA del volume venduto allo scoperto di ogni giorno (cdn.finra.org), un file per giorno di borsa.
Si tengono solo i simboli dell'universo (prova 18) e solo i giorni fino al 31/12/2024 (vault). Un file compresso per giorno in dati/p51_finra/.
Pausa di mezzo secondo fra i file; un 403 si riprova 3 volte con pause di 5 secondi, poi il giorno e' 'mancante'. Si puo' rilanciare: salta i giorni fatti.
Lancio: python3 -m stock.ricerca.prova_051.scarica"""
from __future__ import annotations
import csv
import io
import time
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI

URL = "https://cdn.finra.org/equity/regsho/daily/CNMSshvol{}.txt"
CARTELLA = DATI / "p51_finra"
STATO = CARTELLA / "stato.csv"          # una riga per tentativo finale di ogni giorno: data, esito, tentativi
INIZIO = pd.Timestamp("2018-08-01")
PAUSA, PAUSA_403, TENTATIVI = 0.5, 5.0, 3
INTESTAZIONE = {"User-Agent": "ricerca-dati-pubblici/1.0 (studio accademico; contatto generico)"}


def calendario() -> pd.DatetimeIndex:
    """I giorni di dati/SPY.csv dal 2018-08-01 al 31/12/2024."""
    spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    d = spy.index[(spy.index >= INIZIO)]
    return pd.DatetimeIndex(vault.taglia(pd.Series(0, index=d)).index)


def file_giorno(g: pd.Timestamp) -> Path:
    return CARTELLA / f"{g:%Y%m%d}.csv.gz"


def scarica_giorno(g: pd.Timestamp, simboli: set, sessione) -> tuple[str, int]:
    """('ok'|'mancante'|'errore', numero di tentativi)."""
    esito, t = "errore", 0
    for t in range(1, TENTATIVI + 1):
        try:
            r = sessione.get(URL.format(f"{g:%Y%m%d}"), timeout=60)
        except requests.RequestException:
            time.sleep(PAUSA_403)
            continue
        if r.status_code == 200:
            d = pd.read_csv(io.StringIO(r.text), sep="|", dtype={"Symbol": str}, keep_default_na=False)
            d = d[d["Date"].astype(str) == f"{g:%Y%m%d}"] if "Date" in d else d
            d = d[d["Symbol"].isin(simboli)][["Symbol", "ShortVolume", "ShortExemptVolume", "TotalVolume"]]
            d.insert(0, "Date", g)
            vault.controlla_serie(d.set_index("Date"))
            d.to_csv(file_giorno(g), index=False)
            return "ok", t
        esito = "mancante" if r.status_code in (403, 404) else "errore"
        time.sleep(PAUSA_403)
    return esito, t


def main() -> None:
    from stock.ricerca.dati_comuni import giornalieri_universo
    CARTELLA.mkdir(exist_ok=True)
    simboli = set(giornalieri_universo(500)["simbolo"].unique())
    cal = calendario()
    s = requests.Session(); s.headers.update(INTESTAZIONE)
    nuovo = not STATO.exists()
    with STATO.open("a", newline="") as f:
        w = csv.writer(f)
        if nuovo:
            w.writerow(["data", "esito", "tentativi"])
        for g in cal:
            if file_giorno(g).exists():
                continue
            esito, t = scarica_giorno(g, simboli, s)
            w.writerow([f"{g:%Y-%m-%d}", esito, t]); f.flush()
            time.sleep(PAUSA)
    print("giorni del calendario", len(cal), "file presenti", len(list(CARTELLA.glob("*.csv.gz"))))


if __name__ == "__main__":
    main()
