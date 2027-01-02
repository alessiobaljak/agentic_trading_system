"""Prova 081, ventiquattresimo giro: la direzione del dollaro con le stesse famiglie lente (fondi, ritorno, fiducia), tassi, borse, paura; e coppie legate fra loro (rapporti che tornano)."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, VAL, CAL, prezzi, riga, tabella, a_rischio, prova, sh
P = prezzi(11); dol = -P[G10].mean(axis=1); V = lab.vol(); R = []; g7 = ["EUR", "GBP", "JPY", "CHF", "AUD", "NZD", "CAD"]; SOFT = r"PMI|ISM|Confidence|Sentiment|ZEW|Ifo"
def zt(x, k=250): return ((x - x.rolling(k, min_periods=100).mean()) / x.rolling(k, min_periods=100).std()).clip(-2.5, 2.5)
def sc(x, k=250): return (x / x.rolling(k, min_periods=100).std()).clip(-2.5, 2.5)
S = {}
for n in ("gestori", "veloci", "piccoli"):
    for k in (13, 26, 52): S[f"fondi {n}{k}"] = sg.fondi_giorno(n, lambda t: (t - t.rolling(k, min_periods=13).mean()) / t.rolling(k, min_periods=13).std())[g7].mean(axis=1)
for k in (5, 10, 21, 42, 63, 130, 260): S[f"media{k}"] = sc(dol - dol.rolling(k).mean())
for k in (1, 2, 3, 5, 10, 21, 63): S[f"mom{k}"] = sc(dol.diff(k))
for k in (21, 63, 126):
    f = sg.indice_sorprese(k, 1, "sorpresa", SOFT); S[f"fiducia{k}"] = sc(f["USD"] - f[g7].mean(axis=1)); S[f"fiducia solo USA{k}"] = sc(f["USD"]); d = sg.indice_sorprese(k); S[f"dati{k}"] = sc(d["USD"] - d[g7].mean(axis=1)); S[f"fiducia mondo{k}"] = sc(f.mean(axis=1))
D = sg.due_anni(); sp = D["USD"] - D[["EUR", "GBP", "AUD", "JPY", "SEK"]].mean(axis=1)
for k in (5, 21, 63, 126): S[f"titoli{k}"] = sc(sp.diff(k)); S[f"titoli USA{k}"] = sc(D["USD"].diff(k)); b = sg.borse(); S[f"borsa USA{k}"] = sc(b["USD"].diff(k)); S[f"borsa USA contro{k}"] = sc((b["USD"] - b[["EUR", "GBP", "JPY", "AUD"]].mean(axis=1)).diff(k)); S[f"oro{k}"] = sc(sg.materie("XAUUSD").reindex(P.index).diff(k)); S[f"petrolio{k}"] = sc(sg.materie("BCOUSD").reindex(P.index).diff(k))
for n, s in S.items():
    for L in (5,): w = pd.DataFrame({c: -s / 9 for c in G10}).fillna(0.0).ewm(halflife=L).mean() if not n.startswith("mom") or int(n[3:]) > 9 else pd.DataFrame({c: -s / 9 for c in G10}).fillna(0.0); w = a_rischio(w) * 1.0; a = riga(n, w); b_ = riga("- " + n, -w); R.append(a if a["lordo"] > 0 else b_)
d = pd.DataFrame(R); d["anni+"] = (d[[str(y) for y in range(2016, 2021)]] > 0).sum(axis=1); print("misure", len(d), "lordo medio", d.lordo.mean().round(2)); print(d.sort_values("netto", ascending=False).head(18).round(2).set_index("nome").to_string())
# coppie vicine: distanza dalla media lunga, entrata oltre una soglia, uscita alla media
R = []
for a_, b_ in (("AUD", "NZD"), ("EUR", "CHF"), ("EUR", "GBP"), ("SEK", "NOK"), ("AUD", "CAD"), ("NZD", "CAD"), ("EUR", "SEK"), ("EUR", "NOK"), ("CAD", "NOK"), ("EUR", "PLN"), ("EUR", "HUF"), ("EUR", "CZK"), ("GBP", "CHF"), ("PLN", "HUF")):
    x = P[a_] - P[b_]
    for k in (60, 130, 260):
        m = (x - x.rolling(k).mean()) / x.rolling(k).std(); v = x.diff().ewm(halflife=30, min_periods=40).std() * 260 ** .5; w = pd.DataFrame(0.0, index=P.index, columns=[a_, b_]); q = (-m.clip(-2, 2) * .05 / v / 1.0).ewm(halflife=3).mean(); w[a_], w[b_] = q, -q; R.append(riga(f"{a_}{b_} {k}", w))
d = pd.DataFrame(R); print("coppie vicine: netto medio", d.netto.mean().round(2), "positive", (d.netto > 0).mean().round(2)); print(d.groupby(d.nome.str[-3:]).netto.mean().round(2).to_dict()); print(d.sort_values("netto", ascending=False).head(8).round(2).set_index("nome").to_string())
