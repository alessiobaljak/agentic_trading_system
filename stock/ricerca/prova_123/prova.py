"""Prova 123: fondi a leva su più classi (UPRO, TMF, TQQQ, UGL) con la tendenza (media a 200 giorni) di ogni gamba.
Regole: REGOLE.md (non modificate); letture scelte: AMBIGUITA.md. Nessun dato dopo il 31/12/2024.
Lanciare dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_123.prova   (scrive solo in stock/ricerca/prova_123/)
"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
import warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.dati_comuni import giornalieri_yahoo
from stock.ricerca.prova_001 import esame as E

warnings.filterwarnings("ignore")
QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
R = QUI.parent
SEME = 123
GIORNI = 252
SC = {"UPRO": 0.0002, "TMF": 0.0002, "TQQQ": 0.0002, "UGL": 0.0005}   # scarto per lato (regole)
SEC = 20.6e-6                      # tassa sulle vendite (come la 121; le regole non la citano)
N_SPOST, K_MIN, K_MAX = 200, 21, 250
INIZIO = pd.Timestamp("2016-01-04")
SIMBOLI = ["UPRO", "TMF", "TQQQ", "UGL", "SPY", "TLT", "GLD", "QQQ"]
SCALA = "giorni di borsa; segnale alla chiusura di t, ordine all'apertura di t+1; conto su 252 giorni"
# variante: elenco di gambe (fondo, peso, segnale); segnale None = sempre dentro
VARIANTI = {
    "V1": [("UPRO", 0.55, None), ("TMF", 0.45, None)],
    "V2": [("UPRO", 0.55, "SPY"), ("TMF", 0.45, "TLT")],
    "V3": [("UPRO", 0.55, "VIX34_SPY"), ("TMF", 0.45, "TLT")],
    "V4": [("TQQQ", 0.55, "QQQ"), ("TMF", 0.45, "TLT")],
    "V5": [("UPRO", 0.40, "SPY"), ("TMF", 0.30, "TLT"), ("UGL", 0.30, "GLD")],
    "V6": [("UPRO", 0.55, "SPY")],
}
DESCR = {"V1": "UPRO 55 + TMF 45 sempre", "V2": "UPRO 55 (SPY) + TMF 45 (TLT)", "V3": "UPRO 55 (34 e SPY) + TMF 45 (TLT)",
         "V4": "TQQQ 55 (QQQ) + TMF 45 (TLT)", "V5": "UPRO 40 + TMF 30 + UGL 30 con tendenza", "V6": "UPRO 55 con tendenza, resto contanti"}
ACCANTO = {"HFEA_40_60": [("UPRO", 0.40, None), ("TMF", 0.60, None)]}


# ------------------------------------------------------------------------------------------------ dati
class Dati:
    def __init__(self):
        d = giornalieri_yahoo(SIMBOLI)
        cal = d["SPY"].index
        self.cal = cal[cal >= INIZIO]
        self.idx = self.cal
        self.fondo, self.sig = {}, {}
        for s in SIMBOLI:
            x = d[s].reindex(cal)
            C = x["AdjClose"].astype(float)
            self.fondo[s] = {"C": C.reindex(self.idx).to_numpy(float), "Cp": C.shift(1).reindex(self.idx).to_numpy(float),
                             "O": x["AdjOpen"].astype(float).reindex(self.idx).to_numpy(float)}
        for s in ("SPY", "QQQ", "TLT", "GLD"):
            C = d[s]["AdjClose"].astype(float)
            sopra = (C > C.rolling(200).mean()) & C.rolling(200).count().eq(200)
            # ordine all'apertura di t: segnale alla chiusura di t-1
            self.sig[s] = sopra.shift(1).fillna(False).reindex(self.idx).to_numpy(bool)
        self.q34 = self._q34()
        self.sig["VIX34_SPY"] = self.q34 & self.sig["SPY"]
        self.c = contanti_giornalieri(self.idx).to_numpy(float)
        self.mancanti = {s: int(np.isnan(self.fondo[s]["C"]).sum() + np.isnan(self.fondo[s]["Cp"]).sum() + np.isnan(self.fondo[s]["O"]).sum()) for s in SIMBOLI}
        self.spy = np.nan_to_num(self.fondo["SPY"]["C"] / self.fondo["SPY"]["Cp"] - 1)

    def _q34(self):
        d = pd.read_csv(R / "prova_034/risultati/serie_nette.csv.gz", index_col=0, parse_dates=True)["B premio|R=10|positivo|lungo_o_fuori"]
        s = vault.taglia(d).dropna(); s = s[s.index >= "2016-01-01"].reindex(self.idx)
        nz = (s != 0).to_numpy(); entrata = nz & (np.abs(s.to_numpy() + 1e-4) < 1e-8)
        return nz & ~entrata


# ------------------------------------------------------------------------------------------------ simulazione
def stati(D, legs, spost=None):
    """Matrice dentro/fuori (gambe x giorni); spost = {indice gamba: k} sposta in modo circolare quella gamba."""
    on = []
    for i, (f, w, sg) in enumerate(legs):
        a = np.ones(len(D.idx), bool) if sg is None else D.sig[sg].copy()
        if spost and i in spost:
            a = np.roll(a, int(spost[i]))
        on.append(a)
    return np.array(on)


def simula(D, legs, on, costi=True):
    """Conto giornaliero. Ordini all'apertura; notte con la posizione vecchia; contanti al tasso DTB3 del giorno."""
    n, g = len(D.idx), len(legs)
    cal = D.idx
    nuovo_trim = np.r_[True, np.array([cal[t].quarter != cal[t - 1].quarter or cal[t].year != cal[t - 1].year for t in range(1, n)])]
    V = np.zeros(g); K = 1.0
    x = np.zeros(n); cost = np.zeros(n); cambi = np.zeros(n)
    F = [D.fondo[f] for f, _, _ in legs]
    for t in range(n):
        eq0 = V.sum() + K
        for i in range(g):                      # notte
            r = F[i]["O"][t] / F[i]["Cp"][t]
            V[i] *= 1.0 if np.isnan(r) else r
        eqa = V.sum() + K
        ch = t > 0 and bool((on[:, t] != on[:, t - 1]).any())
        cambi[t] = int((on[:, t] != on[:, t - 1]).sum()) if t > 0 else 0
        if nuovo_trim[t] or ch:
            T = np.array([legs[i][1] * eqa if on[i, t] else 0.0 for i in range(g)])
            sc = np.array([SC[legs[i][0]] for i in range(g)])
            c = float((np.abs(T - V) * sc).sum() + (np.clip(V - T, 0, None) * SEC).sum()) if costi else 0.0
            K = eqa - T.sum() - c
            V = T.copy()
            cost[t] = c / eq0
        for i in range(g):                      # giorno
            r = F[i]["C"][t] / F[i]["O"][t]
            V[i] *= 1.0 if np.isnan(r) else r
        K *= 1 + D.c[t]
        x[t] = (V.sum() + K) / eq0 - 1 if t == 0 else (V.sum() + K) / eq0 - 1
    return x, cost, cambi


def tenuto(D, f):
    I = D.fondo[f]
    return np.nan_to_num(I["C"] / I["Cp"] - 1)


def riferimento_apertura(D, w=(0.55, 0.45), fondi=("UPRO", "TMF")):
    """Seconda ricostruzione a parte: notte e giorno separati, ribilancio all'apertura del primo giorno del trimestre, senza costi né contanti;
    il primo giorno entra all'apertura (la notte prima non c'è)."""
    F = [D.fondo[f] for f in fondi]; w = np.array(w, float); V = w.copy(); n = len(D.idx); x = np.zeros(n)
    for t in range(n):
        e0 = V.sum(); V = V * np.array([f["O"][t] / f["Cp"][t] for f in F])
        if t == 0:
            V = w * e0                      # entrata all'apertura: la notte non c'era
        elif D.idx[t].quarter != D.idx[t - 1].quarter or D.idx[t].year != D.idx[t - 1].year:
            V = V.sum() * w
        V = V * np.array([f["C"][t] / f["O"][t] for f in F]); x[t] = V.sum() / e0 - 1
    return x


def riferimento_v1(D, w=(0.55, 0.45), fondi=("UPRO", "TMF")):
    """Ricostruzione a parte (quadratura): rendimenti chiusura-chiusura, ribilancio alla chiusura del giorno prima del trimestre, senza costi."""
    r = np.array([tenuto(D, f) for f in fondi]); n = r.shape[1]; V = np.array(w, float); x = np.zeros(n)
    for t in range(n):
        if t > 0 and (D.idx[t].quarter != D.idx[t - 1].quarter or D.idx[t].year != D.idx[t - 1].year):
            V = V.sum() * np.array(w)
        e0 = V.sum(); V = V * (1 + r[:, t]); x[t] = V.sum() / e0 - 1
    return x


# ------------------------------------------------------------------------------------------------ misure
def misure(x, spy, c, idx):
    x = np.asarray(x, float); xs = pd.Series(x, index=idx); ss = pd.Series(spy, index=idx)
    m = E.misure(xs); e = E.esame(xs, ss, contanti=pd.Series(c, index=idx))
    return {"giorni": len(x), "annuo": m["annuo_composto"], "discesa": m["discesa_max"], "sharpe": e["misure"]["sharpe"],
            "t": e["in_vigore"]["t_robusto"], "anni_neg": e["esame"]["anni_non_positivi"], "p_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "passa": e["esame"]["passa_esame_e_confronto"], "motivi": e["esame"]["motivi"], "per_anno": e["per_anno_composto"],
            "annuo_somma_oltre": e["misure"]["annuo_somma"]}


def breve(x):
    eq = np.cumprod(1 + np.asarray(x)); return float(eq[-1] ** (GIORNI / len(x)) - 1)


def sharpe_oltre(x, c):
    return E.sharpe(pd.Series(np.asarray(x) - c))


def commit():
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (REGOLE ae91471; codice non committato)"


COL = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "cambi_anno", "costi_anno",
       "annuo_conto", "discesa", "annuo_spy", "discesa_spy", "sharpe_oltre_contanti", "t_robusto", "anni_non_positivi", "prob_batte_spy",
       "criterio_proprietario", "esame", "esito", "note"]


def registra(r):
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COL)
        if nuovo:
            w.writeheader()
        w.writerow({k: r.get(k, "") for k in COL})


def principale(registrare=True):
    RIS.mkdir(exist_ok=True)
    cm = commit(); ora = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    D = Dati(); idx = D.idx
    ms = misure(D.spy, D.spy, D.c, idx)
    spy_annuo = breve(D.spy); spy_dd = E.misure(pd.Series(D.spy, index=idx))["discesa_max"]
    righe, serie, errori = [], {}, []
    elenco = [(v, legs, "variante") for v, legs in VARIANTI.items()] + [(k, legs, "accanto") for k, legs in ACCANTO.items()] + \
             [(f"{f}_tenuto", f, "tenuto") for f in ("UPRO", "TMF", "QQQ")] + [("SPY_tenuto", "SPY", "tenuto")]
    for v, legs, tipo in elenco:
        par = {"variante": v, "gambe": legs if tipo != "tenuto" else legs, "scarto": SC, "sec": SEC}
        riga = {"ora_utc": ora(), "prova": 123, "variante": v, "parametri": json.dumps(par, default=str),
                "impronta_parametri": hashlib.sha1(json.dumps(par, default=str, sort_keys=True).encode()).hexdigest()[:10],
                "scala_di_tempo": SCALA, "commit": cm, "seme": SEME}
        try:
            if tipo == "tenuto":
                x = tenuto(D, legs); cost = np.zeros(len(x)); cambi = np.zeros(len(x)); on = None; lg = None
            else:
                lg = legs; on = stati(D, lg); x, cost, cambi = simula(D, lg, on)
            if np.isnan(x).any():
                raise ValueError("serie con valori mancanti")
            vault.controlla_serie(pd.Series(x, index=idx), prova=123)
            m = misure(x, D.spy, D.c, idx)
            crit = bool(m["annuo"] > spy_annuo and m["annuo"] > 0.144 and m["discesa"] >= spy_dd and m["discesa"] >= -0.34)
            anni = len(x) / GIORNI
            dentro = {lg[i][0] + ("" if lg[i][2] is None else "|" + lg[i][2]): float(on[i].mean()) for i in range(len(lg))} if on is not None else {}
            r = {"variante": v, "tipo": tipo, "descr": DESCR.get(v, v), **{k: m[k] for k in ("giorni", "annuo", "discesa", "sharpe", "t", "p_spy", "passa")},
                 "anni_neg": ",".join(map(str, m["anni_neg"])), "annuo_spy": spy_annuo, "discesa_spy": spy_dd, "criterio": crit,
                 "cambi_anno": float(cambi.sum() / anni), "costi_anno": float(cost.sum() / anni), "dentro": json.dumps({k: round(a, 3) for k, a in dentro.items()}),
                 "per_anno": json.dumps({int(a): round(b, 4) for a, b in m["per_anno"].items()}), "motivi": "; ".join(m["motivi"])}
            righe.append(r); serie[v] = pd.Series(x, index=idx)
            riga.update({"giorni": m["giorni"], "cambi_anno": round(r["cambi_anno"], 2), "costi_anno": round(r["costi_anno"], 5), "annuo_conto": round(m["annuo"], 5),
                         "discesa": round(m["discesa"], 5), "annuo_spy": round(spy_annuo, 5), "discesa_spy": round(spy_dd, 5),
                         "sharpe_oltre_contanti": round(m["sharpe"], 3), "t_robusto": round(m["t"], 2), "anni_non_positivi": ",".join(map(str, m["anni_neg"])),
                         "prob_batte_spy": round(m["p_spy"], 3), "criterio_proprietario": crit, "esame": m["passa"], "esito": "ok", "note": DESCR.get(v, v)})
        except Exception as e:                  # ogni variante si registra, anche se fallita
            errori.append((v, repr(e))); riga.update({"esito": "errore", "note": repr(e)[:200]})
        if registrare:
            registra(riga)
    pd.DataFrame(righe).to_csv(RIS / "riepilogo.csv", index=False)
    pd.DataFrame(serie).to_csv(RIS / "serie_giornaliere.csv.gz", index_label="Date")
    # quadratura V1
    v1 = serie["V1"].to_numpy(); rif = riferimento_v1(D)
    rif2 = riferimento_apertura(D)
    quad = {"annuo_V1": breve(v1), "annuo_riferimento": breve(rif), "scarto": breve(v1) - breve(rif), "annuo_riferimento_apertura": breve(rif2),
            "scarto_apertura": breve(v1) - breve(rif2), "mancanti": D.mancanti}
    # controllo contro la fortuna
    ks = np.random.default_rng(SEME).integers(K_MIN, K_MAX + 1, size=N_SPOST)
    luck = []
    for v in ("V2", "V3", "V4", "V5", "V6"):
        lg = VARIANTI[v]; vero = serie[v].to_numpy(); va = breve(vero); vs = sharpe_oltre(vero, D.c)
        for i, (f, w, sg) in enumerate(lg):
            ann, shp = [], []
            for k in ks:
                x, _, _ = simula(D, lg, stati(D, lg, {i: k})); ann.append(breve(x)); shp.append(sharpe_oltre(x, D.c))
            ann, shp = np.array(ann), np.array(shp)
            luck.append({"variante": v, "gamba": f"{f}|{sg}", "annuo_vero": va, "p95_annuo_spostate": float(np.percentile(ann, 95)), "mediana_spostate": float(np.median(ann)),
                         "percentile_annuo": float((ann < va).mean()), "oltre_p95": bool(va > np.percentile(ann, 95)),
                         "sharpe_vero": vs, "p95_sharpe_spostate": float(np.percentile(shp, 95)), "percentile_sharpe": float((shp < vs).mean())})
    pd.DataFrame(luck).to_csv(RIS / "controllo_fortuna.csv", index=False)
    def dif(a, b):
        ma, mb = misure(serie[a].to_numpy(), D.spy, D.c, idx), misure(serie[b].to_numpy(), D.spy, D.c, idx)
        return {"annuo": ma["annuo"] - mb["annuo"], "discesa": ma["discesa"] - mb["discesa"], "sharpe": ma["sharpe"] - mb["sharpe"]}
    quad["V2-V1"], quad["V6-V2"] = dif("V2", "V1"), dif("V6", "V2")
    json.dump({"quadratura": quad, "errori": errori, "q34_giorni_dentro": int(D.q34.sum())}, open(RIS / "controlli.json", "w"), indent=1, default=str)
    return righe, luck, quad, errori


if __name__ == "__main__":
    righe, luck, quad, err = principale(registrare="--prova" not in sys.argv)
    print("righe", len(righe), "errori", err, "quadratura", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in quad.items() if k in ("annuo_V1", "annuo_riferimento", "scarto", "annuo_riferimento_apertura", "scarto_apertura")})
    for r in righe:
        print(r["variante"], f"annuo {r['annuo']:+.3f} dd {r['discesa']:+.3f} sh {r['sharpe']:.2f} t {r['t']:.2f} neg [{r['anni_neg']}] crit {r['criterio']} esame {r['passa']}")
