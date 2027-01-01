"""Prova 029: orologio di ogni coppia e anno (solo orari e ampiezze delle candele, nessun rendimento).
Scrive orologio.csv (coppia, anno) e orologio_riunioni.csv (scarto in minuti della candela più ampia dall'annuncio)."""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, scarica

Q = Path("forex/ricerca/prova_029")
GRUPPO = "EURUSD GBPUSD USDJPY USDCHF USDCAD AUDUSD NZDUSD USDSEK USDNOK".split()
cal = pd.read_csv(Q / "calendario.csv")
anni, riunioni = [], []
for c in GRUPPO:
    for a in range(2000, 2013):
        f = Path(f"forex/ricerca/dati/minuti/{c}_{a}.parquet")
        if not f.exists():
            anni.append(dict(coppia=c, anno=a, file=False)); continue
        grezzo = pd.read_parquet(f)
        try:
            scarica.controlla_ora(grezzo); errore = ""
        except ValueError as e:
            errore = str(e)
        m = dati.minuti(c, [a])
        ny = m.index.tz_localize("UTC").tz_convert("America/New_York")
        g, h = ny.dayofweek, ny.hour
        x = dict(coppia=c, anno=a, file=True, controlla_ora=errore or "bene", minuti=len(m), primo=str(m.index[0].date()),
                 domenica=float(pd.Series(h[g == 6], index=ny[g == 6].date).groupby(level=0).min().median()) if (g == 6).any() else np.nan)
        amp = (m["h"] - m["l"]) / m["c"]
        amp.index = ny.tz_localize(None)
        off = []
        for r in cal[cal.data.str[:4] == str(a)].itertuples():
            v = amp.loc[f"{r.data} 12:00":f"{r.data} 16:00"]
            if len(v) < 60:
                continue
            o = (v.idxmax() - pd.Timestamp(f"{r.data} {r.ora_ny}")).total_seconds() / 60
            off.append(o); riunioni.append(dict(coppia=c, data=r.data, scarto_minuti=o, minuti_presenti=len(v)))
        o = np.array(off)
        x.update(riunioni=len(o), a_segno=int(((o >= -2) & (o <= 10)).sum()) if len(o) else 0, mediana=float(np.median(o)) if len(o) else np.nan,
                 un_ora_prima=int(((o >= -62) & (o <= -50)).sum()) if len(o) else 0, un_ora_dopo=int(((o >= 58) & (o <= 70)).sum()) if len(o) else 0)
        anni.append(x)
d = pd.DataFrame(anni)
d["dentro"] = d.file & (d.controlla_ora == "bene") & (d.riunioni > 0) & (d.a_segno * 2 >= d.riunioni)
d.to_csv(Q / "orologio.csv", index=False)
r = pd.DataFrame(riunioni); r.to_csv(Q / "orologio_riunioni.csv", index=False)
print("file presenti", int(d.file.sum()), "dentro", int(d.dentro.sum()))
print(d[d.file].pivot(index="anno", columns="coppia", values="dentro").map(lambda v: "." if pd.isna(v) else ("si" if v else "NO")).fillna(".").to_string())
