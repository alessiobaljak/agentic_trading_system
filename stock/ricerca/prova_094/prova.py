"""Prova 94: i grandi del settore guidano i piccoli (ritardo grandi-piccoli). Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_094.prova            # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_094.prova --prova    # come sopra senza registrare
    python3 -m stock.ricerca.prova_094.prova --poche    # solo per provare: 20 estrazioni del controllo, senza registrare

Periodo di sviluppo: nessun dato dopo il 31/12/2024 (stock/VAULT.md). Seme 7 (controllo a caso).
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

from stock.ricerca import dati_comuni as dc
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

QUI = Path(__file__).parent
DATI = dc.DATI
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
COMMIT_REGOLE = "(da REGOLE.md del 17/12/2026)"
INIZIO = "2016-01-04"
LATO = 0.0001
SLIP = 0.0002
SEC = 0.0000206
PREST = 0.02
GIORNI = 252
PESO_GAMBA = 0.5
N_SETTORI = 3
MIN_SETTORE = 6
N_GRANDI = 500
N_UNIVERSO = 1000
STORIA, MIN_STORIA = 252, 200
SEME, N_CASO = 7, 1000
N_SCONTO, N_ALTRI = 10, {"N=6": 6, "N=91": 91}
LATO_PICCOLE_ALTO = 0.0010      # accanto: costo per lato delle piccole come la fascia 0 della prova 21
SCALA = "settimane (ultimo giorno di borsa) o giorni di borsa; entrata all'apertura del giorno dopo, uscita alla chiusura; conto su 252 giorni"
VARIANTI = {"V1": "finestra 1 settimana, tenuta 1 settimana", "V2": "finestra 1 giorno, tenuta 1 giorno",
            "V3": "finestra 4 settimane, tenuta 4 settimane", "V4": "come la 1, solo |G| sopra il 75 percentile dei 252 giorni prima",
            "V5": "come la 1, meta' delle piccole con il beta piu' basso verso il settore (252 giorni prima)",
            "V6": "controllo a caso: G dei settori rimescolati fra i gruppi di piccole, 1000 estrazioni, seme 7"}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto10", "prob_N6", "prob_N91",
           "prob_battere_spy", "prob_battere_spy_con_sconto", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ mondo
class Mondo:
    """Pannelli di apertura e chiusura (aggiustati) con SPY come ultima colonna; universo 1000 del mese, grandi e piccole per settore SIC3."""

    def __init__(self, finto: dict | None = None):
        if finto is not None:                       # solo per i test: struttura gia' pronta
            self.__dict__.update(finto)
            return
        spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
        vault.controlla_serie(spy)
        spy = vault.taglia(spy)
        spy = spy[spy.index >= INIZIO]
        self.cal = spy.index
        n = len(self.cal)
        self.n = n
        # universo: rango 0-499 grandi, 500-999 piccole (rango del mese, calcolato con i dollari del mese prima)
        u = dc.universo_mensile(2000).reset_index(drop=True)
        u["rango"] = u.groupby("mese").cumcount()
        u = u[(u["rango"] < N_UNIVERSO) & (u["mese"] <= vault.FINE_SVILUPPO)]
        sc = {k: int(v) for k, v in json.loads((DATI / "p22_sec" / "simboli_cik.json").read_text()).items()}
        sic = pd.read_csv(DATI / "sec_sic.csv", dtype=str).dropna(subset=["cik", "sic"])
        sic = sic[sic["sic"].str[:3].str.isdigit()]
        sic3 = dict(zip(sic["cik"].astype(int), sic["sic"].str[:3].astype(int)))
        u["cik"] = u["simbolo"].map(sc)
        u["sic3"] = u["cik"].map(sic3)
        self.quota = {"righe_universo": u.groupby(u["rango"] >= N_GRANDI).size().to_dict(),
                      "con_cik": u.groupby(u["rango"] >= N_GRANDI)["cik"].apply(lambda s: float(s.notna().mean())).to_dict(),
                      "con_sic": u.groupby(u["rango"] >= N_GRANDI)["sic3"].apply(lambda s: float(s.notna().mean())).to_dict()}
        u = u[u["sic3"].notna()].copy()
        u["cik"] = u["cik"].astype(int); u["sic3"] = u["sic3"].astype(int)
        simboli = sorted(u["simbolo"].unique())
        cols = ["simbolo", "ora", "Open", "Close"]
        kw = dict(parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False)
        parti = []
        for f in ("giornalieri_universo_500.csv.gz", "p21_giornalieri_nuove.csv.gz"):
            d = pd.read_csv(DATI / f, usecols=cols, **kw)
            parti.append(d[d["simbolo"].isin(set(simboli))])
        g = pd.concat(parti).drop_duplicates(["simbolo", "ora"])
        g = vault.taglia(g.set_index("ora")).reset_index()
        Cc = g.pivot(index="ora", columns="simbolo", values="Close").reindex(self.cal)
        O = g.pivot(index="ora", columns="simbolo", values="Open").reindex(self.cal, columns=Cc.columns)
        self.simboli = list(Cc.columns) + ["__SPY__"]
        self.spy = len(self.simboli) - 1
        self.col = {s: i for i, s in enumerate(self.simboli)}
        adj = spy["Adj Close"]
        Cc = Cc.copy(); O = O.copy()
        Cc["__SPY__"] = adj; O["__SPY__"] = spy["Open"] * adj / spy["Close"]
        vault.controlla_serie(Cc)
        self.O, self.Cn = O.to_numpy(float), Cc.to_numpy(float)
        self.CF = Cc.ffill().to_numpy(float)
        prev = np.vstack([np.full((1, self.CF.shape[1]), np.nan), self.CF[:-1]])
        with np.errstate(divide="ignore", invalid="ignore"):
            self.RET = np.nan_to_num(self.CF / prev - 1.0)
            self.ENTRY = np.nan_to_num(self.CF / self.O - 1.0)
            prevn = np.vstack([np.full((1, self.Cn.shape[1]), np.nan), self.Cn[:-1]])
            self.RETN = self.Cn / prevn - 1.0
        self.date = self.cal.to_numpy("datetime64[D]")
        tit = dc.elenco_titoli().set_index("simbolo")
        self.vendibile = np.array([bool(tit["vendibile_scoperto"].get(s, False)) if s in tit.index else False for s in self.simboli])
        self.mese_riga = pd.PeriodIndex(self.cal, freq="M").to_timestamp()
        # struttura mese per mese
        self.mesi = {}
        self.settori_per_mese = {}
        for mese, gr in u.sort_values(["mese", "rango"]).groupby("mese"):
            gr = gr[gr["simbolo"].isin(self.col)].drop_duplicates("cik")          # una volta per societa' (il rango migliore)
            gr = gr.assign(col=gr["simbolo"].map(self.col))
            grandi = gr[gr["rango"] < N_GRANDI]; piccole = gr[gr["rango"] >= N_GRANDI]
            conta = gr.groupby("sic3").size()
            secs = sorted(s for s in conta.index if conta[s] >= MIN_SETTORE and (grandi["sic3"] == s).any() and (piccole["sic3"] == s).any())
            bc = grandi["col"].to_numpy(int); bs = grandi["sic3"].to_numpy(int)
            B = np.array([(bs == s) for s in secs], dtype=float).reshape(len(secs), len(bc))
            self.mesi[mese] = {"secs": np.array(secs, int), "bigs": bc, "B": B,
                               "picc": {s: piccole.loc[piccole["sic3"] == s, "col"].to_numpy(int) for s in secs},
                               "gran": {s: grandi.loc[grandi["sic3"] == s, "col"].to_numpy(int) for s in secs},
                               "n_grandi": len(grandi), "n_piccole": len(piccole)}

    def ordinabile(self, a: int, j: int) -> bool:
        return bool(a < self.n and np.isfinite(self.O[a, j]) and self.O[a, j] > 0 and np.isfinite(self.CF[a, j]))


# ------------------------------------------------------------------ segnale
def fine_settimana(cal: pd.DatetimeIndex) -> np.ndarray:
    """Indici dell'ultimo giorno di borsa di ogni settimana di calendario (lunedi'-domenica)."""
    sett = cal.to_period("W-SUN")
    ultimo = pd.Series(np.arange(len(cal)), index=cal).groupby(sett).max()
    return ultimo.to_numpy(int)


def segnale_G(M: Mondo, t: int, base: int):
    """G di ogni settore ammesso alla chiusura del giorno t, finestra da base a t. Usa solo prezzi fino a t.
    Ritorna (mese, secs, G): secs = settori con almeno una grande con prezzi validi."""
    me = M.mesi.get(M.mese_riga[t])
    if me is None or base < 0:
        return None, None, None
    b = me["bigs"]
    with np.errstate(divide="ignore", invalid="ignore"):
        r = M.Cn[t, b] / M.Cn[base, b] - 1.0
    ok = np.isfinite(r)
    if ok.sum() == 0:
        return me, np.array([], int), np.array([])
    media = r[ok].mean()
    num = me["B"] @ np.where(ok, r, 0.0); den = me["B"] @ ok.astype(float)
    val = den > 0
    return me, me["secs"][val], (num[val] / den[val]) - media


def soglie_G5(M: Mondo, t: int, me: dict):
    """75 percentile del |G| a 5 giorni di borsa di ogni settore nei STORIA giorni PRIMA di t (t escluso). Ritorna (secs, soglia) con almeno MIN_STORIA validi."""
    if t - STORIA - 5 < 0:
        return np.array([], int), np.array([])
    b = me["bigs"]
    with np.errstate(divide="ignore", invalid="ignore"):
        W = M.Cn[t - STORIA:t][:, b] / M.Cn[t - STORIA - 5:t - 5][:, b] - 1.0
    ok = np.isfinite(W)
    media = np.where(ok.sum(1) > 0, np.where(ok, W, 0.0).sum(1) / np.maximum(ok.sum(1), 1), np.nan)
    num = np.where(ok, W, 0.0) @ me["B"].T; den = ok.astype(float) @ me["B"].T
    with np.errstate(divide="ignore", invalid="ignore"):
        G = np.where(den > 0, num / den, np.nan) - media[:, None]
    valid = np.isfinite(G).sum(0)
    A = np.abs(G)
    soglia = np.full(G.shape[1], np.nan)
    for k in range(G.shape[1]):
        if valid[k] >= MIN_STORIA:
            soglia[k] = np.nanpercentile(A[:, k], 75)
    return me["secs"], soglia


def beta_piccole(M: Mondo, t: int, grandi: np.ndarray, piccole: np.ndarray) -> np.ndarray:
    """Beta di ogni piccola verso il rendimento giornaliero medio delle grandi del settore, STORIA giorni prima di t (t escluso); NaN se meno di MIN_STORIA giorni."""
    if t - STORIA < 0 or len(piccole) == 0:
        return np.full(len(piccole), np.nan)
    R = M.RETN[t - STORIA:t]
    gr = R[:, grandi]
    okg = np.isfinite(gr)
    s = np.where(okg.sum(1) > 0, np.where(okg, gr, 0.0).sum(1) / np.maximum(okg.sum(1), 1), np.nan)
    x = R[:, piccole]
    m = np.isfinite(x) & np.isfinite(s)[:, None]
    cnt = m.sum(0)
    xm = np.where(m, x, 0.0); sm = np.where(m, s[:, None], 0.0)
    with np.errstate(divide="ignore", invalid="ignore"):
        mx = xm.sum(0) / cnt; ms = sm.sum(0) / cnt
        cov = (xm * sm).sum(0) / cnt - mx * ms
        var = (sm * sm).sum(0) / cnt - ms * ms
        beta = cov / var
    return np.where((cnt >= MIN_STORIA) & (var > 0), beta, np.nan)


def scegli_settori(secs: np.ndarray, G: np.ndarray):
    """3 settori con G piu' alto e 3 con G piu' basso (parita': SIC crescente). Servono almeno 6 settori."""
    if len(secs) < 2 * N_SETTORI:
        return None, None
    o = np.argsort(secs, kind="stable"); secs, G = secs[o], G[o]
    alti = secs[np.argsort(-G, kind="stable")[:N_SETTORI]]
    bassi = secs[np.argsort(G, kind="stable")[:N_SETTORI]]
    return alti, bassi


def pesi_gamba(M: Mondo, a: int, cols: list, corto: bool) -> tuple[np.ndarray, np.ndarray]:
    """Titoli che entrano davvero all'apertura del giorno a (prezzo valido; i corti solo se vendibili); pesi uguali, la gamba vale PESO_GAMBA."""
    ok = [j for j in cols if M.ordinabile(a, j) and (not corto or M.vendibile[j])]
    if not ok:
        return np.array([], int), np.array([])
    ok = np.array(sorted(ok), int)
    return ok, np.full(len(ok), (-PESO_GAMBA if corto else PESO_GAMBA) / len(ok))


def periodo_da_settori(M: Mondo, me: dict, a: int, b: int, alti, bassi, filtro_settori=None, meta_beta: int | None = None, t: int | None = None):
    """Costruisce il periodo (a, b, cols, w) dai settori scelti. filtro_settori = insieme di settori che passano (variante 4); meta_beta = t del segnale
    (variante 5: dentro ogni settore la meta' con il beta piu' basso). Il peso e' diviso fra i titoli che entrano davvero (prima del filtro della 4)."""
    cols_gamba = []
    for settori, corto in ((alti, False), (bassi, True)):
        elenco, per_sett = [], {}
        for s in settori:
            c = me["picc"][int(s)]
            if meta_beta is not None:
                be = beta_piccole(M, meta_beta, me["gran"][int(s)], c)
                ok = np.isfinite(be)
                c, be = c[ok], be[ok]
                if len(c) == 0:
                    continue
                k = max(1, len(c) // 2)
                ordine = sorted(range(len(c)), key=lambda i: (be[i], M.simboli[c[i]]))[:k]
                c = c[ordine]
            per_sett[int(s)] = list(map(int, c))
            elenco += per_sett[int(s)]
        ok_cols, w = pesi_gamba(M, a, elenco, corto)
        if filtro_settori is not None:                               # variante 4: tolgo i titoli dei settori non sopra la soglia (il peso resta in contanti)
            tengo = {j for s, cs in per_sett.items() if s in filtro_settori for j in cs}
            m = np.array([j in tengo for j in ok_cols], bool)
            ok_cols, w = ok_cols[m], w[m]
        cols_gamba.append((ok_cols, w))
    cols = np.concatenate([cols_gamba[0][0], cols_gamba[1][0]]); w = np.concatenate([cols_gamba[0][1], cols_gamba[1][1]])
    if len(cols) == 0:
        return None
    o = np.argsort(cols, kind="stable")
    return (a, b, cols[o], w[o])


# ------------------------------------------------------------------ periodi di ogni variante
def periodi_variante(M: Mondo, var: str, perm=None, info: list | None = None):
    """Elenco dei periodi (a, b, cols, w) di una variante. perm = generatore per la 6 (rimescola G fra i settori)."""
    n = M.n
    we = fine_settimana(M.cal)
    out = []

    def aggiungi(t, a, b, base, me, secs, G, v4=False, v5=False):
        if perm is not None:
            G = G[perm.permutation(len(G))]
        alti, bassi = scegli_settori(secs, G)
        if alti is None:
            return
        filtro = None
        if v4:
            s_sec, soglia = soglie_G5(M, t, me)
            posG = dict(zip(secs.tolist(), G.tolist()))
            thr = dict(zip(s_sec.tolist(), soglia.tolist()))
            filtro = {s for s in list(alti) + list(bassi) if np.isfinite(thr.get(int(s), np.nan)) and abs(posG[int(s)]) > thr[int(s)]}
        p = periodo_da_settori(M, me, a, b, alti, bassi, filtro_settori=filtro, meta_beta=t if v5 else None)
        if info is not None:
            info.append({"t": t, "n_settori": len(secs), "n_lunghe": int((p[3] > 0).sum()) if p else 0, "n_corte": int((p[3] < 0).sum()) if p else 0})
        if p is not None:
            out.append(p)

    if var == "V2":
        for t in range(1, n - 1):
            me, secs, G = segnale_G(M, t, t - 1)
            if me is None or len(secs) == 0:
                continue
            aggiungi(t, t + 1, t + 1, t - 1, me, secs, G)
    elif var == "V3":
        for i in range(4, len(we) - 4, 4):
            t, base, fine = we[i], we[i - 4], we[i + 4]
            me, secs, G = segnale_G(M, t, base)
            if me is None or len(secs) == 0:
                continue
            aggiungi(t, t + 1, fine, base, me, secs, G)
    else:
        for i in range(1, len(we) - 1):
            t, base, fine = we[i], we[i - 1], we[i + 1]
            me, secs, G = segnale_G(M, t, base)
            if me is None or len(secs) == 0:
                continue
            aggiungi(t, t + 1, fine, base, me, secs, G, v4=(var == "V4"), v5=(var == "V5"))
    return out


# ------------------------------------------------------------------ simulazione
def simula(M: Mondo, periodi: list, c: np.ndarray, prest: float = PREST, lato_piccole: float | None = None) -> dict:
    """Portafoglio dai periodi. Una posizione uguale (stesso titolo e verso) fra due periodi adiacenti resta (nessun costo sulla parte comune).
    Entrata all'apertura del giorno a (rende chiusura/apertura il primo giorno per la parte nuova), uscita alla chiusura di b.
    Ritorna x = rendimento sul conto di ogni giorno (da cal[1])."""
    n = M.n
    lordo = np.zeros(n); costo = np.zeros(n); pr = np.zeros(n)
    unit = (LATO + SLIP) if lato_piccole is None else lato_piccole
    ordini = 0
    prec = None
    for k, (a, b, cols, w) in enumerate(periodi):
        carr = np.zeros(len(cols))
        if prec is not None and prec[1] == a - 1:
            pcols, pw = prec[2], prec[3]
            _, ic, ip = np.intersect1d(cols, pcols, assume_unique=True, return_indices=True)
            stesso = np.sign(w[ic]) == np.sign(pw[ip])
            carr[ic[stesso]] = np.sign(w[ic[stesso]]) * np.minimum(np.abs(w[ic[stesso]]), np.abs(pw[ip[stesso]]))
            carr_prec = np.zeros(len(pcols)); carr_prec[ip[stesso]] = carr[ic[stesso]]
            uscita = pw - carr_prec
        elif prec is not None:
            uscita = prec[3]
        else:
            uscita = None
        if uscita is not None:                                      # chi esce dal periodo prima: venduto alla chiusura di b del periodo prima
            costo[prec[1]] += np.abs(uscita).sum() * unit + SEC * uscita[uscita > 0].sum()
            ordini += int((np.abs(uscita) > 1e-12).sum())
        extra = w - carr
        costo[a] += np.abs(extra).sum() * unit + SEC * (-extra[extra < 0]).sum()
        ordini += int((np.abs(extra) > 1e-12).sum())
        lordo[a] += (carr * M.RET[a, cols]).sum() + (extra * M.ENTRY[a, cols]).sum()
        if b > a:
            lordo[a + 1:b + 1] += M.RET[a + 1:b + 1][:, cols] @ w
        pr[a:b + 1] += (-w[w < 0]).sum() * prest / GIORNI
        prec = (a, b, cols, w)
    if prec is not None:                                            # uscita dell'ultimo periodo
        costo[prec[1]] += np.abs(prec[3]).sum() * unit + SEC * prec[3][prec[3] > 0].sum()
        ordini += int((np.abs(prec[3]) > 1e-12).sum())
    x = c + lordo - costo - pr
    s = lambda v: pd.Series(v[1:], index=M.cal[1:])
    return {"x": s(x), "g": s(lordo), "costo": s(costo), "prestito": s(pr), "ordini": ordini, "periodi": len(periodi)}


def sharpe_np(v: np.ndarray) -> float:
    return float(v.mean() / v.std(ddof=1) * np.sqrt(GIORNI)) if len(v) > 2 and v.std(ddof=1) > 0 else 0.0


def composto(x: pd.Series) -> float:
    return float((1 + x).prod() - 1) if len(x) else float("nan")


# ------------------------------------------------------------------ esame
def valuta(nome, x, c, spy_r, tutti) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p10 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()}
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    sconto = C.soglia_sharpe(sr_prove, N_SCONTO)
    p_spy_s = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=msp["sharpe"] + sconto)
    neg = ex["esame"]["anni_non_positivi"]
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("oltre i contanti non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T:
        motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if not p10 >= E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N=10 {p10:.2f} sotto 0,80")
    if not p_spy >= E.SOGLIA_PROBABILITA:
        motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f}; con sconto {p_spy_s:.2f})")
    xo, so = x - c.reindex(x.index), spy_r - c.reindex(spy_r.index)
    spo = so.reindex(xo.index)
    beta = float(np.cov(xo, spo)[0, 1] / np.var(spo, ddof=1))
    corr = float(np.corrcoef(xo, spo)[0, 1])
    mix = 0.8 * spo + 0.2 * xo
    mm = E.misure(mix)
    n_mix = max(3, int(round(len(mix) * E.rapporto_robusto(mix, E.RITARDI))))
    p_mix = E.prob_non_fortuna(mm["sharpe"], n_mix, mm["asimmetria"], mm["curtosi"], soglia_annua=msp["sharpe"])
    tot = (1 + x).prod() ** (GIORNI / len(x)) - 1
    spy_tot = (1 + spy_r).prod() ** (GIORNI / len(spy_r)) - 1
    anni3 = {int(y): {"variante": composto(xo[xo.index.year == y]), "spy": composto(so[so.index.year == y])} for y in (2018, 2020, 2022)}
    x17 = xo[xo.index >= "2017-01-01"]
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "sharpe_2017_2024": E.sharpe(x17),
            "annuo_composto_conto": float(tot), "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "volatilita": m["volatilita"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"],
            "giorni_efficaci": n_eff, "prob_sconto10": p10, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"],
            "prob_battere_spy": p_spy, "prob_battere_spy_con_sconto": p_spy_s, "soglia_sconto_N10": sconto, "sharpe_spy": msp["sharpe"],
            "annuo_composto_spy_conto": float(spy_tot), "annuo_composto_spy_oltre": msp["annuo_composto"], "discesa_spy": msp["discesa_max"],
            "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": neg, "anni_2018_2020_2022": anni3,
            "beta_spy": beta, "corr_spy": corr, "mix_20_80": {"sharpe": mm["sharpe"], "annuo_composto_oltre": mm["annuo_composto"], "prob_battere_spy": p_mix},
            "motivi": motivi, "passa": not motivi}


def sotto_periodo(x, c, spy_r, ini, fin) -> dict:
    s = lambda z: z[(z.index >= ini) & (z.index <= fin)]
    xs = s(x); a = xs - c.reindex(xs.index)
    ss = s(spy_r); b = ss - c.reindex(ss.index)
    ma, mb = E.misure(a), E.misure(b)
    return {"giorni": len(xs), "sharpe_oltre": ma["sharpe"], "annuo_composto_oltre": ma["annuo_composto"], "discesa": ma["discesa_max"],
            "spy_sharpe_oltre": mb["sharpe"], "spy_annuo_composto_oltre": mb["annuo_composto"]}


# ------------------------------------------------------------------ registro
def impronta(v) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True, default=str).encode()).hexdigest()[:10]


def commit() -> str:
    try:
        c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    except Exception:
        c = "?"
    return f"{c} (codice della prova non ancora committato)"


def _f(x):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)


def registra(riga: dict) -> None:
    RIS.mkdir(exist_ok=True)
    for f in (REGISTRO, RIS / "varianti.csv"):
        nuovo = not f.exists()
        with f.open("a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=COLONNE)
            if nuovo:
                w.writeheader()
            w.writerow({k: riga.get(k, "") for k in COLONNE})


def riga_da(nome, par, r, ops, seme="nessuno", errore=None, controllo=False, note="") -> dict:
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 94, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": seme}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]),
            "prob_sconto10": _f(r["prob_sconto10"]), "prob_N6": _f(r["prob_altri_N"]["N=6"]), "prob_N91": _f(r["prob_altri_N"]["N=91"]),
            "prob_battere_spy": _f(r["prob_battere_spy"]), "prob_battere_spy_con_sconto": _f(r.get("prob_battere_spy_con_sconto", float("nan"))),
            "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True, n_caso: int = N_CASO):
    RIS.mkdir(exist_ok=True)
    M = Mondo()
    cal, n = M.cal, M.n
    c_all = contanti_giornalieri(cal)
    vault.controlla_serie(c_all)
    c = c_all.to_numpy(float)
    c_s = c_all.iloc[1:]
    spy_s = pd.Series(M.RET[1:, M.spy], index=cal[1:])
    sim, per_info, errori, periodi = {}, {}, {}, {}
    for v in ("V1", "V2", "V3", "V4", "V5"):
        try:
            info = []
            periodi[v] = periodi_variante(M, v, info=info)
            per_info[v] = info
            sim[v] = simula(M, periodi[v], c)
            sim[v + "_p0"] = simula(M, periodi[v], c, prest=0.0)
            sim[v + "_p3"] = simula(M, periodi[v], c, prest=0.03)
            sim[v + "_cara"] = simula(M, periodi[v], c, lato_piccole=LATO_PICCOLE_ALTO)
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    fin = [v for v in ("V1", "V2", "V3", "V4", "V5") if v in sim]
    # controllo a caso (seme 7): V1 con G rimescolati fra i settori
    caso = None
    try:
        rng = np.random.default_rng(SEME)
        sh_caso = np.empty(n_caso)
        for q in range(n_caso):
            p = periodi_variante(M, "V1", perm=rng)
            s = simula(M, p, c)
            sh_caso[q] = E.sharpe(s["x"] - c_s)
        sh = {v: E.sharpe(sim[v]["x"] - c_s) for v in fin}
        caso = {"mediana": float(np.median(sh_caso)), "media": float(sh_caso.mean()), "p5": float(np.percentile(sh_caso, 5)), "p95": float(np.percentile(sh_caso, 95)),
                "min": float(sh_caso.min()), "max": float(sh_caso.max()), "sharpe": sh, "rango": {v: float((sh_caso < s).mean()) for v, s in sh.items()},
                "estrazioni": n_caso}
        pd.DataFrame({"sharpe_oltre_contanti": sh_caso}).to_csv(RIS / "controllo_a_caso.csv", index_label="estrazione")
    except Exception as e:
        errori["V6"] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    tutti = [{"sharpe": E.sharpe(sim[v]["x"] - c_s), "giorni": len(c_s)} for v in fin]
    ris = {}
    for v in fin:
        try:
            ris[v] = valuta(v, sim[v]["x"], c_s, spy_s, tutti)
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    migliore = max(ris, key=lambda v: ris[v]["sharpe"]) if ris else None
    for v in ris:
        ris[v]["controllo_sopra_p95"] = bool(caso and ris[v]["sharpe"] > caso["p95"])
    if migliore and caso and not ris[migliore]["controllo_sopra_p95"]:      # la regola: la migliore fra 1-5 sopra il 95 percentile
        ris[migliore]["motivi"].append(f"la migliore fra 1-5 ({migliore}) non supera il 95 percentile del controllo ({ris[migliore]['sharpe']:.2f} contro {caso['p95']:.2f})")
        ris[migliore]["passa"] = False
    # ----- accanto, senza giudicare
    extra = {}
    for v in fin:
        x = sim[v]["x"]
        inf = pd.DataFrame(per_info[v])
        extra[v] = {"periodi": sim[v]["periodi"], "ordini": sim[v]["ordini"],
                    "costo_annuo": float(sim[v]["costo"].mean() * GIORNI), "prestito_annuo": float(sim[v]["prestito"].mean() * GIORNI),
                    "lordo_annuo": float(sim[v]["g"].mean() * GIORNI),
                    "settori_medi": float(inf["n_settori"].mean()) if len(inf) else float("nan"),
                    "lunghe_medie": float(inf["n_lunghe"].mean()) if len(inf) else float("nan"),
                    "corte_medie": float(inf["n_corte"].mean()) if len(inf) else float("nan"),
                    "periodi_senza_posizioni": int(((inf["n_lunghe"] + inf["n_corte"]) == 0).sum()) if len(inf) else 0,
                    "2016_2019": sotto_periodo(x, c_s, spy_s, "2016-01-01", "2019-12-31"), "2020_2024": sotto_periodo(x, c_s, spy_s, "2020-01-01", "2024-12-31"),
                    "prestito": {lab: {"sharpe": E.esame(sim[k]["x"], spy_s, contanti=c_s)["misure"]["sharpe"],
                                       "annuo_composto_oltre": E.esame(sim[k]["x"], spy_s, contanti=c_s)["misure"]["annuo_composto"]}
                                 for lab, k in (("0%", v + "_p0"), ("2% (regola)", v), ("3%", v + "_p3"))},
                    "scarto_piccole_0.10%": {"sharpe": E.esame(sim[v + "_cara"]["x"], spy_s, contanti=c_s)["misure"]["sharpe"],
                                              "annuo_composto_oltre": E.esame(sim[v + "_cara"]["x"], spy_s, contanti=c_s)["misure"]["annuo_composto"],
                                              "costo_annuo": float(sim[v + "_cara"]["costo"].mean() * GIORNI)}}
    # correlazione con il rimbalzo settimanale della prova 4 (variante 1, serie giornaliera, solo fino al 2024)
    corr4 = {}
    try:
        f4 = QUI.parent / "prova_004" / "risultati" / "variante1_giornaliero.csv"
        d4 = pd.read_csv(f4, index_col=0, parse_dates=True)
        d4 = vault.taglia(d4)
        s4 = d4.iloc[:, -1] if d4.shape[1] else d4.squeeze()
        for v in fin:
            xo = sim[v]["x"] - c_s
            j = pd.concat([xo, s4], axis=1, join="inner").dropna()
            corr4[v] = {"corr": float(j.corr().iloc[0, 1]), "giorni": len(j), "colonna": str(d4.columns[-1])}
    except Exception as e:
        corr4 = {"errore": repr(e)[:200]}
    ser = pd.DataFrame(index=cal[1:])
    for v in fin:
        ser[f"conto_{v}"] = sim[v]["x"]; ser[f"oltre_contanti_{v}"] = sim[v]["x"] - c_s
    ser["SPY_tenuto_conto"] = spy_s; ser["SPY_tenuto_oltre_contanti"] = spy_s - c_s; ser["contanti"] = c_s
    vault.controlla_serie(ser)
    ser.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    settimane = {v: pd.DataFrame(per_info[v]).assign(t=lambda d: [str(cal[i].date()) for i in d["t"]]) for v in fin if per_info.get(v)}
    for v, d in settimane.items():
        d.to_csv(RIS / f"segnali_{v}.csv", index=False)
    scrivi_controllo(M, extra, caso, settimane)
    (RIS / "varianti.json").write_text(json.dumps({"risultati": ris, "caso": caso, "accanto": extra, "correlazione_prova4": corr4, "errori": errori},
                                                   indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    for v in VARIANTI:
        par = {"descrizione": VARIANTI[v], "costo_lato": LATO, "scarto": SLIP, "sec_vendite": SEC, "prestito": PREST, "peso_gamba": PESO_GAMBA,
               "settori_per_gamba": N_SETTORI, "min_settore": MIN_SETTORE, "grandi": N_GRANDI, "universo": N_UNIVERSO, "N_sconto": N_SCONTO, "seme": SEME}
        if v == "V6":
            if caso is None:
                if registrare:
                    registra(riga_da(v, par, None, 0, errore=errori.get("V6", "?")))
                continue
            rg = {"giorni": len(c_s), "sharpe": caso["mediana"], "annuo_composto_oltre": float("nan"), "annuo_composto_conto": float("nan"), "discesa_max": float("nan"),
                  "t_robusto": float("nan"), "prob_sconto10": float("nan"), "prob_altri_N": {"N=6": float("nan"), "N=91": float("nan")}, "prob_battere_spy": float("nan"),
                  "anni_non_positivi": [], "motivi": [], "passa": False}
            nota = (f"Sharpe mediano delle {n_caso} estrazioni; p5 {caso['p5']:.3f}; p95 {caso['p95']:.3f}; min {caso['min']:.3f}; max {caso['max']:.3f}; "
                    + "; ".join(f"{k} {caso['sharpe'][k]:.3f} rango {caso['rango'][k]:.3f}" for k in caso["sharpe"]))
            if registrare:
                registra(riga_da(v, par, rg, 0, seme=str(SEME), controllo=True, note=nota))
        elif v in ris:
            if registrare:
                note = "prestito: " + "; ".join(f"{k} Sharpe {p['sharpe']:.2f}" for k, p in extra[v]["prestito"].items())
                registra(riga_da(v, par, ris[v], sim[v]["ordini"], note=note))
        elif registrare:
            registra(riga_da(v, par, None, 0, errore=errori.get(v, "?")))
    for v, rs in ris.items():
        print(f"{v}: sharpe {rs['sharpe']:.2f} annuo oltre {rs['annuo_composto_oltre']*100:.1f}% dd {rs['discesa_max']*100:.0f}% t {rs['t_robusto']:.2f} "
              f"p10 {rs['prob_sconto10']:.2f} spy {rs['prob_battere_spy']:.2f}/{rs['prob_battere_spy_con_sconto']:.2f} neg {rs['anni_non_positivi']} costo {extra[v]['costo_annuo']*100:.1f}% {'passa' if rs['passa'] else 'no'}")
    if ris:
        r0 = ris[next(iter(ris))]
        print(f"SPY: sharpe {r0['sharpe_spy']:.2f} annuo oltre {r0['annuo_composto_spy_oltre']*100:.1f}% dd {r0['discesa_spy']*100:.0f}%")
    if caso:
        print(f"caso ({n_caso}): mediana {caso['mediana']:.2f} p95 {caso['p95']:.2f} rango " + " ".join(f"{k} {r:.2f}" for k, r in caso["rango"].items()))
    print("errori", errori)


def scrivi_controllo(M, extra, caso, settimane):
    q = M.quota
    righe = ["# Controllo dei dati (prova 94)", "",
             f"* Righe simbolo-mese dell'universo (rango 0-999, feb 2016 - dic 2024): grandi {q['righe_universo'].get(False)}, piccole {q['righe_universo'].get(True)}.",
             f"* Quota con CIK: grandi {q['con_cik'].get(False)*100:.1f}%, piccole {q['con_cik'].get(True)*100:.1f}%; con SIC (entrano): grandi {q['con_sic'].get(False)*100:.1f}%, piccole {q['con_sic'].get(True)*100:.1f}%.",
             f"* Calendario: {M.cal[0].date()} - {M.cal[-1].date()} ({M.n} giorni); ultimo giorno <= 31/12/2024: {bool(M.cal[-1] <= vault.FINE_SVILUPPO)}.",
             f"* Mesi con universo: {len(M.mesi)}; settori ammessi per mese (almeno 6 societa', 1 grande, 1 piccola): minimo {min(len(m['secs']) for m in M.mesi.values())}, "
             f"massimo {max(len(m['secs']) for m in M.mesi.values())}; piccole per mese con SIC: mediana {int(np.median([m['n_piccole'] for m in M.mesi.values()]))}, "
             f"grandi: {int(np.median([m['n_grandi'] for m in M.mesi.values()]))}.", "",
             "## Per variante", "", "| variante | periodi | settori ammessi medi | lunghe medie | corte medie | periodi senza posizioni | ordini | lordo annuo | costo annuo | prestito annuo |", "|---|---|---|---|---|---|---|---|---|---|"]
    for v, d in extra.items():
        righe.append(f"| {v} | {d['periodi']} | {d['settori_medi']:.1f} | {d['lunghe_medie']:.1f} | {d['corte_medie']:.1f} | {d['periodi_senza_posizioni']} | {d['ordini']} | "
                     f"{d['lordo_annuo']*100:.2f}% | {d['costo_annuo']*100:.2f}% | {d['prestito_annuo']*100:.2f}% |")
    if caso:
        righe += ["", f"* Controllo a caso: {caso['estrazioni']} estrazioni, seme {SEME}; Sharpe mediano {caso['mediana']:.3f}, p95 {caso['p95']:.3f}."]
    (RIS / "controllo_dati.md").write_text("\n".join(righe) + "\n", encoding="utf-8")


if __name__ == "__main__":
    poche = "--poche" in sys.argv
    principale(registrare=not ("--prova" in sys.argv or poche), n_caso=20 if poche else N_CASO)
