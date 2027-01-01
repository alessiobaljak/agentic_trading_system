"""Controllo a mano: tre giorni di A riletti dai file grezzi, senza usare calcolo.py per i conti."""
import numpy as np, pandas as pd
from forex.ricerca import spese, dati
from forex.ricerca.prova_003 import calcolo as C
rng = np.random.default_rng(3); cal = dati.calendario()
ny = lambda g: pd.Timestamp(g).tz_localize("America/New_York").utcoffset(); ff = lambda g: pd.Timestamp(g).tz_localize("Europe/Berlin").utcoffset()
sfasati = [g for g in cal if ff(g) - ny(g) != pd.Timedelta(hours=6)]
scelte = [(rng.choice(cal), "EURUSD", "mattina"), (rng.choice(sfasati), "GBPUSD", "pomeriggio"), (C.BCE[rng.integers(len(C.BCE))], "EURUSD", "mattina")]
for g, cp, nome in scelte:
    g = pd.Timestamp(g); gm = C.MATTINA if nome == "mattina" else C.SERA
    raw = pd.read_parquet(dati.DATI / "minuti" / f"{cp}_{g.year}.parquet")
    (he, ce), (hu, cu), lato = gm[1], gm[2], gm[3]
    te = pd.Timestamp(f"{g.date()} {he}", tz=ce).tz_convert("UTC").tz_localize(None); tu = pd.Timestamp(f"{g.date()} {hu}", tz=cu).tz_convert("UTC").tz_localize(None)
    a = raw[raw.index >= te].iloc[0]; b = raw[raw.index >= tu].iloc[0]; ia, ib = raw[raw.index >= te].index[0], raw[raw.index >= tu].index[0]
    p0, p1 = float(a.o), float(b.o); lordo = lato * (p1 / p0 - 1)
    mu = 3 if (g in C.BCE and nome == "mattina") else 1
    d0, d1 = spese.differenza(cp, [ia])[0], spese.differenza(cp, [ib])[0]; s = spese.scarto(cp)
    netto = lordo - (d0 + d1 * mu) / 2 - s * (1 + mu)
    eng = C.gamba(dati.minuti(cp, [g.year]), cp, gm); r = eng[eng.giorno == g].iloc[0]
    print(f"{g.date()} {cp} {nome} lato {lato:+d} | entrata {ia} UTC ({pd.Timestamp(ia).tz_localize('UTC').tz_convert(ce):%H:%M %Z}) p {p0:.5f} | uscita {ib} UTC ({pd.Timestamp(ib).tz_localize('UTC').tz_convert('America/New_York'):%H:%M} NY) p {p1:.5f}")
    print(f"   lordo {lordo*1e4:+.3f} diff {d0*1e4:.3f}/{d1*1e4:.3f} x{mu} scarto {s*1e4:.2f} netto {netto*1e4:+.3f} punti base; interessi 0 | programma {(r.lordo-r.differenza-r.scarto)*1e4:+.3f}")
    assert np.isclose(netto, r.lordo - r.differenza - r.scarto)
