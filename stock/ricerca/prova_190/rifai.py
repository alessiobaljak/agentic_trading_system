"""Prova 190 bis: rifà da zero (senza conto.py né eventi.py) 5 operazioni a caso dai file di prezzo e tutto il conto della V0.
Uso: python3 -m stock.ricerca.prova_190.rifai"""
from pathlib import Path
import numpy as np, pandas as pd

QUI = Path(__file__).parent; DATI = QUI.parent / "dati"; BARRE = DATI / "p190" / "barre"


def chiusure(s, tipo):
    nome = f"alpaca_{s}_1Day_2015-01-01_2024-12-31_{tipo}.csv.gz"
    d = pd.read_csv(DATI / nome if (DATI / nome).exists() else BARRE / nome)
    return pd.Series(d.Close.to_numpy(float), index=d.ora.str[:10])


spy = chiusure("SPY", "all").loc["2016-01-01":]; giorni = list(spy.index)
op = pd.read_csv(QUI / "risultati" / "operazioni_V0.csv"); ev = pd.read_csv(DATI / "p190" / "eventi.csv", keep_default_na=False).set_index("acc")
serie = pd.read_csv(QUI / "risultati" / "serie.csv.gz", index_col=0)
rett = pd.read_csv(QUI.parent / "rettifiche_sbagliate.csv", keep_default_na=False)
R = []
for o in op.sample(5, random_state=190005).itertuples():
    e = ev.loc[o.acc]; acc = pd.Timestamp(e.accettato); g = str(acc.date())
    i = next(k for k, d in enumerate(giorni) if d > g or (d == g and acc.hour * 60 + acc.minute <= 930))
    x = i + 10
    gr, co = chiusure(o.simbolo, "raw"), chiusure(o.simbolo, "all")
    pe, px = gr[giorni[i]], gr[giorni[x]]; ae, ax = co[giorni[i]], co[giorni[x]]
    r = ax / ae - 1; m = spy.iloc[x] / spy.iloc[i] - 1
    netto = (1 + r) * (1 - 0.0005 - 0.0000206) / (1 + 0.0005) - 1
    R.append(dict(simbolo=o.simbolo, accettato=str(acc), entrata=giorni[i], uscita=giorni[x], grezzo_entrata=pe, grezzo_uscita=px, rend_grezzo=px / pe - 1, rend_corretto=r, spy=m,
                  spese=r - netto, prima=r - m, dopo=netto - m, date_uguali=giorni[i] == o.entrata and giorni[x] == o.uscita, scarto_prima=abs(r - m - o.prima), scarto_dopo=abs(netto - m - o.dopo),
                  rettifica=bool(((rett.simbolo == o.simbolo) & (rett.giorno > giorni[i]) & (rett.giorno <= giorni[x])).any())))
R = pd.DataFrame(R); R.to_csv(QUI / "risultati" / "rifatte_a_mano.csv", index=False)
print(R[["simbolo", "accettato", "entrata", "uscita", "grezzo_entrata", "grezzo_uscita", "rend_grezzo", "rend_corretto", "spese", "dopo"]].round(5).to_string(index=False))
print("date uguali", int(R.date_uguali.sum()), "su 5 | scarto massimo prima e dopo le spese", float(R[["scarto_prima", "scarto_dopo"]].max().max()))

# tutto il conto, dalle sole date e dai simboli delle operazioni
P = {s: co.reindex(giorni).ffill() for s in set(op.simbolo) for co in [chiusure(s, "all")]}
for s, g in rett[["simbolo", "giorno"]].itertuples(index=False):
    if s in P and g in P[s].index:
        print("ATTENZIONE rettifica su un titolo comprato:", s, g)
spyq = (1 - 0.0002) / spy.iloc[0]; pos = []; eq = []
for t, d in enumerate(giorni):
    for p in [p for p in pos if p["x"] == d]:
        spyq += p["q"] * P[p["s"]].iloc[t] * (1 - 0.0005 - 0.0000206) / (spy.iloc[t] * 1.0002); pos.remove(p)
    for o in op[op.entrata == d].itertuples():          # nell'ordine in cui il conto le ha aperte
        tot = spyq * spy.iloc[t] + sum(p["q"] * P[p["s"]].iloc[t] for p in pos)
        v = min(0.05 * tot, spyq * spy.iloc[t]); spyq -= v / spy.iloc[t]
        pos.append(dict(s=o.simbolo, x=o.uscita if o.chiusa else "", q=v * (1 - 0.0002 - 0.0000206) / 1.0005 / P[o.simbolo].iloc[t]))
    eq.append(spyq * spy.iloc[t] + sum(p["q"] * P[p["s"]].iloc[t] for p in pos))
mio = np.cumprod(1 + serie.V0.to_numpy())
print("conto rifatto: valore finale", round(eq[-1], 5), "contro", round(mio[-1], 5), "| scarto massimo giornaliero", float(np.max(np.abs(np.array(eq) / mio - 1))))
