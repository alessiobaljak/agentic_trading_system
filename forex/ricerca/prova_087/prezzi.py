"""I prezzi della prova 87 alle ore di Londra (un prezzo per ora, al minuto 5) e alla chiusura delle 17:00 di New York, da `anni_di_ricerca`.

    ore(coppia)        giorno di Londra -> 24 colonne (0..23): apertura del primo minuto presente fra hh:05 e hh:09; vuoto se manca
                       colonna "dopo8": primo prezzo dalle 8:05 in poi dello stesso giorno (per chi deve uscire e non trova il prezzo)
    chiusure(coppia)   giorno di scambio -> ultimo prezzo prima delle 17:00 di New York
Sono prezzi di VENDITA. Copie di passaggio in dati/p087/prezzi_ANNO/, mai nel repository."""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar

CARTELLA = ar.DATI / "p087" / f"prezzi_{ar.FINE.year}"


def _prepara(coppia: str) -> None:
    CARTELLA.mkdir(parents=True, exist_ok=True)
    d = ar.minuti(coppia, ar.STORIA); lon = d.index.tz_localize("UTC").tz_convert("Europe/London").tz_localize(None)
    o = d["o"].to_numpy(); m = np.asarray(lon.minute); h = np.asarray(lon.hour); g = lon.normalize(); ok = (m >= 5) & (m < 10)
    t = pd.DataFrame({"g": g[ok], "h": h[ok], "o": o[ok]}).groupby(["g", "h"])["o"].first().unstack().reindex(columns=range(24)); t.columns = [str(c) for c in t.columns]
    k = (h * 60 + m) >= 485; t["dopo8"] = pd.Series(o[k], index=g[k]).groupby(level=0).first(); t[t.index.dayofweek < 5].to_parquet(CARTELLA / f"{coppia}_ore.parquet")
    ny = (d.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    c = d["c"].groupby(ny).agg(["last", "size"]); c = c[(c.index.dayofweek < 5) & (c["size"] >= 60)]["last"]; c.rename("c").to_frame().to_parquet(CARTELLA / f"{coppia}_chiusure.parquet")


def ore(coppia: str) -> pd.DataFrame:
    f = CARTELLA / f"{coppia}_ore.parquet"
    if not f.exists(): _prepara(coppia)
    d = ar.taglia(pd.read_parquet(f)); d.columns = [int(c) if c != "dopo8" else c for c in d.columns]; return d


def chiusure(coppia: str) -> pd.Series:
    f = CARTELLA / f"{coppia}_chiusure.parquet"
    if not f.exists(): _prepara(coppia)
    return ar.taglia(pd.read_parquet(f))["c"]


if __name__ == "__main__":
    from forex.ricerca.coppie import TUTTE
    for c in TUTTE: print(c, ore(c).shape, len(chiusure(c)), flush=True)
