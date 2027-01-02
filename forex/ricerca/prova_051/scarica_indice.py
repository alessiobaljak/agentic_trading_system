"""Scarica i minuti dell'indice americano (SPXUSD) da HistData, 2016-2024, e controlla copertura e orologio. Nessuna coppia di valute, nessun rendimento.
Uso: PYTHONPATH=. python3 forex/ricerca/prova_051/scarica_indice.py"""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import scarica

DOVE = scarica.DATI / "p051" / "tmp"


def minuti_indice(anno: int) -> pd.DataFrame:
    if anno > 2024:
        raise ValueError("periodo chiuso")
    f = DOVE / f"SPXUSD_{anno}.parquet"
    if not f.exists():
        DOVE.mkdir(parents=True, exist_ok=True)
        b = scarica._prendi(f"{scarica.BASE}/1-minute-bar-quotes/spxusd/{anno}",
                            {"date": anno, "datemonth": anno, "platform": "ASCII", "timeframe": "M1", "fxpair": "SPXUSD"})
        if b is None:
            raise RuntimeError(f"la fonte non ha SPXUSD {anno}")
        d = scarica._csv(b, ["t", "o", "h", "l", "c", "v"], ";")
        d.index = scarica.ora_vera(pd.to_datetime(d.pop("t"), format="%Y%m%d %H%M%S"))
        d = d[d.index.notna()]
        d = d[~d.index.duplicated()]
        d.drop(columns="v").astype(np.float32).sort_index().rename_axis("utc").to_parquet(f, compression="zstd")
    return pd.read_parquet(f)


if __name__ == "__main__":
    righe = []
    for a in range(2016, 2025):
        d = minuti_indice(a)
        ny = d.index.tz_localize("UTC").tz_convert("America/New_York")
        m = np.asarray(ny.hour * 60 + ny.minute)
        amp = np.log(d.h.astype(float) / d.l.astype(float)).to_numpy()
        feriale = np.asarray(ny.dayofweek < 5)
        # giorni in cui ci sono almeno 300 dei 390 minuti della borsa (9:30-16:00)
        borsa = feriale & (m >= 570) & (m < 960)
        conta = pd.Series(ny[borsa].date).value_counts()
        for nome, mesi in (("inverno", [12, 1, 2]), ("estate", [5, 6, 7, 8]), ("marzo dal 9", [3])):
            k = feriale & np.asarray(ny.month.isin(mesi)) & (m >= 480) & (m <= 720)
            if nome == "marzo dal 9":
                k &= np.asarray(ny.day >= 9)
            s = pd.Series(amp[k]).groupby(m[k]).mean()
            p = int(s.idxmax())
            h = pd.Series(m[np.asarray(ny.month.isin(mesi) & (ny.dayofweek < 4))] // 60).value_counts()
            pause = " ".join(str(i) for i in range(24) if h.get(i, 0) < h.median() / 3)
            righe.append((a, nome, int((conta >= 300).sum()), len(conta), f"{p // 60}:{p % 60:02d}", pause))
    t = pd.DataFrame(righe, columns=["anno", "stagione", "giorni_borsa_pieni", "giorni_con_prezzi", "minuto_piu_agitato_8_12", "ore_di_pausa_new_york"])
    t.to_csv(Path(__file__).with_name("controllo_indice.csv"), index=False)
    print(t.to_string(index=False))
