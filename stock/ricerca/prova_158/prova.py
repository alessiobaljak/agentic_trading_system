"""Prova 158: fine del mese nelle obbligazioni non di Stato, aggiunte sopra uno SPY intero. Regole: REGOLE.md; letture: AMBIGUITA.md.

    python3 -W ignore -m stock.ricerca.prova_158.prova varianti          # 6 varianti e misure accanto, registrate in varianti.csv
    python3 -W ignore -m stock.ricerca.prova_158.prova caso 0 500        # calendari a caso, estrazioni [0, 500)
    python3 -W ignore -m stock.ricerca.prova_158.prova lettura           # spostati, unione dei calendari a caso, lettura fissata
    aggiungere --prova per non registrare
"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
TEMP = Path("/tmp/claude-0/s/783908924507/scratchpad/p158")
FONDI = ["SPY", "IEF", "LQD", "MUB", "MBB", "TIP", "PFF"]
PANIERE = ["LQD", "MUB", "MBB", "TIP", "PFF"]
PERIODI = {"2016_2024": ("2016-01-04", "2024-12-31"), "2008_2015": ("2008-01-01", "2015-12-31")}
GIRO = "giro 2: corretto il t della differenza, aggiunti i t per finestra; rendimenti invariati"
DEBITO, SEC, LATO, BASE = 0.0675, 0.0000206, 0.0002, 360
SEME, N_CASO, SPOSTA_CONTROLLO = 158, 1000, 10
DOPO_FINE = pd.Timestamp("2025-01-02")   # sola data di regolamento dell'ultima vendita (calendario, nessun prezzo)
SCALA = "giorni di borsa (righe di yahoo_IEF.csv); ordini alla chiusura di T-3 e T0, AdjClose Yahoo; conto su 252 giorni"
P5 = {s: 0.2 for s in PANIERE}
# variante: (pesi aggiunti nella finestra, spostamento)
VAR = {"V1": (P5, 0), "V2": ({"IEF": 0.5, **{s: 0.1 for s in PANIERE}}, 0), "V3": ({"LQD": 1.0}, 0), "V4": ({"MUB": 1.0}, 0),
       "V5": ({"PFF": 1.0}, 0), "V6": (P5, SPOSTA_CONTROLLO)}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "operazioni",
           "annuo_conto", "annuo_spy", "discesa_conto", "discesa_spy", "sharpe_oltre_contanti", "t_robusto", "t_tetto", "prob_battere_spy",
           "parte_aggiunta_annua_2016_2024", "parte_aggiunta_annua_2008_2015", "netto_ief_annuo_2016_2024", "costi_annui", "interessi_annui",
           "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ dati e calendario
class Dati:
    def __init__(self):
        px = {}
        for s in FONDI:
            d = pd.read_csv(DATI / f"yahoo_{s}.csv", index_col=0, parse_dates=True)
            vault.controlla_serie(d)
            px[s] = d["AdjClose"]
        self.cal = px["IEF"].index
        P = pd.DataFrame(px).reindex(self.cal)
        primo = int(np.flatnonzero(P.notna().all(axis=1).to_numpy())[0])
        assert P.iloc[primo:].notna().all().all(), "buchi dopo l'inizio"
        self.i0 = primo                                                     # chiusura da cui parte il conto
        self.P = P.fillna(1.0).to_numpy(float)                              # prima di i0 non si usa
        R = np.zeros_like(self.P)
        R[primo + 1:] = self.P[primo + 1:] / self.P[primo:-1] - 1
        self.R = R
        self.n = len(self.cal)
        self.giorni = np.r_[0, np.diff(self.cal.values).astype("timedelta64[D]").astype(int)]
        per = self.cal.to_period("M")
        self.mesi = [np.flatnonzero(per == m) for m in per.unique()]
        self.T0 = [int(m[-1]) for m in self.mesi]
        self.c = contanti_giornalieri(self.cal)

    def finestre(self, sposta=0, k=3):
        return [(t - k + sposta, t + sposta) for t in self.T0 if t - k + sposta >= self.i0 and t + sposta <= self.n - 1]

    def a_caso(self, rng):
        out = []
        for m in self.mesi:
            if len(m) < 3:
                continue
            s = int(m[0]) + int(rng.integers(0, len(m) - 3 + 1))            # primo giorno di rendimento del blocco
            if s - 1 >= self.i0:
                out.append((s - 1, s + 2))
        return out


# ------------------------------------------------------------------ conto
def simula(D: Dati, fin, pesi: dict, tasso=DEBITO, costi=None, regolamento=1) -> dict:
    """Quote fisse fra un ordine e l'altro. Interessi della notte i-1 -> i sul saldo della chiusura di i-1-regolamento."""
    n, i0, P = D.n, D.i0, D.P
    cv = np.full(len(FONDI), LATO) if costi is None else np.array([costi.get(s, LATO) for s in FONDI])
    wf = np.array([pesi.get(s, 0.0) for s in FONDI]); wf[0] += 1.0
    wb = np.zeros(len(FONDI)); wb[0] = 1.0
    dentro = np.zeros(n, bool)                                             # dopo la chiusura di i il paniere c'e'
    ordine = np.zeros(n, bool)
    for a, b in fin:
        assert a >= i0 and not dentro[a:b].any(), "finestre sovrapposte o prima dell'inizio"
        dentro[a:b] = True; ordine[a] = True; ordine[b] = True
    E_ = np.ones(n); K = np.zeros(n); inter = np.zeros(n); cost = np.zeros(n); leva = np.ones(n); tit = np.zeros(n)
    q = np.zeros(len(FONDI)); q[0] = 1.0 / P[i0, 0]
    tagli = [int(i) for i in np.flatnonzero(ordine) if i > i0]
    inizio = i0
    for fine in tagli + ([n - 1] if not tagli or tagli[-1] != n - 1 else []):
        val = P[inizio + 1:fine + 1] @ q
        k = K[inizio]
        for j, i in enumerate(range(inizio + 1, fine + 1)):
            saldo = K[max(i - 1 - regolamento, i0)]
            it = max(-saldo, 0.0) * tasso / BASE * D.giorni[i]
            k -= it
            inter[i] = it; K[i] = k; E_[i] = val[j] + k; leva[i] = val[j] / E_[i]
        if ordine[fine]:
            prima = q * P[fine]
            E0 = prima.sum() + K[fine]
            w = wf if dentro[fine] else wb
            e = E0
            for _ in range(30):
                ob = w * e
                kk = float((np.abs(ob - prima) * cv + np.maximum(prima - ob, 0.0) * SEC).sum())
                e = E0 - kk
            K[fine] = E0 - kk - ob.sum(); E_[fine] = E0 - kk; cost[fine] = kk
            leva[fine] = ob.sum() / E_[fine]
            q = ob / P[fine]
        inizio = fine
    prec = E_[i0:-1]
    idx = D.cal[i0 + 1:]
    base = {"x": E_[i0 + 1:] / prec - 1, "spy": D.R[i0 + 1:, 0], "interessi": inter[i0 + 1:] / prec, "costi": cost[i0 + 1:] / prec,
            "leva": leva[i0 + 1:], "ordine": ordine[i0 + 1:], "entrata": (ordine & dentro)[i0 + 1:]}
    return pd.DataFrame(base, index=idx)


def netto_ief(D: Dati, fin, pesi: dict, tasso=DEBITO) -> pd.DataFrame:
    """Per finestra: paniere - beta*IEF, lordo, netto (letterale) e netto con le stesse spese su beta*IEF."""
    y = sum(w * D.R[:, FONDI.index(s)] for s, w in pesi.items())
    x = D.R[:, FONDI.index("IEF")]
    m = np.ones(D.n, bool); m[: D.i0 + 1] = False
    for a, b in fin:
        m[a + 1:b + 1] = False
    cum = lambda v: np.r_[0.0, np.cumsum(np.where(m, v, 0.0))]
    N, X, Y, XY, XX = cum(np.ones(D.n)), cum(x), cum(y), cum(x * y), cum(x * x)
    lordo_tot = sum(pesi.values())
    costo = lordo_tot * (2 * LATO + SEC)
    righe = []
    for a, b in fin:
        da, al = max(a - 251, 0), a + 1
        nn = N[al] - N[da]
        if nn < 40:
            continue
        sx, sy = X[al] - X[da], Y[al] - Y[da]
        beta = (XY[al] - XY[da] - sx * sy / nn) / (XX[al] - XX[da] - sx * sx / nn)
        rp = sum(w * (D.P[b, FONDI.index(s)] / D.P[a, FONDI.index(s)] - 1) for s, w in pesi.items())
        ri = D.P[b, FONDI.index("IEF")] / D.P[a, FONDI.index("IEF")] - 1
        reg_v = D.cal[b + 1] if b + 1 < D.n else DOPO_FINE
        it = lordo_tot * tasso / BASE * (reg_v - D.cal[a + 1]).days
        lordo = rp - beta * ri
        righe.append((D.cal[b], beta, int(nn), rp, ri, lordo, costo, it, lordo - costo - it, lordo - (1 - beta) * (costo + it)))
    return pd.DataFrame(righe, columns=["T0", "beta", "oss", "paniere", "ief", "lordo", "costi", "interessi", "netto", "netto_alt"]).set_index("T0")


# ------------------------------------------------------------------ misure
def annuo(x) -> float:
    return float(np.prod(1 + np.asarray(x)) ** (252 / len(x)) - 1)


def discesa(x) -> float:
    eq = np.r_[1.0, np.cumprod(1 + np.asarray(x, float))]
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def taglia(d, p):
    return d[(d.index >= p[0]) & (d.index <= p[1])]


def media_annua(tab: pd.DataFrame, col: str, p) -> float:
    t = taglia(tab, p)
    anni = int(p[1][:4]) - int(p[0][:4]) + 1
    return float(t[col].sum() / anni)


def misura(d: pd.DataFrame, c: pd.Series, completa=True) -> dict:
    x, spy = d["x"], d["spy"]
    anni = len(d) / 252
    out = {"dal": str(d.index[0].date()), "al": str(d.index[-1].date()), "giorni": len(d), "ordini": int(d["ordine"].sum()), "entrate": int(d["entrata"].sum()),
           "annuo_conto": annuo(x), "annuo_spy": annuo(spy), "discesa_conto": discesa(x), "discesa_spy": discesa(spy),
           "criterio": bool(annuo(x) > annuo(spy) and discesa(x) >= discesa(spy) - 1e-9),
           "parte_aggiunta_annua": float((x - spy).mean() * 252), "parte_aggiunta_composta_annua": annuo(x) - annuo(spy),
           "interessi_annui": float(d["interessi"].sum() / anni), "costi_annui": float(d["costi"].sum() / anni),
           "leva_max": float(d["leva"].max()), "notti_sopra_2": int((d["leva"] > 2.0 + 1e-9).sum())}
    if not completa:
        return out
    ex = E.esame(x, spy, contanti=c)
    m, iv, cs = ex["misure"], ex["in_vigore"], ex["confronto_spy"]
    n_t = min(iv["giorni_efficaci"], m["giorni"])
    dif = x - spy
    r_dif = E.rapporto_robusto(dif, E.RITARDI)
    out.update({"sharpe": m["sharpe"], "sharpe_spy": cs["misure"]["sharpe"], "volatilita": m["volatilita"],
                "t_robusto": iv["t_robusto"], "giorni_efficaci": iv["giorni_efficaci"], "t_tetto": float(m["sharpe"] * np.sqrt(n_t / 252)),
                "prob": iv["probabilita"], "prob_battere_spy": cs["probabilita_di_battere_lo_spy"],
                "prob_battere_spy_tetto": E.prob_non_fortuna(m["sharpe"], n_t, m["asimmetria"], m["curtosi"], soglia_annua=cs["misure"]["sharpe"]),
                "anni_non_positivi": ex["esame"]["anni_non_positivi"], "motivi_esame": ex["esame"]["motivi"], "passa_esame": ex["esame"]["passa_esame_e_confronto"],
                "t_differenza": float(dif.mean() / dif.std() * np.sqrt(min(max(3, round(len(dif) * r_dif)), len(dif))) if dif.std() > 0 else 0),
                "per_anno": {int(a): {"conto": float((1 + g["x"]).prod() - 1), "spy": float((1 + g["spy"]).prod() - 1),
                                      "parte_aggiunta_somma": float((g["x"] - g["spy"]).sum()), "interessi": float(g["interessi"].sum()),
                                      "costi": float(g["costi"].sum())} for a, g in d.groupby(d.index.year)}})
    return out


# ------------------------------------------------------------------ registro
def registra(riga: dict) -> None:
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def base_riga(v, par: dict, seme="nessuno") -> dict:
    return {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 158, "variante": v, "parametri": json.dumps(par),
            "impronta_parametri": hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10], "scala_di_tempo": SCALA,
            "commit": "74de0c5 (regole; codice non salvato)", "seme": seme, "note": GIRO}


def par_di(v):
    pesi, s = VAR[v]
    return {"pesi_aggiunti": pesi, "giorni_finestra": 3, "spostamento": s, "debito": DEBITO, "regolamento": 1, "costo_per_lato": LATO, "sec": SEC}


def scrivi(nome, ogg):
    (RIS / nome).write_text(json.dumps(ogg, indent=1, ensure_ascii=False, default=float), encoding="utf-8")


f4 = lambda z: f"{z:.4f}"


# ------------------------------------------------------------------ 1. varianti
def varianti(registrare=True):
    D = Dati()
    ris, serie, netti = {}, {}, {}
    for v, (pesi, sposta) in VAR.items():
        try:
            fin = D.finestre(sposta)
            d = simula(D, fin, pesi)
            vault.controlla_serie(d)
            nt = netto_ief(D, fin, pesi)
            serie[v], netti[v] = d, nt
            ris[v] = {nome: {**misura(taglia(d, p), D.c), "netto_ief_annuo": media_annua(nt, "netto", p), "netto_alt_annuo": media_annua(nt, "netto_alt", p),
                             "lordo_ief_annuo": media_annua(nt, "lordo", p), "beta_medio": float(taglia(nt, p)["beta"].mean()),
                             "finestre": len(taglia(nt, p)),
                             **{f"t_{k}_finestre": float(taglia(nt, p)[k].mean() / taglia(nt, p)[k].std() * np.sqrt(len(taglia(nt, p)))) for k in ("lordo", "netto")}} for nome, p in PERIODI.items()}
            ris[v]["netto_per_anno"] = {int(a): {k: float(g[k].sum()) for k in ("paniere", "lordo", "netto", "netto_alt")} | {"beta": float(g["beta"].mean())}
                                        for a, g in taglia(nt, ("2008-01-01", "2024-12-31")).groupby(lambda t: t.year)}
            ris[v]["discesa_marzo_2020"] = [discesa(taglia(d, ("2020-01-01", "2020-04-30"))[k]) for k in ("x", "spy")]
            ris[v]["discesa_2022"] = [discesa(taglia(d, ("2022-01-01", "2022-12-31"))[k]) for k in ("x", "spy")]
        except Exception as e:
            errore = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
            print(v, "FALLITA", errore[:300])
            if registrare:
                registra({**base_riga(v, par_di(v)), "esito": "FALLITA", "note": errore[:300]})
            continue
        m, q = ris[v]["2016_2024"], ris[v]["2008_2015"]
        if registrare:
            esito = "controllo (non si giudica)" if v == "V6" else ("passa esame" if m["passa_esame"] else "non passa esame") + (", passa criterio" if m["criterio"] else ", non passa criterio")
            registra({**base_riga(v, par_di(v)), "giorni": m["giorni"], "operazioni": m["ordini"], "annuo_conto": f4(m["annuo_conto"]), "annuo_spy": f4(m["annuo_spy"]),
                      "discesa_conto": f4(m["discesa_conto"]), "discesa_spy": f4(m["discesa_spy"]), "sharpe_oltre_contanti": f4(m["sharpe"]),
                      "t_robusto": f4(m["t_robusto"]), "t_tetto": f4(m["t_tetto"]), "prob_battere_spy": f4(m["prob_battere_spy"]),
                      "parte_aggiunta_annua_2016_2024": f4(m["parte_aggiunta_annua"]), "parte_aggiunta_annua_2008_2015": f4(q["parte_aggiunta_annua"]),
                      "netto_ief_annuo_2016_2024": f4(m["netto_ief_annuo"]), "costi_annui": f4(m["costi_annui"]), "interessi_annui": f4(m["interessi_annui"]),
                      "anni_non_positivi": ",".join(map(str, m["anni_non_positivi"])), "esito": esito, "note": GIRO + "; " + "; ".join(m["motivi_esame"])})
        print(f"{v}: conto {m['annuo_conto']*100:.2f} spy {m['annuo_spy']*100:.2f} dd {m['discesa_conto']*100:.2f}/{m['discesa_spy']*100:.2f} sh {m['sharpe']:.2f}/{m['sharpe_spy']:.2f} "
              f"t {m['t_robusto']:.2f}/{m['t_tetto']:.2f} pSPY {m['prob_battere_spy']:.2f} agg {m['parte_aggiunta_annua']*100:.2f}({q['parte_aggiunta_annua']*100:.2f}) "
              f"ief {m['netto_ief_annuo']*100:.2f}({q['netto_ief_annuo']*100:.2f}) beta {m['beta_medio']:.2f} neg {m['anni_non_positivi']} crit {m['criterio']}")
    # ---------------- accanto V1 e confronto con la 153
    acc = {}
    fin = D.finestre()
    for nome_v, kw in (("V1_senza_debito", {"tasso": 0.0}), ("V6_senza_debito", {"tasso": 0.0}),
                       ("V1_costi_005", {"costi": {s: 0.0005 for s in PANIERE}})):
        v = nome_v.split("_")[0]
        d = simula(D, D.finestre(VAR[v][1]), VAR[v][0], **kw)
        acc[nome_v] = {nome: misura(taglia(d, p), D.c, completa=False) for nome, p in PERIODI.items()}
        if registrare:
            m, q = acc[nome_v]["2016_2024"], acc[nome_v]["2008_2015"]
            registra({**base_riga(nome_v, {**par_di(v), "modifica": {k: kw[k] for k in kw}}), "giorni": m["giorni"], "operazioni": m["ordini"],
                      "annuo_conto": f4(m["annuo_conto"]), "annuo_spy": f4(m["annuo_spy"]), "discesa_conto": f4(m["discesa_conto"]), "discesa_spy": f4(m["discesa_spy"]),
                      "parte_aggiunta_annua_2016_2024": f4(m["parte_aggiunta_annua"]), "parte_aggiunta_annua_2008_2015": f4(q["parte_aggiunta_annua"]),
                      "costi_annui": f4(m["costi_annui"]), "interessi_annui": f4(m["interessi_annui"]), "esito": "misura accanto (non decide)"})
    # 153: (a) col suo codice; (b) stesso motore di questa prova
    from stock.ricerca.prova_153 import prova as P153
    cal3, r3, c3, _ = P153.carica()
    d3 = P153.simula("V1", cal3, r3)
    salvata = pd.read_csv(P153.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["V1_sul_conto"]
    vault.controlla_serie(d3); vault.controlla_serie(salvata)
    acc["153_riprodotta_scarto_massimo"] = float((d3["x"].reindex(salvata.index) - salvata).abs().max())
    b3 = simula(D, fin, {"IEF": 1.0})
    altre = {"153_V1_suo_codice": d3, "153_V1_motore_158": b3}
    for nome_v, d in altre.items():
        acc[nome_v] = {nome: misura(taglia(d, p), D.c, completa=False) for nome, p in PERIODI.items()}
    for nome, p in PERIODI.items():
        a = taglia(serie["V1"], p); b = taglia(b3, p).reindex(a.index)
        u, w = a["x"] - a["spy"], b["x"] - b["spy"]
        attivi = (u != 0) | (w != 0)
        dif = u - w
        acc[f"V1_contro_153_{nome}"] = {"correlazione_parte_aggiunta_nei_giorni_attivi": float(np.corrcoef(u[attivi], w[attivi])[0, 1]),
                                       "differenza_annua": float(dif.mean() * 252),
                                       "t_differenza": float(dif.mean() / dif.std() * np.sqrt(min(max(3, round(len(dif) * E.rapporto_robusto(dif, 20))), len(dif))))}
    if registrare:
        for nome_v in altre:
            m, q = acc[nome_v]["2016_2024"], acc[nome_v]["2008_2015"]
            registra({**base_riga(nome_v, {"confronto": "IEF 100% da T-3 a T0", "regolamento": 0 if "suo" in nome_v else 1}), "giorni": m["giorni"], "operazioni": m["ordini"],
                      "annuo_conto": f4(m["annuo_conto"]), "annuo_spy": f4(m["annuo_spy"]), "discesa_conto": f4(m["discesa_conto"]), "discesa_spy": f4(m["discesa_spy"]),
                      "parte_aggiunta_annua_2016_2024": f4(m["parte_aggiunta_annua"]), "parte_aggiunta_annua_2008_2015": f4(q["parte_aggiunta_annua"]),
                      "esito": "confronto con la 153 (non decide)"})
    out = pd.DataFrame({v: d["x"] for v, d in serie.items()})
    out["SPY"] = serie["V1"]["spy"]; out["153_V1_motore_158"] = b3["x"]
    out = taglia(out, ("2008-01-01", "2024-12-31"))
    vault.controlla_serie(out)
    for nome, p in PERIODI.items():
        taglia(out, p).to_csv(RIS / f"rendimenti_{nome}.csv", index_label="data", float_format="%.7f")
    taglia(netti["V1"], ("2008-01-01", "2024-12-31")).to_csv(RIS / "netto_ief_V1_finestre.csv", index_label="T0", float_format="%.6f")
    scrivi("misure.json", ris); scrivi("accanto.json", acc)
    print("153 scarto", acc["153_riprodotta_scarto_massimo"], "| contro 153:", {k: acc[k] for k in ("V1_contro_153_2016_2024",)})


# ------------------------------------------------------------------ 2. calendari
def una(D: Dati, fin, sposta_controllo) -> dict:
    d = simula(D, fin, P5)
    a, b = taglia(d, PERIODI["2016_2024"]), taglia(d, PERIODI["2008_2015"])
    nt = netto_ief(D, fin, P5)
    ctr = [(x + SPOSTA_CONTROLLO, y + SPOSTA_CONTROLLO) for x, y in fin if y + SPOSTA_CONTROLLO <= D.n - 1]
    dc = taglia(simula(D, ctr, P5), PERIODI["2016_2024"])
    ma, mb = misura(a, D.c, completa=False), misura(b, D.c, completa=False)
    return {"agg": ma["parte_aggiunta_annua"], "agg_prima": mb["parte_aggiunta_annua"], "annuo": ma["annuo_conto"], "dd": ma["discesa_conto"],
            "criterio": ma["criterio"], "netto": media_annua(nt, "netto", PERIODI["2016_2024"]), "netto_alt": media_annua(nt, "netto_alt", PERIODI["2016_2024"]),
            "netto_prima": media_annua(nt, "netto", PERIODI["2008_2015"]), "controllo": float((dc["x"] - dc["spy"]).mean() * 252)}


def caso(da: int, a: int):
    D = Dati()
    righe = []
    for k in range(da, a):
        rng = np.random.default_rng([SEME, k])
        try:
            righe.append({"estrazione": k, **una(D, D.a_caso(rng), SPOSTA_CONTROLLO)})
        except Exception as e:
            righe.append({"estrazione": k, "errore": repr(e)})
    TEMP.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(righe).to_csv(TEMP / f"caso_{da}_{a}.csv", index=False)
    print(da, a, "fatti", sum("errore" not in r for r in righe), "errori", sum("errore" in r for r in righe))


def lettura(registrare=True):
    D = Dati()
    tab = pd.concat([pd.read_csv(f) for f in sorted(TEMP.glob("caso_*.csv"))]).drop_duplicates("estrazione").sort_values("estrazione")
    assert len(tab) == N_CASO and ("errore" not in tab or tab["errore"].isna().all()), f"calendari: {len(tab)}"
    spost = pd.DataFrame([{"spostamento": s, **una(D, D.finestre(s), SPOSTA_CONTROLLO)} for s in range(-10, 11) if s != 0])
    v1 = una(D, D.finestre(0), SPOSTA_CONTROLLO)
    soglia = float(np.percentile(tab["agg"], 95))

    def cond(t):
        return pd.DataFrame({"criterio": t["criterio"].astype(bool), "prima": t["agg_prima"] > 0, "netto_ief": t["netto"] > 0,
                             "sopra_95": t["agg"] > soglia, "controllo": t["controllo"] <= 0})

    rias = {}
    for nome, t in (("a_caso", tab), ("spostati", spost)):
        c = cond(t)
        rias[nome] = {"calendari": len(t), "lettura_intera": int(c.all(axis=1).sum()), "lettura_senza_95": int(c.drop(columns="sopra_95").all(axis=1).sum()),
                      **{k: int(c[k].sum()) for k in c.columns},
                      "quota_sotto_V1": {k: float((t[k] < v1[k]).mean()) for k in ("agg", "agg_prima", "annuo", "netto", "netto_alt", "netto_prima", "controllo")},
                      "media": {k: float(t[k].mean()) for k in ("agg", "agg_prima", "netto", "controllo")},
                      "percentile_95": {k: float(np.percentile(t[k], 95)) for k in ("agg", "annuo", "netto", "agg_prima")}}
    fin = json.loads((RIS / "misure.json").read_text())
    m, q, m6 = fin["V1"]["2016_2024"], fin["V1"]["2008_2015"], fin["V6"]["2016_2024"]
    lett = {"1_V1_passa_criterio": m["criterio"], "2_parte_aggiunta_positiva_2008_2015": bool(q["parte_aggiunta_annua"] > 0),
            "3_netto_di_IEF_positivo": bool(m["netto_ief_annuo"] > 0), "4_sopra_95_percentile_a_caso": bool(v1["agg"] > soglia),
            "5_V6_non_guadagna": bool(m6["parte_aggiunta_annua"] <= 0)}
    lett["interessante"] = all(lett.values())
    assert abs(v1["agg"] - m["parte_aggiunta_annua"]) < 1e-12 and abs(v1["netto"] - m["netto_ief_annuo"]) < 1e-12
    scrivi("calendari.json", {"V1": v1, "soglia_95": soglia, "riassunto": rias, "lettura": lett})
    spost.to_csv(RIS / "calendari_spostati.csv", index=False, float_format="%.6f")
    tab.to_csv(RIS / "calendari_a_caso.csv", index=False, float_format="%.6f")
    if registrare:
        for nome, seme in (("a_caso", SEME), ("spostati", "nessuno")):
            r = rias[nome]
            registra({**base_riga(f"calendari_{nome}", {"calendari": r["calendari"], "pesi": "come V1"}, seme), "giorni": m["giorni"],
                      "parte_aggiunta_annua_2016_2024": f4(r["media"]["agg"]), "parte_aggiunta_annua_2008_2015": f4(r["media"]["agg_prima"]),
                      "netto_ief_annuo_2016_2024": f4(r["media"]["netto"]), "esito": "controllo sul caso",
                      "note": f"lettura intera {r['lettura_intera']}/{r['calendari']}; senza la condizione 95: {r['lettura_senza_95']}; V1 sopra il {r['quota_sotto_V1']['agg']:.1%}"})
    print("V1", {k: round(float(v), 5) for k, v in v1.items()}, "soglia95", round(soglia, 5))
    for k, r in rias.items():
        print(k, {x: r[x] for x in ("calendari", "lettura_intera", "lettura_senza_95", "criterio", "prima", "netto_ief", "sopra_95", "controllo")})
        print(" quota sotto V1", {x: round(y, 3) for x, y in r["quota_sotto_V1"].items()}, "media", {x: round(y * 100, 2) for x, y in r["media"].items()})
    print(lett)


if __name__ == "__main__":
    RIS.mkdir(exist_ok=True)
    registrare = "--prova" not in sys.argv
    arg = [a for a in sys.argv[1:] if a != "--prova"]
    if arg[0] == "varianti":
        varianti(registrare)
    elif arg[0] == "caso":
        caso(int(arg[1]), int(arg[2]))
    else:
        lettura(registrare)
