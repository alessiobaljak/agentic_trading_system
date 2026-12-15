"""Prova 62: scarica i file FINRA delle posizioni corte aperte (due volte al mese), una data alla volta, piano (pausa 1 s), e i tassi FRED DFF e DTB3.
Un file compresso per data di liquidazione in dati/p62_finra/ (solo i simboli dell'elenco di fine 2018); elenco dei 403 in stato.csv.
Date candidate (VERIFICA.md 2): il 15 e l'ultimo giorno lavorativo (lunedi'-venerdi') di ogni mese dal 2017-12-29 al 2024-12-31; se il giorno e' festa
(risposta 403) si prova il giorno lavorativo precedente (al massimo 3 tentativi per data). Si puo' rilanciare: salta le date fatte.
    python3 -m stock.ricerca.prova_062.scarica"""
from __future__ import annotations

import csv
import io
import time

import pandas as pd
import requests

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI, universo_mensile

URL = "https://cdn.finra.org/equity/otcmarket/biweekly/shrt{}.csv"
CARTELLA = DATI / "p62_finra"
STATO = CARTELLA / "stato.csv"
PRIMA, ULTIMA = pd.Timestamp("2017-12-29"), vault.FINE_SVILUPPO
PAUSA = 1.0
INTESTAZIONE = {"User-Agent": "ricerca-dati-pubblici/1.0 (studio accademico; contatto generico)"}
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={}&cosd=2017-01-01&coed=2024-12-31"


def lavorativo_prima(d: pd.Timestamp) -> pd.Timestamp:
    while d.dayofweek >= 5:
        d -= pd.Timedelta(days=1)
    return d


def date_nominali() -> list:
    out = []
    for m in pd.period_range(PRIMA, ULTIMA, freq="M"):
        out += [lavorativo_prima(pd.Timestamp(m.year, m.month, 15)), lavorativo_prima(m.to_timestamp(how="end").normalize())]
    return sorted({d for d in out if PRIMA <= d <= ULTIMA})


def elenco() -> set:
    u = universo_mensile(500)
    return set(u[u["mese"] == "2019-01-01"]["simbolo"])


def file_data(d: pd.Timestamp):
    return CARTELLA / f"{d:%Y%m%d}.csv.gz"


def prova_data(d, simboli, s) -> tuple:
    """('ok', data_usata) oppure ('mancante', None) o ('errore', None)."""
    esito = "mancante"
    g = d
    for k in range(3):
        if k:
            g = lavorativo_prima(g - pd.Timedelta(days=1))
        try:
            r = s.get(URL.format(f"{g:%Y%m%d}"), timeout=90)
        except requests.RequestException:
            esito = "errore"; time.sleep(5); continue
        time.sleep(PAUSA)
        if r.status_code == 200:
            x = pd.read_csv(io.StringIO(r.text), sep="|", dtype={"symbolCode": str}, keep_default_na=False)
            x = x[x["symbolCode"].isin(simboli)][["symbolCode", "currentShortPositionQuantity", "averageDailyVolumeQuantity", "settlementDate"]]
            x.insert(0, "data", g)
            vault.controlla_serie(x.set_index("data"))
            x.to_csv(file_data(g), index=False)
            return "ok", g
        esito = "mancante" if r.status_code in (403, 404) else "errore"
    return esito, None


def tassi() -> None:
    for sid in ("DFF", "DTB3"):
        f = DATI / f"p62_fred_{sid}.csv"
        if f.exists():
            continue
        for k in range(4):
            try:
                r = requests.get(FRED.format(sid), timeout=120, headers=INTESTAZIONE); r.raise_for_status()
                break
            except requests.RequestException:
                if k == 3:
                    raise
                time.sleep(10)
        d = pd.read_csv(io.StringIO(r.text)); d.columns = ["Date", sid]
        d["Date"] = pd.to_datetime(d["Date"]); d[sid] = pd.to_numeric(d[sid], errors="coerce")
        d = vault.taglia(d.set_index("Date").sort_index()); vault.controlla_serie(d); d.to_csv(f)
        print(sid, len(d), d.index[0].date(), d.index[-1].date(), "vuoti", int(d[sid].isna().sum()))


def main() -> None:
    CARTELLA.mkdir(exist_ok=True)
    tassi()
    simboli = elenco()
    s = requests.Session(); s.headers.update(INTESTAZIONE)
    nuovo = not STATO.exists()
    fatte = set()
    if not nuovo:
        fatte = {(pd.Timestamp(r["nominale"])) for r in csv.DictReader(STATO.open()) if r["esito"] == "ok"}
    with STATO.open("a", newline="") as f:
        w = csv.writer(f)
        if nuovo:
            w.writerow(["nominale", "esito", "data_usata"])
        for d in date_nominali():
            if d in fatte:
                continue
            esito, g = prova_data(d, simboli, s)
            w.writerow([f"{d:%Y-%m-%d}", esito, "" if g is None else f"{g:%Y-%m-%d}"]); f.flush()
    print("date nominali", len(date_nominali()), "file presenti", len(list(CARTELLA.glob("*.csv.gz"))), "simboli dell'elenco", len(simboli))


if __name__ == "__main__":
    main()
