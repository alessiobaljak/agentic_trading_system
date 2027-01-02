"""Prova 077: tre operazioni scelte a caso (seme 77), rifatte senza il motore e confrontate. Scrive controllo_a_mano.csv, senza prezzi."""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_077 import finestre as f, motore as m

QUI = Path(__file__).parent
NY = "America/New_York"
rng = np.random.default_rng(77)
ops = f.intenzioni(f.passi("A"), f.gruppo)
comprate = [o for o in ops if o["lato"] == 1 and o["coppia"].endswith("USD")]
vendute = [o for o in ops if o["lato"] == -1 and o["coppia"].endswith("USD")]
davanti = [o for o in ops if o["coppia"].startswith("USD")]
scelte = [dict(x[rng.integers(len(x))]) for x in (comprate, vendute, davanti)]
tab = pd.read_csv(Path(m.__file__).parents[1] / "tassi.csv", index_col=0, parse_dates=True)
riunioni = f.riunioni()
righe = []
for op in scelte:
    c, lato = op["coppia"], op["lato"]
    grezzo = pd.concat([pd.read_parquet(x) for a in sorted({op["entra"].year, op["esce"].year}) for x in sorted((dati.DATI / "minuti").glob(f"{c}_{a}*.parquet"))]).sort_index()
    i = grezzo.index[grezzo.index >= op["entra"]][0]; u = grezzo.index[grezzo.index >= op["esce"]][0]
    pe, px = float(grezzo.loc[i:i, "o"].iloc[0]), float(grezzo.loc[u:u, "o"].iloc[0])
    compra = i if lato == 1 else u
    d = float(spese.differenza(c, [compra])[0]); s = spese.scarto(c)
    if lato == 1: E, X = pe * (1 + d) * (1 + s), px * (1 - s)
    else: E, X = pe * (1 - s), px * (1 + d) * (1 + s)
    conv = 1.0 if c.endswith("USD") else pe / px
    netto_prezzo = lato * (X / E - 1) * conv
    a, b = i.tz_localize("UTC").tz_convert(NY), u.tz_localize("UTC").tz_convert(NY)
    notti = [g for g in f.CAL if a < (g + pd.Timedelta(hours=17)).tz_localize(NY) < b]
    interessi = 0.0; quante = 0
    for g in notti:
        t = tab[tab.index <= g - pd.Timedelta(days=1)].iloc[-1]
        n = 3 if g.dayofweek == (3 if c in ("USDCAD", "USDTRY") else 2) else 1
        interessi += (lato * (t[c[:3]] - t[c[3:]]) / 100 - 0.0075) / 360 * n; quante += n
    mio = netto_prezzo + interessi
    idx, o, cl = m.leggi(c)
    per = {c: m.trova(idx, o, cl, [op], False)[0]}
    m.metti_cambi(per); w = m.prezza(per[c])[0]
    finestra = [str(r.date()) for r in riunioni if r <= i.normalize() + pd.Timedelta(days=3)][-1]
    righe.append(dict(coppia=c, lato=lato, riunione=finestra, entra_ny=str(a)[:16], esce_ny=str(b)[:16], differenza_pct=round(d * 100, 5), scarto_pct=s * 100,
                      notti=quante, interessi_pct=round(interessi * 100, 5), netto_mano_pct=round(mio * 100, 5), netto_motore_pct=round(w["netto"] * 100, 5),
                      scostamento=float(abs(mio - w["netto"]))))
pd.DataFrame(righe).to_csv(QUI / "controllo_a_mano.csv", index=False)
print(pd.DataFrame(righe).to_string(index=False))
for op in scelte:
    t = f.tassi_del(op["entra"].normalize())[f.VALUTE]
    p = f.CAL.get_loc(op["entra"].normalize())
    z = [f.CAL.get_loc(r) for r in riunioni if r in f.CAL]
    r = max(x for x in z if x - 2 <= p)
    print(op["coppia"], "entrata al giorno", p - r, "uscita al giorno", f.CAL.get_loc(op["esce"].normalize()) - r, "ordine", " ".join(f"{v}:{t[v]*100:g}" for v in sorted(t.index, key=lambda v: (-round(t[v], 8), f.VALUTE.index(v)))))
