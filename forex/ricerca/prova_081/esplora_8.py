"""Prova 081, ottavo giro: prima e dopo le decisioni delle banche centrali e i dati forti (occupazione, inflazione): andamento medio, continuazione e ritorno."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, VAL, CAL, prezzi
def t(x): x = pd.Series(x).dropna(); return x.mean() / x.std() * np.sqrt(len(x)) if len(x) > 5 else 0
P = prezzi(11).reindex(CAL); N = P.copy(); N["USD"] = 0.0; N = N[G10 + ["USD"]]; N = N.sub(N.mean(axis=1), axis=0) * 1e4        # valore contro la media delle dieci
r = ar.riunioni(); print(r.banca.value_counts().to_dict()); pos = {d: i for i, d in enumerate(CAL)}
mappa = {"Fed": "USD", "FED": "USD", "FOMC": "USD", "BCE": "EUR", "ECB": "EUR", "BoE": "GBP", "BOE": "GBP", "BoJ": "JPY", "BOJ": "JPY", "RBA": "AUD", "SNB": "CHF", "Riksbank": "SEK", "RIKSBANK": "SEK", "Norges": "NOK", "NORGES": "NOK", "Norges Bank": "NOK"}
def righe(eventi, nome):
    R = []
    for et, f in (("media prima -5..-1", lambda s, i: s[i - 1] - s[i - 5]), ("media prima -2..0", lambda s, i: s[i] - s[i - 2]), ("media prima -1..0", lambda s, i: s[i] - s[i - 1]), ("media dopo 1..3", lambda s, i: s[i + 3] - s[i + 1]), ("media dopo 1..6", lambda s, i: s[i + 6] - s[i + 1]), ("continua: dopo 1..3 col segno di 0..1", lambda s, i: (s[i + 3] - s[i + 1]) * np.sign(s[i + 1] - s[i])),
                  ("continua 1..6", lambda s, i: (s[i + 6] - s[i + 1]) * np.sign(s[i + 1] - s[i])), ("continua 1..11", lambda s, i: (s[i + 11] - s[i + 1]) * np.sign(s[i + 1] - s[i])), ("continua 1..21", lambda s, i: (s[i + 21] - s[i + 1]) * np.sign(s[i + 1] - s[i])), ("continua 1..6 dal segno -1..1", lambda s, i: (s[i + 6] - s[i + 1]) * np.sign(s[i + 1] - s[i - 1])),
                  ("prima contro l'ultimo mese -2..0", lambda s, i: -(s[i] - s[i - 2]) * np.sign(s[i - 2] - s[max(i - 22, 0)])), ("prima contro i 5 giorni -1..0", lambda s, i: -(s[i] - s[i - 1]) * np.sign(s[i - 1] - s[max(i - 6, 0)]))):
        x = pd.Series({(i, v): f(N[v].to_numpy(), i) for i, v in eventi if 6 <= i < len(CAL) - 22}); k = np.array([CAL[i].year for i, v in x.index]); R.append({"evento": nome, "che cosa": et, "n": len(x), "media": x.mean(), "t": t(x), **{y: t(x[k == y]) for y in range(2016, 2021)}})
    return R
ev = [(pos[pd.Timestamp(d)], mappa[b]) for b, d in zip(r.banca, r.data) if b in mappa and pd.Timestamp(d) in pos]; out = righe(ev, "tutte")
for v in sorted({v for _, v in ev}): out += [x for x in righe([e for e in ev if e[1] == v], v)]
d = pd.DataFrame(out).round(2); print(d[d.evento == "tutte"].to_string()); print(d[(d.evento != "tutte") & (d.t.abs() > 2)].to_string())
s = sg.sorprese(); s = s[s.giorno >= "2016-01-01"]
for n, rx in (("occupazione", r"Non-Farm Employment Change|^Employment Change|Claimant"), ("inflazione", r"CPI"), ("crescita", r"GDP"), ("vendite", r"Retail Sales"), ("fiducia", r"PMI")):
    q = s[(s.forza == 3) & s.nome.str.contains(rx) & s.valuta.isin(N.columns)].groupby(["giorno", "valuta"]).sorpresa.sum(); ev = [(pos[g], v) for g, v in q.index if g in pos]; d = pd.DataFrame(righe(ev, n)).round(2); print(d[(d.t.abs() > 1.6)].to_string())
    x = pd.Series({(i, v): (N[v].to_numpy()[i + 6] - N[v].to_numpy()[i + 1]) * np.sign(z) for (i, v), z in zip(ev, q[[g in pos for g, _ in q.index]]) if i < len(CAL) - 7}); print(n, "dopo 1..6 col segno della sorpresa", len(x), round(x.mean(), 1), round(t(x), 2))
