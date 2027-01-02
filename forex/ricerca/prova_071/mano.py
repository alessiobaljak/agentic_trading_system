"""Prova 071: tre operazioni di A scelte a caso (seme 71) ricalcolate dai file originali, senza il motore. I prezzi restano nella cartella dei dati."""
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI)); sys.path.insert(0, str(QUI.parents[2]))
from forex.ricerca import dati, spese
from segnale import VALUTE, calendario_entrate, rapporti

FUORI = QUI.parent / "dati" / "p071"
COPPIA = {v: (v + "USD" if v in ("EUR", "GBP", "AUD", "NZD") else "USD" + v) for v in VALUTE}
t = rapporti()
cal = pd.read_parquet(FUORI / "calendario.parquet")


def z_a_mano(v, data):
    g = t[t.v == v].sort_values("d").reset_index(drop=True)
    i = int(g.index[g.d == data][0])
    n = [(g.asset_mgr_positions_long[k] - g.asset_mgr_positions_short[k]) / g.open_interest_all[k] if k >= 0 else None for k in range(i - 56, i + 1)]
    f = [None if n[k] is None or n[k - 4] is None else n[k] - n[k - 4] for k in range(4, len(n))]
    prima = [x for x in f[-53:-1] if x is not None]
    return f[-1] / np.std(prima, ddof=1) if len(prima) >= 40 else None


def pesi(r):
    z = {v: z_a_mano(v, r.rapporto) for v in VALUTE}; z["USD"] = 0.0
    o = sorted(z, key=lambda v: (-z[v], v))
    return {v: (0.5 if v in o[:3] else -0.5 if v in o[-3:] else 0.0) for v in z}, z


lati = []                  # per valuta: tratti con lo stesso lato
aperti = {v: None for v in VALUTE}
for r in cal.itertuples():
    w = {v: 0.0 for v in VALUTE} if r.senza else pesi(r)[0]
    for v in VALUTE:
        s = np.sign(w[v]); a = aperti[v]
        if (a[1] if a else 0) != s:
            if a:
                lati.append((v, a[0], r.Index, a[1]))
            aperti[v] = (r.Index, s) if s else None

rng = np.random.default_rng(71)
while True:
    scelte = [lati[i] for i in sorted(rng.choice(len(lati), 3, replace=False))]
    segni = {s if COPPIA[v].endswith("USD") else -s for v, _, _, s in scelte}
    if segni == {1, -1}:
        break
out = []
for v, a, b, s in scelte:
    c = COPPIA[v]; lato = int(s if c.endswith("USD") else -s)
    ra, rb = cal.loc[a], cal.loc[b]
    m = dati.minuti(c, [ra.giorno.year] if ra.giorno.year == rb.giorno.year else [ra.giorno.year, rb.giorno.year])
    def prezzo(x):
        s_ = m[(m.index >= x) & (m.index < x + pd.Timedelta(minutes=30))]
        return s_.index[0], float(s_["o"].iloc[0])
    (ta, pa), (tb, pb) = prezzo(ra.istante), prezzo(rb.istante)
    sc = spese.scarto(c)
    da = float(spese.differenza(c, [ra.istante])[0]); db = float(spese.differenza(c, [rb.istante])[0])
    q = (lambda p: 1.0) if c.endswith("USD") else (lambda p: 1 / p)
    u = 1 / (pa * q(pa))                                    # unità per un dollaro di valore all'apertura
    lordo = lato * (pb - pa) * u * q(pb)
    diff = -u * q(pb) * (pa * da if lato > 0 else pb * db)
    scar = -u * q(pb) * (pa + pb) * sc
    g = dati.giorni(c)["c"].reindex(dati.calendario()).ffill()
    notti = g[(g.index >= ra.giorno) & (g.index < rb.giorno)]
    interessi = sum(u * p * q(p) * float(spese.notte(c, [d], lato)[0]) for d, p in notti.items())
    netto = lordo + diff + scar + interessi
    w, z = pesi(cal.loc[a]) if not ra.senza else ({}, {})
    out.append({"coppia": c, "lato": lato, "rapporto_entrata": str(ra.rapporto.date()), "segnali": {k: round(float(x), 2) for k, x in z.items()},
                "entrata": str(ta), "uscita": str(tb), "prezzo_entrata": pa, "prezzo_uscita": pb, "differenza_entrata": da, "differenza_uscita": db, "scarto": sc,
                "giorni_con_notte": len(notti), "lordo": lordo, "differenza": diff, "scarto_pagato": scar, "interessi": interessi, "netto": netto})
(FUORI / "mano.json").write_text(json.dumps(out, indent=1))
for o in out:
    print({k: (round(x, 7) if isinstance(x, float) else x) for k, x in o.items() if k not in ("segnali", "prezzo_entrata", "prezzo_uscita")})
    print("   segnali:", o["segnali"])
print("tratti in tutto:", len(lati))
