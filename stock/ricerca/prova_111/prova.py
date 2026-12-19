"""Prova 111: «Stocks on the Move» (Clenow), momento fra azioni con filtro d'indice e peso dal rischio, solo lunghe. Regole: REGOLE.md.

    python3 -m stock.ricerca.prova_111.prova            # 7 varianti, registrate in varianti.csv (solo aggiunta), serie in risultati/
    python3 -m stock.ricerca.prova_111.prova --prova    # come sopra senza registrare
Nessun dato dal 2 gennaio 2025 (vault.taglia). Seme 111. Segnale alla chiusura del giorno di borsa prima del mercoledi, ordini all'apertura del mercoledi.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca import dati_comuni as DC
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

QUI = Path(__file__).parent
DATI = QUI / "dati"
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
SPY_CSV = QUI.parent / "dati" / "SPY.csv"
SEME = 111
N_CASO = 200
GIORNI = 252
N_SCONTO = 7
N_ALTRI = {"N=10 (7 + vicine 11, 92, 46)": 10, "N=110 (tutte)": 110}
COMM = 0.0005
SCARTO_TOP, SCARTO_ALTRE = 0.0002, 0.0005
TASSA = 0.0000206
RISCHIO, MAX_PESO, N_TOP_SCARTO = 0.001, 0.10, 100
INIZIO, FINE = "2016-01-01", "2024-12-31"
SCALA = "settimane (segnale alla chiusura del giorno prima del mercoledi, ordine all'apertura del mercoledi); conto su giorni di borsa, 252 l'anno"
BASE = {"W": 90, "M": 100, "K": 20, "frazione": 0.20, "filtro": True, "vendi_tutto": False, "pesi": "rischio", "caso": False}
VARIANTI = {
    "V1": dict(BASE),
    "V2": dict(BASE, filtro=False),
    "V3": dict(BASE, vendi_tutto=True),
    "V4": dict(BASE, pesi="uguali"),
    "V5": dict(BASE, W=60, M=50),
    "V6": dict(BASE, K=10, frazione=0.10),
    "V7": dict(BASE, caso=True),
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "giri_posizioni_anno",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "discesa_max", "t_robusto", "prob_sconto7", "prob_battere_spy",
           "anni_non_positivi", "sharpe_spy_stessi_giorni", "esito", "note"]


# ------------------------------------------------------------------ dati
def carica_spy() -> pd.DataFrame:
    d = pd.read_csv(SPY_CSV, index_col=0, parse_dates=True).sort_index()
    d = vault.taglia(d)
    vault.controlla_serie(d)
    return d


def carica_pannello() -> dict:
    """Matrici giorni x simboli (aggiustate): Open, High, Low, Close. Giorni = quelli di SPY da gennaio 2015. Universo mensile come da loader."""
    f = DATI / "pannello.pkl"
    if f.exists():
        return pd.read_pickle(f)
    DATI.mkdir(exist_ok=True)
    d = vault.taglia(DC.giornalieri_universo(500).set_index("ora"))
    d = d.reset_index()
    d["ora"] = pd.to_datetime(d["ora"]).dt.normalize()
    spy = carica_spy()
    giorni = spy.index[spy.index >= "2015-01-01"]
    simboli = sorted(d["simbolo"].unique())
    # il 2015 serve solo per le finestre: dai file per simbolo (stessa regola «all»), dove esistono
    pre = []
    for s in simboli:
        g = DC.DATI / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_all.csv.gz"
        if g.exists():
            x = DC._leggi(g)
            x.index = x.index.tz_localize(None).normalize()
            x = x[x.index < "2016-01-01"][["Open", "High", "Low", "Close"]].copy()
            x["simbolo"] = s
            x.index.name = "ora"
            x = x.reset_index()
            pre.append(x)
    tutto = pd.concat([d[["ora", "simbolo", "Open", "High", "Low", "Close"]]] + pre, ignore_index=True)
    tutto = tutto.drop_duplicates(["ora", "simbolo"], keep="first")
    out = {}
    for k in ("Open", "High", "Low", "Close"):
        out[k] = tutto.pivot(index="ora", columns="simbolo", values=k).reindex(index=giorni, columns=simboli)
    out["fondi"] = None
    vault.controlla_serie(out["Close"])
    pd.to_pickle(out, f)
    return out


def carica_universo(simboli, giorni) -> dict:
    """Per ogni mese: maschera dei simboli nell'universo e dei primi 100 (scarto piu' basso)."""
    u = DC.universo_mensile(500)
    pos = {s: i for i, s in enumerate(simboli)}
    uni, top = {}, {}
    for m, g in u.groupby("mese"):
        a = np.zeros(len(simboli), bool); b = np.zeros(len(simboli), bool)
        ss = [pos[s] for s in g["simbolo"] if s in pos]
        a[ss] = True
        b[[pos[s] for s in g["simbolo"].iloc[:N_TOP_SCARTO] if s in pos]] = True
        uni[(m.year, m.month)], top[(m.year, m.month)] = a, b
    return {"uni": uni, "top": top}


# ------------------------------------------------------------------ segnali (solo dati fino alla riga j compresa)
def calcola_segnale(Cl, Hi, Lo, j: int, W: int, M: int) -> dict:
    """Cl, Hi, Lo: matrici (giorni x simboli) aggiustate. Usa solo le righe <= j. Ritorna S, ammessa (senza universo), ATR."""
    n = Cl.shape[1]
    if j < max(W, M, 21):
        return {"S": np.full(n, np.nan), "ok": np.zeros(n, bool), "atr": np.full(n, np.nan)}
    y = np.log(Cl[j - W + 1:j + 1])
    x = np.arange(W) - (W - 1) / 2.0
    sxx = float(x @ x)
    valida = ~np.isnan(y).any(axis=0)
    yc = y - np.nanmean(y, axis=0)
    with np.errstate(all="ignore"):
        pend = (x @ np.nan_to_num(y - np.nanmean(y, axis=0))) / sxx
        r2 = pend ** 2 * sxx / np.sum(yc ** 2, axis=0)
        S = (np.exp(pend * GIORNI) - 1) * r2
        ma = Cl[j - M + 1:j + 1].mean(axis=0)
        ret = Cl[j - W + 1:j + 1] / Cl[j - W:j] - 1
        salto = np.nanmax(np.abs(ret), axis=0) if True else None
        pc = Cl[j - 20:j]
        tr = np.maximum(Hi[j - 19:j + 1] - Lo[j - 19:j + 1], np.maximum(np.abs(Hi[j - 19:j + 1] - pc), np.abs(Lo[j - 19:j + 1] - pc)))
        atr = tr.mean(axis=0)
        ok = valida & (Cl[j] > ma) & (np.isfinite(ret).all(axis=0)) & (salto <= 0.15) & (Cl[j] >= 5.0) & np.isfinite(S) & np.isfinite(atr) & (atr > 0)
    return {"S": S, "ok": ok, "atr": atr}


def filtro_indice(spy_adj: pd.Series) -> pd.Series:
    """Vero nel giorno t se SPY(t) > media a 200 giorni che finisce in t (nessun dato dopo t)."""
    return spy_adj > spy_adj.rolling(200).mean()


def giorni_ordine(indice: pd.DatetimeIndex) -> list[tuple[int, int]]:
    """(posizione del giorno-segnale, posizione del giorno-ordine): il primo giorno di borsa da mercoledi in poi di ogni settimana; segnale = giorno di borsa prima."""
    s = pd.Series(np.arange(len(indice)), index=indice)
    out = []
    iso = indice.isocalendar()
    for _, g in s.groupby([iso["year"].values, iso["week"].values]):
        g = g[g.index.weekday >= 2]
        if len(g) and g.iloc[0] >= 1:
            out.append((int(g.iloc[0]) - 1, int(g.iloc[0])))
    return sorted(out, key=lambda t: t[1])


# ------------------------------------------------------------------ simulazione
class Pan:
    pass


def prepara(P: dict, spy: pd.DataFrame, uni: dict) -> Pan:
    p = Pan()
    p.idx = P["Close"].index
    p.simboli = list(P["Close"].columns)
    p.Cl, p.Hi, p.Lo, p.Op = (P[k].to_numpy(float) for k in ("Close", "High", "Low", "Open"))
    CF = pd.DataFrame(p.Cl).ffill().to_numpy()
    p.CF = CF
    prev = np.vstack([np.full((1, CF.shape[1]), np.nan), CF[:-1]])
    op = np.where(np.isnan(p.Op), prev, p.Op)
    p.OF = pd.DataFrame(op).ffill().to_numpy()
    last = np.full(CF.shape[1], -1)
    for k in range(CF.shape[1]):
        v = np.flatnonzero(~np.isnan(p.Cl[:, k]))
        last[k] = v[-1] if len(v) else -1
    p.ultimo = last
    p.spy_adj = spy["Adj Close"].reindex(p.idx)
    p.filtro = filtro_indice(p.spy_adj).to_numpy()
    p.uni = uni
    p.ordini = [(j, i) for j, i in giorni_ordine(p.idx) if p.idx[i] >= pd.Timestamp(INIZIO)]
    p.sig = {}
    return p


def segnali(p: Pan, W: int, M: int) -> dict:
    ch = (W, M)
    if ch not in p.sig:
        p.sig[ch] = {j: calcola_segnale(p.Cl, p.Hi, p.Lo, j, W, M) for j, _ in p.ordini}
    return p.sig[ch]


def simula(p: Pan, v: dict, c: pd.Series, rng=None, scarto_x: float = 1.0, log=None) -> tuple[pd.Series, dict]:
    sig = segnali(p, v["W"], v["M"])
    n = len(p.simboli)
    sh = np.zeros(n); avg = np.zeros(n); cash = 1.0
    ordini = {i: j for j, i in p.ordini}
    prima = p.idx.get_indexer([p.idx[p.idx >= pd.Timestamp(INIZIO)][0]])[0]
    rc = c.reindex(p.idx).fillna(0.0).to_numpy()
    rets, eprev = np.zeros(len(p.idx)), 1.0
    quota = np.zeros(len(p.idx))
    st = {"chiusure": 0, "acquisti": 0, "nodi": [], "usciti": 0, "usciti_danno": 0, "usciti_perdita": 0.0, "max_somma_pesi": 0.0, "traffico": 0.0, "costi": 0.0}
    k_ord = 0
    for i in range(prima, len(p.idx)):
        cash *= 1.0 + rc[i]
        # società uscite dalla borsa: chiuse all'ultimo prezzo noto
        morte = (sh > 0) & (p.ultimo < i) & (p.ultimo >= 0)
        if morte.any():
            for k in np.flatnonzero(morte):
                px = p.CF[i, k]
                cr = (COMM + SCARTO_ALTRE * scarto_x + TASSA) * sh[k] * px
                cash += sh[k] * px - cr; st["costi"] += cr
                st["usciti"] += 1
                r = px / avg[k] - 1
                if r < 0:
                    st["usciti_danno"] += 1; st["usciti_perdita"] += r
                st["chiusure"] += 1
                sh[k] = 0; avg[k] = 0
        if i in ordini:
            j = ordini[i]
            s = sig[j]
            O = np.where(np.isnan(p.OF[i]), 0.0, p.OF[i])
            E0 = cash + float(sh @ O)
            m = (p.idx[j].year, p.idx[j].month)
            if m in p.uni["uni"]:
                inuni, top = p.uni["uni"][m], p.uni["top"][m]
                A = s["ok"] & inuni & (O > 0)
                # per le tenute si accetta l'apertura mancante: O>0 solo per chi si compra; la tenuta usa solo s["ok"] & inuni
                Aten = s["ok"] & inuni
                nA = int(Aten.sum())
                ordine_rank = np.full(n, 10 ** 9)
                cand = np.flatnonzero(Aten)
                if len(cand):
                    o = cand[np.argsort(-s["S"][cand], kind="stable")]
                    ordine_rank[o] = np.arange(1, len(o) + 1)
                taglio = max(1, math.ceil(v["frazione"] * nA)) if nA else 0
                tenuta = Aten if v["caso"] else (Aten & (ordine_rank <= taglio))
                held = sh > 0
                vendi = held & ~tenuta
                indice_ok = bool(p.filtro[j]) if not np.isnan(p.spy_adj.iloc[j]) and not np.isnan(p.filtro[j]) else False
                if v["vendi_tutto"] and v["filtro"] and not indice_ok:
                    vendi = held.copy()
                rate = COMM + np.where(top, SCARTO_TOP, SCARTO_ALTRE) * scarto_x
                for k in np.flatnonzero(vendi):
                    ntl = sh[k] * O[k]
                    cr = (rate[k] + TASSA) * ntl
                    cash += ntl - cr; st["costi"] += cr; st["traffico"] += ntl
                    st["chiusure"] += 1
                    if log is not None: log.append((p.idx[i], p.simboli[k], "V", O[k]))
                    sh[k] = 0; avg[k] = 0
                held = sh > 0
                compra_ok = (indice_ok or not v["filtro"]) and not (v["vendi_tutto"] and v["filtro"] and not indice_ok)
                nuovi = np.array([], int)
                if compra_ok:
                    posti = v["K"] - int(held.sum())
                    if posti > 0:
                        if v["caso"]:
                            pool = np.flatnonzero(A & ~held)
                            if len(pool):
                                nuovi = rng.choice(pool, size=min(posti, len(pool)), replace=False)
                        else:
                            lim = min(v["K"], taglio)
                            primi = np.flatnonzero((ordine_rank <= lim) & A & ~held)
                            primi = primi[np.argsort(ordine_rank[primi])]
                            nuovi = primi[:posti]
                E1 = cash + float(sh @ O)
                ribil = (k_ord % 2 == 0)
                k_ord += 1
                insieme = np.flatnonzero(held)
                tgt_idx = np.concatenate([insieme, nuovi]).astype(int) if len(nuovi) else insieme
                if len(tgt_idx):
                    atr = s["atr"][tgt_idx]
                    if v["pesi"] == "rischio":
                        t = RISCHIO * E1 / atr
                    else:
                        t = np.full(len(tgt_idx), E1 / v["K"] if v["pesi"] == "uguali" else 0.0) / O[tgt_idx]
                    t = np.minimum(t, MAX_PESO * E1 / O[tgt_idx])
                    val = t * O[tgt_idx]
                    if val.sum() > E1:
                        t = t * (E1 / val.sum())
                    st["max_somma_pesi"] = max(st["max_somma_pesi"], float((t * O[tgt_idx]).sum() / E1))
                    if not ribil:
                        # solo i nuovi: i vecchi restano; quanto serve non supera i contanti
                        mask_nuovi = np.isin(tgt_idx, nuovi)
                        t = np.where(mask_nuovi, t, sh[tgt_idx])
                    delta = t - sh[tgt_idx]
                    # prima le vendite (riduzioni), poi gli acquisti
                    for q in np.flatnonzero(delta < 0):
                        k = tgt_idx[q]; ds = -delta[q]; ntl = ds * O[k]
                        cr = (rate[k] + TASSA) * ntl
                        cash += ntl - cr; st["costi"] += cr; st["traffico"] += ntl
                        sh[k] -= ds
                    acq = np.flatnonzero(delta > 0)
                    if len(acq):
                        need = float(sum(delta[q] * O[tgt_idx[q]] * (1 + rate[tgt_idx[q]]) for q in acq))
                        f = min(1.0, max(cash, 0.0) / need) if need > 0 else 1.0
                        for q in acq:
                            k = tgt_idx[q]; ds = delta[q] * f; ntl = ds * O[k]
                            cr = rate[k] * ntl
                            cash -= ntl + cr; st["costi"] += cr; st["traffico"] += ntl
                            avg[k] = (avg[k] * sh[k] + O[k] * ds) / (sh[k] + ds) if sh[k] + ds > 0 else 0.0
                            if sh[k] == 0:
                                st["acquisti"] += 1
                            sh[k] += ds
                            if log is not None: log.append((p.idx[i], p.simboli[k], "A", O[k]))
        e = cash + float(sh @ np.nan_to_num(p.CF[i]))
        rets[i] = e / eprev - 1.0
        eprev = e
        quota[i] = (e - cash) / e if e > 0 else 0.0
    ix = p.idx[prima:]
    r = pd.Series(rets[prima:], index=ix)
    st["quota_media"] = float(quota[prima:].mean())
    anni = (ix[-1] - ix[0]).days / 365.25
    st["giri_anno"] = st["chiusure"] / anni
    st["traffico_anno"] = st["traffico"] / anni
    return r, st


# ------------------------------------------------------------------ esame
def esame_variante(x: pd.Series, spy_r: pd.Series, c: pd.Series, tutti: list, sh_caso=None) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p7 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()}
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    neg = ex["esame"]["anni_non_positivi"]
    motivi = []
    if not m["annuo_somma"] > 0: motivi.append("oltre i contanti non positivo")
    if neg: motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T: motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if not p7 >= E.SOGLIA_PROBABILITA: motivi.append(f"probabilita' con sconto N=7 {p7:.2f} sotto 0,80")
    if not p_spy >= E.SOGLIA_PROBABILITA: motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f})")
    if m["sharpe"] < msp["sharpe"]: motivi.append(f"Sharpe {m['sharpe']:.2f} sotto lo SPY {msp['sharpe']:.2f}")
    return {"giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_oltre": m["annuo_composto"], "discesa_max": m["discesa_max"],
            "t_robusto": iv["t_robusto"], "giorni_efficaci": n_eff, "prob_sconto7": p7, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"],
            "prob_battere_spy": p_spy, "sharpe_spy": msp["sharpe"], "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"],
            "anni_non_positivi": neg, "motivi": motivi}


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
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: _f(riga.get(k, "")) for k in COLONNE})


def esegui(registra_righe: bool = True) -> dict:
    RIS.mkdir(parents=True, exist_ok=True)
    spy = carica_spy()
    P = carica_pannello()
    uni = carica_universo(list(P["Close"].columns), P["Close"].index)
    p = prepara(P, spy, uni)
    giorni = p.idx[p.idx >= pd.Timestamp(INIZIO)]
    c = contanti_giornalieri(spy.index)
    spy_r = spy["Adj Close"].pct_change().reindex(giorni)
    cw = c.reindex(giorni)
    ora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    cm = commit()
    ser, stt, errori = {}, {}, {}
    for v in ("V1", "V2", "V3", "V4", "V5", "V6"):
        try:
            ser[v], stt[v] = simula(p, VARIANTI[v], c)
            vault.controlla_serie(ser[v])
            ser[v].to_csv(RIS / f"serie_{v}.csv", header=["rendimento_netto"])
        except Exception as e:  # anche fallita si registra
            errori[v] = f"{type(e).__name__}: {e}"; traceback.print_exc()
            if registra_righe:
                registra({"ora_utc": ora, "prova": 111, "variante": v, "parametri": json.dumps(VARIANTI[v]), "impronta_parametri": impronta(VARIANTI[v]),
                          "scala_di_tempo": SCALA, "commit": cm, "seme": SEME, "esito": "fallita", "note": errori[v]})
    spy_r.to_csv(RIS / "serie_SPY.csv", header=["rendimento"])
    # V7: controllo a caso (200 estrazioni, seme 111)
    sh_caso, serie_caso = [], []
    try:
        figli = np.random.SeedSequence(SEME).spawn(N_CASO)
        for s_ in figli:
            r, _ = simula(p, VARIANTI["V7"], c, rng=np.random.default_rng(s_))
            sh_caso.append(E.sharpe(r - cw)); serie_caso.append(r)
        ser["V7"] = pd.concat(serie_caso, axis=1).mean(axis=1)   # media delle 200 serie, solo come serie di riferimento
        ser["V7"].to_csv(RIS / "serie_V7_media_200.csv", header=["rendimento_netto"])
    except Exception as e:
        errori["V7"] = f"{type(e).__name__}: {e}"; traceback.print_exc()
    p5, p50, p95 = (float(np.percentile(sh_caso, q)) for q in (5, 50, 95)) if sh_caso else (float("nan"),) * 3
    pd.Series(sh_caso, name="sharpe_oltre_contanti").to_csv(RIS / "sharpe_V7_200.csv")
    nomi = [v for v in ("V1", "V2", "V3", "V4", "V5", "V6") if v in ser]
    tutti = [{"sharpe": E.sharpe(ser[v] - cw), "giorni": len(ser[v])} for v in nomi] + ([{"sharpe": p50, "giorni": len(giorni)}] if sh_caso else [])
    ris = {v: esame_variante(ser[v], spy_r, c, tutti) for v in nomi}
    sh_spy = E.sharpe(spy_r - cw)
    # sensibilita': scarto raddoppiato sulla V1 (non e' una variante)
    r2, _ = simula(p, VARIANTI["V1"], c, scarto_x=2.0)
    sens = {"sharpe_V1_scarto_doppio": E.sharpe(r2 - cw)}
    # accanto
    accanto = {}
    for v in nomi:
        x = ser[v]
        accanto[v] = {"quota_media": stt[v]["quota_media"], "giri_posizioni_anno": stt[v]["giri_anno"], "traffico_portafoglio_anno": stt[v]["traffico_anno"],
                      "corr_spy": float(np.corrcoef(x.values, spy_r.reindex(x.index).values)[0, 1]),
                      "anno": {a: float((1 + x[x.index.year == a]).prod() - 1) for a in (2018, 2020, 2022)},
                      "usciti": stt[v]["usciti"], "usciti_con_danno": stt[v]["usciti_danno"], "perdita_media_usciti_danno":
                      (stt[v]["usciti_perdita"] / stt[v]["usciti_danno"] if stt[v]["usciti_danno"] else 0.0), "max_somma_pesi": stt[v]["max_somma_pesi"],
                      "costi_totali_su_capitale_iniziale": stt[v]["costi"]}
    accanto["SPY"] = {"anno": {a: float((1 + spy_r[spy_r.index.year == a]).prod() - 1) for a in (2018, 2020, 2022)}}
    # esito per variante secondo regole
    esiti = {}
    for v in nomi:
        mot = list(ris[v]["motivi"])
        if stt[v]["giri_anno"] > 300: mot.append(f"giri {stt[v]['giri_anno']:.0f} l'anno sopra 300")
        if v == "V1" and sh_caso and ris["V1"]["sharpe"] <= p95: mot.append(f"V1 sotto il 95 percentile del controllo a caso ({p95:.2f})")
        if v == "V1" and "V2" in ris and ris["V2"]["sharpe"] > ris["V1"]["sharpe"]: mot.append("V2 (senza filtro) meglio della V1")
        esiti[v] = mot
    ora_scrittura = ora
    if registra_righe:
        for v in nomi:
            r = ris[v]
            par = dict(VARIANTI[v], costi={"comm": COMM, "scarto_top100": SCARTO_TOP, "scarto_altre": SCARTO_ALTRE, "tassa": TASSA})
            registra({"ora_utc": ora_scrittura, "prova": 111, "variante": v, "parametri": json.dumps(par, ensure_ascii=False), "impronta_parametri": impronta(par),
                      "scala_di_tempo": SCALA, "commit": cm, "seme": SEME, "giorni": r["giorni"], "giri_posizioni_anno": stt[v]["giri_anno"],
                      "sharpe_oltre_contanti": r["sharpe"], "annuo_composto_oltre_contanti": r["annuo_composto_oltre"], "discesa_max": r["discesa_max"],
                      "t_robusto": r["t_robusto"], "prob_sconto7": r["prob_sconto7"], "prob_battere_spy": r["prob_battere_spy"],
                      "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"])), "sharpe_spy_stessi_giorni": sh_spy,
                      "esito": "calcolata", "note": " ; ".join(esiti[v]) + (" | non passa" if esiti[v] else " | passa l'esame")})
        par = dict(VARIANTI["V7"], estrazioni=N_CASO)
        registra({"ora_utc": ora_scrittura, "prova": 111, "variante": "V7", "parametri": json.dumps(par), "impronta_parametri": impronta(par), "scala_di_tempo": SCALA,
                  "commit": cm, "seme": SEME, "giorni": len(giorni), "sharpe_oltre_contanti": p50, "esito": "calcolata" if sh_caso else "fallita",
                  "note": f"Sharpe oltre i contanti delle {N_CASO} estrazioni: p5 {p5:.3f}, mediana {p50:.3f}, p95 {p95:.3f}; V1 {ris['V1']['sharpe']:.3f}" if sh_caso and "V1" in ris else errori.get("V7", "")})
    out = {"ris": ris, "esiti": esiti, "caso": {"p5": p5, "p50": p50, "p95": p95}, "sharpe_spy": sh_spy, "sens": sens, "accanto": accanto, "errori": errori}
    (RIS / "riepilogo.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = esegui(registra_righe="--prova" not in sys.argv)
    L = [f"SPY tenuto (oltre contanti, stessi giorni): Sharpe {o['sharpe_spy']:.2f}", f"V7 caso: p5 {o['caso']['p5']:.2f} p50 {o['caso']['p50']:.2f} p95 {o['caso']['p95']:.2f}"]
    for v, r in o["ris"].items():
        L.append(f"{v}: Sharpe {r['sharpe']:.2f} t {r['t_robusto']:.2f} anni neg {r['anni_non_positivi']} p7 {r['prob_sconto7']:.2f} pSPY {r['prob_battere_spy']:.2f} giri {o['accanto'][v]['giri_posizioni_anno']:.0f} | {' ; '.join(o['esiti'][v]) or 'passa'}")
    L.append(f"sensibilita' {o['sens']}  errori {o['errori']}")
    print("\n".join(L[:20]))
