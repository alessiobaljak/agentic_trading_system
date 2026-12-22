"""Prova 133: fondo a 12 scadenze contro fondo a una scadenza (gas UNL/UNG, petrolio USL/USO). Regole: REGOLE.md (non modificate);
letture: AMBIGUITA.md. Nessun dato dopo il 31/12/2024. Prima `scarica.py`, poi dalla radice:
PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_133.prova [--prova]  (con --prova non registra)"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_133 import scarica as S

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
R = QUI.parent
SEME, N_SPOST = 133, 1000
CONTO = 25000.0
SEC = 20.6e-6
DEBITO, BASE = 0.0675, 360.0
PRESTITO = 0.03
FINESTRA = 63
INIZIO = pd.Timestamp("2016-01-04")
ATT = ["SPY", "UNG", "UNL", "USO", "USL"]
COSTO = {"SPY": 0.0002, "UNG": 0.0005, "UNL": 0.003, "USO": 0.0005, "USL": 0.003}
COPPIE = {"gas": ("UNL", "UNG"), "petrolio": ("USL", "USO")}     # (12 mesi, vicino)
# (peso dello SPY, {coppia: (peso per lato, segno fisso o None = pendenza)})
VARIANTI = {
    "V1": (1.0, {"gas": (0.30, 1)}),
    "V2": (1.0, {"gas": (0.30, None)}),
    "V3": (1.0, {"petrolio": (0.30, None)}),
    "V4": (1.0, {"gas": (0.20, None), "petrolio": (0.20, None)}),
    "V5": (0.0, {"gas": (0.50, None), "petrolio": (0.50, None)}),
    "V6": (1.0, {"petrolio": (0.30, 1)}),
}
DESCR = {"V1": "lungo UNL corto UNG sempre, 30%, sopra SPY", "V2": "gas secondo la pendenza, 30%, sopra SPY",
         "V3": "petrolio secondo la pendenza, 30%, sopra SPY", "V4": "gas e petrolio secondo la pendenza, 20%, sopra SPY",
         "V5": "V4 senza SPY, 50% per lato ciascuna", "V6": "lungo USL corto USO sempre, 30%, sopra SPY"}
SCALA = "giorni di borsa; decisione a fine mese, ordine alla chiusura del primo giorno dopo; conto su 252 giorni"


class Dati:
    def __init__(self, yahoo=None, grezzo=None, inizio=INIZIO, contanti=None):
        y = yahoo or {s: S.yahoo(s) for s in ATT}
        g = grezzo or {s: S.alpaca(s, "raw") for s in ATT}
        cal = y["SPY"].index
        adj = pd.DataFrame({s: y[s]["AdjClose"].reindex(cal) for s in ATT})
        self.r63 = adj / adj.shift(FINESTRA) - 1
        dv = pd.DataFrame({s: (y[s]["Close"] * y[s]["Volume"]).reindex(cal) for s in ATT})
        adv = dv.rolling(20).mean().shift(1)                 # media dei 20 giorni prima del giorno dell'ordine
        self.idx = cal[cal >= inizio]
        self.adj = adj.reindex(self.idx)
        self.raw = pd.DataFrame({s: g[s]["Close"].reindex(self.idx) for s in ATT})
        if self.adj.isna().any().any() or self.raw.isna().any().any() or self.r63.reindex(self.idx).isna().any().any():
            raise ValueError("buchi nei dati")
        self.ret = (adj / adj.shift(1) - 1).reindex(self.idx)
        self.adv = adv.reindex(self.idx)
        # decisioni: ultimo giorno di ogni mese -> ordine al primo giorno di borsa dopo
        mesi = cal.to_period("M")
        primo = np.r_[False, mesi[1:] != mesi[:-1]]
        pos = [i for i in range(len(cal)) if primo[i] and cal[i] >= inizio]
        self.ordini = [self.idx.get_loc(cal[i]) for i in pos]
        self.decisioni = [cal[i - 1] for i in pos]
        self.pend = {k: np.array([self.r63.at[d, a] - self.r63.at[d, b] for d in self.decisioni]) for k, (a, b) in COPPIE.items()}
        self.c = contanti_giornalieri(self.idx) if contanti is None else contanti


def segni(D, var, spost=0, contrario=False):
    out = {}
    for k, (w, fisso) in VARIANTI[var][1].items():
        s = np.full(len(D.ordini), fisso, float) if fisso is not None else np.sign(D.pend[k])
        if spost:
            s = np.roll(s, spost)
        out[k] = -s if contrario else s
    return out


def simula(D, var, seg, costo=COSTO, prestito=None, dettagli=False):
    """Conto in dollari, chiusura per chiusura. V = valore (con segno) di ogni posizione. Restituisce la serie dei rendimenti sul conto."""
    prestito = prestito or {s: PRESTITO for s in ATT}
    w_spy, coppie = VARIANTI[var]
    ret = D.ret[ATT].to_numpy(float); raw = D.raw[ATT].to_numpy(float)
    cst = np.array([costo[s] for s in ATT]); pr = np.array([prestito[s] for s in ATT])
    giorni = np.r_[0, np.diff(D.idx.values).astype("timedelta64[D]").astype(int)]
    ordine = {t: i for i, t in enumerate(D.ordini)}
    n = len(D.idx); V = np.zeros(len(ATT)); eq = CONTO; prima = CONTO
    x = np.zeros(n); tot_costi = np.zeros(n); tot_deb = np.zeros(n); tot_pr = np.zeros(n); pos = np.zeros((n, len(ATT))); conto = np.zeros(n)
    forzate, scambi, lordo_max, margine_max = [], [], 0.0, 0.0
    for t in range(n):
        if eq <= 0:
            continue
        if t:
            debito = max(V[V > 0].sum() - eq, 0.0) * DEBITO * giorni[t] / BASE
            pre = float((np.where(V < 0, -V, 0.0) * pr).sum()) * giorni[t] / BASE
            eq += float(V @ ret[t]) - debito - pre
            V = V * (1 + ret[t])
            tot_deb[t] = debito / prima; tot_pr[t] = pre / prima
        if t in ordine and eq > 0:
            i = ordine[t]

            def bersaglio(e):
                T = np.zeros(len(ATT)); T[0] = w_spy * e
                for k, (w, _) in coppie.items():
                    a, b = COPPIE[k]; s = seg[k][i]
                    T[ATT.index(a)] += s * w * e; T[ATT.index(b)] -= s * w * e
                for j in np.where(T < 0)[0]:                 # corti a quote intere
                    T[j] = -math.floor(-T[j] / raw[t, j] + 1e-9) * raw[t, j]
                return T

            def costi(T):
                d = T - V
                return float((np.abs(d) * cst).sum() + np.clip(-d, 0, None).sum() * SEC)

            c = costi(bersaglio(eq)); T = bersaglio(eq - c); c = costi(T)
            if dettagli:
                for j, s in enumerate(ATT):
                    if abs(T[j] - V[j]) > 1e-9:
                        scambi.append({"data": D.idx[t], "fondo": s, "prima": V[j] / eq, "dopo": T[j] / (eq - c),
                                       "ordine_25k": abs(T[j] / (eq - c) - V[j] / eq) * CONTO, "adv20": float(D.adv.iloc[t][s])})
            eq -= c; V = T; tot_costi[t] = c / prima
            lordo_max = max(lordo_max, float(np.abs(V).sum() / eq))
        # margine alla chiusura
        q = np.abs(V) / raw[t]
        req = 0.25 * V[V > 0].sum()
        for j in np.where(V < 0)[0]:
            req += max(2.5 * q[j], 1.0 * -V[j]) if raw[t, j] < 5 else max(5.0 * q[j], 0.30 * -V[j])
        if eq > 0:
            margine_max = max(margine_max, req / eq)
        if eq < req - 1e-9:
            c = float((np.abs(V) * cst).sum() + np.clip(V, 0, None).sum() * SEC)
            eq -= c; V = np.zeros(len(ATT)); forzate.append(D.idx[t]); tot_costi[t] += c / prima
        eq = max(eq, 0.0)
        x[t] = eq / prima - 1; pos[t] = V / eq if eq > 0 else 0.0; conto[t] = eq; prima = eq if eq > 0 else 1.0
    # la serie comincia il giorno dopo il primo ordine, con il costo d'entrata dentro
    serie = pd.Series(x[1:], index=D.idx[1:]); serie.iloc[0] = (1 + x[0]) * (1 + x[1]) - 1
    out = {"x": serie, "forzate": forzate, "lordo_max": lordo_max, "margine_max": margine_max,
           "costi_anno": float(tot_costi.sum() / (n / 252)), "debito_anno": float(tot_deb.sum() / (n / 252)), "prestito_anno": float(tot_pr.sum() / (n / 252))}
    if dettagli:
        out["pos"] = pd.DataFrame(pos, index=D.idx, columns=ATT); out["scambi"] = pd.DataFrame(scambi); out["conto"] = pd.Series(conto, index=D.idx)
    return out


def annuo(x):
    return float(np.prod(1 + np.asarray(x)) ** (252 / len(x)) - 1)


def discesa(x):
    eq = np.r_[1.0, np.cumprod(1 + np.asarray(x))]
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def serie_promosse():
    def col(p, f, c):
        d = pd.read_csv(R / f"prova_{p}/risultati/{f}", index_col=0, parse_dates=True)
        s = d[c].astype(float)
        s.index = pd.DatetimeIndex(s.index).normalize()
        return vault.taglia(s)
    return {13: col("013", "serie_1.csv", "netto"), 20: col("020", "serie_nette.csv.gz", "CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=SPY|segno=lungo"),
            50: col("050", "serie_nette.csv.gz", "B3_VIX9D_sopra_VIX_fuori"), 56: col("056", "rendimenti_giornalieri.csv", "4"),
            88: col("088", "rendimenti_giornalieri.csv", "V3_sul_conto"), 96: col("096", "rendimenti_giornalieri.csv", "V4"),
            116: col("116", "rendimenti_giornalieri.csv", "V5")}


def misure(x, spy, c):
    e = E.esame(x, spy, contanti=c)
    ann, dd, sa, sd = annuo(x), discesa(x), annuo(spy), discesa(spy)
    anni = {int(a): round(float((1 + g).prod() - 1), 5) for a, g in x.groupby(x.index.year)}
    giu = spy < -0.02
    return {"giorni": len(x), "annuo": ann, "discesa": dd, "annuo_spy": sa, "discesa_spy": sd, "criterio": bool(ann > sa and dd >= sd),
            "sharpe": e["misure"]["sharpe"], "t": e["in_vigore"]["t_robusto"], "t65": e["controllo_65_ritardi"]["t_robusto"],
            "prob": e["in_vigore"]["probabilita"], "p_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "sharpe_spy": e["confronto_spy"]["misure"]["sharpe"], "esame": e["esame"]["passa_esame_e_confronto"],
            "motivi": "; ".join(e["esame"]["motivi"]), "anni_neg": ",".join(map(str, e["esame"]["anni_non_positivi"])),
            "per_anno_conto": anni, "per_anno_oltre": {int(a): round(float(v), 5) for a, v in e["per_anno"].items()},
            "beta": float(np.cov(x, spy)[0, 1] / spy.var(ddof=1)),
            "giorni_spy_sotto_2": int(giu.sum()), "media_nei_giorni_spy_sotto_2": float(x[giu].mean()), "spy_in_quei_giorni": float(spy[giu].mean())}


def commit():
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice non committato)"


COL = ["ora_utc", "prova", "variante", "tipo", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "costi_anno",
       "debito_anno", "prestito_anno", "annuo_conto", "discesa", "annuo_spy", "discesa_spy", "sharpe_oltre_contanti", "t_robusto",
       "anni_non_positivi", "prob_batte_spy", "criterio_proprietario", "esame", "non_eseguibile", "esito", "note"]


def registra(r):
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COL)
        if nuovo:
            w.writeheader()
        w.writerow({k: r.get(k, "") for k in COL})


def base_riga(var, tipo, par, cm):
    s = json.dumps(par, sort_keys=True)
    return {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 133, "variante": var, "tipo": tipo, "parametri": s,
            "impronta_parametri": hashlib.sha1(s.encode()).hexdigest()[:10], "scala_di_tempo": SCALA, "commit": cm, "seme": SEME}


def campi(m, o):
    return {"giorni": m["giorni"], "costi_anno": round(o["costi_anno"], 5), "debito_anno": round(o["debito_anno"], 5),
            "prestito_anno": round(o["prestito_anno"], 5), "annuo_conto": round(m["annuo"], 5), "discesa": round(m["discesa"], 5),
            "annuo_spy": round(m["annuo_spy"], 5), "discesa_spy": round(m["discesa_spy"], 5), "sharpe_oltre_contanti": round(m["sharpe"], 3),
            "t_robusto": round(m["t"], 2), "anni_non_positivi": m["anni_neg"], "prob_batte_spy": round(m["p_spy"], 3),
            "criterio_proprietario": m["criterio"], "esame": m["esame"]}


def principale(registrare=True):
    RIS.mkdir(exist_ok=True)
    cm = commit(); D = Dati()
    spy = D.ret["SPY"].iloc[1:]; c = D.c        # stessi giorni della serie: SPY dalla chiusura del primo ordine
    righe, serie, errori, fortuna = [], {}, [], []

    def prova_una(var, tipo, par, fai):
        riga = base_riga(var, tipo, par, cm)
        try:
            o = fai()
            vault.controlla_serie(o["x"])
            m = misure(o["x"], spy, c)
            m.update({"forzate": len(o["forzate"]), "lordo_max": o["lordo_max"], "margine_max": o["margine_max"],
                      "costi_anno": o["costi_anno"], "debito_anno": o["debito_anno"], "prestito_anno": o["prestito_anno"]})
            riga.update(campi(m, o)); riga["esito"] = "ok"
            return riga, o, m
        except Exception as e:                  # ogni variante si registra, anche se fallita
            errori.append((var, tipo, repr(e))); riga.update({"esito": "errore", "note": repr(e)[:200]})
            return riga, None, None

    ks = np.random.default_rng(SEME).integers(1, len(D.ordini), size=N_SPOST)
    for var in VARIANTI:
        par = {"variante": var, "spy": VARIANTI[var][0], "coppie": VARIANTI[var][1], "costi": COSTO, "prestito": PRESTITO, "debito": DEBITO, "finestra": FINESTRA}
        riga, o, m = prova_una(var, "variante", par, lambda: simula(D, var, segni(D, var), dettagli=True))
        if o:
            sc = o["scambi"]; unl = sc[sc.fondo == "UNL"]
            oltre = unl[unl.ordine_25k > 0.05 * unl.adv20]
            riga["non_eseguibile"] = bool(len(oltre)) if len(unl) else "senza UNL"
            m.update({"ordini_unl": len(unl), "ordini_unl_oltre": len(oltre), "non_eseguibile": riga["non_eseguibile"]})
            serie[var] = o["x"]; righe.append({"variante": var, **m})
            o["pos"].to_csv(RIS / f"posizioni_{var}.csv.gz"); sc.to_csv(RIS / f"ordini_{var}.csv", index=False)
            riga["note"] = f"{DESCR[var]}; forzate {len(o['forzate'])}; ordini UNL oltre il 5%: {len(oltre)}/{len(unl)}"
        if registrare:
            registra(riga)
        ctr = [("coppia_al_contrario", {}, lambda: simula(D, var, segni(D, var, contrario=True))),
               ("costi_060_UNL_USL", {"UNL": 0.006, "USL": 0.006}, lambda: simula(D, var, segni(D, var), costo={**COSTO, "UNL": 0.006, "USL": 0.006})),
               ("prestito_10_UNG", {"UNG": 0.10}, lambda: simula(D, var, segni(D, var), prestito={**{s: PRESTITO for s in ATT}, "UNG": 0.10}))]
        for nome, extra, fai in ctr:
            r2, o2, m2 = prova_una(var, nome, {**par, "controllo": nome, **extra}, fai)
            r2["note"] = r2.get("note") or nome
            if registrare:
                registra(r2)
            if m2:
                righe.append({"variante": f"{var} {nome}", **m2}); serie[f"{var}_{nome}"] = o2["x"]
        if any(f is None for _, f in VARIANTI[var][1].values()):
            r3 = base_riga(var, "segno_spostato_1000", {**par, "estrazioni": N_SPOST}, cm)
            try:
                vero = serie[var]; va, vs = annuo(vero), E.sharpe(vero - c.reindex(vero.index))
                ann, shp = [], []
                for k in ks:
                    x = simula(D, var, segni(D, var, spost=int(k)))["x"]
                    ann.append(annuo(x)); shp.append(E.sharpe(x - c.reindex(x.index)))
                ann, shp = np.array(ann), np.array(shp)
                f = {"variante": var, "annuo_vero": va, "annuo_mediana": float(np.median(ann)), "annuo_p95": float(np.percentile(ann, 95)),
                     "percentile_annuo": float((ann < va).mean()), "sharpe_vero": vs, "sharpe_mediana": float(np.median(shp)),
                     "sharpe_p95": float(np.percentile(shp, 95)), "percentile_sharpe": float((shp < vs).mean())}
                fortuna.append(f)
                r3.update({"esito": "ok", "giorni": len(vero), "annuo_conto": round(f["annuo_mediana"], 5), "sharpe_oltre_contanti": round(f["sharpe_mediana"], 3),
                           "note": f"mediana delle estrazioni nelle colonne; vero al percentile annuo {f['percentile_annuo']:.3f}, sharpe {f['percentile_sharpe']:.3f}"})
            except Exception as e:
                errori.append((var, "segno_spostato", repr(e))); r3.update({"esito": "errore", "note": repr(e)[:200]})
            if registrare:
                registra(r3)
    pd.DataFrame(righe).to_csv(RIS / "riepilogo.csv", index=False)
    pd.DataFrame(fortuna).to_csv(RIS / "controllo_a_caso.csv", index=False)
    pd.DataFrame({k: serie[k] for k in VARIANTI if k in serie}).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="Date")
    pd.DataFrame(serie).to_csv(RIS / "serie_con_controlli.csv.gz", index_label="Date")
    pd.DataFrame({"decisione": D.decisioni, "ordine": [D.idx[t] for t in D.ordini], "pendenza_gas": D.pend["gas"],
                  "pendenza_petrolio": D.pend["petrolio"]}).to_csv(RIS / "segnali.csv", index=False)
    corr = {}
    for p, s in serie_promosse().items():
        for v in VARIANTI:
            if v not in serie:
                continue
            j = pd.concat([serie[v], s], axis=1, join="inner").dropna()
            corr.setdefault(v, {})[f"p{p}"] = float(j.iloc[:, 0].corr(j.iloc[:, 1]))
            corr[v][f"p{p}_oltre_spy"] = float((j.iloc[:, 0] - spy.reindex(j.index)).corr(j.iloc[:, 1] - spy.reindex(j.index)))
            corr[v][f"p{p}_giorni"] = len(j)
    pd.DataFrame(corr).T.to_csv(RIS / "correlazioni_promosse.csv", index_label="variante")
    json.dump({"errori": errori, "decisioni": len(D.ordini), "mesi_pendenza_positiva": {k: int((v > 0).sum()) for k, v in D.pend.items()}},
              open(RIS / "controlli.json", "w"), indent=1)
    return righe, fortuna, errori


if __name__ == "__main__":
    righe, fortuna, err = principale(registrare="--prova" not in sys.argv)
    print("errori", err)
    for r in righe:
        if " " not in r["variante"]:
            print(r["variante"], f"annuo {r['annuo']:+.3f}/{r['annuo_spy']:+.3f} dd {r['discesa']:+.3f}/{r['discesa_spy']:+.3f} sh {r['sharpe']:.2f} t {r['t']:.2f} pspy {r['p_spy']:.2f} neg[{r['anni_neg']}] crit {r['criterio']} esame {r['esame']} noneseg {r['non_eseguibile']} forz {r['forzate']}")
