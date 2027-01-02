"""Prova 69, primo passo: per ogni coppia e giorno lun-ven, istanti e prezzi di entrata e uscita (una coppia alla volta), più i minuti 8:00-16:59 di New York.
Salva tutto in forex/ricerca/dati/p069/. Nessun rendimento qui."""
import numpy as np
import pandas as pd
from pathlib import Path
from forex.ricerca import dati
from forex.ricerca.coppie import TUTTE

OUT = Path(__file__).parents[1] / "dati" / "p069"
NY = "America/New_York"
GIORNI = pd.bdate_range("2016-01-01", "2024-12-31")
MINUTI = 540                                              # 8:00 - 16:59


def istanti(ore, minuti=0):
    return (GIORNI + pd.Timedelta(hours=ore, minutes=minuti)).tz_localize(NY).tz_convert("UTC").tz_localize(None).as_unit("ns")


def una(coppia):
    d = dati.minuti(coppia)
    idx = d.index.as_unit("ns"); t = idx.asi8
    o, c = d["o"].to_numpy(), d["c"].to_numpy()
    e0, x0, f0 = istanti(8), istanti(15, 55), istanti(17)
    ie = np.searchsorted(t, e0.asi8); ix = np.searchsorted(t, x0.asi8)
    ie_ = np.minimum(ie, len(t) - 1); ix_ = np.minimum(ix, len(t) - 1)
    ok_e = (ie < len(t)) & (t[ie_] - e0.asi8 <= 5 * 60 * 10**9)
    ok_x = ix < len(t)
    r = pd.DataFrame({"giorno": GIORNI})
    r["te"] = pd.DatetimeIndex(np.where(ok_e, t[ie_], np.iinfo(np.int64).min).astype("datetime64[ns]"))
    r["pe"] = np.where(ok_e, o[ie_], np.nan)
    r["tx"] = pd.DatetimeIndex(np.where(ok_x, t[ix_], np.iinfo(np.int64).min).astype("datetime64[ns]"))
    r["px"] = np.where(ok_x, o[ix_], np.nan)
    # ultimo prezzo prima delle 17:00 di ogni giorno (per valutare le posizioni rimaste aperte)
    i17 = np.searchsorted(t, f0.asi8) - 1
    r["p17"] = np.where(i17 >= 0, c[np.maximum(i17, 0)], np.nan)
    # minuti 8:00-16:59: chiusura di ogni minuto
    m = np.full((len(GIORNI), MINUTI), np.nan, dtype=np.float32)
    pos = np.searchsorted(e0.asi8, t, side="right") - 1
    off = (t - e0.asi8[np.maximum(pos, 0)]) // (60 * 10**9)
    ok = (pos >= 0) & (off >= 0) & (off < MINUTI)
    m[pos[ok], off[ok]] = c[ok]
    r.to_parquet(OUT / f"{coppia}.parquet")
    np.save(OUT / f"{coppia}_min.npy", m)
    return int(ok_e.sum()), int(ok_x.sum())


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    righe = []
    for c in TUTTE:
        righe.append((c, *una(c)))
    pd.DataFrame(righe, columns=["coppia", "entrate", "uscite"]).to_csv(OUT / "presenze.csv", index=False)
    print("coppie", len(righe), "giorni", len(GIORNI))
