"""Misura preliminare per REGOLE_346 (solo fino al 31/12/2024): somiglianze, soldi usati di giorno e di notte, prezzi dei titoli della 176.
Nessun rendimento di conti combinati. PYTHONPATH=. python3 stock/insieme/misura/misura_346.py"""
from pathlib import Path
import numpy as np
import pandas as pd
from stock.insieme import calcolo_224 as C
from stock.ricerca import vault

QUI = Path(__file__).resolve().parent
D = C.carica()
i0 = D["i0"]
# rendimenti giornalieri di ognuna (da sole)
A = pd.read_csv(C.RIS / "serie.csv.gz", index_col=0, parse_dates=True)["A"]
S = pd.DataFrame({"conto224": A, "vix": C.sola(D, "VIX"), "feste_L2": C.sola(D, "20", ell=2.0), "notte176": D["s176"], "SPY": D["spy"]})
S = vault.taglia(S).loc["2018-01-02":"2024-12-31"].dropna()
c = D["cc"].reindex(S.index).fillna(0.0)
X = S.sub(c, axis=0)
X["notte176"] = S["notte176"]
X.corr().round(2).to_csv(QUI / "346_correlazione.csv")
M = (1 + S).resample("ME").prod() - 1
M.corr().round(2).to_csv(QUI / "346_correlazione_mesi.csv")
# quando le altre perdono: media di ognuna nei mesi in cui la riga perde
q = pd.DataFrame({k: M[M[k] < 0].mean() * 100 for k in M.columns}).T
q.round(2).to_csv(QUI / "346_quando_perde.csv")
# esposizione lorda di giorno e di notte
wn, wd = C.unisci(D, C.q_A())
m = C.moltiplicatore(D, wn, wd)


def taglia(w):
    g = np.abs(w).sum(1)
    return np.abs(w * np.where(g > C.TETTO, C.TETTO / np.maximum(g, 1e-12), 1.0)[:, None]).sum(1)


L = {"conto224": (taglia(wn * m[:, None]), taglia(wd * m[:, None])), "vix": tuple(np.abs(D["H"]["VIX"][j]).sum(1) for j in (0, 1)),
     "feste_L2": tuple(2 * np.abs(D["H"]["20"][j]).sum(1) for j in (0, 1))}
sel = (D["cal"] >= "2018-01-02")
R = []
for k, (n, g) in L.items():
    for nome, v in (("notte", n[sel]), ("giorno", g[sel])):
        R.append({"strategia": k, "quando": nome, "media": v.mean(), "massimo": v.max(), "giorni_con_posizione": (v > 1e-9).mean()})
pd.DataFrame(R).round(3).to_csv(QUI / "346_esposizione.csv", index=False)
# somma a parti intere: quanto spesso comprato+venduto supererebbe 2 (senza rendimenti)
notte = (L["conto224"][0] + L["vix"][0] + L["feste_L2"][0])[sel]
giorno = (L["conto224"][1] + L["vix"][1] + L["feste_L2"][1])[sel]
T = []
for nome, q4, q176 in (("un_quarto_ciascuna", 1 / 4, 1 / 4), ("borsa_un_terzo_notte_mezza", 1 / 3, 0.5), ("borsa_un_terzo_notte_intera", 1 / 3, 1.0)):
    n, g = notte * q4 + q176, giorno * q4
    T.append({"quote": nome, "notte_media": n.mean(), "notte_max": n.max(), "notte_sopra_1_9": (n > 1.9).mean(), "giorno_media": g.mean(), "giorno_max": g.max()})
pd.DataFrame(T).round(3).to_csv(QUI / "346_limiti.csv", index=False)
for f in ("346_correlazione", "346_correlazione_mesi", "346_quando_perde", "346_esposizione", "346_limiti"):
    print(f)
    print(pd.read_csv(QUI / f"{f}.csv").to_string(index=False))
