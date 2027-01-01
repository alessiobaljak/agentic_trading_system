"""Prova 029: perché il controllo dell'orologio si ferma (solo orari, nessun rendimento). Scrive orologio_causa.csv."""
from pathlib import Path
import numpy as np
import pandas as pd

Q = Path("forex/ricerca/prova_029")
d = pd.read_csv(Q / "orologio.csv")
righe = []
for x in d[d.file].itertuples():
    g = pd.read_parquet(f"forex/ricerca/dati/minuti/{x.coppia}_{x.anno}.parquet", columns=["c"])
    ny = g.index.tz_localize("UTC").tz_convert("America/New_York")
    w, h = ny.dayofweek, ny.hour
    fuori = pd.Series(w[((w == 6) & (h < 17)) | ((w == 4) & (h >= 17)) | (w == 5)], index=ny[((w == 6) & (h < 17)) | ((w == 4) & (h >= 17)) | (w == 5)].date)
    n = fuori.groupby(level=0).size()
    tanti = n[n >= 10].index
    r = dict(coppia=x.coppia, anno=x.anno, giorni_fuori=len(tanti), di_cui_sabato=sum(t.weekday() == 5 for t in tanti),
             di_cui_domenica=sum(t.weekday() == 6 for t in tanti), di_cui_venerdi=sum(t.weekday() == 4 for t in tanti))
    for nome, mesi in (("estate", (6, 7, 8)), ("inverno", (1, 2, 12))):
        s = np.isin(ny.month, mesi)
        for quale, giorno, fn, limite in (("chiude_venerdi", 4, "max", (ny.hour < 17)), ("apre_domenica", 6, "min", (ny.hour >= 12))):
            k = s & (w == giorno) & limite
            t = ny[k]
            v = pd.Series(t.hour * 60 + t.minute, index=t.date).groupby(level=0).agg(fn).median() if k.any() else np.nan
            r[f"{quale}_{nome}"] = "" if pd.isna(v) else f"{int(v) // 60:02d}:{int(v) % 60:02d}"
    righe.append(r)
r = pd.DataFrame(righe)
r.to_csv(Q / "orologio_causa.csv", index=False)
u = pd.read_csv(Q / "orologio_riunioni.csv")
u["anno"] = u.data.str[:4].astype(int)
u["estate"] = u.data.str[5:7].astype(int).between(4, 10)
u["a_segno"] = u.scarto_minuti.between(-2, 10)
print("anno | coppie-riunioni a segno % (tutte / estate / inverno) | mediana scarto | venerdi chiude e/i | domenica apre e/i | giorni fuori (sab, dom, ven)")
for a, g in u.groupby("anno"):
    z = r[r.anno == a]
    m = lambda k: z[k].replace("", np.nan).dropna().mode().iat[0] if z[k].replace("", np.nan).notna().any() else "-"
    print(a, f"{g.a_segno.mean()*100:.0f} / {g[g.estate].a_segno.mean()*100:.0f} / {g[~g.estate].a_segno.mean()*100:.0f}", g.scarto_minuti.median(),
          m("chiude_venerdi_estate"), m("chiude_venerdi_inverno"), m("apre_domenica_estate"), m("apre_domenica_inverno"),
          f"{z.giorni_fuori.sum()} ({z.di_cui_sabato.sum()},{z.di_cui_domenica.sum()},{z.di_cui_venerdi.sum()})")
