"""Prova 055, preparazione: cambi della banca centrale (tagliati appena letti) e, coppia per coppia, chiusure del giorno e prezzo delle 15:00 di Francoforte."""
import io, sys, urllib.request, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, "/home/user/agentic_trading_system")
from forex.ricerca import dati
from forex.ricerca.coppie import TUTTE

FUORI = Path("/home/user/agentic_trading_system/forex/ricerca/dati/p055")
URL = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"
VALUTE = "USD GBP JPY CHF AUD NZD CAD SEK NOK CZK DKK HUF PLN TRY ZAR MXN SGD HKD".split()


def banca():
    grezzo = urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "ricerca-cambi"}), timeout=60).read()
    z = zipfile.ZipFile(io.BytesIO(grezzo))
    d = pd.read_csv(z.open(z.namelist()[0]), index_col=0, parse_dates=True, na_values=["N/A"])
    d = d[d.index <= "2024-12-31"].sort_index()[VALUTE]
    d.to_csv(FUORI / "bce_fino_2024.csv")
    print("banca centrale:", d.index[0].date(), d.index[-1].date(), "righe", len(d))
    print("primo giorno per valuta tardiva:", {c: str(d[c].first_valid_index().date()) for c in VALUTE if d[c].first_valid_index() > pd.Timestamp("1999-02-01")})
    print("buchi dopo il primo giorno:", {c: int(d[c][d[c].first_valid_index():].isna().sum()) for c in VALUTE if d[c][d[c].first_valid_index():].isna().any()})


def prezzi():
    cal = dati.calendario()
    piano = (cal + pd.Timedelta(hours=15)).tz_localize("Europe/Berlin").tz_convert("UTC").tz_localize(None).as_unit("ns")
    senza = []
    for coppia in TUTTE:
        m = dati.minuti(coppia); ind = m.index.as_unit("ns")
        g = (ind.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
        chiusura = m["c"].groupby(g).last().reindex(cal)
        pos = ind.searchsorted(piano); manca = pos >= len(ind); posv = np.minimum(pos, len(ind) - 1)
        prezzo = m["o"].to_numpy()[posv].copy(); ora = ind[posv].to_numpy().copy(); giorno = g[posv]
        for i in np.where(manca)[0]:
            prezzo[i] = m["c"].iloc[-1]; ora[i] = piano[i].to_datetime64(); senza.append((coppia, str(cal[i].date())))
        esec = cal.searchsorted(giorno); esec = np.where(manca, np.arange(len(cal)), np.minimum(esec, len(cal) - 1))
        ritardo = (ora - piano.to_numpy()) / np.timedelta64(1, "m")
        np.savez(FUORI / f"giorni_{coppia}.npz", chiusura=chiusura.to_numpy(), prezzo=prezzo, ora=ora, esec=esec, ritardo=ritardo)
        del m
    print("coppie:", len(TUTTE), "giorni:", len(cal), "senza prezzo dopo le 15:", len(senza), senza[:3])


if __name__ == "__main__":
    banca(); prezzi()
