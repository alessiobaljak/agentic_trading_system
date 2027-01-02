"""Ricerca di errori dopo il calcolo: il lato di ogni operazione di A concorda con la previsione salvata in quell'istante, e il movimento vero della coppia
dall'istante all'uscita, rifatto dai prezzi in dollari delle due valute, concorda con il guadagno prima delle spese."""
import numpy as np
import pandas as pd

from forex.ricerca.prova_089 import comune as C, comune_prova as P, motore as M, segnali as S

serie = S.serie_della_prova()
c, ex, W, mese, F, valida = P.giro(serie)
op = pd.read_csv(C.QUI / "operazioni_A.csv.gz", parse_dates=["entrata_utc", "uscita_utc"])
g, T = c["g"], c["T"]
ti, to = C.minuti_int(pd.DatetimeIndex(op.entrata_utc)), C.minuti_int(pd.DatetimeIndex(op.uscita_utc))
i = np.searchsorted(T[:, 0], ti, "right") - 1
k = (ti - T[i, 0]) // 30
ia = np.array([M.lati(x)[0] for x in op.coppia])
ib = np.array([M.lati(x)[1] for x in op.coppia])
f = F[i, k, ia] - F[i, k, ib]
concorde = ((f * op.lato.to_numpy()[:, None]) > 0).any(1)


def valore(lato_valuta, t):
    out = np.zeros(len(t))
    for j, v in enumerate(C.VALUTE):
        m = lato_valuta == j
        if m.any():
            segno = 1.0 if C.PAIA[v].endswith("USD") else -1.0
            out[m] = segno * np.log(C.prezzo(serie[C.PAIA[v]], t[m] + 1, 60))
    return out


mossa = (valore(ia, to) - valore(ib, to)) - (valore(ia, ti) - valore(ib, ti))
x = op.lato.to_numpy() * mossa
ok = np.isfinite(x)
out = {"operazioni": len(op), "lato_concorde_con_previsione": int(concorde.sum()), "correlazione_con_prima": float(np.corrcoef(x[ok], op.prima.to_numpy()[ok])[0, 1]),
       "media_prima_da_valute": float(x[ok].mean()), "media_prima": float(op.prima.mean())}
# su tutti gli istanti delle 12 valute, dal 2016: pendenza del movimento dei 60 minuti dopo sulla previsione
sel = g >= "2016-01-01"
y = np.nan_to_num(c["y"][0] * c["typ"][0])[sel, :, :12]
fv = F[sel, :, :12, 0]
for nome, m in (("tutti", np.abs(fv) > 0), ("previsioni_grandi", np.abs(fv) >= 0.00027)):
    out[f"pendenza_{nome}"] = float((fv[m] * y[m]).sum() / (fv[m] ** 2).sum())
    out[f"media_nel_verso_{nome}"] = float((np.sign(fv[m]) * y[m]).mean())
    out[f"casi_{nome}"] = int(m.sum())
pd.DataFrame([out]).to_csv(C.QUI / "controllo_verso.csv", index=False)
print(out)
