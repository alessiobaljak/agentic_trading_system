"""Prova 72: dettaglio del controllo 4. Solo presenza dei prezzi all'ora di entrata, nessun valore di prezzo."""
import numpy as np
import pandas as pd
from segnale import LISTE, PRINCIPALE, QUI, VERSIONI, Prezzi, giri, londra16, segnale

prezzi = {v: Prezzi(PRINCIPALE[v]) for v in LISTE}
righe, riassunto = [], []
for nome, (p, tenuta) in VERSIONI.items():
    for v in LISTE:
        s = segnale(v, p)
        P = prezzi[v]
        fatti, tentativi = giri(s.astype(int), tenuta, P)
        for g, ok in tentativi:
            ts = londra16(g)
            i = P.primo(ts)
            ritardo = (P.t[i] - np.datetime64(ts, "ns")) / np.timedelta64(1, "m")
            righe.append({"versione": nome, "valuta": v, "giorno": g.date(), "entrata": bool(ok), "minuti_di_ritardo": int(ritardo)})
        periodi = (s & ~s.shift(1, fill_value=False)).cumsum()[s]
        anno = periodi.index.year
        interi = periodi[anno == 2023].groupby(periodi[anno == 2023]).apply(lambda x: x.index)
        aperti = [any(f["entrata"] <= d for d in idx for f in fatti if f["entrata"] in idx) for idx in interi]
        giorni2023 = s[s & (s.index.year == 2023)].index
        con = sum(P.c_e(londra16(d)) for d in giorni2023)
        t23 = [ok for g, ok in tentativi if g.year == 2023]
        riassunto.append({"versione": nome, "valuta": v, "tentate_2023": len(t23), "mancate_2023": len(t23) - sum(t23), "giorni_segnale_2023": len(giorni2023),
                          "giorni_segnale_con_prezzo": int(con), "periodi_2023": len(interi), "periodi_con_entrata": int(sum(aperti))})
pd.DataFrame(righe).to_csv(QUI / "entrate.csv", index=False)
r = pd.DataFrame(riassunto)
r.to_csv(QUI / "entrate_2023.csv", index=False)
print(r.to_string(index=False))
print(r.groupby("versione").sum(numeric_only=True).to_string())
x = pd.DataFrame(righe)
m = x[(x.versione == "A") & ~x.entrata]
print(m[["valuta", "giorno", "minuti_di_ritardo"]].head(6).to_string(index=False), "\nritardo mediano delle mancate:", m.minuti_di_ritardo.median(), "min", m.minuti_di_ritardo.min(), "max", m.minuti_di_ritardo.max())
