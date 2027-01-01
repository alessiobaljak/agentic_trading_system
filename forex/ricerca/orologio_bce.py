"""Controllo indipendente dell'orologio dei prezzi a un minuto, contro il cambio ufficiale della Banca centrale europea rilevato alle 14:15 di
Francoforte. Per ogni coppia, anno e stagione: lo spostamento in minuti che avvicina di più i due prezzi; 0 = ora giusta, 60 = un'ora sbagliata.
Nessun rendimento e nessun prezzo nel file che scrive (`orologio_bce.csv`). Solo fino al 31/12/2024.
Uso: PYTHONPATH=. python3 forex/ricerca/orologio_bce.py"""
from __future__ import annotations

import io
import urllib.request
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from forex.ricerca.coppie import TUTTE
from forex.ricerca.scarica import DATI

FONTE = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"
PASSI = list(range(-180, 181, 5))
STAGIONI = {"inverno": [12, 1, 2], "estate": [5, 6, 7, 8]}


def ufficiali() -> pd.DataFrame:
    with urllib.request.urlopen(FONTE, timeout=60) as r: z = zipfile.ZipFile(io.BytesIO(r.read()))
    d = pd.read_csv(z.open("eurofxref-hist.csv"), index_col=0, parse_dates=True).apply(pd.to_numeric, errors="coerce").sort_index()
    return d[d.index <= "2024-12-31"].assign(EUR=1.0)


def _coppia(a: tuple) -> list:
    c, u = a; righe = []
    for f in sorted((DATI / "minuti").glob(f"{c}_*.parquet")):
        anno = int(f.stem[-4:]); g = u[u.index.year == anno].dropna()
        if g.empty: continue
        d = pd.read_parquet(f)["c"]
        t = (g.index + pd.Timedelta(hours=14, minutes=15)).tz_localize("Europe/Berlin").tz_convert("UTC").tz_localize(None)
        for nome, mesi in STAGIONI.items():
            m = g.index.month.isin(mesi); e = []
            for k in PASSI:
                p = d.reindex(t[m] + pd.Timedelta(minutes=k), method="ffill", tolerance=pd.Timedelta(minutes=5)).to_numpy()
                e.append(np.nanmedian(np.abs(p / g[m].to_numpy() - 1)) * 1e4 if np.isfinite(p).sum() >= 20 else np.nan)
            if np.isfinite(e).any():
                righe.append((c, anno, nome, PASSI[int(np.nanargmin(e))], *(round(float(x), 2) for x in (np.nanmin(e), e[PASSI.index(-60)], e[PASSI.index(60)]))))
    return righe


def main() -> None:
    b = ufficiali(); lavori = [(c, b[c[3:]] / b[c[:3]]) for c in TUTTE if c[:3] in b and c[3:] in b]
    with ProcessPoolExecutor(2) as ex: r = [x for l in ex.map(_coppia, lavori) for x in l]
    d = pd.DataFrame(r, columns=["coppia", "anno", "stagione", "minuti", "scarto_decimillesimi", "un_ora_prima", "un_ora_dopo"])
    d.to_csv(Path(__file__).with_name("orologio_bce.csv"), index=False)
    print("coppie", d.coppia.nunique(), "controlli", len(d), "entro 10 minuti", int((d.minuti.abs() <= 10).sum()))
    print("senza cambio ufficiale:", [c for c in TUTTE if c not in set(d.coppia)]); print(d[d.minuti.abs() > 10].to_string())


if __name__ == "__main__": main()
