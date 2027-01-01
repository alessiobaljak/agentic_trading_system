"""Controllo indipendente di operazioni estratte a caso (seme 40): ciclo semplice minuto per minuto, senza motore.py. Stampa a schermo."""
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese

NY, LO, GMT = ZoneInfo("America/New_York"), ZoneInfo("Europe/London"), ZoneInfo("UTC")
T = Path(__file__).parent.parent / "dati" / "p040" / "tmp"
d = pd.read_parquet(T / "candidate_k1.parquet")
d = d[(d.versione == "A") & (d.giorno >= "2016-01-01")]
rng = np.random.default_rng(40)
scelte = [d[(d.lato == 1) & (d.tipo == "protezione")], d[(d.lato == -1) & (d.tipo == "tempo")], d[d.interessi != 0], d[(d.lato == -1) & (d.tipo == "protezione")], d[d.c_scarto < -(d.coppia.map(spese.scarto) * 3.5)]]
BANCHE = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": "America/New_York", "NORGES": "Europe/Oslo",
          "RBA": "Australia/Sydney", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}
riunioni = [pd.Timestamp(f"{b.data} {b.ora_locale}").tz_localize(BANCHE[b.banca]).tz_convert("UTC")
            for b in pd.read_csv(T.parents[2] / "banche_centrali.csv").itertuples()]


def per(t):
    u = pd.Timestamp(t).tz_localize("UTC")
    n, l, f = u.tz_convert("America/New_York"), u.tz_convert("Europe/London"), u.tz_convert("Europe/Berlin")
    orari = [(n, 8, 30), (n, 10, 0), (n, 14, 0), (l, 12, 0), (l, 7, 0) if l.year >= 2020 else (l, 9, 30),
             (f, 13, 45) if u < pd.Timestamp("2022-07-01", tz="UTC") else (f, 14, 15)]
    vicino = any(abs(x.hour * 60 + x.minute - h * 60 - m) <= 5 for x, h, m in orari)
    return 3 if vicino or any(abs((u - e).total_seconds()) <= 300 for e in riunioni) else 1


for g in scelte:
    r = g.iloc[int(rng.integers(len(g)))]
    c, lato, giorno = r.coppia, int(r.lato), r.giorno
    x = dati.minuti(c, range(giorno.year - 1, min(giorno.year + 1, 2025)))
    per_giorno = {}
    for t, riga in x[(x.index > giorno - timedelta(days=50)) & (x.index < giorno + timedelta(days=6))].iterrows():
        n = t.to_pydatetime().replace(tzinfo=GMT).astimezone(NY)
        per_giorno.setdefault((n + timedelta(hours=7)).date(), []).append((t, riga.o, riga.h, riga.l, riga.c))
    validi = [k for k, v in sorted(per_giorno.items()) if len(v) >= 60 and k.weekday() < 5]
    oggi = validi.index(giorno.date())
    ieri = per_giorno[validi[oggi - 1]]
    O, H, L, C = ieri[0][1], max(z[2] for z in ieri), min(z[3] for z in ieri), ieri[-1][4]
    a20 = sum(max(z[2] for z in per_giorno[k]) - min(z[3] for z in per_giorno[k]) for k in validi[oggi - 20:oggi]) / 20
    liv, p = (L if lato > 0 else H), 0.1 * a20
    rotto, prima, minimo, massimo, ent = False, None, 9e9, 0, None
    for t, o, h, l, cl in per_giorno[giorno.date()]:
        u = t.to_pydatetime().replace(tzinfo=GMT)
        if ent is None:
            fin = u.astimezone(LO).hour >= 8 and u.astimezone(NY).hour < 12
            if fin and rotto and prima is not None and (prima < liv if lato > 0 else prima > liv) and (h >= liv if lato > 0 else l <= liv):
                dif = float(spese.differenza(c, [t])[0])
                base, dif = dif, dif * per(t)
                ent = (t, max(liv, o) if lato > 0 else min(liv, o), dif, minimo if lato > 0 else massimo * (1 + base))
            else:
                rotto |= (l <= liv - p) if lato > 0 else (h >= liv + p)
                minimo, massimo, prima = min(minimo, l), max(massimo, h), cl
    t_in, grezzo, dif, S = ent
    sc = spese.scarto(c)
    limite = datetime(giorno.year, giorno.month, giorno.day, 15, 55, tzinfo=NY)
    esito = None
    for t, o, h, l, cl in [z for k in sorted(per_giorno) if k >= giorno.date() for z in per_giorno[k] if z[0] >= t_in]:
        u = t.to_pydatetime().replace(tzinfo=GMT)
        d_ora = float(spese.differenza(c, [t])[0]) * per(t)
        if (l <= S) if lato > 0 else (h * (1 + d_ora) >= S):
            fuori = S if t == t_in else (min(S, o) if lato > 0 else max(S, o * (1 + d_ora)))
            esito = ("protezione", t, fuori, d_ora)
            break
        if u >= limite:
            esito = ("tempo", t, o if lato > 0 else o * (1 + d_ora), d_ora)
            break
    ask = grezzo * (1 + dif) if lato > 0 else grezzo
    print(f"\nper in entrata {per(t_in)}, in uscita {per(esito[1])}")
    print(f"{c} {'compra' if lato > 0 else 'vende'} {giorno.date()} ieri O {O} H {H} L {L} C {C} pos {(O - L) / (H - L):.2f}/{(C - L) / (H - L):.2f} p {p:.5f}")
    print(f" entrata a mano {t_in} (Londra {t_in.tz_localize('UTC').tz_convert(LO):%H:%M}, New York {t_in.tz_localize('UTC').tz_convert(NY):%H:%M}) grezzo {grezzo} diff {dif:.5%} scarto {sc:.3%} S {S:.6f}")
    print(f" motore  {r.t_entrata} entrata {r.entrata:.6f} S {r.S:.6f}")
    print(f" uscita a mano {esito[1]} {esito[0]} prezzo {esito[2]:.6f} | motore {r.t_uscita} {r.tipo} {r.uscita:.6f}")
    for molt in (1, 3):
        e = ask * (1 + lato * sc * molt)
        for mu in (1, 3):
            f = esito[2] * (1 - lato * sc * mu)
            if abs(e / r.entrata - 1) < 1e-8 and abs(f / r.uscita - 1) < 1e-8:
                print(f" spese combaciano: per {molt} in entrata, per {mu} in uscita; netto prezzo a mano {lato * (f / e - 1):.5%} motore {r.netto_prezzo:.5%}")
    if r.interessi != 0:
        ts = spese.tassi()
        gg = pd.date_range(giorno, esito[1] + pd.Timedelta(hours=2), freq="D")[:-1] if esito[1].date() > giorno.date() else [giorno]
        for q in gg:
            if q.weekday() < 5:
                tb, tq = ts.loc[q, c[:3]], ts.loc[q, c[3:]]
                m = max(spese.MARGINE.get(c[:3], 0.0075), spese.MARGINE.get(c[3:], 0.0075))
                n = 3 if q.weekday() == (3 if c in spese.GIOVEDI else 2) else 1
                print(f" notte {q.date()} tasso {c[:3]} {tb:.4%} {c[3:]} {tq:.4%} margine {m:.2%} notti {n}: {n * (lato * (tb - tq) - m) / 360:.6%}")
        print(f" interessi motore {r.interessi:.6%}")
