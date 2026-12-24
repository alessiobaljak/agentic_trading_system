"""Prova 167: la notte fra 1.500 azioni (regole: REGOLE.md, letture: AMBIGUITA.md). Dati prima: scarica.py.
    python3 -m stock.ricerca.prova_167.prova a|b|c|notti"""
import datetime
import json
import math
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from stock.ricerca import dati_comuni as dc
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.vault import controlla_serie, taglia
from stock.ricerca.prova_001.esame import esame, misure, sharpe
from stock.ricerca.prova_006 import prova as p6
from stock.ricerca.prova_013 import prova as p13
from stock.ricerca.prova_013 import scarica as s13

QUI = Path(__file__).parent
RIS = QUI / "risultati"
D = dc.DATI / "p167"
SEME = 167
W = 252
SEC, PRESTITO = p6.SEC, p6.PRESTITO
SPY_COSTO = 0.0001
EXTRA = {"C_posizioni": 0.0, "+0,02%": 0.0002, "+0,05%": 0.0005}
# nome: (N al rialzo, N al ribasso o 0 = SPY, insieme)
VERSIONI = {"V1": (50, 50, "1500"), "V2": (100, 100, "1500"), "V3": (150, 150, "1500"), "V4": (100, 100, "501-1500"),
            "V5": (50, 0, "1500"), "V6": (50, 0, "500"), "13": (50, 50, "500")}
NOMI6 = ["V1", "V2", "V3", "V4", "V5", "V6"]
G = ("top100", "altre", "501-1500")


# ------------------------------------------------------------------ dati
def leggi_pezzi(adj, colonne):
    d = pd.concat((pd.read_csv(f, dtype={"simbolo": str, "Open": np.float64, "Close": np.float64}, keep_default_na=False,
                               na_values={"Open": [""], "Close": [""], "Volume": [""]}) for f in sorted(D.glob(f"{adj}_*.csv.gz"))), ignore_index=True)
    d["ora"] = pd.to_datetime(d["ora"])
    d = d.drop_duplicates(["ora", "simbolo"])
    controlla_serie(d.set_index("ora"), prova=167)
    return {c: d.pivot(index="ora", columns="simbolo", values=c) for c in colonne}


def spy_barre(adj="all"):
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31", adj)
    spy.index = spy.index.tz_localize(None).normalize()
    return taglia(spy)


def segnale(notte):
    return notte.rolling(W, min_periods=math.ceil(0.9 * W)).mean()


def dati():
    """Matrici sul calendario dello SPY, colonne in ordine alfabetico, per i 1.500 e per i 500 (identici alla 13)."""
    spy = spy_barre()
    cal = spy.index
    P = {c: m.reindex(cal).sort_index(axis=1) for c, m in leggi_pezzi("all", ["Open", "Close", "Volume"]).items()}
    u15, u5 = dc.universo_mensile(1500), dc.universo_mensile(500)
    notte, elig, scambi = p6.prepara(P, u15)
    col = notte.columns
    in5 = np.zeros(notte.shape, bool)
    mese = cal.to_period("M").to_timestamp()
    for m, g in u5.groupby("mese"):
        j = col.get_indexer(g["simbolo"].unique())
        in5[np.ix_(mese == m, j[j >= 0])] = True
    el, sc = elig.to_numpy(), scambi.to_numpy()
    el5 = el & in5
    gruppo = np.where(in5, 1, 2).astype(np.int8)
    for i in range(len(cal)):
        e = np.flatnonzero(el5[i])
        top = e[np.argsort(-np.nan_to_num(sc[i][e], nan=-1), kind="stable")[:100]]
        gruppo[i, top] = 0
    b = {"cal": cal, "col": col, "nt": notte.to_numpy(), "sg": segnale(notte).to_numpy(), "gruppo": gruppo,
         "el": {"1500": el, "501-1500": el & ~in5}, "sc": sc}
    # i 500: il file già salvato dalla 6/13
    P5, spy5, u = p6.carica()
    n5, e5, s5 = p6.prepara(P5, u)
    e5n, s5n = e5.to_numpy(), s5.to_numpy()
    g5 = np.ones(n5.shape, np.int8)
    for i in range(len(n5)):
        e = np.flatnonzero(e5n[i])
        g5[i, e[np.argsort(-np.nan_to_num(s5n[i][e], nan=-1), kind="stable")[:100]]] = 0
    a = {"cal": n5.index, "col": n5.columns, "nt": n5.to_numpy(), "sg": segnale(n5).to_numpy(), "gruppo": g5, "el": {"500": e5n}}
    assert a["cal"].equals(cal)
    spy_notte = (spy["Open"] / spy["Close"].shift(1) - 1)
    spy_cc = (spy["Close"] / spy["Close"].shift(1) - 1)
    return {"1500": b, "500": a, "cal": cal, "spy_notte": spy_notte.to_numpy(), "spy_cc": spy_cc.dropna()}


def insieme(T, nome):
    return T["500"] if nome == "500" else T["1500"]


def scegli(B, i, nome, n_l, n_c):
    """Posizioni decise alla chiusura del giorno i (None se gli idonei sono troppo pochi)."""
    ok = B["el"][nome][i] & ~np.isnan(B["sg"][i])
    if ok.sum() < 2 * max(n_l, n_c or n_l):
        return None
    idx = np.flatnonzero(ok)
    s = B["sg"][i][idx]
    lunghi = idx[np.argsort(-s, kind="stable")[:n_l]]
    corti = idx[np.argsort(s, kind="stable")[:n_c]] if n_c else idx[:0]
    return lunghi, corti


# ------------------------------------------------------------------ parte A
def leggi_min(g, tipo):
    d = pd.read_csv(D / f"min_{tipo}_{g.date()}.csv.gz", dtype={"simbolo": str}, keep_default_na=False, na_values={"PrezzoMedio": [""]})
    if tipo == "g" or d.empty:
        return d
    d["hm"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(dc.NEW_YORK).dt.strftime("%H:%M")
    d["PrezzoMedio"] = d["PrezzoMedio"].fillna(d["Close"])
    return d[d["Volume"] > 0]


def casi_gruppo(T):
    B = T["1500"]
    cal, col = B["cal"], B["col"]
    pos_g = {g: i for i, g in enumerate(cal)}
    righe, cache = [], {}

    def pos(i):
        if i not in cache:
            v4 = scegli(B, i, "501-1500", 100, 100)
            v2 = scegli(B, i, "1500", 100, 100)
            cache[i] = [(set(p[0]), set(p[1])) if p else (set(), set()) for p in (v4, v2)]
        return cache[i]

    for g in s13.giorni_campionati():
        k = pos_g.get(g)
        if k is None or not (D / f"min_g_{g.date()}.csv.gz").exists():
            continue
        dg = leggi_min(g, "g").set_index("simbolo")
        ap, ch = leggi_min(g, "ap"), leggi_min(g, "ch")
        for asta, i in (("ap", k - 1), ("ch", k)):
            if i < 0:
                continue
            mn = ap if asta == "ap" else ch
            ref = p13.riferimenti(mn, p13.AP_PRIMA if asta == "ap" else p13.CH_PRIMA, p13.AP_DOPO if asta == "ap" else p13.CH_DOPO) if len(mn) else None
            hm, cc = ("09:30", "Open") if asta == "ap" else ("16:00", "Close")
            chk = mn[mn["hm"] == hm].set_index("simbolo")[cc] if len(mn) else pd.Series(dtype=float)
            (l4, c4), (l2, c2) = pos(i)
            segno = 1 if asta == "ch" else -1
            for j in np.flatnonzero(B["el"]["501-1500"][i]):
                s = col[j]
                caso = {"giorno": g, "asta": asta, "simbolo": s, "lato_v4": segno if j in l4 else -segno if j in c4 else 0,
                        "lato_v2": segno if j in l2 else -segno if j in c2 else 0, "A": np.nan, "A_min": np.nan,
                        "prima": np.nan, "dopo": np.nan, "n_prima": 0, "n_dopo": 0}
                if s in dg.index:
                    r = dg.loc[s]
                    A = r["Open"] if asta == "ap" else r["Close"]
                    if A > 0 and r["Open"] > 0 and r["Close"] > 0:
                        caso["A"] = float(A)
                        if s in chk.index:
                            caso["A_min"] = float(chk.loc[s])
                        if ref is not None:
                            for nome in ("prima", "dopo"):
                                t = ref[nome]
                                if s in t.index:
                                    caso["n_" + nome] = int(t.loc[s, "n"]); caso[nome] = float(t.loc[s, "pv"] / t.loc[s, "v"])
                righe.append(caso)
    c = pd.DataFrame(righe)
    c["mese"] = c["giorno"].dt.to_period("M")
    return c


def parte_a():
    T = dati()
    c = casi_gruppo(T)
    c.to_csv(RIS / "casi_asta_501_1500.csv.gz", index=False)
    rep = {"casi": int(len(c)), "giorni": int(c["giorno"].nunique()), "controllo_A": {}}
    chk = c.dropna(subset=["A", "A_min"])
    for a in ("ap", "ch"):
        x = chk[chk["asta"] == a]
        q = float((np.abs(x["A"] / x["A_min"] - 1) <= 1e-4).mean())
        rep["controllo_A"][a] = {"casi": int(len(x)), "quota_entro_0.01pct": q}
        if q < 0.90:
            c.loc[c["asta"] == a, "A"] = c.loc[c["asta"] == a, "A_min"]
    righe = []
    for asta in ("ap", "ch"):
        x = c[c["asta"] == asta]
        due = x["A"].notna() & (x["n_prima"] >= 2) & (x["n_dopo"] >= 2)
        modo = "due"
        if due.mean() < 0.5:
            modo = "dopo" if asta == "ap" else "prima"
            tenuti = x["A"].notna() & (x["n_" + modo] >= 2)
        else:
            tenuti = due
        t = x[tenuti].copy()
        t["R"] = (t["prima"] + t["dopo"]) / 2 if modo == "due" else t[modo]
        t["scarto"] = np.log(t["A"] / t["R"])
        t = t[np.isfinite(t["scarto"])]
        t["assoluto"] = t["scarto"].abs() / 2
        anno = t["giorno"].dt.year
        for per, (a0, a1) in p13.PERIODI.items():
            tp = t[(anno >= a0) & (anno <= a1)]
            elenco = [("C_assoluto", tp, "assoluto")]
            for nome, lato in (("V4", "lato_v4"), ("V2", "lato_v2")):
                z = tp[tp[lato] != 0].copy()
                z["costo_pos"] = z[lato] * z["scarto"]
                elenco.append((f"C_posizioni_{nome}", z, "costo_pos"))
            for stat, d, val in elenco:
                lo, hi = p13.intervallo(d, val, np.random.default_rng(p13.SEME))
                righe.append({"gruppo": "501-1500", "asta": asta, "statistica": stat, "periodo": per, "valore": p13.statistica_titoli(d, val),
                              "ic_basso": lo, "ic_alto": hi, "n_titoli": int(d["simbolo"].nunique()), "n_casi": int(len(d)),
                              "media_semplice_casi": float(d[val].mean()), "quota_tenuta": float(tenuti.mean()), "modo": modo})
    out = pd.DataFrame(righe)
    out.to_csv(RIS / "costi_asta_501_1500.csv", index=False)
    # campione per le quote
    rng = np.random.default_rng(SEME)
    nuovi = c[(c["lato_v4"] != 0) | (c["lato_v2"] != 0)][["giorno", "simbolo"]].drop_duplicates()
    old = pd.read_csv(p13.RIS / "casi_asta.csv.gz", usecols=["giorno", "simbolo", "gruppo", "lato"], dtype={"simbolo": str},
                      keep_default_na=False, parse_dates=["giorno"])
    old = old[old["lato"] != 0].drop_duplicates(["giorno", "simbolo"])
    a = nuovi.iloc[rng.choice(len(nuovi), min(1500, len(nuovi)), replace=False)].assign(gruppo="501-1500")
    b = old.iloc[rng.choice(len(old), min(750, len(old)), replace=False)][["giorno", "simbolo", "gruppo"]]
    q = pd.concat([a, b])
    q["giorno"] = pd.to_datetime(q["giorno"]).dt.date
    q.to_csv(RIS / "campione_quote.csv", index=False)
    json.dump(rep, open(RIS / "parte_a_controlli.json", "w"), indent=1)
    print(json.dumps(rep))
    print(out[out["periodo"] == "tutti"].round(6).to_string())


def tassi():
    """{gruppo: (chiusura, apertura)}: top100 e altre dalla 13; 501-1500 il più alto fra V4 e V2 (negativo = 0)."""
    t = dict(p13.tassi_da_costi()["1 C_posizioni"])
    d = pd.read_csv(RIS / "costi_asta_501_1500.csv")
    d = d[(d["periodo"] == "tutti") & d["statistica"].str.startswith("C_posizioni")]
    t["501-1500"] = tuple(max(0.0, float(d[d["asta"] == a]["valore"].max())) for a in ("ch", "ap"))
    return t


# ------------------------------------------------------------------ parte B
def serie(T, nome_v, tt, el_override=None, azzera=None):
    """Per giorno i+1: lordo, netto (C_posizioni), tasse (solo tassa e prestito). Tutti «oltre gli interessi»."""
    n_l, n_c, nome = VERSIONI[nome_v]
    B = insieme(T, nome)
    if el_override is not None:
        B = dict(B, el=dict(B["el"], **{nome: el_override}))
    cal = B["cal"]
    nt = np.nan_to_num(B["nt"])
    if azzera is not None:
        nt = np.where(azzera, 0.0, nt)
    cg = np.array([sum(tt[g]) for g in G])
    out = np.full((len(cal), 3), np.nan)
    pesi = {}
    for i in range(len(cal) - 1):
        p = scegli(B, i, nome, n_l, n_c)
        if p is None:
            continue
        L, C = p
        wl = 0.5 / n_l
        gg = (cal[i + 1] - cal[i]).days
        lordo = wl * nt[i + 1][L].sum()
        costo = wl * cg[B["gruppo"][i][L]].sum()
        if n_c:
            lordo -= 0.5 / n_c * nt[i + 1][C].sum()
            costo += 0.5 / n_c * cg[B["gruppo"][i][C]].sum()
        else:
            lordo -= 0.5 * T["spy_notte"][i + 1]
            costo += 0.5 * 2 * SPY_COSTO
        fisso = SEC * 1.0 + PRESTITO * gg * 0.5
        out[i + 1] = lordo, lordo - costo - fisso, lordo - fisso
    return pd.DataFrame(out, index=cal, columns=["lordo", "netto", "tasse"]).dropna()


def composto(x, freq):
    return (1 + x).resample(freq).prod(min_count=1).dropna() - 1


def quote_guadagno(conto):
    return {"giorni": float((conto > 0).mean()), "settimane": float((composto(conto, "W-FRI") > 0).mean()),
            "mesi": float((composto(conto, "ME") > 0).mean())}


def riassunto(x, cc, spy_cc, sh_versioni):
    """x = netta oltre gli interessi; il conto rende interessi + x."""
    cc = cc.reindex(x.index)
    conto = x + cc
    e = esame(conto, spy_cc.reindex(x.index), contanti=cc, sharpe_versioni=sh_versioni, n_versioni=6)
    m = e["misure"]
    anni_conto = composto(conto, "YE")
    peggio = float(x.min())
    q, q0 = quote_guadagno(conto), quote_guadagno(x)
    spm = e["confronto_spy"]["misure"]
    r = {"giorni_n": len(x), "annuo_oltre_interessi": m["annuo_composto"], "annuo_somma": m["annuo_somma"], "sharpe": m["sharpe"],
         "t_robusto": e["in_vigore"]["t_robusto"], "prob_con_sconto": e["esame"]["sconto"]["probabilita"],
         "discesa": m["discesa_max"], "discesa_conto": misure(conto)["discesa_max"], "annuo_conto": misure(conto)["annuo_composto"],
         **q, **{k + "_senza_interessi": v for k, v in q0.items()},
         "peggior_giorno": float(conto.min()), "giorno_del_peggiore": str(conto.idxmin().date()),
         "giorni_per_recuperare": float(-peggio / x.mean()) if x.mean() > 0 else None,
         "anni_non_positivi_oltre_interessi": e["esame"]["anni_non_positivi"],
         "anni_oltre_interessi_composti_non_positivi": [int(a.year) for a, v in composto(x, "YE").items() if v <= 0],
         "anni_conto_non_positivi": [int(a.year) for a, v in anni_conto.items() if v <= 0],
         "per_anno_oltre_interessi": e["per_anno"], "per_anno_conto": {int(a.year): float(v) for a, v in anni_conto.items()},
         "scarto_in_piu_che_azzera": float(x.mean() / 2.0), "motivi_esame": e["esame"]["motivi"],
         "spy": {"sharpe": spm["sharpe"], "annuo_oltre_interessi": spm["annuo_composto"], "discesa": spm["discesa_max"],
                 "prob_di_batterlo": e["confronto_spy"]["probabilita_di_battere_lo_spy"]},
         "esame_passa": e["esame"]["passa_esame_e_confronto"]}
    r["vincente_sviluppo"] = bool(r["giorni"] >= 0.60 and r["mesi"] >= 0.75 and not r["anni_conto_non_positivi"] and r["prob_con_sconto"] >= 0.80)
    return r


def registra(variante, parametri, giorni, sh, annuo, esito, note=""):
    f = QUI / "varianti.csv"
    pd.DataFrame([{"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 167, "variante": variante,
                   "parametri": parametri, "seme": SEME, "giorni": giorni, "sharpe_oltre_contanti": sh, "annuo_oltre_contanti": annuo,
                   "esito": esito, "note": note}]).to_csv(f, mode="a", header=not f.exists(), index=False)


def parte_b():
    T = dati()
    tt = tassi()
    S = {v: serie(T, v, tt) for v in VERSIONI}
    # la 13 di riferimento contro la serie salvata
    rif = pd.read_csv(p13.RIS / "serie_1.csv", index_col=0, parse_dates=True)
    com = rif.index.intersection(S["13"].index)
    ripro = {"giorni_salvati": len(rif), "giorni_ricalcolati": len(S["13"]), "comuni": len(com),
             "differenza_max_netto": float((S["13"].loc[com, "netto"] - rif.loc[com, "netto"]).abs().max()),
             "differenza_max_lordo": float((S["13"].loc[com, "lordo"] - rif.loc[com, "lordo"]).abs().max())}
    idx = S["13"].index
    for s in S.values():
        idx = idx.intersection(s.index)
    S = {v: s.loc[idx] for v, s in S.items()}
    cc = contanti_giornalieri(T["cal"]).reindex(idx)
    spy_cc = T["spy_cc"]
    ris = {"riproduzione_13": ripro, "tassi": tt, "primo": str(idx[0].date()), "ultimo": str(idx[-1].date()), "versioni": {}}
    for lettura, e in EXTRA.items():
        xx = {v: s["netto"] - 2 * e for v, s in S.items()}
        for x in xx.values():
            controlla_serie(x, prova=167)
        shv = [sharpe(xx[v]) for v in NOMI6]
        for v in VERSIONI:
            try:
                r = riassunto(xx[v], cc, spy_cc, shv)
                r["scarto_totale_per_lato_che_azzera"] = float(S[v]["tasse"].mean() / 2.0)
                reg = p6.regressione(xx[v], spy_cc)
                r["beta_spy"], r["beta_spy_notte"] = reg["beta"], p6.regressione(xx[v], pd.Series(T["spy_notte"], index=T["cal"]))["beta"]
                if v in ("V5", "V6"):
                    senza = xx[v] + 0.5 * PRESTITO * pd.Series((idx - T["cal"][T["cal"].get_indexer(idx) - 1]).days, index=idx)
                    r["senza_prestito_su_spy"] = {"annuo": misure(senza)["annuo_composto"], "sharpe": sharpe(senza)}
                ris["versioni"].setdefault(v, {})[lettura] = r
                registra(v, json.dumps({"n": VERSIONI[v], "lettura": lettura, "tassi": tt}), r["giorni_n"], round(r["sharpe"], 3),
                         round(r["annuo_oltre_interessi"], 4), "VINCENTE SVILUPPO" if r["vincente_sviluppo"] else "NO",
                         ("riferimento; " if v == "13" else "") + "; ".join(r["motivi_esame"]))
            except Exception as ex:
                traceback.print_exc()
                registra(v, lettura, 0, "", "", "FALLITA: " + repr(ex))
    # controllo (non versione): 5 $ sul prezzo non aggiustato
    B = T["1500"]
    raw = leggi_pezzi("raw", ["Close"])["Close"].reindex(index=T["cal"], columns=B["col"]).to_numpy()
    el = B["el"]["1500"] & (np.nan_to_num(raw) >= 5)
    x = serie(T, "V2", tt, el_override=el)["netto"].reindex(idx)
    ris["controllo_5_dollari_grezzi_V2"] = {"annuo": misure(x)["annuo_composto"], "sharpe": sharpe(x),
                                            "quota_idonei_tolti": float(1 - el.sum() / B["el"]["1500"].sum())}
    registra("controllo V2 5$ grezzi", "non è una versione", len(x), round(sharpe(x), 3), round(misure(x)["annuo_composto"], 4), "CONTROLLO")
    tab = pd.DataFrame({v: S[v]["netto"] for v in VERSIONI})
    tab["contanti"] = cc
    tab["SPY"] = spy_cc.reindex(idx)
    tab.to_csv(RIS / "serie.csv", index_label="giorno")
    pd.DataFrame({v: S[v]["lordo"] for v in VERSIONI}).to_csv(RIS / "serie_lorde.csv", index_label="giorno")
    json.dump(ris, open(RIS / "risultati.json", "w"), indent=1, default=str)
    print(json.dumps(ripro), ris["primo"], ris["ultimo"], tt)
    for lettura in EXTRA:
        for v in VERSIONI:
            r = ris["versioni"][v][lettura]
            print(f"{lettura[:5]} {v:3} ann {r['annuo_oltre_interessi']*100:6.2f} Sh {r['sharpe']:5.2f} t {r['t_robusto']:5.2f} dd {r['discesa']*100:6.1f} "
                  f"g/s/m {r['giorni']*100:.1f}/{r['settimane']*100:.1f}/{r['mesi']*100:.1f} peg {r['peggior_giorno']*100:.2f} anni- {r['anni_non_positivi_oltre_interessi']} "
                  f"conto- {r['anni_conto_non_positivi']} pr {r['prob_con_sconto']:.2f}")


# ------------------------------------------------------------------ parte C: azioni intere
def serie_intera(T, v, tt, raw, spy_raw, capitale, extra):
    n_l, n_c, nome = VERSIONI[v]
    B = insieme(T, nome)
    cal, nt = B["cal"], np.nan_to_num(B["nt"])
    cg = np.array([sum(tt[g]) for g in G]) + 2 * extra
    out, investito, saltati = [], [], []
    giorni = []
    for i in range(len(cal) - 1):
        p = scegli(B, i, nome, n_l, n_c)
        if p is None:
            continue
        L, C = p
        gg = (cal[i + 1] - cal[i]).days
        tot, netto, persi = [0.0, 0.0], 0.0, 0
        for lato, (idx, n, segno) in enumerate(((L, n_l, 1), (C, n_c, -1))):
            if not n:
                continue
            prezzo = raw[i][idx]
            ok = np.isfinite(prezzo) & (prezzo > 0)
            q = np.where(ok, np.floor(capitale * 0.5 / n / np.where(ok, prezzo, 1.0) + 1e-9), 0.0)
            w = q * np.where(ok, prezzo, 0.0) / capitale
            persi += int((q == 0).sum())
            tot[lato] = w.sum()
            netto += segno * (w * nt[i + 1][idx]).sum() - (w * cg[B["gruppo"][i][idx]]).sum()
        if not n_c:
            q = math.floor(tot[0] * capitale / spy_raw[i])
            tot[1] = q * spy_raw[i] / capitale
            netto -= tot[1] * T["spy_notte"][i + 1] + tot[1] * 2 * (SPY_COSTO + extra)
        netto -= SEC * (tot[0] + tot[1]) + PRESTITO * gg * tot[1]
        out.append(netto); investito.append((tot[0], tot[1])); saltati.append(persi / (n_l + n_c)); giorni.append(cal[i + 1])
    return pd.Series(out, index=giorni), np.array(investito), np.array(saltati)


def parte_c():
    T = dati()
    tt = tassi()
    mat = leggi_pezzi("raw", ["Close"])["Close"]
    raws = {n: mat.reindex(index=T["cal"], columns=insieme(T, n)["col"]).to_numpy() for n in ("1500", "500")}
    spy_raw = spy_barre("raw")["Close"].reindex(T["cal"]).to_numpy()
    idx = pd.read_csv(RIS / "serie.csv", index_col=0, parse_dates=True).index
    cc = contanti_giornalieri(T["cal"]).reindex(idx)
    righe = []
    for v in ("V2", "V5", "13"):
        for cap in (10_000, 25_000, 50_000, 100_000):
            for lettura, e in EXTRA.items():
                x, inv, salt = serie_intera(T, v, tt, raws[VERSIONI[v][2]], spy_raw, cap, e)
                x, k = x.reindex(idx), x.index.get_indexer(idx)
                conto = x + cc
                m = misure(x)
                r = {"versione": v, "capitale": cap, "lettura": lettura, "annuo_oltre_interessi": m["annuo_composto"], "sharpe": m["sharpe"],
                     "discesa": m["discesa_max"], **quote_guadagno(conto), "peggior_giorno": float(conto.min()),
                     "anni_non_positivi": [int(a.year) for a, z in composto(x, "YE").items() if z <= 0],
                     "lungo_investito_medio": float(inv[k, 0].mean() / 0.5), "corto_investito_medio": float(inv[k, 1].mean() / 0.5),
                     "posti_saltati": float(salt[k].mean()), "dollari_annui_medi": float(m["annuo_somma"] * cap)}
                righe.append(r)
                registra(f"C {v} {cap}", "azioni intere, " + lettura, len(x), round(m["sharpe"], 3), round(m["annuo_composto"], 4), "PARTE C")
    out = pd.DataFrame(righe)
    out.to_csv(RIS / "capitale.csv", index=False)
    print(out[out["lettura"] == "C_posizioni"].drop(columns=["lettura"]).round(4).to_string(index=False))


# ------------------------------------------------------------------ notti oltre ±40%
def operazioni(simboli, giorno):
    par = {"symbols": simboli, "start": str((giorno - pd.Timedelta(days=5)).date()),
           "end": str(min(giorno + pd.Timedelta(days=5), pd.Timestamp("2024-12-31")).date()), "limit": 1000}
    for t in range(8):
        r = requests.get("https://data.alpaca.markets/v1/corporate-actions", params=par, timeout=60)
        if r.status_code != 429:
            break
        time.sleep(4 + 2 * t)
    r.raise_for_status()
    out = []
    for tipo, lista in (r.json().get("corporate_actions") or {}).items():
        for a in lista:
            quando = a.get("ex_date") or a.get("process_date") or a.get("effective_date")
            rap = f" {a.get('old_rate')}->{a.get('new_rate')}" if a.get("new_rate") is not None else ""
            out.append(f"{tipo} {quando}{rap}")
    return "; ".join(sorted(out))


def notti():
    T = dati()
    tt = tassi()
    idx = pd.read_csv(RIS / "serie.csv", index_col=0, parse_dates=True).index
    mat = leggi_pezzi("raw", ["Open", "Close"])
    trovate = {}
    for v, (n_l, n_c, nome) in VERSIONI.items():
        B = insieme(T, nome)
        cal, col = B["cal"], B["col"]
        for i in range(len(cal) - 1):
            if cal[i + 1] not in idx:
                continue
            p = scegli(B, i, nome, n_l, n_c)
            if p is None:
                continue
            for J, n, segno in ((p[0], n_l, 1), (p[1], n_c, -1)):
                for j in J[np.abs(np.nan_to_num(B["nt"][i + 1][J])) > 0.4] if n else []:
                    k = (cal[i + 1], col[j])
                    r = trovate.setdefault(k, {"giorno": cal[i + 1], "simbolo": col[j], "notte": float(B["nt"][i + 1][j]), "prima": cal[i]})
                    r[v] = segno * 0.5 / n * r["notte"]
    righe = []
    for (g, s), r in sorted(trovate.items()):
        cp = mat["Close"].at[r["prima"], s] if r["prima"] in mat["Close"].index and s in mat["Close"] else np.nan
        op = mat["Open"].at[g, s] if g in mat["Open"].index and s in mat["Open"] else np.nan
        r["chiusura_grezza_prima"], r["apertura_grezza"] = cp, op
        r["notte_grezza"] = op / cp - 1
        r["operazioni_alpaca"] = operazioni(s, g)
        rap = 1 + r["notte"]
        rr = rap if rap > 1 else 1 / rap
        r["vicino_a_rapporto_intero"] = bool(round(rr) >= 2 and abs(rr / round(rr) - 1) < 0.04)
        righe.append(r)
    d = pd.DataFrame(righe)
    d.to_csv(RIS / "notti_oltre_40.csv", index=False)
    # peso sul risultato
    masc = {}
    for nome in ("1500", "500"):
        B = insieme(T, nome)
        masc[nome] = np.abs(np.nan_to_num(B["nt"])) > 0.4
    pes = {}
    for v, (_, _, nome) in VERSIONI.items():
        x = serie(T, v, tt)["netto"].reindex(idx)
        z = serie(T, v, tt, azzera=masc["500" if nome == "500" else "1500"])["netto"].reindex(idx)
        pes[v] = {"casi": int(d[v].notna().sum()) if v in d else 0, "somma_contributi_annua": float((x - z).mean() * 252),
                  "annuo": misure(x)["annuo_composto"], "annuo_senza": misure(z)["annuo_composto"], "sharpe": sharpe(x), "sharpe_senza": sharpe(z)}
    # sopravvivenza, prestabili, fondi sfuggiti
    el = dc.elenco_titoli().set_index("simbolo")
    B = T["1500"]
    cal, col = B["cal"], B["col"]
    inatt = (el["stato"].reindex(col) == "inactive").to_numpy()
    facile = (el["facile_prestito"].reindex(col).astype(str) == "True").to_numpy()
    anni = cal.year.to_numpy()
    E = B["el"]["1500"]
    altro = {"quota_idonei_oggi_inattivi_per_anno": {int(a): float(inatt[np.nonzero(E[anni == a])[1]].mean()) for a in range(2016, 2025)}}
    for v in ("V2", "V4", "13"):
        n_l, n_c, nome = VERSIONI[v]
        Bv = insieme(T, nome)
        f = (el["facile_prestito"].reindex(Bv["col"]).astype(str) == "True").to_numpy()
        q = [f[p[1]].mean() for i in range(len(cal) - 1) if (p := scegli(Bv, i, nome, n_l, n_c)) is not None]
        altro[f"corti_non_facili_da_prendere_oggi_{v}"] = float(1 - np.mean(q))
    nomi = el["nome"].reindex(col[E.any(axis=0)]).astype(str)
    sosp = nomi[nomi.str.contains(r"Fund|ETF|ETN|Notes|Preferred|Warrant|\bUnits?\b|Acquisition Corp", case=False, regex=True)]
    altro["nomi_sospetti_nell_universo"] = {"quanti": int(len(sosp)), "esempi": sosp.head(40).to_dict()}
    json.dump({"peso": pes, "altro": altro}, open(RIS / "notti_peso.json", "w"), indent=1)
    print("notti oltre 40%:", len(d), "| con operazioni:", int((d["operazioni_alpaca"] != "").sum()), "| vicine a rapporto intero:", int(d["vicino_a_rapporto_intero"].sum()))
    for v, r in pes.items():
        print(v, {k: round(z, 4) if isinstance(z, float) else z for k, z in r.items()})
    print(json.dumps({k: v for k, v in altro.items() if k != "nomi_sospetti_nell_universo"}), len(sosp))


if __name__ == "__main__":
    RIS.mkdir(exist_ok=True)
    {"a": parte_a, "b": parte_b, "c": parte_c, "notti": notti}[sys.argv[1]]()
