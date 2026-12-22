"""Prova 136: rimbalzo di gennaio dei titoli venduti per le tasse. Regole: REGOLE.md; letture: AMBIGUITA.md. Nessun dato dopo il 31/12/2024.
Lanciare dalla radice (dopo scarica.py e universo.py):  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_136.prova"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_136 import universo as U

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
SEME, GIORNI, N_CASO, N_TIT, N_CEF = 136, 252, 1000, 30, 15
INIZIO = pd.Timestamp("2016-01-04")
SC = {"titoli": 0.0010, "SPY": 0.0002, "IWM": 0.0002, "MUB": 0.0005, "cef": 0.0010}
SEC = 20.6e-6
DEBITO, PRESTITO = 0.0675, 0.03
PROMOSSE = [13, 20, 50, 56, 88, 96, 116]
SCALA = "giorni di borsa; ordine alla chiusura del quinto ultimo giorno di dicembre; conto su 252 giorni"
VARIANTI = {   # spy, peso titoli, coperto con IWM, peso fondi chiusi (e MUB corto), uscita
    "V1": (True, 0.50, False, 0.0, "u10"), "V2": (True, 0.50, False, 0.0, "u20"), "V3": (True, 0.50, True, 0.0, "u10"),
    "V4": (False, 1.00, False, 0.0, "u10"), "V5": (True, 0.0, False, 0.50, "u10"), "V6": (True, 0.25, False, 0.25, "u10")}


# ------------------------------------------------------------------------------------------------ dati
def etf(s):
    d = pd.read_csv(DATI / f"yahoo_{s}.csv", index_col=0, parse_dates=True)
    return d["AdjClose"].astype(float)


class Mercato:
    def __init__(self):
        self.fin, self.registro, self.conteggi, self.el = U.prepara()
        px = {s: etf(s) for s in ("SPY", "IWM", "MUB")}
        cal = px["SPY"].index
        self.idx = cal[cal >= INIZIO]
        self.r = {s: px[s].reindex(cal).pct_change().reindex(self.idx).fillna(0.0).to_numpy() for s in px}
        self.mancanti = {s: int(px[s].reindex(self.idx).isna().sum()) for s in px}
        self.c = contanti_giornalieri(self.idx).to_numpy(float)
        self.notti = np.r_[1, np.diff(self.idx.values).astype("timedelta64[D]").astype(int)]
        self.cef = self._cef()

    def _cef(self):
        out = {}
        for s in pd.read_csv(DATI / "elenco_cef.csv", keep_default_na=False)["simbolo"]:
            f = DATI / f"yahoo_{s}.csv"
            d = pd.read_csv(f, index_col=0, parse_dates=True)
            if len(d) and "AdjClose" in d:
                out[s] = vault.taglia(d[["Close", "AdjClose"]].astype(float).dropna())
        return out


def percorso_titolo(f, s, uscita):
    """Valore di 1 investito alla chiusura del quinto ultimo giorno, giorno per giorno fino all'uscita. (percorso, comprato, sparito, giorno ultimo)."""
    t = f["titoli"][s]
    g = f["giorni"]
    i5, iu = g.get_loc(f["quinto"]), g.get_loc(f[uscita])
    pos = t["pos"]
    r = np.ones(len(g))
    for k, j in enumerate(pos):
        if k:
            r[j] = t["r"][k]
    if i5 not in pos:
        return np.ones(iu - i5 + 1), False, False, None
    for j, d in t["divi"].items():
        if j < len(g):
            r[j] += d
    sparito = bool(pos.max() < iu)
    r = np.where(np.isnan(r), 1.0, r)
    return np.r_[1.0, np.cumprod(r[i5 + 1:iu + 1])], True, sparito, g[pos.max()]


def gamba_titoli(M, f, nomi, uscita, meno30=False):
    P, B, spariti = [], [], 0
    g = f["giorni"]
    i5, iu = g.get_loc(f["quinto"]), g.get_loc(f[uscita])
    for s in nomi:
        p, comprato, sparito, ultimo = percorso_titolo(f, s, uscita)
        if sparito:
            spariti += 1
            if meno30:
                j = max(0, g.get_loc(ultimo) - i5)
                p = p.copy(); p[j:] *= 0.7
        P.append(p); B.append(comprato)
    P, B = np.array(P).T, np.array(B)
    n = len(nomi)
    # G = valore della parte investita per 1 di gamba; frazione = quota davvero comprata
    return {"G": P[:, B].sum(axis=1) / n, "n": int(B.sum()), "non_comprati": int((~B).sum()), "spariti": spariti, "P": P, "B": B}


def scegli_cef(M, f, uscita="u10"):
    perdite = {}
    for s, d in M.cef.items():
        C = d["Close"]
        if f["sesto"] not in C.index or f["quinto"] not in C.index:
            continue
        inizio = C[(C.index >= f["primo"]) & (C.index <= f["primo"] + pd.Timedelta(days=8))]
        if not len(inizio):
            continue
        perdite[s] = C[f["sesto"]] / inizio.iloc[0] - 1
    nomi = [s for s, _ in sorted(perdite.items(), key=lambda kv: (kv[1], kv[0]))[:N_CEF]]
    g = f["giorni"][f["giorni"].get_loc(f["quinto"]):f["giorni"].get_loc(f[uscita]) + 1]
    P = np.array([(M.cef[s]["AdjClose"].reindex(g).ffill() / M.cef[s]["AdjClose"][f["quinto"]]).to_numpy() for s in nomi]).T
    return nomi, perdite, P.mean(axis=1)


# ------------------------------------------------------------------------------------------------ simulazione
def simula(M, piani, spy, scarto=None, compensato=False):
    """piani: lista di finestre {i0, gambe:[(nome, peso, segno, percorso G (parte investita), quota investita, chiave_costo)]}.
    Conto giornaliero; ordini alla chiusura; torna serie e voci di costo."""
    sc = dict(SC, **(scarto or {}))
    n = len(M.idx)
    per_i0 = {p["i0"]: p for p in piani}
    eq, S = 1.0, 1.0 if spy else 0.0
    gambe: list[dict] = []
    x, costo, debito, prestito = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    lordo_max, margine, ridotti, operazioni = 0.0, 0, 0, 0
    for t in range(n):
        e0 = eq
        lordo_l = S + sum(g["v"] for g in gambe if g["segno"] > 0)
        Sh = sum(g["v"] for g in gambe if g["segno"] < 0)
        cassa = max(0.0, eq - lordo_l)
        deb = max(0.0, lordo_l - eq - (Sh if compensato else 0.0))
        interessi = cassa * M.c[t]
        cd = deb * DEBITO * M.notti[t] / 360
        cp = Sh * PRESTITO * M.notti[t] / 360
        pnl = S * M.r["SPY"][t]
        S *= 1 + M.r["SPY"][t]
        for g in gambe:
            k = t - g["i0"]
            r = g["G"][k] / g["G"][k - 1] - 1 if g["G"][k - 1] else 0.0
            pnl += g["segno"] * g["v"] * r
            g["v"] *= 1 + r
        eq += pnl + interessi - cd - cp
        debito[t], prestito[t] = cd / e0, cp / e0
        c = 0.0
        # uscita
        for g in [g for g in gambe if t - g["i0"] == len(g["G"]) - 1]:
            v = g["v"]
            c += v * sc[g["chiave"]] + (v * SEC if g["segno"] > 0 else 0.0)
            gambe.remove(g); operazioni += 1
        entra = per_i0.get(t)
        chiusa = c > 0
        if entra:
            base = eq - c
            for nome, peso, segno, G, quota, chiave in entra["gambe"]:
                if quota <= 0:
                    continue
                v = peso * base * quota
                G = G / G[0]
                gambe.append({"nome": nome, "i0": t, "G": G, "v": v, "segno": segno, "chiave": chiave})
                c += v * sc[chiave] + (v * SEC if segno < 0 else 0.0)
                operazioni += 1
        if spy and (entra or chiusa):
            meta = eq - c                              # lo SPY torna al 100% del conto DOPO tutti i costi, compreso il suo
            costo_spy = 0.0
            for _ in range(4):
                d = (meta - costo_spy) - S
                costo_spy = abs(d) * sc["SPY"] + max(0.0, -d) * SEC
            d = (meta - costo_spy) - S
            c += costo_spy
            S += d
        eq -= c
        lordo = (S + sum(g["v"] for g in gambe)) / eq
        if lordo > 2.0 + 1e-6:                        # somma di lunghi e corti mai oltre 2 volte il conto
            q = 2.0 / lordo
            d = (S + sum(g["v"] for g in gambe)) * (1 - q)
            S *= q
            for g in gambe:
                g["v"] *= q
            eq -= d * 0.001; c += d * 0.001; ridotti += 1
            lordo = 2.0
        lordo_max = max(lordo_max, lordo)
        req = 0.25 * (S + sum(g["v"] for g in gambe if g["segno"] > 0)) + 0.30 * sum(g["v"] for g in gambe if g["segno"] < 0)
        margine += int(eq < req)
        costo[t] = c / e0
        x[t] = eq / e0 - 1
    return {"x": x, "costo": costo, "debito": debito, "prestito": prestito, "lordo_max": lordo_max, "margine": margine,
            "ridotti": ridotti, "operazioni": operazioni}


def piani(M, v, mese="dic", nomi_per=None, meno30=False):
    spy, pt, coperto, pc, uscita = VARIANTI[v]
    out, info = [], []
    for f in M.fin:
        if f["mese"] != mese:
            continue
        i0 = M.idx.get_loc(f["quinto"])
        gambe = []
        rec = {"finestra": f["nome"], "entrata": str(f["quinto"].date()), "uscita": str(f[uscita].date())}
        giorni = M.idx[i0:M.idx.get_loc(f[uscita]) + 1]
        if pt:
            nomi = (nomi_per or {}).get(f["nome"]) or U.peggiori(f, N_TIT)
            g = gamba_titoli(M, f, nomi, uscita, meno30)
            gambe.append(("titoli", pt, 1, g["G"] / (g["n"] / len(nomi)), g["n"] / len(nomi), "titoli"))
            rec.update({"rend_titoli": float(g["G"][-1] / g["G"][0] - 1), "comprati": g["n"], "spariti": g["spariti"]})
            if coperto:
                p = np.cumprod(np.r_[1.0, 1 + M.r["IWM"][i0 + 1:i0 + len(giorni)]])
                gambe.append(("IWM", pt, -1, p, 1.0, "IWM"))
                rec["rend_IWM"] = float(p[-1] - 1)
        if pc:
            nc, _, P = scegli_cef(M, f, uscita)
            gambe.append(("cef", pc, 1, P, 1.0, "cef"))
            p = np.cumprod(np.r_[1.0, 1 + M.r["MUB"][i0 + 1:i0 + len(giorni)]])
            gambe.append(("MUB", pc, -1, p, 1.0, "MUB"))
            rec.update({"rend_cef": float(P[-1] - 1), "rend_MUB": float(p[-1] - 1), "cef_scelti": len(nc), "cef": " ".join(nc)})
        rec["rend_SPY"] = float(np.prod(1 + M.r["SPY"][i0 + 1:i0 + len(giorni)]) - 1)
        out.append({"i0": i0, "gambe": gambe})
        info.append(rec)
    return out, info


# ------------------------------------------------------------------------------------------------ misure e registro
def annuo(x):
    return float(np.prod(1 + np.asarray(x)) ** (GIORNI / len(x)) - 1)


def discesa(x):
    eq = np.cumprod(1 + np.asarray(x))
    return float((eq / np.maximum.accumulate(np.maximum(eq, 1.0)) - 1).min())


def misure(x, spy, c, idx):
    xs, ss = pd.Series(x, index=idx), pd.Series(spy, index=idx)
    e = E.esame(xs, ss, contanti=pd.Series(c, index=idx))
    iv = e["in_vigore"]
    brutti = spy < -0.02
    return {"giorni": len(x), "annuo": annuo(x), "discesa": discesa(x), "annuo_spy": annuo(spy), "discesa_spy": discesa(spy),
            "sharpe": e["misure"]["sharpe"], "t": iv["t_robusto"], "p_fortuna": iv["probabilita"],
            "p_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"], "sharpe_spy": e["confronto_spy"]["misure"]["sharpe"],
            "anni_neg": ",".join(map(str, e["esame"]["anni_non_positivi"])), "esame": e["esame"]["passa_esame_e_confronto"],
            "motivi": "; ".join(e["esame"]["motivi"]), "criterio": bool(annuo(x) > annuo(spy) and round(discesa(x), 4) >= round(discesa(spy), 4)),
            "beta": float(np.cov(x, spy)[0, 1] / np.var(spy, ddof=1)),
            "anni": {int(a): float((1 + g).prod() - 1) for a, g in xs.groupby(xs.index.year)},
            "giorni_spy_sotto_2": int(brutti.sum()), "media_quei_giorni": float(np.mean(x[brutti])),
            "media_spy_quei_giorni": float(np.mean(spy[brutti]))}


COL = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "operazioni_anno",
       "costi_anno", "debito_anno", "prestito_anno", "annuo_conto", "discesa", "annuo_spy", "discesa_spy", "sharpe_oltre_contanti",
       "t_robusto", "anni_non_positivi", "prob_batte_spy", "criterio_proprietario", "esame", "esito", "note"]


def registra(nome, par, m=None, costi=None, note="", esito="ok"):
    par_s = json.dumps(par, sort_keys=True, default=str)
    r = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 136, "variante": nome, "parametri": par_s,
         "impronta_parametri": hashlib.sha1(par_s.encode()).hexdigest()[:10], "scala_di_tempo": SCALA,
         "commit": "non committato (regole committate dalla sessione principale)", "seme": SEME, "esito": esito, "note": note}
    if m:
        r.update({"giorni": m["giorni"], "annuo_conto": round(m["annuo"], 5), "discesa": round(m["discesa"], 5),
                  "annuo_spy": round(m["annuo_spy"], 5), "discesa_spy": round(m["discesa_spy"], 5), "sharpe_oltre_contanti": round(m["sharpe"], 3),
                  "t_robusto": round(m["t"], 2), "anni_non_positivi": m["anni_neg"], "prob_batte_spy": round(m["p_spy"], 3),
                  "criterio_proprietario": m["criterio"], "esame": m["esame"]})
    r.update(costi or {})
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COL)
        if nuovo:
            w.writeheader()
        w.writerow({k: r.get(k, "") for k in COL})


def a_caso(M, v="V1"):
    """1.000 portafogli di 30 titoli a caso fra gli ammissibili comprabili di ogni finestra di dicembre, stessa uscita di V1."""
    rng = np.random.default_rng(SEME)
    mat = []
    for f in M.fin:
        if f["mese"] != "dic":
            continue
        g = gamba_titoli(M, f, sorted(f["titoli"]), "u10")
        mat.append((M.idx.get_loc(f["quinto"]), g["P"][:, g["B"]]))
    ann, medie = [], []
    for _ in range(N_CASO):
        pl, rend = [], []
        for i0, P in mat:
            k = rng.choice(P.shape[1], N_TIT, replace=False)
            G = P[:, k].mean(axis=1)
            pl.append({"i0": i0, "gambe": [("titoli", 0.5, 1, G, 1.0, "titoli")]})
            rend.append(G[-1] - 1)
        ann.append(annuo(simula(M, pl, True)["x"])); medie.append(float(np.mean(rend)))
    universo = [float(P[-1].mean() - 1) for _, P in mat]
    return np.array(ann), np.array(medie), universo


def principale(registrare=True):
    RIS.mkdir(exist_ok=True)
    M = Mercato()
    idx, spy, c = M.idx, M.r["SPY"], M.c
    anni = len(idx) / GIORNI
    reg = registra if registrare else (lambda *a, **k: None)
    righe, serie, finestre, sim_info = [], {}, [], {}

    def giro(nome, v, tipo="variante", note="", mese="dic", meno30=False, **kw):
        try:
            pl, info = piani(M, v, mese=mese, meno30=meno30)
            sim = simula(M, pl, VARIANTI[v][0], **kw)
            x = sim["x"]
            vault.controlla_serie(pd.Series(x, index=idx), prova=136)
            m = misure(x, spy, c, idx)
        except Exception as ex:
            reg(nome, {"v": v, "extra": nome}, note=repr(ex)[:200], esito="errore")
            raise
        costi = {"operazioni_anno": round(sum(r.get("comprati", 0) for r in info) * 2 / anni, 1), "costi_anno": round(float(sim["costo"].sum() / anni), 5),
                 "debito_anno": round(float(sim["debito"].sum() / anni), 5), "prestito_anno": round(float(sim["prestito"].sum() / anni), 5)}
        par = {"v": v, "spy_titoli_coperto_cef_uscita": VARIANTI[v], "mese": mese, "costi": dict(SC, **(kw.get("scarto") or {})), "extra": nome}
        reg(nome, par, m, costi, note)
        righe.append({"nome": nome, "tipo": tipo, **{k: a for k, a in m.items() if k != "anni"}, **{f"a{a}": b for a, b in m["anni"].items()},
                      **costi, "margine_violato": sim["margine"], "lordo_max": sim["lordo_max"], "riduzioni_leva": sim["ridotti"]})
        serie[nome] = x
        finestre.extend({"variante": nome, **r} for r in info)

    for v in VARIANTI:
        giro(v, v, note="variante dichiarata; giro 2: corretta la contabilità dello SPY (restava sopra il 100% del costo del ribilancio)")
    for v, (s, pt, cop, pc, _) in VARIANTI.items():
        if pt:
            giro(f"{v}_costo_030", v, "controllo", "controllo: titoli 0,30% per lato", scarto={"titoli": 0.003})
            giro(f"{v}_sparito_meno30", v, "controllo", "controllo: -30% ai titoli spariti nella finestra", meno30=True)
        if cop or pc:
            giro(f"{v}_debito_compensato", v, "informazione", "solo informazione: debito compensato dal ricavato del corto", compensato=True)
    giro("V1_giugno", "V1", "controllo", "controllo: stessa regola a giugno", mese="giu")
    ann, medie, universo = a_caso(M)
    base = [r for r in finestre if r["variante"] == "V1"]
    v1_medie = float(np.mean([r["rend_titoli"] for r in base]))
    caso = {"n": N_CASO, "annuo_V1": annuo(serie["V1"]), "annuo_mediana": float(np.median(ann)), "annuo_p95": float(np.percentile(ann, 95)),
            "percentile_V1_annuo": float((ann < annuo(serie["V1"])).mean()), "media_finestra_V1": v1_medie,
            "media_finestra_mediana": float(np.median(medie)), "media_finestra_p95": float(np.percentile(medie, 95)),
            "percentile_V1_finestra": float((medie < v1_medie).mean()), "universo_tutto_per_finestra": universo}
    pd.DataFrame({"annuo": ann, "media_finestra": medie}).to_csv(RIS / "portafogli_a_caso.csv", index=False)
    reg("V1_1000_a_caso", {"v": "V1", "n": N_CASO, "seme": SEME}, None, {"giorni": len(idx), "annuo_conto": round(caso["annuo_mediana"], 5)},
        f"controllo: mediana dei 1000; p95 {caso['annuo_p95']:.4f}; V1 {caso['annuo_V1']:.4f} al percentile {caso['percentile_V1_annuo']:.3f}")
    from stock.ricerca.prova_120 import serie as Sx
    corr = {}
    for n in PROMOSSE:
        s = Sx.serie_2016_2024(n)
        if Sx.S20[n][2] != "E":
            s = s - pd.Series(c, index=idx).reindex(s.index)
        for v in VARIANTI:
            a = pd.Series(serie[v] - c, index=idx)
            com = a.index.intersection(s.dropna().index)
            corr.setdefault(v, {})[n] = float(np.corrcoef(a.loc[com], s.loc[com])[0, 1])
    pd.DataFrame(righe).to_csv(RIS / "riepilogo.csv", index=False)
    pd.DataFrame(finestre).to_csv(RIS / "finestre.csv", index=False)
    pd.DataFrame({**serie, "SPY": spy, "contanti": c}, index=idx).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="Date", float_format="%.8f")
    pos = []
    for f in M.fin:
        for i, s in enumerate(U.peggiori(f)):
            p10, comprato, sparito, ultimo = percorso_titolo(f, s, "u10")
            p20 = percorso_titolo(f, s, "u20")[0]
            pos.append({"finestra": f["nome"], "posto": i + 1, "simbolo": s, "perdita": f["titoli"][s]["perdita"], "comprato": int(comprato),
                        "rend_u10": float(p10[-1] - 1), "rend_u20": float(p20[-1] - 1), "sparito": int(sparito),
                        "ultima_barra": str(ultimo.date()) if ultimo is not None else ""})
    pd.DataFrame(pos).to_csv(RIS / "posizioni.csv", index=False)
    json.dump({"a_caso": caso, "correlazioni": corr, "mancanti_etf": M.mancanti, "cef_con_dati": len(M.cef)},
              open(RIS / "controlli.json", "w"), indent=1)
    return righe, caso


if __name__ == "__main__":
    righe, caso = principale(registrare="--senza-registro" not in sys.argv)
    for r in righe:
        if r["tipo"] == "variante" or r["nome"] == "V1_giugno":
            print(f"{r['nome']:10s} annuo {r['annuo']:+.3f} dd {r['discesa']:+.3f} sh {r['sharpe']:.2f} t {r['t']:.2f} neg[{r['anni_neg']}] p {r['p_spy']:.2f} crit {r['criterio']} esame {r['esame']}")
    print("SPY", round(righe[0]["annuo_spy"], 4), round(righe[0]["discesa_spy"], 4), "| caso pct", caso["percentile_V1_annuo"], caso["percentile_V1_finestra"])
