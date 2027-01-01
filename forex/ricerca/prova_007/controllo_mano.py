"""Tre ordini presi a caso (seme 7), rifatti dai file grezzi senza usare le funzioni del motore per prezzi, spese e interessi."""
import pickle
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati
from forex.ricerca.prova_007 import calcola as m

Q = Path(__file__).parent
_, ops, ordini, _ = pickle.loads((m.DOVE / "esito_A.pkl").read_bytes())
diff = pd.read_csv(Q.parent / "differenze.csv")
tassi = pd.read_csv(Q.parent / "tassi.csv", index_col=0, parse_dates=True)
scelte = ops.iloc[np.sort(np.random.default_rng(7).choice(len(ops), 3, replace=False))]
for _, o in scelte.iterrows():
    c = o["coppia"]
    mm = dati.minuti(c)
    for nome, t in (("entrata", o["entrata_utc"]), ("uscita", o["uscita_utc"])):
        ny = t.tz_localize("UTC").tz_convert(m.NY)
        g = diff[(diff.coppia == c) & (diff.giorno == ny.dayofweek) & (diff.ora == ny.hour)].set_index("anno")["media"]
        d = max(g.get(ny.year, 0), g.median()) + 0.0001
        x = ordini[(ordini.coppia == c) & (ordini.quando_utc == t)].iloc[0]
        print(f"{c} lato {o.lato:+d} {nome} {ny:%a %Y-%m-%d %H:%M} NY apertura={mm.loc[t, 'o']:.5f} differenza a mano={d:.6f} motore={x.differenza:.6f} scarto={x.scarto} per {x['mult']:.0f}")
    inizio = o["entrata_utc"].tz_localize("UTC").tz_convert(m.NY).normalize().tz_localize(None)
    fine = o["uscita_utc"].tz_localize("UTC").tz_convert(m.NY)
    ultimo = fine.normalize().tz_localize(None) - pd.Timedelta(days=0 if fine.hour >= 16 else 1)
    q = lambda p: 1 / p if c.startswith("USD") else p
    chius = dati.giorni(c)["c"]
    # cambio e interessi rifatti con le quantità degli ordini
    mie = ordini[(ordini.coppia == c) & (ordini.quando_utc >= o["entrata_utc"]) & (ordini.quando_utc <= o["uscita_utc"])]
    unita, ultimo_q, cambio, inter, notti = 0.0, None, 0.0, 0.0, 0
    base = None
    for g in pd.bdate_range(inizio, fine.normalize().tz_localize(None)):
        for _, x in mie[(mie.quando_utc.dt.date == g.date()) & (mie.quando_utc.dt.hour < 16)].iterrows():
            nq = q(mm.loc[x.quando_utc, "o"])
            cambio += unita * (nq - ultimo_q) if unita else 0.0
            ultimo_q = nq
            unita = x.dopo if x.quando_utc != o["uscita_utc"] else 0.0
        if g > ultimo or not unita:
            continue
        nq = q(chius.get(g, np.nan)) if g in chius.index else ultimo_q
        cambio += unita * (nq - ultimo_q)
        ultimo_q = nq
        t = tassi[:g - pd.Timedelta(days=1)].iloc[-1]
        lato = np.sign(unita) * (-1 if c.startswith("USD") else 1)
        n = 3 if g.dayofweek == 2 else 1
        margine = 0.0075
        inter += abs(unita) * ultimo_q * (lato * (t[c[:3]] - t[c[3:]]) / 100 - margine) / 360 * n
        notti += n
    spese_mano = 0.0
    for _, x in mie.iterrows():
        unita_x = x.dopo if x.quando_utc == o["entrata_utc"] else x.prima if x.quando_utc == o["uscita_utc"] else x.dopo - x.prima
        spese_mano += abs(unita_x) * q(mm.loc[x.quando_utc, "o"]) * (x.differenza / 2 + x.scarto) * x["mult"]
    r = o["cambio"], o["incassati"] + o["pagati"]
    print(f"   differenza+scarto a mano {spese_mano:.2f} $, motore {-(o['differenza'] + o['scarto']) * cambio / r[0]:.2f} $; ordini nell'episodio {len(mie)}")
    # segnale dell'entrata rifatto dai rendimenti (versione A)
    giov = inizio - pd.Timedelta(days=inizio.dayofweek + 4)
    rend, g0 = m.rendimenti(), m.griglia()
    k = len(g0[g0 <= giov]) - 1
    tab = pd.DataFrame({v: [rend[v][:giov].iloc[-1] - rend[v][:g0[k - n]].iloc[-1] for n in (21, 63, 252)] for v in m.VALUTE})
    tab = tab.sub(tab.mean(axis=1), axis=0)
    w = tab.div(tab.abs().sum(axis=1), axis=0).mean()
    val = c[3:] if c.startswith("USD") else c[:3]
    print(f"   giovedì {giov.date()}: peso a mano di {val} {4 * w[val] / w.drop('USD').abs().sum():+.4f}, motore {m.pesi(rend, inizio, (21, 63, 252))[val]:+.4f}")
    print(f"   notti={notti} cambio/interessi a mano in dollari: {cambio:.2f} / {inter:.2f}; rapporto interessi-cambio a mano {inter / cambio:.5f}, motore {r[1] / r[0]:.5f}; "
          f"conto all'apertura implicito a mano {cambio / r[0]:.2f} e {inter / r[1]:.2f}")
