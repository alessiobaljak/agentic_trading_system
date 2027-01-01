"""Controlla i prezzi scaricati e scrive controllo_dati.csv: una riga per coppia e anno (python3 -m forex.ricerca.controllo_dati)."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca.dati import DATI, pulisci

def uno(f: Path) -> dict:
    d = pd.read_parquet(f); c, a = f.stem.split("_"); p = pulisci(d)
    ny = d.index.tz_localize("UTC").tz_convert("America/New_York"); h = ny.hour; dom = ny.dayofweek == 6
    prime = pd.Series(ny[dom].hour * 60 + ny[dom].minute, index=ny[dom].date).groupby(level=0).min()          # apertura della domenica
    mesi = pd.DatetimeIndex(prime.index).month; estate, inverno = prime[np.isin(mesi, range(4, 11))], prime[np.isin(mesi, (1, 2, 12))]
    pi = p.index.to_series().diff().dt.total_seconds() / 60; ny2 = p.index.tz_localize("UTC").tz_convert("America/New_York")
    lun_ven = pd.bdate_range(f"{a}-01-01", f"{a}-12-31"); g = p.groupby((ny2.tz_localize(None) + pd.Timedelta(hours=7)).normalize()).size().reindex(lun_ven).fillna(0)
    r = p["c"].pct_change()
    return dict(coppia=c, anno=int(a), minuti=len(d), doppi=int(d.index.duplicated().sum()), tolti_orario=int((((ny.dayofweek == 5) | ((ny.dayofweek == 4) & (h >= 17)) | (dom & (h < 17)))).sum()),
        incoerenti=int(((d.h < d[["o", "c"]].max(axis=1)) | (d.l > d[["o", "c"]].min(axis=1)) | (d.l <= 0)).sum()),
        sbagliati=len(d) - len(p) - int(((ny.dayofweek == 5) | ((ny.dayofweek == 4) & (h >= 17)) | (dom & (h < 17))).sum()) - int(d.index.duplicated().sum()),
        apre_estate=float(estate.median()) / 60 if len(estate) else np.nan, apre_inverno=float(inverno.median()) / 60 if len(inverno) else np.nan,
        giorni_vuoti=int((g == 0).sum()), giorni_magri=int(((g > 0) & (g < 720)).sum()), buchi_ore=int(((pi > 60) & (pi < 1500)).sum()), salto_max=float(r.abs().max()), salto_quando=str(r.abs().idxmax()))

def main():
    with ProcessPoolExecutor(3) as ex: t = pd.DataFrame(ex.map(uno, sorted((DATI / "minuti").glob("*.parquet")), chunksize=4))
    t.sort_values(["coppia", "anno"]).to_csv(Path(__file__).with_name("controllo_dati.csv"), index=False, float_format="%.5g"); return t

if __name__ == "__main__":
    t = main(); print(len(t), "file,", t.coppia.nunique(), "coppie"); print(t[["doppi", "incoerenti", "sbagliati", "tolti_orario", "giorni_vuoti", "giorni_magri", "buchi_ore"]].describe().loc[["mean", "50%", "max"]].round(1).to_string())
    print(t.groupby("anno")[["apre_estate", "apre_inverno", "minuti", "giorni_vuoti", "giorni_magri"]].median().to_string()); print(t.nlargest(8, "salto_max")[["coppia", "anno", "salto_max", "salto_quando", "sbagliati"]].to_string())
