"""Prova 247: accordi con esito, universo, segnali; prezzi per titolo sul calendario di borsa. Nessun rendimento qui."""
import json
from pathlib import Path
import numpy as np, pandas as pd
QUI = Path(__file__).parent; DATI = QUI.parent / "dati"; D = DATI / "p247"
def calendario():
    y = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date"); y = y[y.index <= "2024-12-31"]
    cal = y.index[y.index >= "2015-09-01"]; return cal, y.reindex(cal)
CAL, SPY = calendario(); G = {d.strftime("%Y-%m-%d"): k for k, d in enumerate(CAL)}; N = len(CAL)
SCORPORI = {("CUZ", "2016-10-07"), ("SIR", "2018-12-28"), ("BTX", "2018-11-29"), ("UTX", "2020-04-03"), ("BEP", "2020-07-30")}   # Alpaca li segna come frazionamenti: sono distribuzioni
DOPO_LO_SCORPORO = {("UTX", "2020-04-03"), ("BEP", "2020-07-30")}   # chi riceve le azioni alla chiusura non ha la distribuzione (per CUZ il 2016-10-07 invece si': la fusione e' del giorno prima)
def titolo(d, sim):
    """Dalle barre (grezze, frazionamenti, tutto) alle serie sul calendario: apertura, chiusura, controvalore, fattore di frazionamento (azioni nuove per vecchia), dividendo per azione."""
    x = d[(d.sim == sim) & (d.v_raw > 0) & (d.c_raw > 0)].drop_duplicates("g").set_index("g").sort_index(); x = x[x.index.isin(G)]
    k = np.array([G[g] for g in x.index], dtype=int); o, c, v = np.full(N, np.nan), np.full(N, np.nan), np.full(N, np.nan); fr, dv = np.ones(N), np.zeros(N)
    o[k], c[k], v[k] = x.o_raw, x.c_raw, x.c_raw * x.v_raw
    cr, cs, ca = x.c_raw.to_numpy(float), x.c_split.to_numpy(float), x.c_all.to_numpy(float)
    for j in range(1, len(x)):
        s0, s1 = cr[j - 1] / cs[j - 1], cr[j] / cs[j]; kk = s0 / s1
        if (sim, x.index[j]) in SCORPORI:
            dv[k[j]] = max(0.0, cr[j - 1] - float(x.o_raw.iloc[j])); continue      # valore distribuito: chiusura di prima meno apertura (la serie di Alpaca per questi giorni e' sbagliata)
        if abs(kk - 1) > 0.02: fr[k[j]] = kk
        f0, f1 = ca[j - 1] / cs[j - 1], ca[j] / cs[j]; div = cs[j - 1] * (1 - f0 / f1) * s0
        if div >= 0.02 and f1 / f0 - 1 > 0.0008 and div < 0.25 * cr[j - 1]: dv[k[j]] = div / kk
    return dict(o=o, c=c, v=v, fr=fr, dv=dv)
def correzioni():
    R = {}
    for l in (QUI / "correzioni_esiti.txt").read_text().splitlines():
        if l.startswith("#") or not l.strip(): continue
        p = l.split(); s, _, anno = p[0].partition("@"); R[(s, anno)] = (p[1], p[2])
    return R
def seduta_dopo(acc, n=1):
    """Indice sul calendario della n-esima seduta che apre dopo l'ora di accettazione (AAAAMMGGhhmmss, New York)."""
    g = pd.Timestamp(acc[:8]); k = int(CAL.searchsorted(g))
    if k < N and CAL[k] == g and acc[8:12] >= "0930": k += 1
    return k + n - 1
def accordi():
    """Lista con esito e condizioni dell'universo. stato: chiuso | rotto | aperto."""
    T = pd.read_csv(QUI / "accordi.csv", dtype={"acc": str}); C = correzioni(); out, scartati = [], []
    def via(r, m): scartati.append((r.sim, r.simc, r.acc[:8], m))
    for r in T.itertuples():
        d = pd.read_parquet(D / "prezzi" / f"{r.sim}_{r.simc}_{r.acc[:8]}.parquet"); A, B = titolo(d, r.sim), titolo(d, r.simc)
        entra = seduta_dopo(r.acc, 2); prima = entra - 1; sg = int(CAL.searchsorted(pd.Timestamp(r.acc[:8])))     # sg: primo giorno >= data del documento
        va, vb = np.flatnonzero(np.isfinite(A["c"])), np.flatnonzero(np.isfinite(B["c"]))
        if not len(va[va < sg]) or not len(vb[vb < sg]): via(r, "senza prezzi prima del segnale (non quotata NYSE/Nasdaq o non in Alpaca)"); continue
        pb0 = B["c"][vb[vb < sg][-1]]
        if r.rapporto * pb0 / (r.rapporto * pb0 + r.contanti) < 0.90: via(r, "contanti oltre il 10%"); continue
        x = C.get((r.sim, r.acc[:4])) or C.get((r.sim, "")); ultimo = va[-1]
        if x and x[0] == "R": stato, fine, rott = "rotto", seduta_dopo(x[1]), x[1]
        elif x: stato, fine, rott = "chiuso", G[f"{x[1][:4]}-{x[1][4:6]}-{x[1][6:]}"], ""
        elif CAL[ultimo] >= pd.Timestamp("2024-12-24"): stato, fine, rott = "aperto", N - 1, ""
        else: stato, fine, rott = "chiuso", int(ultimo), ""
        if entra >= N: via(r, "segnale negli ultimi giorni del 2024"); continue
        if fine <= entra or (stato == "chiuso" and ultimo < entra): via(r, "concluso o rotto prima dell'entrata"); continue
        if not (len(va[va <= prima]) and len(vb[vb <= prima])): via(r, "senza prezzi il giorno prima"); continue
        pa, pb = A["c"][va[va <= prima][-1]], B["c"][vb[vb <= prima][-1]]
        if pa < 5: via(r, "presa sotto 5 $"); continue
        med = A["v"][va[va < sg][-60:]]
        if len(med) < 5 or np.median(med) < 1e6: via(r, "controvalore mediano sotto 1 milione"); continue
        rapp = r.rapporto * np.prod(B["fr"][sg:prima + 1]) / np.prod(A["fr"][sg:prima + 1])
        out.append(dict(sim=r.sim, simc=r.simc, acc=r.acc, rapporto=float(rapp), contanti=float(r.contanti), entra=entra, fine=int(fine), stato=stato, rott=rott, pa=float(pa), pb=float(pb),
                        scarto=float((rapp * pb + r.contanti - pa) / pa), medA=float(np.median(med)), medB=float(np.median(B["v"][vb[vb < sg][-60:]])), A=A, B=B))
    return out, scartati
