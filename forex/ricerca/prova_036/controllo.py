"""Controllo a mano di tre operazioni a caso della versione A (seme 36): rifatte da capo e confrontate con il motore. Solo a schermo."""
import random
import sys

import pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system")
from forex.ricerca import dati, spese
from forex.ricerca.prova_036 import motore as m

caso = random.Random(36)
scelte = []
while len(scelte) < 3:
    n = caso.randrange(1, len(m.CAL) - 2)
    s = m.segnali_gruppo(n)
    if not s:
        continue
    c = caso.choice(sorted(s))
    lato = 1 if s[c] > 0 else -1
    mancano = {1, -1} - {x[1] for x in scelte}
    if len(scelte) == 2 and mancano and lato not in mancano:
        continue
    if len(scelte) == 2 and not any(x[0].startswith("USD") for x in scelte) and not c.startswith("USD"):
        continue
    scelte.append((c, lato, n))

tassi = pd.read_csv("/home/user/agentic_trading_system/forex/ricerca/tassi.csv", index_col=0, parse_dates=True).sort_index()
for c, lato, n in scelte:
    r = m.operazione(c, lato, n, "A")
    d, e = m.CAL[n + 1], m.CAL[n + 2]
    px = dati.minuti(c, [d.year, e.year] if e.year != d.year else [d.year])
    ny = px.index.tz_localize("UTC").tz_convert("America/New_York")
    ta = px.index[(ny >= pd.Timestamp(f"{d.date()} 03:10", tz=ny.tz))][0]
    tb = px.index[(ny >= pd.Timestamp(f"{e.date()} 03:10", tz=ny.tz))][0]
    pa, pb = px.loc[ta, "o"], px.loc[tb, "o"]
    compra = ta if lato > 0 else tb
    dfz = spese.differenza(c, [compra])[0]
    s = 0.00002
    # interessi: tasso noto il giorno prima, meno il margine, 360 giorni, tripla il mercoledì (giovedì per USDCAD)
    ieri = tassi[tassi.index < d].iloc[-1] / 100
    notti = 3 if d.dayofweek == (3 if c == "USDCAD" else 2) else 1
    inter = (lato * (ieri[c[:3]] - ieri[c[3:]]) - 0.0075) / 360 * notti
    conv = 1.0
    if c[3:] != "USD":
        g = dati.giorni("USD" + c[3:])["c"]
        conv = g[g.index < d].iloc[-1] / g[g.index < e].iloc[-1]
    if lato > 0:
        prezzi = (pb * (1 - s)) / (pa * (1 + dfz) * (1 + s)) - 1
    else:
        prezzi = -((pb * (1 + dfz) * (1 + s)) / (pa * (1 - s)) - 1)
    mano = prezzi * conv + inter
    print(f"{c} lato {lato:+d} | segnale {m.CAL[n].date()} | entrata {ta} uscita {tb} (Greenwich) | prezzi {pa} {pb} | moltiplicatori {r['per_tre']}")
    print(f"   differenza {dfz:.6f}/{r['differenza']:.6f} | interessi {inter:.8f}/{r['interessi']:.8f} ({notti} notti) | netto a mano {mano:.8f} motore {r['netto']:.8f} | scarto fra i due {mano - r['netto']:.2e}")
    print(f"   volumi relativi del giorno: {m.volume_relativo().loc[m.CAL[n]].round(2).to_dict()}")
    print(f"   movimenti: { {k: round(m.movimento(m.coppia_di(k), n, True) * 100, 3) for k, x in m.volume_relativo().loc[m.CAL[n]].items() if x < 1} } pesi coppia: { {k: round(v, 3) for k, v in m.segnali_gruppo(n).items()} }")
