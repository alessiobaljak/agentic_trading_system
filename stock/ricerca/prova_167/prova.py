"""Prova 167: la notte fra 1.500 azioni (regole: REGOLE.md e ../prova_162/AGGIUNTA_ASTE.md, letture: AMBIGUITA.md).
Dati prima: scarica.py giornalieri, stock.ricerca.scarica_aste (cartelle aste500 e aste1500).
    python3 -m stock.ricerca.prova_167.prova a|b|c|notti|v|n2"""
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


# ------------------------------------------------------------------ aste ufficiali
def aste(cal, colonne):
    """Matrici dei prezzi d'asta (non aggiustati): apertura e chiusura, dalle cartelle aste500 e aste1500."""
    files = sorted((dc.DATI / "aste500").glob("*.parquet")) + sorted((dc.DATI / "aste1500").glob("*.parquet"))
    d = pd.concat((pd.read_parquet(f, columns=["sim", "g", "ap", "ch"]) for f in files), ignore_index=True)
    d["g"] = pd.to_datetime(d["g"]).dt.tz_localize(None).dt.normalize()
    d = d[(d["g"] <= "2024-12-31") & d["sim"].isin(set(colonne))].drop_duplicates(["g", "sim"])
    for c in ("ap", "ch"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    return {c: d.pivot(index="g", columns="sim", values=c).reindex(index=cal, columns=colonne).to_numpy(float) for c in ("ap", "ch")}


def notte_asta(cal, colonne, adj_o, adj_c, raw_c):
    """Notte fra asta di chiusura e asta d'apertura, aggiustata; gamba senza asta = barra."""
    A = aste(cal, colonne)
    f = np.where((raw_c > 0) & (adj_c > 0), adj_c / np.where(raw_c > 0, raw_c, 1.0), np.nan)
    ap, ch = A["ap"] * f, A["ch"] * f
    manca_ap, manca_ch = ~(ap > 0), ~(ch > 0)
    ap = np.where(manca_ap, adj_o, ap)
    ch = np.where(manca_ch, adj_c, ch)
    nt = np.full(ap.shape, np.nan)
    nt[1:] = np.where(ap[1:] > 0, ap[1:], np.nan) / ch[:-1] - 1
    ma = np.zeros(ap.shape, bool); mc = np.zeros(ap.shape, bool)
    ma[1:], mc[1:] = manca_ap[1:], manca_ch[:-1]          # per la notte che finisce in quella riga
    return nt, ma, mc, A


def aggiungi_aste(T):
    mat = leggi_pezzi("all", ["Open", "Close"])
    raw = leggi_pezzi("raw", ["Close"])["Close"]
    cal = T["cal"]
    for nome in ("1500", "500"):
        B = T[nome]
        o, c, r = (m.reindex(index=cal, columns=B["col"]).to_numpy(float) for m in (mat["Open"], mat["Close"], raw))
        B["nt_asta"], B["manca_ap"], B["manca_ch"], A = notte_asta(cal, B["col"], np.where(o > 0, o, np.nan), c, r)
        B["asta_ap"], B["asta_ch"], B["bar_o"], B["bar_c"] = A["ap"], A["ch"], o, c
        B["raw_c"] = np.where(A["ch"] > 0, A["ch"], r)
        B["f"] = c / r
    spy, spyr = spy_barre("all"), spy_barre("raw")
    col = pd.Index(["SPY"])
    nt, ma, mc, A = notte_asta(cal, col, spy[["Open"]].reindex(cal).to_numpy(float), spy[["Close"]].reindex(cal).to_numpy(float),
                               spyr[["Close"]].reindex(cal).to_numpy(float))
    T["spy_notte_asta"] = nt[:, 0]
    T["spy_raw_c"] = np.where(A["ch"][:, 0] > 0, A["ch"][:, 0], spyr["Close"].reindex(cal).to_numpy(float))
    T["spy_asta_mancante"] = int((ma | mc).sum())
    return T


# ------------------------------------------------------------------ parte A (sostituita dalle aste): barra contro asta, e scarto
def parte_a():
    T = aggiungi_aste(dati())
    cal = T["cal"]
    righe, casi_q = [], []
    camp = set(s13.giorni_campionati())
    for v, gruppi in (("V2", ("501-1500",)), ("V4", ("501-1500",)), ("13", ("top100", "altre"))):
        n_l, n_c, nome = VERSIONI[v]
        B = insieme(T, nome)
        racc = {}
        for i in range(len(cal) - 1):
            p = scegli(B, i, nome, n_l, n_c)
            if p is None:
                continue
            for J, lato in ((p[0], 1), (p[1], -1)):
                g = B["gruppo"][i][J]
                for asta, k, barra, segno in (("chiusura", i, B["bar_c"], 1), ("apertura", i + 1, B["bar_o"], -1)):
                    x = segno * lato * np.log(B["asta_" + ("ch" if asta == "chiusura" else "ap")][k][J] * B["f"][k][J] / barra[k][J])
                    for nome_g in gruppi:
                        m = (g == G.index(nome_g)) & np.isfinite(x)
                        racc.setdefault((nome_g, asta), []).append(pd.DataFrame({"j": J[m], "x": x[m], "anno": cal[k].year}))
                        racc.setdefault((nome_g, asta, "tot"), []).append((int((g == G.index(nome_g)).sum()), int(m.sum())))
                if cal[i] in camp:
                    for j in J:
                        nome_g = G[B["gruppo"][i][j]]
                        if nome_g in gruppi:
                            casi_q.append((cal[i].date(), B["col"][j], nome_g))
        for nome_g in gruppi:
            for asta in ("chiusura", "apertura"):
                d = pd.concat(racc[(nome_g, asta)])
                tot = np.array(racc[(nome_g, asta, "tot")]).sum(axis=0)
                righe.append({"posizioni": v, "gruppo": nome_g, "asta": asta, "casi": len(d), "quota_con_asta": float(tot[1] / tot[0]),
                              "media": float(d["x"].mean()), "mediana_sui_titoli": float(d.groupby("j")["x"].mean().median()),
                              "media_assoluta": float(d["x"].abs().mean()), "media_senza_1pct_estremi": float(d["x"].clip(*d["x"].quantile([0.01, 0.99])).mean()),
                              **{f"media_{a}": float(d.loc[d["anno"].between(*r), "x"].mean()) for a, r in
                                 (("2016-18", (2016, 2018)), ("2019-21", (2019, 2021)), ("2022-24", (2022, 2024)))}})
    out = pd.DataFrame(righe)
    out.to_csv(RIS / "barra_contro_asta.csv", index=False)
    q = pd.DataFrame(casi_q, columns=["giorno", "simbolo", "gruppo"]).drop_duplicates(["giorno", "simbolo"]).reset_index(drop=True)
    rng = np.random.default_rng(SEME)
    a, b = q[q["gruppo"] == "501-1500"], q[q["gruppo"] != "501-1500"]
    pd.concat([a.iloc[rng.choice(len(a), 600, replace=False)], b.iloc[rng.choice(len(b), 300, replace=False)]]).to_csv(RIS / "campione_quote.csv", index=False)
    print(out.round(6).to_string(index=False))
    print("notti SPY senza asta", T["spy_asta_mancante"])


def tassi_barre():
    """Confronto con le barre: C_posizioni della 13; per 501-1500 i valori di «altre»."""
    t = dict(p13.tassi_da_costi()["1 C_posizioni"])
    t["501-1500"] = t["altre"]
    return t


ZERO = {g: (0.0, 0.0) for g in G}
LETTURE = {"asta": ("asta", 0.0), "asta +0,02%": ("asta", 0.0002), "asta +0,05%": ("asta", 0.0005), "barre C_posizioni": ("barre", 0.0)}


# ------------------------------------------------------------------ parte B
def serie(T, nome_v, tt, el_override=None, azzera=None, modo="asta"):
    """Per giorno i+1: lordo, netto (C_posizioni), tasse (solo tassa e prestito). Tutti «oltre gli interessi»."""
    n_l, n_c, nome = VERSIONI[nome_v]
    B = insieme(T, nome)
    if el_override is not None:
        B = dict(B, el=dict(B["el"], **{nome: el_override}))
    cal = B["cal"]
    nt = np.nan_to_num(B["nt_asta" if modo == "asta" else "nt"])
    spy_n = T["spy_notte_asta" if modo == "asta" else "spy_notte"]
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
            lordo -= 0.5 * spy_n[i + 1]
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
    T = aggiungi_aste(dati())
    tt = {"asta": ZERO, "barre": tassi_barre()}
    SS = {m: {v: serie(T, v, tt[m], modo=m) for v in VERSIONI} for m in ("asta", "barre")}
    # la 13 di riferimento (barre) contro la serie salvata
    rif = pd.read_csv(p13.RIS / "serie_1.csv", index_col=0, parse_dates=True)
    s13b = SS["barre"]["13"]
    com = rif.index.intersection(s13b.index)
    ripro = {"giorni_salvati": len(rif), "giorni_ricalcolati": len(s13b), "comuni": len(com),
             "differenza_max_netto": float((s13b.loc[com, "netto"] - rif.loc[com, "netto"]).abs().max()),
             "differenza_max_lordo": float((s13b.loc[com, "lordo"] - rif.loc[com, "lordo"]).abs().max())}
    idx = SS["asta"]["13"].index
    for S in SS.values():
        for s in S.values():
            idx = idx.intersection(s.index)
    SS = {m: {v: s.loc[idx] for v, s in S.items()} for m, S in SS.items()}
    cc = contanti_giornalieri(T["cal"]).reindex(idx)
    spy_cc = T["spy_cc"]
    ris = {"riproduzione_13": ripro, "tassi_barre": tt["barre"], "primo": str(idx[0].date()), "ultimo": str(idx[-1].date()), "versioni": {}}
    # quante gambe senza asta fra le posizioni
    manca = {}
    for v, (n_l, n_c, nome) in VERSIONI.items():
        B = insieme(T, nome)
        a = c = n = 0
        for i in range(len(B["cal"]) - 1):
            p = scegli(B, i, nome, n_l, n_c)
            if p is None or B["cal"][i + 1] not in idx:
                continue
            J = np.concatenate(p)
            a += int(B["manca_ap"][i + 1][J].sum()); c += int(B["manca_ch"][i + 1][J].sum()); n += len(J)
        manca[v] = {"posizioni_notte": n, "senza_asta_apertura": a / n, "senza_asta_chiusura": c / n}
    ris["aste_mancanti"] = manca
    for lettura, (m, e) in LETTURE.items():
        S = SS[m]
        xx = {v: s["netto"] - 2 * e for v, s in S.items()}
        for x in xx.values():
            controlla_serie(x, prova=167)
        shv = [sharpe(xx[v]) for v in NOMI6]
        spy_n = pd.Series(T["spy_notte_asta" if m == "asta" else "spy_notte"], index=T["cal"])
        for v in VERSIONI:
            try:
                r = riassunto(xx[v], cc, spy_cc, shv)
                r["scarto_totale_per_lato_che_azzera"] = float(S[v]["tasse"].mean() / 2.0)
                r["beta_spy"], r["beta_spy_notte"] = p6.regressione(xx[v], spy_cc)["beta"], p6.regressione(xx[v], spy_n)["beta"]
                if v in ("V5", "V6"):
                    senza = xx[v] + 0.5 * PRESTITO * pd.Series((idx - T["cal"][T["cal"].get_indexer(idx) - 1]).days, index=idx)
                    r["senza_prestito_su_spy"] = {"annuo": misure(senza)["annuo_composto"], "sharpe": sharpe(senza)}
                ris["versioni"].setdefault(v, {})[lettura] = r
                registra(v, json.dumps({"n": VERSIONI[v], "lettura": lettura, "tassi": tt[m]}), r["giorni_n"], round(r["sharpe"], 3),
                         round(r["annuo_oltre_interessi"], 4), "VINCENTE SVILUPPO" if r["vincente_sviluppo"] else "NO",
                         ("riferimento; " if v == "13" else "") + "; ".join(r["motivi_esame"]))
            except Exception as ex:
                traceback.print_exc()
                registra(v, lettura, 0, "", "", "FALLITA: " + repr(ex))
    S = SS["asta"]
    # controllo (non versione): 5 $ sul prezzo non aggiustato
    B = T["1500"]
    raw = leggi_pezzi("raw", ["Close"])["Close"].reindex(index=T["cal"], columns=B["col"]).to_numpy()
    el = B["el"]["1500"] & (np.nan_to_num(raw) >= 5)
    x = serie(T, "V2", ZERO, el_override=el)["netto"].reindex(idx)
    ris["controllo_5_dollari_grezzi_V2"] = {"annuo": misure(x)["annuo_composto"], "sharpe": sharpe(x),
                                            "quota_idonei_tolti": float(1 - el.sum() / B["el"]["1500"].sum())}
    registra("controllo V2 5$ grezzi", "non è una versione", len(x), round(sharpe(x), 3), round(misure(x)["annuo_composto"], 4), "CONTROLLO")
    for m, f in (("asta", "serie.csv"), ("barre", "serie_barre.csv")):
        tab = pd.DataFrame({v: SS[m][v]["netto"] for v in VERSIONI})
        tab["contanti"] = cc
        tab["SPY"] = spy_cc.reindex(idx)
        tab.to_csv(RIS / f, index_label="giorno")
    pd.DataFrame({v: S[v]["lordo"] for v in VERSIONI}).to_csv(RIS / "serie_lorde.csv", index_label="giorno")
    json.dump(ris, open(RIS / "risultati.json", "w"), indent=1, default=str)
    print(json.dumps(ripro), ris["primo"], ris["ultimo"])
    print(json.dumps(manca))
    for lettura in LETTURE:
        for v in VERSIONI:
            r = ris["versioni"][v][lettura]
            print(f"{lettura[:11]:11} {v:3} ann {r['annuo_oltre_interessi']*100:6.2f} Sh {r['sharpe']:5.2f} t {r['t_robusto']:5.2f} dd {r['discesa']*100:6.1f} "
                  f"g/s/m {r['giorni']*100:.1f}/{r['settimane']*100:.1f}/{r['mesi']*100:.1f} peg {r['peggior_giorno']*100:.2f} a- {r['anni_non_positivi_oltre_interessi']} "
                  f"c- {r['anni_conto_non_positivi']} pr {r['prob_con_sconto']:.2f} be {r['scarto_in_piu_che_azzera']*1e4:.2f}")


# ------------------------------------------------------------------ parte C: azioni intere
def serie_intera(T, v, tt, raw, spy_raw, capitale, extra, modo="asta"):
    n_l, n_c, nome = VERSIONI[v]
    B = insieme(T, nome)
    cal, nt = B["cal"], np.nan_to_num(B["nt_asta" if modo == "asta" else "nt"])
    spy_n = T["spy_notte_asta" if modo == "asta" else "spy_notte"]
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
            netto -= tot[1] * spy_n[i + 1] + tot[1] * 2 * (SPY_COSTO + extra)
        netto -= SEC * (tot[0] + tot[1]) + PRESTITO * gg * tot[1]
        out.append(netto); investito.append((tot[0], tot[1])); saltati.append(persi / (n_l + n_c)); giorni.append(cal[i + 1])
    return pd.Series(out, index=giorni), np.array(investito), np.array(saltati)


def parte_c():
    T = aggiungi_aste(dati())
    tt = {"asta": ZERO, "barre": tassi_barre()}
    idx = pd.read_csv(RIS / "serie.csv", index_col=0, parse_dates=True).index
    cc = contanti_giornalieri(T["cal"]).reindex(idx)
    righe = []
    for v in ("V2", "V5", "13"):
        for cap in (10_000, 25_000, 50_000, 100_000):
            for lettura, (modo, e) in LETTURE.items():
                B = insieme(T, VERSIONI[v][2])
                x, inv, salt = serie_intera(T, v, tt[modo], B["raw_c"], T["spy_raw_c"], cap, e, modo)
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
    print(out[out["lettura"] == "asta"].drop(columns=["lettura"]).round(4).to_string(index=False))


# ------------------------------------------------------------------ notti oltre ±40%
def operazioni(simboli, giorno):
    par = {"symbols": simboli, "start": str((giorno - pd.Timedelta(days=5)).date()),
           "end": str(min(giorno + pd.Timedelta(days=5), pd.Timestamp("2024-12-31")).date()), "limit": 1000}
    for t in range(600):
        r = requests.get("https://data.alpaca.markets/v1/corporate-actions", params=par, timeout=60)
        if r.status_code != 429:
            break
        time.sleep(0.6 + np.random.random())
    r.raise_for_status()
    out = []
    for tipo, lista in (r.json().get("corporate_actions") or {}).items():
        for a in lista:
            quando = a.get("ex_date") or a.get("process_date") or a.get("effective_date")
            rap = f" {a.get('old_rate')}->{a.get('new_rate')}" if a.get("new_rate") is not None else ""
            out.append(f"{tipo} {quando}{rap}")
    return "; ".join(sorted(out))


def notti():
    T = aggiungi_aste(dati())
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
                for j in J[np.abs(np.nan_to_num(B["nt_asta"][i + 1][J])) > 0.4] if n else []:
                    k = (cal[i + 1], col[j])
                    r = trovate.setdefault(k, {"giorno": cal[i + 1], "simbolo": col[j], "notte": float(B["nt_asta"][i + 1][j]), "prima": cal[i],
                                             "notte_barre": float(B["nt"][i + 1][j])})
                    r[v] = segno * 0.5 / n * r["notte"]
    righe = []
    fc = RIS / "operazioni_cache.json"
    cache = json.loads(fc.read_text()) if fc.exists() else {}
    print("casi da controllare:", len(trovate), "| già in memoria:", len(cache), flush=True)
    for k_, (g, s) in enumerate(sorted(trovate)):
        r = trovate[(g, s)]
        cp = mat["Close"].at[r["prima"], s] if r["prima"] in mat["Close"].index and s in mat["Close"] else np.nan
        op = mat["Open"].at[g, s] if g in mat["Open"].index and s in mat["Open"] else np.nan
        r["chiusura_grezza_prima"], r["apertura_grezza"] = cp, op
        r["notte_grezza"] = op / cp - 1
        chiave = f"{g.date()} {s}"
        if chiave not in cache:
            cache[chiave] = operazioni(s, g)
            if len(cache) % 25 == 0:
                fc.write_text(json.dumps(cache))
                print(k_, flush=True)
        r["operazioni_alpaca"] = cache[chiave]
        rap = 1 + r["notte"]
        rr = rap if rap > 1 else 1 / rap
        r["vicino_a_rapporto_intero"] = bool(round(rr) >= 2 and abs(rr / round(rr) - 1) < 0.04)
        righe.append(r)
    fc.write_text(json.dumps(cache))
    d = pd.DataFrame(righe)
    d.to_csv(RIS / "notti_oltre_40.csv", index=False)
    # peso sul risultato
    masc = {}
    for nome in ("1500", "500"):
        B = insieme(T, nome)
        masc[nome] = np.abs(np.nan_to_num(B["nt_asta"])) > 0.4
    pes = {}
    for v, (_, _, nome) in VERSIONI.items():
        x = serie(T, v, ZERO)["netto"].reindex(idx)
        z = serie(T, v, ZERO, azzera=masc["500" if nome == "500" else "1500"])["netto"].reindex(idx)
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


def verifiche():
    """Segnale, idoneità e posizioni ricalcolati con i dati troncati a una data: identici."""
    spy = spy_barre()
    P = {c: m.reindex(spy.index).sort_index(axis=1) for c, m in leggi_pezzi("all", ["Open", "Close", "Volume"]).items()}
    u = dc.universo_mensile(1500)
    nt, el, sc = p6.prepara(P, u)
    sg = segnale(nt)
    out = {}
    for d in ("2017-06-15", "2020-03-16", "2022-10-31", "2024-06-28"):
        D_ = pd.Timestamp(d)
        nt2, el2, sc2 = p6.prepara({c: m.loc[:D_] for c, m in P.items()}, u[u["mese"] <= D_])
        sg2 = segnale(nt2)
        a, b = sg.loc[D_].to_numpy(), sg2.loc[D_].to_numpy()
        out[d] = {"segnale_identico": bool(np.array_equal(a, b, equal_nan=True)), "idonei_identici": bool((el.loc[D_] == el2.loc[D_]).all()),
                  "titoli_col_segnale": int(np.isfinite(a).sum())}
    json.dump(out, open(RIS / "verifiche_troncamento.json", "w"), indent=1)
    print(json.dumps(out))


# casi letti uno per uno: errori di dati riconosciuti (gli altri: prezzo non aggiustato coerente e, quasi sempre, volume di almeno 3 volte)
ERRORI = {("2017-11-29", "CNX"): "scorporo registrato come raggruppamento 1 a 8: il prezzo vero scende del 14%, quello aggiustato dell'89%",
          ("2022-10-04", "BHVN"): "due società sotto lo stesso simbolo (acquisto Pfizer in contanti e scorporo): la perdita del 95% è falsa"}


def controllo_notti():
    d = pd.read_csv(RIS / "notti_oltre_40.csv", parse_dates=["giorno", "prima"], keep_default_na=False, na_values=[""])
    r = leggi_pezzi("raw", ["Close", "Volume"])
    righe = []
    for x in d.itertuples():
        v = r["Volume"][x.simbolo]
        rv = float(v.at[x.giorno] / v[:x.prima].dropna().tail(20).median())
        k = (str(x.giorno.date()), x.simbolo)
        righe.append((float(r["Close"].at[x.giorno, x.simbolo]), rv, "ERRORE: " + ERRORI[k] if k in ERRORI else
                      "vero per quanto si vede (prezzo non aggiustato coerente)" + ("" if rv >= 3 else ", volume poco sopra il normale")))
    d["chiusura_grezza_giorno"], d["volume_su_mediana20"], d["giudizio"] = zip(*righe)
    d.to_csv(RIS / "notti_oltre_40.csv", index=False)
    T = aggiungi_aste(dati())
    idx = pd.read_csv(RIS / "serie.csv", index_col=0, parse_dates=True).index
    out = {}
    for v, (_, _, nome) in VERSIONI.items():
        B = insieme(T, nome)
        m = np.zeros(B["nt_asta"].shape, bool)
        for g, s_ in ERRORI:
            if s_ in B["col"]:
                m[B["cal"].get_loc(pd.Timestamp(g)), B["col"].get_loc(s_)] = True
        x = serie(T, v, ZERO)["netto"].reindex(idx)
        z = serie(T, v, ZERO, azzera=m)["netto"].reindex(idx)
        out[v] = {"annuo": misure(x)["annuo_composto"], "annuo_senza_errori": misure(z)["annuo_composto"], "sharpe": sharpe(x),
                  "sharpe_senza_errori": sharpe(z), "giorni_cambiati": int((np.abs(x - z) > 1e-12).sum()), "anni_senza_errori":
                  {int(a.year): float(q) for a, q in composto(z, "YE").items()}, "mesi_in_guadagno_senza_errori": float((composto(z + contanti_giornalieri(idx), "ME") > 0).mean())}
    json.dump(out, open(RIS / "notti_errori.json", "w"), indent=1)
    for v, q in out.items():
        print(v, {k: round(z, 4) if isinstance(z, float) else z for k, z in q.items() if k != "anni_senza_errori"})


if __name__ == "__main__":
    RIS.mkdir(exist_ok=True)
    {"a": parte_a, "b": parte_b, "c": parte_c, "notti": notti, "v": verifiche, "n2": controllo_notti}[sys.argv[1]]()
