"""Domanda del proprietario, 2 gennaio 2027: «Sei sicuro che queste spese siano reali? Non gonfiate?». Rifà l'esame di ogni prova con le sole spese di prezzo
(differenza e scarti) moltiplicate per 1, 0,4 (il broker più economico) e 0 (gratis); gli interessi restano. Per il gruppo il peso costante si ricava dalla serie
salvata e si controlla che la riproduca; poi ogni coppia da sola, 1 volta il conto. Le entrate e le uscite restano quelle delle prove.
Uso: PYTHONPATH=. python3 forex/ricerca/controllo_spese/rifai.py"""
import glob
import re
from pathlib import Path

import numpy as np
import pandas as pd

from forex.ricerca import dati, esame as E

R = Path("forex/ricerca"); QUI = Path(__file__).parent; CAL = dati.calendario(); LIV = (1.0, 0.4, 0.0)
LORDO = ["lordo", "prima_delle_spese", "cambio", "prezzo"]; PIU = ["interessi_incassati", "incassati", "int_incassati", "notte_incassata", "notte", "interessi"]
MENO = ["interessi_pagati", "pagati", "int_pagati", "notte_pagata", "correzione_hk"]
COSTI = ["differenza", "scarto", "spese", "diff", "spesa_diff", "spese_prezzo", "spesa_prezzo", "c_differenza", "c_scarto", "scarto_extra", "notizie", "differenza_e_scarto"]
USCITA = ["uscita_utc", "uscita", "chiusura_utc", "chiusura", "chiusa_utc", "t_uscita", "ora_uscita", "uscita_new_york"]


def leggi(f):
    d = pd.read_csv(f); g = next((c for c in LORDO if c in d), None); u = next((c for c in USCITA if c in d), None)
    if g is None or u is None: return None
    if "coppia" not in d: d["coppia"] = "?"
    pos = sum((d[c].fillna(0).abs() if c in ("interessi_incassati", "incassati", "int_incassati", "notte_incassata") else d[c].fillna(0)) for c in PIU if c in d)
    neg = sum(d[c].fillna(0).abs() for c in MENO if c in d)
    d["_lordo"] = d[g]; d["_int"] = pos - neg
    netto = "netto" if "netto" in d else ("netto_prezzo" if "netto_prezzo" in d else None)
    if "netto_prezzo" in d and "netto" not in d: d["_costo"] = d["_lordo"] - d["netto_prezzo"]
    elif any(c in d for c in COSTI): d["_costo"] = sum(d[c].fillna(0).abs() for c in COSTI if c in d)
    else: d["_costo"] = d["_lordo"] + d["_int"] - d[netto]
    t = pd.to_datetime(d[u]); t = t.dt.tz_localize(None) if t.dt.tz is not None else t
    ny = t if "new_york" in u else t.dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None)
    d["_giorno"] = (ny + pd.Timedelta(hours=7)).dt.normalize(); k = CAL.searchsorted(d["_giorno"]); d["_giorno"] = CAL[np.minimum(k, len(CAL) - 1)]
    return d


def serie(d, liv, peso=1.0):
    x = ((d["_lordo"] + d["_int"] - liv * d["_costo"]) * peso).groupby(d["_giorno"]).sum(); return x.reindex(CAL).fillna(0.0)


def pesi(d):
    """Le letture possibili del gruppo: peso scritto nel file oppure costante, tutte le righe o solo quelle del gruppo."""
    out = {"tutte": pd.Series(1.0, index=d.index)}
    for c in ("quota_nel_gruppo", "peso28", "quota", "peso"):
        if c in d: out[c] = d[c].fillna(0).abs()
    for c in ("gruppo", "nel_gruppo", "in_32", "fatta_nel_gruppo", "lettura"):
        if c in d:
            for v in d[c].dropna().unique()[:6]:
                for n, p in list(out.items()):
                    if "|" not in n: out[f"{n}|{c}={v}"] = p * (d[c] == v)
    return out


righe, coppie = [], []
for f in sorted(glob.glob(str(R / "prova_*/operazioni_*.csv*"))):
    m = re.search(r"prova_(\d+)/operazioni_([ABC]|V[123])\.csv", f)
    if not m or int(m[1]) in (25, 29, 27, 37): continue
    d = leggi(f); sf = R / f"prova_{m[1]}/serie_{m[2]}.csv"
    if d is None or not sf.exists(): righe.append((int(m[1]), m[2], "non leggibile")); continue
    s = pd.read_csv(sf, index_col=0, parse_dates=True); s = s[[c for c in s if "nett" in c] or s.columns[:1]].iloc[:, 0].reindex(CAL).fillna(0.0)
    best = (-1, None, 0, None)
    for n, p in pesi(d).items():
        x = serie(d, 1.0, p); v = float(x @ x)
        if v == 0: continue
        w = float(x @ s) / v; c = float(np.corrcoef(x.resample("ME").sum(), s.resample("ME").sum())[0, 1])
        if c > best[0]: best = (c, n, w, p)
    c, n, w, p = best; k = p > 0; r = dict(prova=int(m[1]), versione=m[2], peso=n, concordanza=round(c, 3), operazioni=int(k.sum()),
                                          lordo_medio=d["_lordo"][k].mean() * 1e4, costo_medio=d["_costo"][k].mean() * 1e4)
    for l in LIV:
        x = s + (serie(d, l, p * w) - serie(d, 1.0, p * w)); e = E.esame(x, [E.sharpe(x)])
        r |= {f"anno_{l}": e["rendimento_annuo"] * 100, f"t_{l}": e["t_robusto"], f"persi_{l}": len(e["anni_in_perdita"])}
    righe.append(r)
    for cp, g in d.groupby("coppia"):
        if cp == "?" or len(g) < 30: continue
        for l in LIV:
            x = serie(g.drop_duplicates(subset=[q for q in ("_giorno", "lato", "_lordo", "_costo") if q in g]), l); e = E.esame(x, [E.sharpe(x)])
            coppie.append((int(m[1]), m[2], cp, l, len(g), e["rendimento_annuo"] * 100, e["t_robusto"], len(e["anni_in_perdita"])))
t = pd.DataFrame([r for r in righe if isinstance(r, dict)]); t.round(3).to_csv(QUI / "gruppi.csv", index=False)
print([r for r in righe if not isinstance(r, dict)])
pd.set_option("display.width", 250); print(t.round(2).to_string())
c = pd.DataFrame(coppie, columns=["prova", "versione", "coppia", "livello", "operazioni", "anno", "t", "anni_persi"]); c.round(3).to_csv(QUI / "coppie.csv.gz", index=False)
for l in LIV:
    g = c[c.livello == l]; print("livello", l, "casi", len(g), "in guadagno", int((g.anno > 0).sum()), "t>=3", int((g.t >= 3).sum()), "nessun anno perso", int((g.anni_persi == 0).sum()), "tutti e due", int(((g.t >= 3) & (g.anni_persi == 0)).sum()))
print(c[(c.livello < 1) & (c.t >= 3)].sort_values("t", ascending=False).head(25).round(2).to_string())
