#!/usr/bin/env python3
"""Audit della prova 314: le entrate di B rifatte scambio per scambio (aggTrades dell'archivio pubblico, solo 2021-2024), dopo
`prova314_scambi_2026-12-30.py`. Uso: python3 -I audits/repro/prova314_rivedi_2026-12-30.py CARTELLA_SCAMBI CACHE
Per ogni entrata con gli scambi: minimo vero contro candela, dollari scambiati sotto il livello, quando nel minuto, poi l'uscita vera: vendita limite
all'obiettivo spedita `lat` secondi dopo il riempimento (se il prezzo e' gia' sopra: eseguita al prezzo del momento, a mercato), stop a mercato
eseguito al primo scambio dopo `lat` secondi dallo scatto, tempo all'apertura del 240o minuto. Oltre la finestra degli scambi: candele da 1 minuto."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
R = QUI.parents[1] / "research/programma7/risultati_trecentoquattordicesima"
CART, CACHE = Path(sys.argv[1]), Path(sys.argv[2])
d = pd.read_csv(R / "operazioni_B.csv.gz")
assert d.entrata_utc_minuto.max() < 20089 * 1440
strato = pd.read_csv(CART / "ordine.csv").set_index("i").strato
k_obi, k_stop = 0.05, 0.10
TAK, MAK = 0.0005, 0.0002


def candele(i):
    f = CART / f"k_{i}.csv"
    x = pd.read_csv(f, header=0 if open(f).read(1).isalpha() else None)
    a = x.iloc[:, [0, 1, 2, 3, 4, 7, 8]].to_numpy(float)
    a[:, 0] = np.where(a[:, 0] > 1e14, a[:, 0] / 1000, a[:, 0]) // 60000
    return a


def vera(r, T, K, lat, solo_g=False, lat_ordine=0.0, peggio=False):
    """(prezzo d'entrata, prezzo d'uscita, a_limite, tipo, secondi) con gli scambi; None se il livello non e' passato."""
    P = r.prezzo_entrata
    t0 = r.entrata_utc_minuto * 60000
    G, S = P * (1 + k_obi), P * (1 - k_stop)
    tt, pr = T[:, 0], T[:, 1]
    q = np.flatnonzero((tt >= t0 + lat_ordine * 1000) & (tt < t0 + 60000) & (pr < P))
    if not len(q):
        return None
    e = q[0]
    te = tt[e]
    fine_t = (r.entrata_utc_minuto + 240) * 60000
    via = te + lat * 1000                                                     # la vendita arriva in borsa
    dopo = np.arange(e, len(tt))
    # stop dal riempimento (ordine gia' sul posto con la stessa latenza), obiettivo da `via`
    st = dopo[(pr[dopo] <= S) & (tt[dopo] >= te)]
    ist = st[0] if len(st) else None
    iv = np.searchsorted(tt, via)
    go = None
    if iv < len(tt):
        if pr[max(iv - 1, e)] > G:                                            # al momento dell'invio e' gia' sopra: eseguita subito, a mercato
            go = (iv, pr[max(iv - 1, e)] if not solo_g else G, solo_g)
        else:
            x = iv + np.flatnonzero(pr[iv:] > G)[:1]
            if len(x):
                go = (int(x[0]), G, True)
    if ist is not None and (go is None or ist < go[0]):
        w = max(ist, min(np.searchsorted(tt, tt[ist] + lat * 1000), len(tt) - 1))
        x_ = pr[ist:w + 1].min() if peggio else pr[w]                          # `peggio`: il prezzo piu' basso fra lo scatto e `lat` secondi dopo
        return te, x_, False, "stop", (tt[ist] - te) / 1000
    if go is not None and tt[min(go[0], len(tt) - 1)] < fine_t:
        return te, go[1], go[2], "obiettivo" if go[2] else "obiettivo a mercato", (tt[go[0]] - te) / 1000
    # oltre la finestra: candele da 1 minuto
    ult = int(tt[-1] // 60000)
    for m in K[K[:, 0] > ult]:
        if m[1] <= S:
            return te, m[1], False, "stop", (m[0] * 60000 - te) / 1000
        if m[0] >= r.entrata_utc_minuto + 240:
            return te, m[1], False, "tempo", (m[0] * 60000 - te) / 1000
        if m[3] <= S:
            return te, S * (1 - 0.0002), False, "stop", (m[0] * 60000 - te) / 1000
        if m[2] > G:
            return te, G, True, "obiettivo", (m[0] * 60000 - te) / 1000
    return te, r.prezzo_uscita, r.uscita == "obiettivo", r.uscita + " (regola)", np.nan


def netto(P, X, lim, r):
    s = 0.0 if lim else 0.0002
    return X / P * (1 - s) * (1 - (MAK if lim else TAK)) - 1 - MAK - r.funding


righe, cand = [], []
for i, r in d.iterrows():
    K = candele(i)
    z = K[K[:, 0] == r.entrata_utc_minuto]
    if not len(z):
        cand.append((i, np.nan, np.nan, np.nan, np.nan))
        continue
    z = z[0]
    dd = K[K[:, 0] == r.entrata_utc_minuto + 1]
    cand.append((i, z[1], z[3], z[5], dd[0][1] if len(dd) else np.nan))
    f = CART / f"a_{i}.npy"
    if not f.exists():
        continue
    T = np.load(f)
    T = T[np.argsort(T[:, 0], kind="stable")]
    t0 = r.entrata_utc_minuto * 60000
    M = T[(T[:, 0] >= t0) & (T[:, 0] < t0 + 60000)]
    P = r.prezzo_entrata
    sotto = M[M[:, 1] < P]
    al = M[M[:, 1] <= P]
    o = {"i": i, "strato": strato[i], "netto_regole": r.netto, "valore": r.valore, "tipo_regole": r.uscita, "min_scambi": M[:, 1].min() if len(M) else np.nan,
         "min_candela": z[3], "usd_minuto": float((M[:, 1] * M[:, 2]).sum()), "usd_minuto_candela": z[5], "usd_sotto": float((sotto[:, 1] * sotto[:, 2]).sum()),
         "usd_sotto_venduti": float((sotto[:, 1] * sotto[:, 2] * sotto[:, 3]).sum()), "scambi_sotto": len(sotto),
         "primo_s": (sotto[0, 0] - t0) / 1000 if len(sotto) else np.nan, "durata_s": (sotto[-1, 0] - sotto[0, 0]) / 1000 if len(sotto) else np.nan,
         "usd_primi_1s": float((lambda q: (q[:, 1] * q[:, 2]).sum())(sotto[sotto[:, 0] <= sotto[0, 0] + 1000])) if len(sotto) else 0.0,
         "profondita": 1 - (M[:, 1].min() / P) if len(M) else np.nan}
    for nome, kw in (("l0", dict(lat=0.0)), ("l05", dict(lat=0.5)), ("l1", dict(lat=1.0)), ("l3", dict(lat=3.0)), ("l10", dict(lat=10.0)), ("l1G", dict(lat=1.0, solo_g=True)),
                     ("l1p", dict(lat=1.0, peggio=True)), ("l1pG", dict(lat=1.0, peggio=True, solo_g=True)), ("l3p", dict(lat=3.0, peggio=True)), ("l1ord2", dict(lat=1.0, lat_ordine=2.0)), ("l1ord5", dict(lat=1.0, lat_ordine=5.0))):
        v = vera(r, T, K, **kw)
        if v is None:
            o[nome], o[nome + "_tipo"] = np.nan, "non eseguito"
            continue
        te, X, lim, tipo, sec = v
        o[nome], o[nome + "_tipo"], o[nome + "_sec"] = netto(P, X, lim, r), tipo, sec
        o[nome + "_X"] = X / P - 1
    righe.append(o)
D = pd.DataFrame(righe).set_index("i")
C = pd.DataFrame(cand, columns=["i", "apre", "minimo", "usd", "apre_dopo"]).set_index("i")
D.to_csv(CACHE / "scambi_riviste.csv")
C.to_csv(CACHE / "candele_riviste.csv")
out = {"entrate_con_scambi": len(D), "strati": D.strato.value_counts().to_dict(),
       "candele_senza_minuto": int(C.minimo.isna().sum()), "candele_minimo_sotto_livello": int((C.minimo < d.prezzo_entrata).sum()),
       "minimo_scambi_uguale_candela": int((abs(D.min_scambi / D.min_candela - 1) < 1e-9).sum()), "minimo_scambi_sotto_livello": int((D.min_scambi < d.prezzo_entrata[D.index]).sum()),
       "volume_scambi_su_candela": float((D.usd_minuto / D.usd_minuto_candela).median())}
q = [0, .01, .05, .1, .25, .5, .75, .9]
out["usd_sotto"] = {str(x): float(D.usd_sotto.quantile(x)) for x in q}
out["usd_sotto_primo_secondo"] = {str(x): float(D.usd_primi_1s.quantile(x)) for x in q}
for quota in (20, 30, 200, 300, 2000):
    out[f"volume sotto il livello minore di {quota} USDT"] = {n: float((x.usd_sotto < quota).mean()) for n, x in (("tutte", D), ("caso", D[D.strato == "caso"]))}
out["primo_secondo_del_minuto"] = {f"entro {s} s": float((D.primo_s[D.strato == "caso"] < s).mean()) for s in (1, 2, 5, 10, 30)}
out["durata_sotto_s"] = {str(x): float(D.durata_s.quantile(x)) for x in (.1, .25, .5, .75)}
usd_reg = (d.valore * d.netto).sum()
for nome in ("l0", "l05", "l1", "l3", "l10", "l1G", "l1p", "l1pG", "l3p", "l1ord2", "l1ord5"):
    x = D[nome]
    e = x.notna()
    diff = (x - D.netto_regole)
    g = {"eseguite": int(e.sum())}
    for st, z in D[e].groupby("strato"):
        g[st] = {"n": len(z), "regole": float(z.netto_regole.mean()), "vero": float(z[nome].mean()), "diff_in_conto": float(((z[nome] - z.netto_regole) * z.valore).sum())}
    ca = D.strato == "caso"
    mancano = [i for i in d.index if i not in D.index]
    dm = (diff[ca & e]).mean()
    g["errore_diff_caso"] = float(diff[ca & e].std() / np.sqrt((ca & e).sum()))
    g["netto_totale_stimato"] = float((D.valore * x.fillna(0)).sum() + (d.valore[mancano] * (d.netto[mancano] + dm)).sum())
    g["netto_totale_regole"] = float(usd_reg)
    g["tipi"] = D[nome + "_tipo"].value_counts().to_dict()
    out[nome] = g
stp = D[D.l1_tipo == "stop"]
out["stop_prezzo_vero"] = {l: {str(p): float(D[l + "_X"][D[l + "_tipo"] == "stop"].quantile(p)) for p in (.05, .25, .5, .75, .95)} | {"media": float(D[l + "_X"][D[l + "_tipo"] == "stop"].mean())} for l in ("l0", "l05", "l1", "l3", "l1p", "l3p")}
sp = D[D.strato == "sopra"]
out["sopra_obiettivo"] = {"tipi_vero_l1": sp.l1_tipo.value_counts().to_dict(), "secondi_mediani": float(sp.l1_sec.median()), "uscita_regole_media": float((d.prezzo_uscita / d.prezzo_entrata - 1)[sp.index].mean()),
                          "uscita_vera_l1": float(sp.l1_X.mean())}
(QUI / "prova314_2026-12-30_esito_scambi.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
for n, v in out.items():
    print(n, json.dumps(v, ensure_ascii=False)[:420] if not isinstance(v, dict) or "eseguite" not in v else
          {a: (round(b, 4) if isinstance(b, float) else b) for a, b in v.items() if a in ("eseguite", "errore_diff_caso", "netto_totale_stimato", "tipi")} | {a: (round(v[a]["regole"], 4), round(v[a]["vero"], 4)) for a in ("caso", "peggiori", "sopra")})
print(D[D.scambi_sotto == 0][["min_scambi", "min_candela", "usd_minuto", "usd_minuto_candela"]].join(d[["moneta", "g" if "g" in d else "entrata_utc_minuto", "prezzo_entrata", "netto", "uscita"]]).to_string())
