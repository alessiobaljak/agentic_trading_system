"""Scarica i minuti di petrolio (WTIUSD) e oro (XAUUSD) da HistData, 2016-2024, e controlla dove cade la pausa giornaliera.

  python3 -m forex.ricerca.prova_038.scarica_materie
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca import scarica
from forex.ricerca.vault import FINE_SVILUPPO, PeriodoChiuso

DOVE = scarica.DATI / "p038"
SIMBOLI = ("WTIUSD", "XAUUSD")


def minuti_materia(simbolo: str, anno: int) -> None:
    if anno > FINE_SVILUPPO.year:
        raise PeriodoChiuso(f"il {anno} è chiuso")
    f = DOVE / f"{simbolo}_{anno}.parquet"
    if f.exists():
        return
    DOVE.mkdir(parents=True, exist_ok=True)
    b = scarica._prendi(f"{scarica.BASE}/1-minute-bar-quotes/{simbolo.lower()}/{anno}",
                        {"date": anno, "datemonth": anno, "platform": "ASCII", "timeframe": "M1", "fxpair": simbolo})
    if b is None:
        raise RuntimeError(f"la fonte non ha {simbolo} {anno}")
    d = scarica._csv(b, ["t", "o", "h", "l", "c", "v"], ";")
    d.index = scarica.ora_vera(pd.to_datetime(d.pop("t"), format="%Y%m%d %H%M%S"))
    d = d[d.index.notna()]
    d = d[~d.index.duplicated()]
    d.drop(columns="v").astype(np.float32).sort_index().rename_axis("utc").to_parquet(f.with_suffix(".tmp"), compression="zstd")
    f.with_suffix(".tmp").rename(f)


def pausa() -> pd.DataFrame:
    """Per anno, simbolo e stagione: minuti per ora di New York (lunedì-giovedì) in rapporto all'ora tipica."""
    righe = []
    for s in SIMBOLI:
        for a in range(2016, 2025):
            if not (DOVE / f"{s}_{a}.parquet").exists():
                continue
            d = pd.read_parquet(DOVE / f"{s}_{a}.parquet")
            ny = d.index.tz_localize("UTC").tz_convert("America/New_York")
            for stagione, mesi in (("estate", (4, 5, 6, 7, 8, 9, 10)), ("inverno", (1, 2, 12)), ("cambio_ora", (3,))):
                sel = ny.month.isin(mesi) & (ny.dayofweek < 4)
                if stagione == "estate":
                    sel &= ~((ny.month == 10) & (ny.day > 24))
                x = ny[sel]
                giorni = len(set(x.date))
                n = pd.Series(x.hour).value_counts().reindex(range(24), fill_value=0) / giorni / 60
                altre = n.drop(17)
                righe.append(dict(simbolo=s, anno=a, stagione=stagione, giorni=giorni, ora16=n[16], ora17=n[17], ora18=n[18],
                                  mediana_altre=altre.median(), minima_altre=altre.min(), ora_minima=int(n.idxmin())))
    return pd.DataFrame(righe)


if __name__ == "__main__":
    for s in SIMBOLI:
        for a in range(2016, 2025):
            minuti_materia(s, a)
    p = pausa()
    p.to_csv(DOVE / "controllo_pausa.csv", index=False, float_format="%.3f")
    male = p[~((p.ora17 < 0.05) & (p.ora16 > 0.4) & (p.ora18 > 0.4) & (p.ora_minima == 17))]
    print("controlli", len(p), "falliti", len(male))
    print(male.to_string() if len(male) else p.groupby(["simbolo", "stagione"])[["ora16", "ora17", "ora18", "minima_altre"]].mean().round(3).to_string())
