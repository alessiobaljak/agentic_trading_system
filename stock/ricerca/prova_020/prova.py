"""Prova 20: la fabbrica a eventi (regole: REGOLE.md; letture: VERIFICA.md). Motore: prova_018/fabbrica.py (simula, classifica), non modificato.
Lancio: python3 -m stock.ricerca.prova_020.prova            (le 556 varianti, scrive varianti.csv e risultati/)
        python3 -m stock.ricerca.prova_020.prova --prova    (una variante per famiglia, niente registro, scrive in /tmp: solo per provare il codice)
Un evento = una o piu' gambe (titolo o fondo, peso in valore, giorno di entrata e di uscita alla chiusura)."""
from __future__ import annotations

import csv
import json
import math
import subprocess
import sys
import traceback
import warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import dati_comuni as dc, vault
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_018 import conto, fabbrica as fb
from stock.ricerca.prova_020 import griglia

warnings.filterwarnings("ignore")
QUI = Path(__file__).parent
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
SEME = 20
PESO = 1 / 20                    # ogni evento su un titolo vale 1/20 del capitale
N_REGOLE = 556
FATTORI = [1.5, 2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25]
MIN_BETA_VALIDI = 126
FAM_100 = {"giorno di notizia", "salto grande", "entrata e uscita dall'universo"}      # almeno 100 eventi; le altre 30
FAM_STOCK = {"giorno di notizia", "salto grande", "frazionamento", "entrata e uscita dall'universo"}
CAMPI = ["ora_utc", "prova", "famiglia", "variante", "parametri", "scala_di_tempo", "commit", "seme", "giorni", "inizio", "eventi", "sharpe",
         "annuo_composto", "discesa_max", "t_robusto", "probabilita", "p_sconto", "anni_non_positivi", "beta", "sharpe_senza_costi",
         "sharpe_senza_salti", "costo_bp_giorno", "controllo_a", "controllo_b", "controllo_c", "candidata", "esito", "note"]


# ------------------------------------------------------------------------------------------------ dati
class Ctx:
    pass


def carica() -> Ctx:
    c = Ctx()
    p = fb.Pannello.da_dati()
    barre = {}
    for s in ("SPY", "QQQ", "IWM"):
        b = dc.barre_alpaca(s, "1Day", "2016-01-01", "2024-12-31")
        b.index = b.index.tz_localize(None).normalize()
        barre[s] = b
    date = barre["SPY"].index
    c.extra_date = [int(len(p.date) - len(date.intersection(p.date))), int(len(date) - len(date.intersection(p.date)))]
    simboli = list(p.simboli)
    rid = lambda a: pd.DataFrame(a, index=p.date, columns=simboli).reindex(date)
    O, C, V = rid(p.O), rid(p.C), rid(p.V)
    amm, top = rid(p.ammessi).fillna(False).to_numpy(bool), rid(p.top100).fillna(False).to_numpy(bool)
    T = len(date)
    spy_c, spy_o = barre["SPY"]["Close"].to_numpy(float), barre["SPY"]["Open"].to_numpy(float)
    z = np.zeros((T, 1), bool)
    c.P = fb.Pannello(date=date, simboli=np.array(simboli + ["SPY"]), O=np.hstack([O.to_numpy(float), spy_o[:, None]]),
                      C=np.hstack([C.to_numpy(float), spy_c[:, None]]), V=np.hstack([V.to_numpy(float), np.zeros((T, 1))]),
                      ammessi=np.hstack([amm, z]), top100=np.hstack([top, ~z]), spy=spy_c)
    c.col_spy = len(simboli)
    cols = ["SPY", "QQQ", "IWM"]
    c.F = fb.Pannello(date=date, simboli=np.array(cols), O=np.column_stack([barre[s]["Open"].to_numpy(float) for s in cols]),
                      C=np.column_stack([barre[s]["Close"].to_numpy(float) for s in cols]), V=np.zeros((T, 3)),
                      ammessi=np.zeros((T, 3), bool), top100=np.ones((T, 3), bool), spy=spy_c)
    c.spy_ret = pd.Series(spy_c, index=date).pct_change()
    c.T, c.date = T, date
    c.start_stock = int(np.flatnonzero(amm.sum(1) >= fb.MIN_AMMESSI)[0])
    c.start_universo = int(date.searchsorted(pd.Timestamp("2016-08-01")))
    c.K = {}
    c.simboli = simboli
    # appartenenza all'universo per mese (senza la condizione dei 63 giorni), per la famiglia 4
    u = dc.universo_mensile(500).reset_index(drop=True)
    u = u.assign(pos=u.groupby("mese").cumcount())
    c.U500 = pd.crosstab(u["mese"], u["simbolo"]).reindex(columns=simboli, fill_value=0).astype(bool)
    u1 = u[u["pos"] < 100]
    c.U100 = pd.crosstab(u1["mese"], u1["simbolo"]).reindex(index=c.U500.index, columns=simboli, fill_value=0).astype(bool)
    Cn = C.to_numpy(float)
    c.storia = np.hstack([(pd.DataFrame(Cn).notna().cumsum().shift(1).fillna(0).to_numpy() >= fb.MIN_STORIA), z])
    c.calendari = calendari(date)
    return c


def calendari(date: pd.DatetimeIndex) -> dict:
    pos = lambda d: int(date.searchsorted(pd.Timestamp(d), side="right") - 1)
    mesi = pd.period_range("2016-01", "2024-12", freq="M")

    def terzo_venerdi(p):
        d = p.to_timestamp()
        return d + pd.Timedelta(days=(4 - d.weekday()) % 7 + 14)

    fine_mese = [pos(p.to_timestamp(how="end").normalize()) for p in mesi]
    fed = pd.read_csv(Path(__file__).parents[1] / "prova_017" / "riunioni_fed_2016_2024.csv")
    fed = fed[fed["tipo"] == "programmata"]
    mancanti = pd.bdate_range(date[0], date[-1]).difference(date)
    return {
        "scadenza mensile delle opzioni": sorted({pos(terzo_venerdi(p)) for p in mesi}),
        "scadenza trimestrale (le quattro streghe)": sorted({pos(terzo_venerdi(p)) for p in mesi if p.month in (3, 6, 9, 12)}),
        "ultimo giorno del trimestre": sorted({pos(p.to_timestamp(how="end").normalize()) for p in mesi if p.month in (3, 6, 9, 12)}),
        "vigilia di festa": sorted({pos(h) for h in mancanti}),
        "riunione della Fed": sorted({pos(d) for d in pd.to_datetime(fed["giorno_annuncio"])}),
        "ultimo giorno del mese": sorted(set(fine_mese)),
        "_feste_giorni": [str(h.date()) for h in mancanti],
    }


# ------------------------------------------------------------------------------------------------ beta e segnali (con cache)
def beta_matrice(c: Ctx) -> np.ndarray:
    """B[t, j] = pendenza della regressione di r del titolo su r dello SPY sui 252 giorni che finiscono in t (almeno 126 validi), tra 0 e 3."""
    if "B" in c.K:
        return c.K["B"]
    P = c.P
    R = np.full_like(P.C, np.nan)
    R[1:] = P.C[1:] / P.C[:-1] - 1
    rs = np.full(c.T, np.nan)
    rs[1:] = P.spy[1:] / P.spy[:-1] - 1
    ok = np.isfinite(R) & np.isfinite(rs)[:, None]
    y = np.where(ok, R, 0.0)
    x = np.where(ok, rs[:, None], 0.0)
    ro = lambda a: pd.DataFrame(a).rolling(252, min_periods=1).sum().to_numpy()
    n, sx, sy, sxy, sxx = ro(ok.astype(float)), ro(x), ro(y), ro(x * y), ro(x * x)
    with np.errstate(all="ignore"):
        var = sxx - sx * sx / n
        b = np.where((n >= MIN_BETA_VALIDI) & (var > 1e-12), (sxy - sx * sy / n) / var, np.nan)
    c.K["B"] = np.clip(b, 0.0, 3.0)
    return c.K["B"]


def base_notizia(c: Ctx) -> dict:
    if "notizia" in c.K:
        return c.K["notizia"]
    P = c.P
    V = pd.DataFrame(P.V)
    media = V.rolling(63, min_periods=63).mean().shift(1).to_numpy()
    with np.errstate(all="ignore"):
        rapporto = np.where(media > 0, P.V / media, np.nan)
        n = np.full_like(P.C, np.nan)
        n[1:] = P.O[1:] / P.C[:-1] - 1
        sd = pd.DataFrame(n).rolling(63, min_periods=63).std().shift(1).to_numpy()
        g = P.C / P.O - 1
        r = np.full_like(P.C, np.nan)
        r[1:] = P.C[1:] / P.C[:-1] - 1
    med = pd.DataFrame(P.V).rolling(60, min_periods=60).median().shift(1).to_numpy()
    vol3 = np.where(med > 0, P.V >= 3 * med, False)       # per il confronto con la prova 3 (approssimato, vedi VERIFICA.md)
    c.K["notizia"] = {"rapporto": rapporto, "n": n, "sd": sd, "g": g, "r": r, "vol3": vol3}
    return c.K["notizia"]


def candidati_notizia(c, rho, sig):
    k = ("not", rho, sig)
    if k not in c.K:
        b = base_notizia(c)
        with np.errstate(all="ignore"):
            m = c.P.ammessi & (b["rapporto"] >= rho) & (b["sd"] > 0) & (np.abs(b["n"]) >= sig * b["sd"]) & np.isfinite(b["r"]) & (b["r"] != 0)
        D, j = np.nonzero(m)
        c.K[k] = (D, j, np.sign(b["r"][D, j]).astype(int))
    return c.K[k]


def candidati_salto(c, soglia, cond):
    k = ("salto", soglia, cond)
    if k not in c.K:
        b = base_notizia(c)
        n, g = b["n"], b["g"]
        with np.errstate(all="ignore"):
            m = c.P.ammessi & np.isfinite(n) & (np.abs(n) >= soglia - 1e-12)
            s = np.sign(n)
            if cond == "conferma":
                m &= np.isfinite(g) & (np.sign(g) == s)
            elif cond == "riempie":
                m &= np.isfinite(g) & (np.sign(g) == -s) & (np.abs(g) >= 0.5 * np.abs(n))
        D, j = np.nonzero(m)
        c.K[k] = (D, j, s[D, j].astype(int))
    return c.K[k]


def candidati_split(c):
    if "split" in c.K:
        return c.K["split"]
    P = c.P
    mat = {}
    for agg in ("raw", "split"):
        d = pd.read_csv(dc.DATI / f"p20_{agg}_universo.csv.gz", parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False)
        mat[agg] = d.pivot(index="ora", columns="simbolo", values="Close").reindex(index=c.date, columns=c.simboli)
    q = (mat["raw"] / mat["split"]).to_numpy(float)
    rap = np.full_like(q, np.nan)
    rap[1:] = q[:-1] / q[1:]            # un frazionamento diretto il giorno D: il prezzo grezzo scende di f, quello aggiustato no
    mask = np.zeros(q.shape, bool)
    for f in FATTORI:
        mask |= np.abs(rap / f - 1) <= 0.01
    mask &= P.ammessi[:, :-1]
    D, j = np.nonzero(mask)
    c.K["split"] = (D, j, np.ones(len(D), int))
    return c.K["split"]


def candidati_universo(c, tipo):
    k = ("univ", tipo)
    if k in c.K:
        return c.K[k]
    mesi = c.U500.index
    mese_d = c.date.to_period("M").to_timestamp()
    primi = {}
    for i, m in enumerate(mese_d):
        primi.setdefault(m, i)
    U5, U1 = c.U500.to_numpy(), c.U100.to_numpy()
    D, J = [], []
    for ix, m in enumerate(mesi):
        if m not in primi or primi[m] < c.start_universo:
            continue
        e = primi[m]
        if tipo == "ingresso_500":
            if ix < 6:
                continue
            msk = U5[ix] & ~U5[ix - 6:ix].any(0)
        elif tipo == "uscita_500":
            if ix < 3:
                continue
            msk = U5[ix - 3:ix].all(0) & ~U5[ix]
        elif tipo == "ingresso_100":
            if ix < 3:
                continue
            msk = U1[ix] & ~U1[ix - 3:ix].any(0)
        else:
            if ix < 3:
                continue
            msk = U1[ix - 3:ix].all(0) & ~U1[ix]
        ok = msk & np.isfinite(c.P.C[e, :-1]) & c.storia[e, :-1]
        for j in np.flatnonzero(ok):
            D.append(e)
            J.append(j)
    c.K[k] = (np.array(D, int), np.array(J, int), np.ones(len(D), int))
    return c.K[k]


# ------------------------------------------------------------------------------------------------ gambe ed eventi
class Gambe:
    def __init__(s, peso_ev: float, scala: bool):
        s.col, s.w, s.e, s.x, s.ev, s.conta, s.top = [], [], [], [], [], [], []
        s.nev, s.peso_ev, s.scala = 0, peso_ev, scala

    def evento(s, gambe: list):
        for col, w, e, x, top, conta in gambe:
            s.col.append(col); s.w.append(w); s.e.append(e); s.x.append(x); s.ev.append(s.nev); s.conta.append(conta); s.top.append(top)
        s.nev += 1


def eventi_titolo(c, cand, H_fn, a, verso, cop) -> Gambe:
    """Un evento per titolo alla volta (si guarda il giorno D dell'evento: D < uscita della posizione aperta = non si apre)."""
    P, T = c.P, c.T
    D, J, S = cand
    G = Gambe(PESO, True)
    ultima_uscita = {}
    B = beta_matrice(c) if cop == "spy" else None
    for d, j, s in zip(D, J, S):
        e = d + a
        if e < 1 or e >= T - 1 or not np.isfinite(P.C[e, j]) or P.C[e, j] <= 0:
            continue
        if d < ultima_uscita.get(j, -1):
            continue
        x = min(e + H_fn, T - 1)
        sg = s * (1 if verso in ("con", "lungo") else -1)
        gambe = [(j, sg * PESO, e, x, bool(P.top100[e, j]), True)]
        if cop == "spy":
            b = B[e - 1, j]
            if not np.isfinite(b):
                continue
            gambe.append((c.col_spy, -sg * PESO * b, e, x, True, False))
        ultima_uscita[j] = e + H_fn
        G.evento(gambe)
    return G


def eventi_fondi(c, E: list, a: int, b: int, strumento: str, segno: str) -> Gambe:
    G = Gambe(1.0, False)
    sg = 1 if segno == "lungo" else -1
    gamb = {"SPY": [(0, 1.0)], "QQQ": [(1, 1.0)], "IWM": [(2, 1.0)], "IWM-SPY": [(2, 0.5), (0, -0.5)]}[strumento]
    ultima = -1
    for E_ in E:
        e, x = E_ + a, E_ + b
        if e < 0 or x > c.T - 1 or e < ultima:
            continue
        G.evento([(col, sg * w, e, x, True, False) for col, w in gamb])
        ultima = x
    return G


def eventi_vetrina(c, cal: str, a: int, b: int, hor: int, verso: str) -> Gambe:
    P = c.P
    k = ("vetr", cal, a, hor)
    E = c.calendari[cal]
    if k not in c.K:
        seg = np.full_like(P.C, np.nan)
        for E_ in E:
            e = E_ + a
            if e - 1 - hor >= 0:
                seg[e] = P.C[e - 1] / P.C[e - 1 - hor] - 1       # fino alla chiusura del giorno prima dell'entrata
        lunghi, corti, kk, _ = fb.classifica(seg, P, seme=SEME)
        c.K[k] = (lunghi, corti, kk)
    lunghi, corti, kk = c.K[k]
    G = Gambe(1.0, False)
    ultima = -1
    sg = 1 if verso == "con" else -1
    for E_ in E:
        e, x = E_ + a, min(E_ + b, c.T - 1)
        if e - 1 - hor < 0 or kk[e] == 0 or e < ultima or e >= c.T - 1:
            continue
        w = 0.5 / kk[e]
        gambe = [(j, sg * w, e, x, bool(P.top100[e, j]), False) for j in np.flatnonzero(lunghi[e])]
        gambe += [(j, -sg * w, e, x, bool(P.top100[e, j]), False) for j in np.flatnonzero(corti[e])]
        G.evento(gambe)
        ultima = x
    return G


def genera(c: Ctx, v: dict) -> tuple[Gambe, int]:
    """(gambe, indice del primo giorno della serie)."""
    f = v["famiglia"]
    if f == "giorno di notizia":
        return eventi_titolo(c, candidati_notizia(c, v["rho"], v["sigma"]), v["tenuta"], 1, v["verso"], v["copertura"]), c.start_stock
    if f == "salto grande":
        return eventi_titolo(c, candidati_salto(c, v["soglia"], v["condizione"]), v["tenuta"], 1, v["verso"], v["copertura"]), c.start_stock
    if f == "frazionamento":
        return eventi_titolo(c, candidati_split(c), v["tenuta"], v["entrata"], v["segno"], v["copertura"]), c.start_stock
    if f == "entrata e uscita dall'universo":
        return eventi_titolo(c, candidati_universo(c, v["tipo"]), v["tenuta"], 0, v["segno"], v["copertura"]), c.start_universo
    if f == "vetrina di fine periodo":
        return eventi_vetrina(c, v["calendario"], v["entrata"], v["uscita"], v["orizzonte"], v["verso"]), c.start_stock
    return eventi_fondi(c, c.calendari[v["calendario"]], v["entrata"], v["uscita"], v["strumento"], v["segno"]), 0


# ------------------------------------------------------------------------------------------------ simulazione
def simula_gambe(c: Ctx, G: Gambe, fondi: bool, shift: int = 0, drop: tuple = ()) -> dict:
    P = c.F if fondi else c.P
    T, N = P.C.shape
    col, w, e, x, ev, conta, top = (np.array(a) for a in (G.col, G.w, G.e, G.x, G.ev, G.conta, G.top))
    if len(col) == 0:
        z = pd.Series(0.0, index=P.date)
        return {k: z for k in ("netta", "senza_costi", "netta_senza_salti", "costi", "lordo", "esposizione", "scambio")}
    keep = ~np.isin(ev, list(drop)) if drop else np.ones(len(col), bool)
    e2, x2 = e + shift, np.minimum(x + shift, T - 1)
    ok = keep & (e2 < T - 1) & (x2 > e2)
    ok &= np.isfinite(P.C[np.minimum(e2, T - 1), col]) & (P.C[np.minimum(e2, T - 1), col] > 0)
    S = np.zeros((T, N))
    costi = np.zeros((T, N), bool)
    cnt = np.zeros(T + 1)
    for i in np.flatnonzero(ok):
        S[e2[i]:x2[i], col[i]] += w[i] / P.C[e2[i], col[i]]
        costi[e2[i]:x2[i] + 1, col[i]] |= top[i]
        if conta[i]:
            cnt[e2[i]] += 1
            cnt[x2[i]] -= 1
    if G.scala:
        n = np.cumsum(cnt)[:T]
        S *= np.where(n > 1 / PESO, (1 / PESO) / np.maximum(n, 1), 1.0)[:, None]
    return fb.simula(S, 1, P, None, costi_top100=costi)


def pnl_eventi(c: Ctx, G: Gambe, fondi: bool) -> np.ndarray:
    """Rendimento lordo di ogni evento con peso unitario (somma dei pesi in valore): per i controlli e per le misure per evento."""
    P = c.F if fondi else c.P
    col, w, e, x, ev = (np.array(a) for a in (G.col, G.w, G.e, G.x, G.ev))
    if len(col) == 0:
        return np.zeros(0)
    Cf = P.Cf
    with np.errstate(all="ignore"):
        g = w * (Cf[x, col] / Cf[e, col] - 1)
    return np.bincount(ev, weights=np.nan_to_num(g), minlength=G.nev) / G.peso_ev


def beta_su_spy(x: pd.Series, spy: pd.Series) -> float:
    s = spy.reindex(x.index)
    ok = x.notna() & s.notna()
    cv = np.cov(x[ok], s[ok])
    return float(cv[0, 1] / cv[1, 1])


# ------------------------------------------------------------------------------------------------ una variante
def calcola(c: Ctx, v: dict) -> dict:
    fondi = v["famiglia"] not in FAM_STOCK | {"vetrina di fine periodo"}
    G, start = genera(c, v)
    r = simula_gambe(c, G, fondi)
    x = r["netta"].iloc[start:]
    spy = c.spy_ret.reindex(x.index)
    e = es.esame(x, spy)
    m, iv, cs = e["misure"], e["in_vigore"], e["confronto_spy"]
    pnl = pnl_eventi(c, G, fondi)
    out = {"G": G, "start": start, "serie": x, "esame": e, "eventi": G.nev, "giorni": m["giorni"], "inizio": str(x.index[0].date()),
           "sharpe": m["sharpe"], "annuo_composto": m["annuo_composto"], "annuo_somma": m["annuo_somma"], "discesa_max": m["discesa_max"],
           "t_robusto": iv["t_robusto"], "probabilita": iv["probabilita"], "giorni_efficaci": iv["giorni_efficaci"], "asimmetria": m["asimmetria"],
           "curtosi": m["curtosi"], "anni_non_positivi": e["esame"]["anni_non_positivi"], "motivi": e["esame"]["motivi"],
           "beta": beta_su_spy(x, c.spy_ret), "sharpe_senza_costi": es.sharpe(r["senza_costi"].iloc[start:]),
           "sharpe_senza_salti": es.sharpe(r["netta_senza_salti"].iloc[start:]), "costo_bp_giorno": float(r["costi"].iloc[start:].mean() * 1e4),
           "sharpe_spy": cs["misure"]["sharpe"], "p_batte_spy": cs["probabilita_di_battere_lo_spy"], "passa_confronto": e["esame"]["passa_esame_e_confronto"],
           "giorni_mercato": int((r["esposizione"].iloc[start:] > 0).sum())}
    ne = max(G.nev, 1)
    out["bp_per_evento_netto"] = float(x.sum() / ne / G.peso_ev * 1e4)
    out["costo_bp_per_evento"] = float(r["costi"].iloc[start:].sum() / ne / G.peso_ev * 1e4)
    out["eventi_positivi"] = float((pnl > 0).mean()) if len(pnl) else float("nan")
    # tre controlli
    a = (r["lordo"].iloc[start:] - 2 * r["costi"].iloc[start:])
    out["controllo_a"] = bool(a.mean() > 0)
    if fondi and v["famiglia"] != "vetrina di fine periodo":
        xb = x.copy()
        xb[xb.nlargest(5).index] = 0.0
        out["controllo_b"] = bool(xb.mean() > 0)
    else:
        migliori = tuple(np.argsort(-pnl)[:5]) if len(pnl) else ()
        xb = simula_gambe(c, G, fondi, drop=migliori)["netta"].iloc[start:]
        out["controllo_b"] = bool(xb.mean() > 0)
    xc = simula_gambe(c, G, fondi, shift=1)["netta"].iloc[start:]
    out["controllo_c"] = bool(xc.mean() > 0)
    # per i confronti con la prova 3 (famiglie 1 e 2): quota di eventi in giorni con volume >= 3 volte la mediana dei 60 giorni prima
    if v["famiglia"] in ("giorno di notizia", "salto grande") and G.nev:
        vol3 = base_notizia(c)["vol3"]
        ev_primo = {}
        for i, evn in enumerate(G.ev):
            if G.conta[i]:
                ev_primo[evn] = (G.e[i] - 1, G.col[i])
        out["quota_volume3"] = float(np.mean([vol3[d, j] for d, j in ev_primo.values()]))
    return out


def commit() -> str:
    h = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{h} (regole fe1282b; codice della prova non ancora committato)"


def registra(riga: dict, csv_path: Path) -> None:
    nuovo = not csv_path.exists()
    with csv_path.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in CAMPI})


def esegui(prova: bool = False) -> dict:
    out_dir = Path("/tmp/claude-0/s/783908924507/scratchpad/p20") if prova else RIS
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "varianti_prova.csv" if prova else CSV
    if csv_path.exists() and not prova:
        raise SystemExit("varianti.csv esiste gia': il registro e' in sola aggiunta, il lancio intero non si ripete sullo stesso file")
    g = griglia.griglia()
    if len(g) != 556:
        raise SystemExit(f"la griglia ha {len(g)} varianti, non 556: si ferma tutto")
    if prova:
        visti, sub = set(), []
        for v in g:
            if v["famiglia"] not in visti:
                visti.add(v["famiglia"])
                sub.append(v)
        g = sub
    c = carica()
    vault.controlla_serie(pd.Series(0, index=c.date))
    cm = commit()
    risultati, errori = {}, {}
    for v in g:
        try:
            risultati[v["nome"]] = calcola(c, v)
        except Exception:
            errori[v["nome"]] = traceback.format_exc(limit=3).replace("\n", " | ")
    sh_tutti = [m["sharpe"] for m in risultati.values()]
    serie = {n: m["serie"] for n, m in risultati.items()}
    vault.controlla_serie(pd.DataFrame(serie))
    gr = conto.gruppi(serie) if len(serie) > 2 else []
    v_gr = conto.v_simmetrica(gr) if gr else sh_tutti
    ora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    fam = {v["nome"]: v for v in g}
    for n, m in risultati.items():
        v = fam[n]
        args = (m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"])
        m["p_sconto"] = conto.sharpe_corretto(*args, sh_tutti, N_REGOLE)
        m["p_sconto_10"] = conto.sharpe_corretto(*args, sh_tutti, 10)
        m["p_famiglie"] = conto.sharpe_corretto(*args, v_gr, max(2, len(gr)))
        minimo = 100 if v["famiglia"] in FAM_100 else 30
        m["minimo_eventi"] = minimo
        m["misurabile"] = m["eventi"] >= 30
        m["candidata"] = bool(m["passa_confronto"] and m["p_sconto"] >= es.SOGLIA_PROBABILITA and -0.3 <= m["beta"] <= 0.3 and m["eventi"] >= minimo
                              and m["controllo_a"] and m["controllo_b"] and m["controllo_c"])
        sd = pd.Series(serie[n])
        x18 = sd[sd.index >= "2018-01-01"]
        e18 = es.esame(x18, c.spy_ret.reindex(x18.index))
        m["candidata_2018"] = bool(e18["esame"]["passa_esame_e_confronto"] and conto.sharpe_corretto(
            e18["misure"]["sharpe"], e18["in_vigore"]["giorni_efficaci"], e18["misure"]["asimmetria"], e18["misure"]["curtosi"], sh_tutti, N_REGOLE)
            >= es.SOGLIA_PROBABILITA and -0.3 <= beta_su_spy(x18, c.spy_ret) <= 0.3 and m["controllo_a"] and m["controllo_b"] and m["controllo_c"]
            and m["eventi"] >= minimo)
        m["candidata_senza_salti"] = bool(m["candidata"] and m["sharpe_senza_salti"] > m["sharpe_spy"])
        parametri = json.dumps({k: val for k, val in v.items() if k not in ("nome",)}, ensure_ascii=False)
        registra({"ora_utc": ora, "prova": 20, "famiglia": v["famiglia"], "variante": n, "parametri": parametri,
                  "scala_di_tempo": "giorni di borsa, entrata e uscita alla chiusura", "commit": cm, "seme": SEME, "giorni": m["giorni"],
                  "inizio": m["inizio"], "eventi": m["eventi"], "sharpe": round(m["sharpe"], 4), "annuo_composto": round(m["annuo_composto"], 5),
                  "discesa_max": round(m["discesa_max"], 4), "t_robusto": round(m["t_robusto"], 3), "probabilita": round(m["probabilita"], 4),
                  "p_sconto": round(m["p_sconto"], 4), "anni_non_positivi": ",".join(map(str, m["anni_non_positivi"])), "beta": round(m["beta"], 4),
                  "sharpe_senza_costi": round(m["sharpe_senza_costi"], 4), "sharpe_senza_salti": round(m["sharpe_senza_salti"], 4),
                  "costo_bp_giorno": round(m["costo_bp_giorno"], 4), "controllo_a": m["controllo_a"], "controllo_b": m["controllo_b"],
                  "controllo_c": m["controllo_c"], "candidata": m["candidata"],
                  "esito": "calcolata" if m["misurabile"] else "NON MISURABILE (sotto 30 eventi, calcolata lo stesso)",
                  "note": "; ".join(m["motivi"])}, csv_path)
    for n, msg in errori.items():
        v = fam[n] if n in fam else {"famiglia": ""}
        registra({"ora_utc": ora, "prova": 20, "famiglia": v["famiglia"], "variante": n, "parametri": json.dumps(v, ensure_ascii=False),
                  "scala_di_tempo": "giorni di borsa", "commit": cm, "seme": SEME, "esito": "FALLITA", "note": msg[:400]}, csv_path)
    pd.DataFrame(serie).to_csv(out_dir / "serie_nette.csv.gz")
    sintesi = {"n_varianti": len(risultati), "n_fallite": len(errori), "falliti": list(errori), "gruppi": len(gr), "v_gruppi": v_gr,
               "feste": c.calendari["_feste_giorni"], "conteggi_calendari": {k: len(v) for k, v in c.calendari.items() if not k.startswith("_")},
               "date_fuori_spy_nel_pannello": c.extra_date, "n_split": int(len(candidati_split(c)[0])) if "split" in c.K else None,
               "variabili": {n: {k: val for k, val in m.items() if k not in ("G", "serie", "esame")} for n, m in risultati.items()}}
    (out_dir / "risultati.json").write_text(json.dumps(sintesi, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    return sintesi


if __name__ == "__main__":
    o = esegui(prova="--prova" in sys.argv)
    cand = [n for n, m in o["variabili"].items() if m["candidata"]]
    print(f"varianti calcolate {o['n_varianti']}, fallite {o['n_fallite']}, candidate {len(cand)}, gruppi per correlazione {o['gruppi']}")
    for n in o["falliti"][:5]:
        print("FALLITA", n)
