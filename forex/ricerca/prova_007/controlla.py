"""Controlli sui rendimenti scaricati, prima di ogni calcolo: copertura, buchi, unità, salti, date."""
from pathlib import Path
import pandas as pd

D = Path(__file__).parents[1] / "dati" / "p007"
for v in ("USD", "EUR", "GBP", "JPY", "AUD", "SEK"):
    s = pd.read_csv(D / f"rend_{v}.csv", index_col=0, parse_dates=True)["rendimento"]
    g = s.index.to_series().diff().dt.days
    per_anno = s.groupby(s.index.year).size()
    print(v, f"n={len(s)} doppie={int(s.index.duplicated().sum())} fine_sett={int((s.index.dayofweek>4).sum())}",
          f"min={s.min():.3f} max={s.max():.3f} salto_max={s.diff().abs().max():.3f} il {s.diff().abs().idxmax().date()}",
          f"buco_max={int(g.max())}g il {g.idxmax().date()} oltre7={int((g>7).sum())} anni {per_anno.min()}-{per_anno.max()}")
    print("   fine anno", {a: round(float(x), 2) for a, x in s.groupby(s.index.year).last().items()})
