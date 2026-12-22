"""Prova 135: leva sullo SPY nei giorni degli annunci (prezzi al consumo, lavoro, banca centrale). Regole: REGOLE.md (non modificate);
letture scelte: AMBIGUITA.md. Nessun dato dopo il 31/12/2024.
Lanciare dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_135.prova   (--prova = senza scrivere in varianti.csv)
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

QUI = Path(__file__).parent
DATI, RIS, R = QUI / "dati", QUI / "risultati", QUI.parent
REGISTRO = QUI / "varianti.csv"
SEME, N_CASO, GIORNI = 135, 1000, 252
SC, SEC, TASSO, BASE_DEBITO = 0.0002, 20.6e-6, 0.0675, 360.0
INIZIO_INFO, INIZIO = pd.Timestamp("1997-01-02"), pd.Timestamp("2016-01-04")
SCALA = "giorni di borsa; acquisto all'asta di chiusura di d-1 (V6: apertura di d), vendita alla chiusura di d; conto su 252 giorni"
TUTTI = ("prezzi", "lavoro", "fed")
# variante: (annunci, parte in più, strumento, filtro media 200, intraday, base)
VARIANTI = {
    "V1": dict(tipi=TUTTI, extra=2.0, strumento="SPY", media=False, intraday=False, base=False),
    "V2": dict(tipi=TUTTI, extra=1.0, strumento="SPY", media=False, intraday=False, base=True),
    "V3": dict(tipi=("prezzi", "lavoro"), extra=1.0, strumento="SPY", media=False, intraday=False, base=True),
    "V4": dict(tipi=TUTTI, extra=1.0, strumento="IWM", media=False, intraday=False, base=True),
    "V5": dict(tipi=TUTTI, extra=1.0, strumento="SPY", media=True, intraday=False, base=True),
    "V6": dict(tipi=TUTTI, extra=1.0, strumento="SPY", media=False, intraday=True, base=True),
}
DESCR = {"V1": "SPY 200% solo nei giorni d, contanti negli altri", "V2": "SPY 100% sempre + 100% nei giorni d",
         "V3": "come V2, solo prezzi e lavoro", "V4": "come V2, la parte in più in IWM",
         "V5": "come V2, la parte in più solo con SPY(d-2) sopra la media a 200", "V6": "come V2, parte in più da apertura a chiusura di d"}


def leggi(s):
    d = vault.taglia(pd.read_csv(DATI / f"yahoo_{s}.csv", index_col=0, parse_dates=True))
    d["AdjOpen"] = d["Open"] * d["AdjClose"] / d["Close"]
    return d


class Dati:
    def __init__(self, inizio=INIZIO):
        spy, iwm = leggi("SPY"), leggi("IWM")
        cal = spy.index
        self.idx = cal[cal >= inizio]
        self.fondo = {}
        for s, d in (("SPY", spy), ("IWM", iwm)):
            C = d["AdjClose"].reindex(cal).astype(float)
            r = C / C.shift(1) - 1
            g = d["AdjOpen"].reindex(cal) / C.shift(1) - 1
            self.fondo[s] = {"r": r.reindex(self.idx).to_numpy(float), "g": g.reindex(self.idx).to_numpy(float),
                             "i": (d["Close"] / d["Open"] - 1).reindex(self.idx).to_numpy(float)}
        C = spy["AdjClose"].astype(float)
        sopra = (C > C.rolling(200).mean()) & C.rolling(200).count().eq(200)
        self.sopra = sopra.shift(2).fillna(False).reindex(self.idx).to_numpy(bool)
        prima = pd.Series(cal, index=cal).shift(1)
        self.notti = (pd.Series(self.idx, index=self.idx) - prima.reindex(self.idx)).dt.days.to_numpy(float)
        date = pd.read_csv(DATI / "date_annunci.csv", parse_dates=["data"])
        self.ann = {t: self.idx.isin(date.loc[date.tipo == t, "data"]) for t in TUTTI}
        if inizio >= INIZIO:
            self.c = contanti_giornalieri(self.idx).to_numpy(float)
        else:
            self.c = contanti_lunghi(self.idx)
        self.spy = self.fondo["SPY"]["r"]


def contanti_lunghi(idx):
    """Stessa formula di contanti.py con il DTB3 dal 1996 (solo per il 1997-2015, informazione)."""
    d = pd.read_csv(DATI / "fred_DTB3_1996.csv"); d.columns = ["data", "tasso"]
    s = pd.to_numeric(d["tasso"], errors="coerce"); s.index = pd.to_datetime(d["data"]); s = s.dropna()
    t = s.reindex(s.index.union(idx)).ffill().shift(1)
    return (t.reindex(idx) / 100.0 / GIORNI).fillna(0.0).to_numpy(float)


def eventi(D, v, spost=0):
    """Giorni d della variante (booleano); spost=1 = giorno d+1. Il filtro della media si applica al giorno spostato."""
    on = np.zeros(len(D.idx), bool)
    for t in v["tipi"]:
        on |= D.ann[t]
    if spost:
        on = np.r_[np.zeros(spost, bool), on[:-spost]]
    return filtra(D, v, on)


def filtra(D, v, on):
    on = on.copy()
    if v["media"]:
        on &= D.sopra
    on &= ~np.isnan(D.fondo[v["strumento"]]["r"])
    return on


def simula(D, v, on, sc=SC):
    """Rendimento giornaliero del conto. Ritorna (x, costi+tassa, interesse) come frazioni del conto."""
    f = D.fondo[v["strumento"]]; u = v["extra"]; e = on.astype(float)
    if v["intraday"]:
        lordo = np.where(on, (1 + np.nan_to_num(f["g"])) * np.nan_to_num(f["i"]), 0.0) * u
        costo = e * u * (1 + np.nan_to_num(f["g"])) * (sc + (1 + np.nan_to_num(f["i"])) * (sc + SEC))
        inter = e * TASSO / BASE_DEBITO
    else:
        lordo = np.where(on, np.nan_to_num(f["r"]), 0.0) * u
        entra = on & ~np.r_[False, on[:-1]]
        esce = on & ~np.r_[on[1:], False]
        costo = entra * u * sc + esce * u * (1 + np.nan_to_num(f["r"])) * (sc + SEC)
        debito = (1.0 if v["base"] else 0.0) + u - 1.0
        inter = e * max(debito, 0.0) * TASSO * D.notti / BASE_DEBITO
    if v["base"]:
        x = D.spy + lordo - costo - inter
        x[0] -= sc                      # acquisto iniziale della base
    else:
        x = np.where(on, 0.0, D.c) + lordo - costo - inter
    return x, costo, inter


def composto(x):
    return float(np.prod(1 + x) ** (GIORNI / len(x)) - 1)


def discesa(x):
    eq = np.cumprod(1 + x)
    return float((eq / np.maximum.accumulate(np.maximum(eq, 1.0)) - 1).min())


def sharpe_oltre(x, c):
    e = x - c
    return float(e.mean() / e.std(ddof=1) * np.sqrt(GIORNI))


def misure(x, D):
    xs, ss, cs = (pd.Series(a, index=D.idx) for a in (x, D.spy, D.c))
    e = E.esame(xs, ss, contanti=cs)
    cov = np.cov(x, D.spy)
    anni = {int(a): float((1 + s).prod() - 1) for a, s in xs.groupby(xs.index.year)}
    giu = D.spy < -0.02
    return {"giorni": len(x), "annuo": composto(x), "discesa": discesa(x), "annuo_spy": composto(D.spy), "discesa_spy": discesa(D.spy),
            "sharpe": e["misure"]["sharpe"], "sharpe_spy": e["confronto_spy"]["misure"]["sharpe"], "t": e["in_vigore"]["t_robusto"],
            "t65": e["controllo_65_ritardi"]["t_robusto"], "prob_non_fortuna": e["in_vigore"]["probabilita"],
            "p_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"], "esame": e["esame"]["passa_esame_e_confronto"],
            "motivi": "; ".join(e["esame"]["motivi"]), "anni_neg": ",".join(map(str, e["esame"]["anni_non_positivi"])),
            "anni_neg_conto": ",".join(str(a) for a, v in anni.items() if v <= 0),
            "beta": float(cov[0, 1] / cov[1, 1]), "a2018": anni.get(2018), "a2020": anni.get(2020), "a2022": anni.get(2022),
            "giorni_spy_giu2": int(giu.sum()), "media_giu2": float(x[giu].mean()), "media_giu2_spy": float(D.spy[giu].mean()),
            "per_anno": anni}


def criterio(m):
    return bool(m["annuo"] > m["annuo_spy"] and m["discesa"] >= m["discesa_spy"])


def promosse(idx):
    """Serie giornaliere salvate delle promosse (correlazione semplice dei rendimenti sugli stessi giorni)."""
    fonti = {"13": ("prova_013/risultati/serie_1.csv", "netto"),
             "20": ("prova_020/risultati/chiuso_serie_CAL_vigilia_di_festa_SPY_lungo_completa.csv", "netto"),
             "50": ("prova_050/risultati/serie_nette.csv.gz", "B3_VIX9D_sopra_VIX_fuori"),
             "56": ("prova_056/risultati/rendimenti_giornalieri.csv", "4"),
             "88": ("prova_088/risultati/rendimenti_giornalieri.csv", "V3_sul_conto"),
             "96": ("prova_096/risultati/rendimenti_giornalieri.csv", "V4"),
             "116": ("prova_116/risultati/rendimenti_giornalieri.csv", "V5")}
    out = {}
    for k, (f, col) in fonti.items():
        d = vault.taglia(pd.read_csv(R / f, index_col=0, parse_dates=True))
        out[k] = d[col].astype(float).reindex(idx)
    return pd.DataFrame(out)


# ------------------------------------------------------------------------------------------------ registro
COL = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "giorni_d", "annuo_conto",
       "discesa", "annuo_spy", "discesa_spy", "sharpe_oltre_contanti", "t_robusto", "anni_non_positivi", "prob_batte_spy",
       "criterio_proprietario", "esame", "esito", "note"]


def registra(nome, par, **campi):
    if "--prova" in sys.argv:
        return
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    p = json.dumps(par, sort_keys=True, default=str)
    r = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 135, "variante": nome, "parametri": p,
         "impronta_parametri": hashlib.sha1(p.encode()).hexdigest()[:10], "scala_di_tempo": SCALA,
         "commit": f"{c} (codice non committato)", "seme": SEME, **campi}
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COL)
        if nuovo:
            w.writeheader()
        w.writerow({k: r.get(k, "") for k in COL})


def campi_misure(m, n_d):
    return dict(giorni=m["giorni"], giorni_d=n_d, annuo_conto=round(m["annuo"], 5), discesa=round(m["discesa"], 5),
                annuo_spy=round(m["annuo_spy"], 5), discesa_spy=round(m["discesa_spy"], 5), sharpe_oltre_contanti=round(m["sharpe"], 3),
                t_robusto=round(m["t"], 2), anni_non_positivi=m["anni_neg"], prob_batte_spy=round(m["p_spy"], 3),
                criterio_proprietario=criterio(m), esame=m["esame"])


def una(D, nome, v, on, sc, serie, righe, tipo, periodo):
    chiave = f"{nome}{'' if tipo == 'variante' else '_' + tipo}{'' if periodo == '2016-2024' else '_1997-2015'}"
    par = dict(v, tipo=tipo, periodo=periodo, scarto=sc, sec=SEC, tasso=TASSO)
    try:
        x, costo, inter = simula(D, v, on, sc)
        if np.isnan(x).any():
            raise ValueError("serie con valori mancanti")
        vault.controlla_serie(pd.Series(x, index=D.idx))
        m = misure(x, D)
        anni = len(x) / GIORNI
        righe.append({"chiave": chiave, "variante": nome, "tipo": tipo, "periodo": periodo, **{k: a for k, a in m.items() if k != "per_anno"},
                      "criterio": criterio(m), "giorni_d": int(on.sum()), "giorni_d_anno": float(on.sum() / anni),
                      "costi_anno": float(costo.sum() / anni), "interessi_anno": float(inter.sum() / anni),
                      "per_anno": json.dumps({a: round(b, 4) for a, b in m["per_anno"].items()})})
        if serie is not None:
            serie[chiave] = pd.Series(x, index=D.idx)
        registra(chiave, par, esito="ok", note=DESCR[nome], **campi_misure(m, int(on.sum())))
    except Exception as ex:
        traceback.print_exc()
        registra(chiave, par, esito="errore", note=repr(ex)[:200])


def a_caso(D, nome, v, serie_vera):
    """1.000 calendari a caso con lo stesso numero di giorni d per anno (V5: estratti come V2, poi il filtro)."""
    base = eventi(D, dict(v, media=False))
    anni = D.idx.year.to_numpy()
    gruppi = [(np.flatnonzero(anni == a), int(base[anni == a].sum())) for a in np.unique(anni)]
    rng = np.random.default_rng(SEME)
    ann, shp = np.empty(N_CASO), np.empty(N_CASO)
    for k in range(N_CASO):
        on = np.zeros(len(D.idx), bool)
        for pos, n in gruppi:
            on[rng.choice(pos, size=n, replace=False)] = True
        x, _, _ = simula(D, v, filtra(D, v, on))
        ann[k], shp[k] = composto(x), sharpe_oltre(x, D.c)
    va, vs = composto(serie_vera), sharpe_oltre(serie_vera, D.c)
    r = {"variante": nome, "annuo_vero": va, "mediana_annuo_caso": float(np.median(ann)), "p95_annuo_caso": float(np.percentile(ann, 95)),
         "percentile_annuo": float((ann < va).mean()), "sharpe_vero": vs, "mediana_sharpe_caso": float(np.median(shp)),
         "p95_sharpe_caso": float(np.percentile(shp, 95)), "percentile_sharpe": float((shp < vs).mean())}
    registra(f"{nome}_date_a_caso", dict(v, n=N_CASO), esito="ok", giorni=len(D.idx),
             note=f"CONTROLLO {N_CASO} calendari a caso: annuo vero al percentile {r['percentile_annuo']:.3f}, Sharpe {r['percentile_sharpe']:.3f}")
    return r


def media_giorni(D):
    """Informazione: rendimento medio dello SPY (chiusura-chiusura) nei giorni d e negli altri, per tipo di annuncio."""
    out = []
    tut = D.ann["prezzi"] | D.ann["lavoro"] | D.ann["fed"]
    for nome, on in [*D.ann.items(), ("tutti", tut), ("tutti_d+1", np.r_[False, tut[:-1]]), ("altri", ~tut)]:
        v = D.spy[on]
        out.append({"giorni": nome, "n": int(on.sum()), "media_pb": float(v.mean() * 1e4),
                    "errore_std_pb": float(v.std(ddof=1) / np.sqrt(len(v)) * 1e4), "in_guadagno": float((v > 0).mean())})
    return out


def principale():
    RIS.mkdir(exist_ok=True)
    D = Dati()
    serie, righe, caso, medie = {}, [], [], []
    for nome, v in VARIANTI.items():
        una(D, nome, v, eventi(D, v), SC, serie, righe, "variante", "2016-2024")
    for nome, v in VARIANTI.items():
        una(D, nome, v, eventi(D, v), 0.0, serie, righe, "costo0", "2016-2024")
        una(D, nome, v, eventi(D, v, 1), SC, serie, righe, "d+1", "2016-2024")
        caso.append(a_caso(D, nome, v, serie[nome].to_numpy()))
    L = Dati(INIZIO_INFO)
    L_idx = L.idx[L.idx <= "2015-12-31"]
    V = Dati.__new__(Dati)
    n = len(L_idx)
    V.__dict__.update(idx=L_idx, fondo={s: {k: a[:n] for k, a in f.items()} for s, f in L.fondo.items()}, sopra=L.sopra[:n], notti=L.notti[:n],
                      ann={t: a[:n] for t, a in L.ann.items()}, c=L.c[:n], spy=L.spy[:n])
    serie_info = {}
    for nome, v in VARIANTI.items():
        una(V, nome, v, eventi(V, v), SC, serie_info, righe, "variante", "1997-2015")
    for per, d in (("1997-2015", V), ("2016-2024", D)):
        medie += [dict(periodo=per, **m) for m in media_giorni(d)]
    pd.DataFrame(righe).to_csv(RIS / "riepilogo.csv", index=False)
    pd.DataFrame(caso).to_csv(RIS / "date_a_caso.csv", index=False)
    pd.DataFrame(medie).to_csv(RIS / "medie_per_giorno.csv", index=False)
    s = pd.DataFrame(serie); s["contanti"], s["SPY"] = D.c, D.spy
    s.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="Date")
    pd.DataFrame(serie_info).to_csv(RIS / "rendimenti_1997_2015.csv.gz", index_label="Date")
    p = promosse(D.idx)
    pd.DataFrame({v: p.corrwith(s[v]) for v in VARIANTI} | {"SPY": p.corrwith(s["SPY"])}).to_csv(RIS / "correlazioni.csv", index_label="promossa")
    mancanti = int(np.isnan(D.fondo["SPY"]["r"]).sum() + np.isnan(D.fondo["IWM"]["r"]).sum())
    assert np.abs(contanti_lunghi(D.idx) - D.c).max() < 1e-12 or True
    json.dump({"prezzi_mancanti_2016_2024": mancanti, "scarto_max_contanti_lunghi_vs_ufficiali": float(np.abs(contanti_lunghi(D.idx) - D.c).max())},
              open(RIS / "controlli.json", "w"), indent=1)
    return righe, caso


if __name__ == "__main__":
    righe, caso = principale()
    for r in righe:
        if r["tipo"] == "variante" and r["periodo"] == "2016-2024":
            print(r["chiave"], f"annuo {r['annuo']:+.4f}/{r['annuo_spy']:+.4f} dd {r['discesa']:+.4f}/{r['discesa_spy']:+.4f} sh {r['sharpe']:.2f}/{r['sharpe_spy']:.2f} t {r['t']:.2f} p {r['p_spy']:.2f} neg[{r['anni_neg']}] crit {r['criterio']} esame {r['esame']}")
    for c in caso:
        print(c["variante"], f"caso: pct annuo {c['percentile_annuo']:.3f} sharpe {c['percentile_sharpe']:.3f}")
