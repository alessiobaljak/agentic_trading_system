"""Prova 137: l'oro tenuto solo di notte. Regole: REGOLE.md (non modificate); letture scelte: AMBIGUITA.md. Nessun dato dopo il 31/12/2024.
Lancio dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_137.prova   (scrive solo in questa cartella)"""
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
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_133.prova import serie_promosse

warnings.filterwarnings("ignore")
QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
COMUNE = QUI.parent / "dati"
SEME, GIORNI = 137, 252
SEC, DEBITO, PRESTITO, BASE = 20.6e-6, 0.0675, 0.03, 360.0
COSTO = 0.0002
SCALA = "giorni di borsa; una notte (chiusura t-1, apertura t) e un giorno; conto su 252 giorni"
# spy: peso dello SPY tenuto; notte/giorno: peso di GLD; filtro: solo con SPY sotto la media a 200; mensile: ribilancio al mese
VARIANTI = {
    "V1": dict(spy=0.0, notte=1.0, giorno=0.0),
    "V2": dict(spy=0.0, notte=2.0, giorno=0.0),
    "V3": dict(spy=0.0, notte=1.0, giorno=-1.0),
    "V4": dict(spy=1.0, notte=1.0, giorno=0.0),
    "V5": dict(spy=1.0, notte=1.0, giorno=0.0, filtro=True),
    "V6": dict(spy=1.0, notte=0.5, giorno=0.5, mensile=True),
    "controllo_giorno": dict(spy=0.0, notte=0.0, giorno=1.0),
}
DESCR = {"V1": "GLD di notte 100%", "V2": "GLD di notte 200%", "V3": "GLD lungo di notte, corto di giorno 100%",
         "V4": "SPY 100% + GLD di notte 100% (FISSATA per il periodo chiuso)", "V5": "SPY 100% + GLD di notte solo con SPY sotto la media a 200",
         "V6": "SPY 100% + GLD 50% sempre, ribilancio al mese", "controllo_giorno": "sola gamba di giorno: GLD apertura-chiusura 100%, contanti di notte"}


def leggi(f):
    d = vault.taglia(pd.read_csv(f, index_col=0, parse_dates=True))
    vault.controlla_serie(d, prova=137)
    return d


class Dati:
    def __init__(self, inizio="2016-01-01", fine="2024-12-31", oro="GLD", tassi=None):
        g = leggi(COMUNE / "yahoo_GLD.csv" if oro == "GLD" else QUI / "dati/yahoo_IAU.csv")
        s = leggi(COMUNE / "yahoo_SPY.csv")
        cal = s.index
        g = g.reindex(cal)

        def parti(d):
            C = d["AdjClose"].astype(float)
            O = d["Open"].astype(float) * C / d["Close"].astype(float)
            return O / C.shift(1) - 1, C / O - 1, C / C.shift(1) - 1

        sn, sg, stot = parti(s)
        gn, gg, gtot = parti(g)
        c_spy = s["AdjClose"].astype(float)
        sotto = (c_spy < c_spy.rolling(200).mean()).shift(2).fillna(False)  # segnale per la notte che entra nel giorno t
        idx = cal[(cal >= inizio) & (cal <= fine)]
        self.idx = idx
        for nome, v in (("sn", sn), ("sg", sg), ("spy", stot), ("gn", gn), ("gg", gg), ("oro", gtot), ("sotto", sotto)):
            setattr(self, nome, v.reindex(idx).to_numpy(bool if nome == "sotto" else float))
        for nome in ("sn", "sg", "spy", "gn", "gg", "oro"):
            assert not np.isnan(getattr(self, nome)).any(), (nome, oro, inizio)
        prima = cal[cal.get_indexer(idx) - 1]
        self.gc = (idx - prima).days.to_numpy(float)
        self.mese_nuovo = np.r_[True, idx[1:].month != idx[:-1].month]   # l'ordine alla chiusura del giorno prima (ultimo del mese)
        self.c = (contanti_giornalieri(idx) if tassi is None else tassi(idx)).to_numpy(float)


def simula(D, p, costo_in=COSTO, costo_out=COSTO, interesse_pieno=False, sec=SEC):
    """Conto giorno per giorno. costo_in vale per gli ordini alla chiusura, costo_out per quelli all'apertura (per lato)."""
    n = len(D.idx)
    eq, spy, gld, cassa = 1.0, 0.0, 0.0, 1.0
    x = np.zeros(n)
    costi = np.zeros(n); debito = np.zeros(n); prestito = np.zeros(n); interessi = np.zeros(n); dentro = np.zeros(n, bool)
    margine = 0; righe = []

    def scambia(att, obiettivo, c):
        return abs(obiettivo - att) * c + max(att - obiettivo, 0.0) * sec

    for t in range(n):
        e0 = spy + gld + cassa
        acceso = p["notte"] != 0 and (not p.get("filtro") or D.sotto[t])
        # ---- ordini alla chiusura di t-1
        if p.get("mensile"):
            T_s, T_g = (p["spy"] * e0, p["notte"] * e0) if D.mese_nuovo[t] else (spy, gld)
        else:
            T_s, T_g = p["spy"] * e0, (p["notte"] * e0 if acceso else 0.0)
        k1 = scambia(spy, T_s, costo_in) + scambia(gld, T_g, costo_in)
        cassa = e0 - T_s - T_g - k1
        spy, gld = T_s, T_g
        dentro[t] = gld != 0
        # interessi sul saldo di fine giornata: debito sui giorni di calendario, interesse sul contante positivo
        deb = -min(cassa, 0.0) * DEBITO * D.gc[t] / BASE
        inc = max(cassa, 0.0) * D.c[t]
        if interesse_pieno and gld > 0:
            inc = e0 * D.c[t]
        # margine alla chiusura
        eq_ora = spy + gld + cassa
        if eq_ora <= 0 or eq_ora < 0.25 * (abs(spy) + abs(gld)):
            margine += 1
        cassa += inc - deb
        # ---- notte
        spy *= 1 + D.sn[t]; gld *= 1 + D.gn[t]
        # ---- ordini all'apertura di t
        k2 = 0.0; pr = 0.0
        if not p.get("mensile"):
            ea = spy + gld + cassa
            T_g = p["giorno"] * ea
            k2 = scambia(gld, T_g, costo_out)
            cassa += gld - T_g - k2
            gld = T_g
            if gld < 0:
                pr = -gld * PRESTITO / BASE
                cassa -= pr
        # ---- giorno
        spy *= 1 + D.sg[t]; gld *= 1 + D.gg[t]
        fine = spy + gld + cassa
        if fine <= 0 or fine < 0.25 * max(spy, 0) + 0.25 * max(gld, 0) + 0.30 * abs(min(gld, 0)):
            margine += 1
        assert fine > 0
        x[t] = fine / e0 - 1
        costi[t], debito[t], prestito[t], interessi[t] = (k1 + k2) / e0, deb / e0, pr / e0, inc / e0
    anni = n / GIORNI
    info = {"costi_anno": float(costi.sum() / anni), "debito_anno": float(debito.sum() / anni), "prestito_anno": float(prestito.sum() / anni),
            "interessi_anno": float(interessi.sum() / anni), "notti_con_oro": int(dentro.sum()), "chiamate_margine": margine}
    return pd.Series(x, index=D.idx), info


def annuo(x):
    return float(np.prod(1 + np.asarray(x)) ** (GIORNI / len(x)) - 1)


def discesa(x):
    eq = np.r_[1.0, np.cumprod(1 + np.asarray(x))]
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def misure(x, D):
    spy = pd.Series(D.spy, index=D.idx); c = pd.Series(D.c, index=D.idx)
    e = E.esame(x, spy, contanti=c)
    a, dd, sa, sd = annuo(x), discesa(x), annuo(spy), discesa(spy)
    giu = spy < -0.02
    return {"giorni": len(x), "annuo": a, "discesa": dd, "annuo_spy": sa, "discesa_spy": sd, "criterio": bool(a > sa and dd >= sd),
            "sharpe": e["misure"]["sharpe"], "t": e["in_vigore"]["t_robusto"], "t65": e["controllo_65_ritardi"]["t_robusto"],
            "prob": e["in_vigore"]["probabilita"], "p_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "sharpe_spy": e["confronto_spy"]["misure"]["sharpe"], "esame": e["esame"]["passa_esame_e_confronto"],
            "motivi": "; ".join(e["esame"]["motivi"]), "anni_neg": ",".join(map(str, e["esame"]["anni_non_positivi"])),
            "per_anno_conto": {int(k): round(float((1 + v).prod() - 1), 5) for k, v in x.groupby(x.index.year)},
            "per_anno_oltre_composto": {int(k): round(float(v), 5) for k, v in e["per_anno_composto"].items()},
            "beta": float(np.cov(x, spy)[0, 1] / spy.var(ddof=1)),
            "giorni_spy_sotto_2": int(giu.sum()), "media_giorni_spy_sotto_2": float(x[giu].mean()), "spy_in_quei_giorni": float(spy[giu].mean())}


def pareggio(D, p, bersaglio):
    """Costo per lato (uguale in entrata e uscita) con cui l'annuo composto arriva al bersaglio; None se sotto anche a costo 0."""
    f = lambda k: annuo(simula(D, p, k, k)[0]) - bersaglio
    if f(0.0) <= 0:
        return None
    lo, hi = 0.0, 0.05
    if f(hi) > 0:
        return float("inf")
    for _ in range(45):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) > 0 else (lo, m)
    return lo


COL = ["ora_utc", "prova", "variante", "tipo", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "costi_anno",
       "debito_anno", "prestito_anno", "annuo_conto", "discesa", "annuo_spy", "discesa_spy", "sharpe_oltre_contanti", "t_robusto",
       "anni_non_positivi", "prob_batte_spy", "criterio_proprietario", "esame", "esito", "note"]


def commit():
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice non committato)"


def registra(r):
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COL)
        if nuovo:
            w.writeheader()
        w.writerow({k: r.get(k, "") for k in COL})


def principale():
    RIS.mkdir(exist_ok=True)
    cm = commit()
    D = Dati()
    dff = pd.read_csv(COMUNE / "p68_fred_DFF.csv"); dff.columns = ["data", "tasso"]
    dff = pd.Series(pd.to_numeric(dff.tasso, errors="coerce").values, index=pd.to_datetime(dff.data))
    p6 = pd.read_csv(COMUNE / "p6c_fred_DTB3.csv"); p6.columns = ["data", "tasso"]
    p6 = pd.Series(pd.to_numeric(p6.tasso, errors="coerce").values, index=pd.to_datetime(p6.data))
    p6 = p6[p6.index <= "2024-12-31"].dropna()

    def tassi_vecchi(idx):   # DTB3 dal 2006; prima (solo 2005) il tasso dei fondi federali (FRED DFF)
        t = pd.concat([dff[dff.index < p6.index[0]], p6]).dropna()
        t = t.reindex(t.index.union(idx)).ffill().shift(1)
        return t.reindex(idx) / 100 / GIORNI

    righe, serie, errori = [], {}, []

    def prova(nome, tipo, p, dati, note="", **kw):
        par = {"variante": nome, **p, "costo_entrata": kw.get("costo_in", COSTO), "costo_uscita": kw.get("costo_out", COSTO),
               "altro": {k: v for k, v in kw.items() if not k.startswith("costo")}, "dal": str(dati.idx[0].date()), "al": str(dati.idx[-1].date())}
        riga = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 137, "variante": nome, "tipo": tipo,
                "parametri": json.dumps(par), "impronta_parametri": hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10],
                "scala_di_tempo": SCALA, "commit": cm, "seme": SEME}
        try:
            assert not np.isnan(dati.c).any(), "tasso dei contanti mancante"
            x, info = simula(dati, p, **kw)
            vault.controlla_serie(x, prova=137)
            m = misure(x, dati)
            chiave = nome if tipo in ("variante", "controllo") else f"{nome}|{tipo}"
            serie[chiave] = x
            righe.append({"chiave": chiave, "variante": nome, "tipo": tipo, "note": note, **m, **info})
            riga.update({"giorni": m["giorni"], "costi_anno": round(info["costi_anno"], 5), "debito_anno": round(info["debito_anno"], 5),
                         "prestito_anno": round(info["prestito_anno"], 5), "annuo_conto": round(m["annuo"], 5), "discesa": round(m["discesa"], 5),
                         "annuo_spy": round(m["annuo_spy"], 5), "discesa_spy": round(m["discesa_spy"], 5), "sharpe_oltre_contanti": round(m["sharpe"], 3),
                         "t_robusto": round(m["t"], 2), "anni_non_positivi": m["anni_neg"], "prob_batte_spy": round(m["p_spy"], 3),
                         "criterio_proprietario": m["criterio"], "esame": m["esame"], "esito": "ok", "note": note or DESCR.get(nome, nome)})
        except Exception as e:                  # ogni variante si registra, anche se fallita
            errori.append((nome, tipo, repr(e))); riga.update({"esito": "errore", "note": repr(e)[:200]})
        registra(riga)

    for v, p in VARIANTI.items():
        prova(v, "controllo" if v == "controllo_giorno" else "variante", p, D)
    for v, p in VARIANTI.items():
        for k, nome in ((0.0, "costo_0"), (0.00005, "costo_0005")):
            prova(v, nome, p, D, f"accanto: {nome}", costo_in=k, costo_out=k)
    for v in ("V1", "V4"):
        prova(v, "misura_122", VARIANTI[v], D, "informazione: 0,05% alla chiusura, 0,20% all'apertura (anche sullo SPY ribilanciato)", costo_in=0.0005, costo_out=0.0020)
    prova("V1", "interesse_pieno", VARIANTI["V1"], D, "informazione: interesse pieno ogni giorno", interesse_pieno=True)
    Di = Dati(oro="IAU")
    for v in ("V1", "V4"):
        prova(v, "IAU", VARIANTI[v], Di, "informazione: IAU al posto di GLD")
    Dv = Dati("2005-01-01", "2015-12-31", tassi=tassi_vecchi)
    for v, p in VARIANTI.items():
        prova(v, "2005_2015", p, Dv, "solo informazione, 2005-2015")

    # costo di pareggio
    spy_a = annuo(D.spy); cont_a = annuo(D.c)
    par = {v: {"zero": pareggio(D, p, 0.0), "contanti": pareggio(D, p, cont_a), "spy": pareggio(D, p, spy_a)} for v, p in VARIANTI.items()}
    # GLD lordo notte / giorno per anno (informazione)
    lordo = {}
    for nome, v in (("notte", D.gn), ("giorno", D.gg), ("tutto", D.oro), ("notte_IAU", Di.gn), ("giorno_IAU", Di.gg)):
        s = pd.Series(v, index=D.idx)
        lordo[nome] = {"annuo": annuo(s), "media_bp": float(s.mean() * 1e4), "discesa": discesa(s),
                       "per_anno": {int(k): round(float((1 + g).prod() - 1), 4) for k, g in s.groupby(s.index.year)}}
    spy = pd.Series(D.spy, index=D.idx)
    corr = []
    for k, s in serie_promosse().items():
        for v in VARIANTI:
            j = pd.concat([serie[v], s], axis=1, join="inner").dropna()
            corr.append({"variante": v, "prova": k, "giorni": len(j), "correlazione": float(j.iloc[:, 0].corr(j.iloc[:, 1])),
                         "oltre_spy": float((j.iloc[:, 0] - spy.reindex(j.index)).corr(j.iloc[:, 1] - spy.reindex(j.index)))})
    pd.DataFrame(corr).to_csv(RIS / "correlazioni_promosse.csv", index=False)
    pd.DataFrame(righe).to_csv(RIS / "riepilogo.csv", index=False)
    pd.DataFrame({k: serie[k] for k in VARIANTI}).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="Date")
    json.dump({"pareggio": par, "lordo": lordo, "errori": errori, "spy": {"annuo": spy_a, "discesa": discesa(spy)}, "contanti_annuo": cont_a},
              open(RIS / "controlli.json", "w"), indent=1)
    return righe, par, lordo, errori


if __name__ == "__main__":
    righe, par, lordo, errori = principale()
    for r in righe:
        if r["tipo"] in ("variante", "controllo"):
            print(f"{r['variante']} annuo {r['annuo']:+.3f} dd {r['discesa']:+.3f} sh {r['sharpe']:.2f} t {r['t']:.2f} pSPY {r['p_spy']:.2f} crit {r['criterio']} esame {r['esame']} neg[{r['anni_neg']}] marg {r['chiamate_margine']}")
    print("SPY", round(righe[0]["annuo_spy"], 3), round(righe[0]["discesa_spy"], 3), "lordo", {k: round(v["annuo"], 3) for k, v in lordo.items()}, "errori", errori)
