"""Prova 131: controllo a mano di 10 dei 111 titoli ammessi con una chiusura sotto 8 $ dopo il giorno 60 (seme 131).
Solo descrizione dei dati, nessun rendimento della strategia. Lancio: python3 /percorso/controllo_a_mano.py"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI)); sys.path.insert(0, str(QUI.parents[2]))
import copertura as C

D = C.DATI
seg = pd.read_csv(D / "segmenti.csv", parse_dates=["inizio", "fine", "collocamento"])
b = C.leggi_barre(D / "barre_raw.csv.gz")
nomi = pd.read_csv(D / "candidati.csv", dtype=str, keep_default_na=False).set_index("simbolo")["nome"]
op = json.loads((D / "operazioni.json").read_text())
bb = {s: g for s, g in b.groupby("simbolo")}
sotto = []
for r in seg[seg.filtro & ~seg.continuazione].itertuples():
    x = bb[r.simbolo]; x = x[(x.data >= r.inizio) & (x.data <= r.fine)]
    if (x.close.iloc[60:] < 8.0).any():
        sotto.append((r.simbolo, r.inizio, r.fine))
sotto.sort()
scelti = [sotto[i] for i in sorted(np.random.default_rng(131).choice(len(sotto), 10, replace=False))]
print("sotto 8 $:", len(sotto))
for s, ini, fine in scelti:
    x = bb[s]; x = x[(x.data >= ini) & (x.data <= fine)].reset_index(drop=True)
    k = x.index[(x.close < 8) & (x.index >= 60)][0]
    salto = x.close.pct_change()
    j = salto.abs().idxmax()
    ev = []
    for tipo, v in op.items():
        if tipo == "cash_dividends":
            continue
        for e in v:
            if s in (e.get("symbol"), e.get("old_symbol"), e.get("new_symbol"), e.get("acquiree_symbol"), e.get("source_symbol")):
                ev.append(f"{tipo[:-1]} {e.get('effective_date') or e.get('ex_date') or e.get('process_date')} {e.get('old_symbol') or e.get('acquiree_symbol') or e.get('symbol') or ''}>{e.get('new_symbol') or e.get('acquirer_symbol') or ''}")
    print(f"\n{s} | {nomi[s][:60]} | {ini.date()}..{fine.date()} n={len(x)} | primo sotto 8: {x.data[k].date()} a {x.close[k]:.2f} | minimo {x.close.min():.2f} massimo {x.close.max():.2f} ultimo {x.close.iloc[-1]:.2f}")
    print("  intorno:", [(str(d.date())[2:], round(c, 2), int(v)) for d, c, v in zip(x.data[k-4:k+2], x.close[k-4:k+2], x.volume[k-4:k+2])])
    print(f"  salto massimo {salto[j]:+.0%} il {x.data[j].date()} ({x.close[j-1]:.2f}>{x.close[j]:.2f}); buco massimo giorni {x.data.diff().dt.days.max():.0f}; volume mediano {x.volume.median():.0f}")
    print("  eventi:", ev[:6])
