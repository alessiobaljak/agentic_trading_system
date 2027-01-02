"""Prova 081, quarantacinquesimo giro: ogni misura pesata con quanto ha reso nell'ultimo periodo (solo passato): le misure che hanno funzionato continuano a funzionare? E il misto si regola sui suoi ultimi mesi?"""
import numpy as np, pandas as pd, contextlib, io, sys
with contextlib.redirect_stdout(io.StringIO()):
    from forex.ricerca.prova_081.esplora_39 import X as MIS
from forex.ricerca.prova_081 import lab, ricette as rc
from forex.ricerca.prova_081.lab import G10, prezzi, quote, z, sh, prova
P = prezzi(11); V = lab.vol()[G10]; e = P[G10].diff().shift(-1) / V * 260 ** .5                        # rendimento del giorno dopo, in unità di rischio
Z = {k: f.clip(-2.5, 2.5).fillna(0.0) for k, f in MIS.items()}; r = pd.DataFrame({k: (f * e.sub(e.mean(axis=1), axis=0)).mean(axis=1) for k, f in Z.items()}).fillna(0.0); noto = r.shift(1)   # il guadagno di ieri si conosce oggi
def pesata(vita, modo, nomi=None, mensile=True):
    n = nomi or list(Z); q = noto[n]["2015":]; m = q.ewm(halflife=vita, min_periods=60).mean(); s = q.ewm(halflife=vita, min_periods=60).std(); t = (m / s).fillna(0.0); t = t[~t.index.to_period("M").duplicated()].reindex(t.index).ffill() if mensile else t
    if modo == "segno": w = np.sign(t)
    elif modo == "migliori": a = t.abs().rank(axis=1, ascending=False) <= 15; w = np.sign(t) * a
    else: w = t
    o = sum(Z[k].mul(w[k].reindex(P.index).fillna(0.0), axis=0) for k in n); return o
R = []
def val(nome, o): x = prova(quote(o, lisciato=8)); R.append({"nome": nome, "netto": sh(x), "dal 2017": sh(x["2017":]), **{str(a): x[str(a)].sum() * 100 for a in range(2016, 2021)}})
for v in (60, 125, 250, 500):
    for modo in ("lineare", "segno", "migliori"): val(f"vita {v} {modo}", pesata(v, modo))
pr = [k for k in Z if k.startswith(("mom", "media", "valore", "dal ", "momento", "vol", "camb vol", "asim", "massimo", "minimo", "beta dollaro"))]
for v in (125, 250): val(f"vita {v} lineare solo prezzo", pesata(v, "lineare", pr)); val(f"vita {v} lineare senza prezzo", pesata(v, "lineare", [k for k in Z if k not in pr]))
print(pd.DataFrame(R).set_index("nome").round(2).to_string())
# memoria dei guadagni: su tutte le misure, il rendimento del mese dopo dato quello dei mesi prima
M = r["2015":].groupby(r["2015":].index.to_period("M")).mean()
for k in (1, 3, 6, 12): a = M.rolling(k).mean().shift(1); b = M; ok = a.notna(); print("memoria", k, "mesi: legame", round(np.corrcoef(a[ok].stack(), b[ok].stack())[0, 1], 3))
B = prova(quote(rc.fra_valute(sum(rc.fra_valute(f) for f in (rc.fondi(), rc.ritorno(rc.prezzi(11).reindex(rc.GG).ffill()), rc.fiducia()))), lisciato=8))
for k in (63, 125, 250): a = B.rolling(k).sum().shift(1); print("misto: dopo", k, "giorni buoni", round(sh(B[a > a.median()]), 2), "dopo giorni peggiori", round(sh(B[a <= a.median()]), 2))
