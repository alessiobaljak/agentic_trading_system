"""Prova 97: inversione in giornata fra azioni (dalle 15:30 alla chiusura). Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_097.prova            # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_097.prova --prova    # come sopra senza registrare
    python3 -m stock.ricerca.prova_097.prova --poche    # solo per provare: 20 estrazioni del controllo, senza registrare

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
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
COMMIT_REGOLE = "(da REGOLE.md del 17/12/2026)"
INIZIO = "2016-01-04"
GIORNI = 252
COMM_M, COMM_L = 0.0005, 0.0002        # commissione per lato: a mercato / ordine limite (accanto)
SLIP_T, SLIP_S = 0.0002, 0.0001        # scarto di prezzo per lato: titoli / SPY
SEC = 0.0000206
PREST = {"2%": 0.02, "0%": 0.0, "3%": 0.03}
GAMBA = 0.5                            # ogni gamba pesa il 50% del conto (in pari in dollari)
MIN_TITOLI = 100
GAP_MAX = 0.10
FIN_BETA, MIN_BETA = 252, 120
SOGLIA_SPY = 0.01
SEME, N_CASO = 7, 1000
N_SCONTO, N_ALTRI = 10, {"N=6": 6, "N=94": 94}
SLOT_SEGNALE, SLOT_ENTRATA = 11, 12
SCALA = "giorni di borsa (righe di SPY.csv); segnale alle 15:30, entrata all'apertura della barra 12, uscita alla chiusura (V5: apertura del giorno dopo); conto su 252 giorni"
VARIANTI = {"V1": "quintili, uscita alla chiusura", "V2": "decili", "V3": "solo volume della mattina sopra la mediana dei 20 giorni prima",
            "V4": "solo giorni con SPY 9:30-15:30 mosso meno dell'1%", "V5": "come la 1, uscita all'apertura del giorno dopo",
            "V6": "controllo a caso: R mescolati fra le azioni di ogni giorno, 1000 estrazioni, seme 7"}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto10", "prob_N6", "prob_N94",
           "prob_battere_spy", "prob_battere_spy_con_sconto", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ dati
class Mondo:
    """Pannelli (giorni x simboli, simboli in ordine alfabetico) delle barre da 30 minuti e dei prezzi giornalieri."""

    def __init__(self):
        spy = pd.read_csv(dc.DATI / "SPY.csv", index_col=0, parse_dates=True)
        vault.controlla_serie(spy)
        spy = vault.taglia(spy)
        spy = spy[spy.index >= INIZIO]
        self.cal = spy.index
        self.spy_r = spy["Adj Close"].pct_change()                       # SPY tenuto, chiusura aggiustata su chiusura aggiustata
        cal = self.cal
        parti = []
        for pre, slots in (("p14", (1, 7, SLOT_ENTRATA)), ("p97", (0, SLOT_SEGNALE))):
            for f in sorted(dc.DATI.glob(f"{pre}_20??-??.csv.gz")):
                if int(f.name[4:8]) > 2024:                               # periodo chiuso: i file del 2025 in poi non si aprono
                    continue
                d = pd.read_csv(f, parse_dates=["giorno"], dtype={"simbolo": str}, keep_default_na=False)
                parti.append(d[d["slot"].isin(slots)])
        d = pd.concat(parti, ignore_index=True).drop_duplicates(["simbolo", "giorno", "slot"])
        vault.controlla_serie(d.set_index("giorno"))
        d = vault.taglia(d.set_index("giorno")).reset_index()
        self.simboli = sorted(d["simbolo"].unique())
        pv = lambda x, col: x.pivot(index="giorno", columns="simbolo", values=col).reindex(index=cal, columns=self.simboli)
        s0, s11, s12 = d[d["slot"] == 0], d[d["slot"] == SLOT_SEGNALE], d[d["slot"] == SLOT_ENTRATA]
        self.O0, self.C11 = pv(s0, "Open").to_numpy(float), pv(s11, "Close").to_numpy(float)
        self.O12, self.C12 = pv(s12, "Open").to_numpy(float), pv(s12, "Close").to_numpy(float)
        mat = d[d["slot"].isin((0, 1, 7, SLOT_SEGNALE))].groupby(["giorno", "simbolo"])["Volume"].sum().rename("v").reset_index()
        self.VM = pv(mat, "v")                                           # volume della mattina (slot 0-11)
        g = dc.giornalieri_universo(500)
        vault.controlla_serie(g.set_index("ora"))
        g = vault.taglia(g.set_index("ora")).reset_index()
        cl = g.pivot(index="ora", columns="simbolo", values="Close").reindex(index=cal, columns=self.simboli)
        op = g.pivot(index="ora", columns="simbolo", values="Open").reindex(index=cal, columns=self.simboli)
        self.PREV = cl.shift(1).to_numpy(float)
        self.OPEN_DOPO = op.shift(-1).to_numpy(float)
        # beta a 252 giorni (giorni prima), minimo 120; altrimenti 1
        r = cl.pct_change(fill_method=None)
        rs = self.spy_r.reindex(cal)
        cov = r.rolling(FIN_BETA, min_periods=MIN_BETA).cov(rs)
        var = rs.rolling(FIN_BETA, min_periods=MIN_BETA).var()
        self.BETA = cov.div(var, axis=0).shift(1).fillna(1.0).to_numpy(float)
        # universo del mese (dal mese prima)
        u = dc.universo_mensile(500)
        u = u[u["mese"] <= vault.FINE_SVILUPPO]
        mese = pd.PeriodIndex(cal, freq="M").to_timestamp()
        col = {s: i for i, s in enumerate(self.simboli)}
        ins = np.zeros((len(cal), len(self.simboli)), bool)
        riga_mese = {m: np.flatnonzero(mese == m) for m in u["mese"].unique()}
        for m, gr in u.groupby("mese"):
            ii = [col[s] for s in gr["simbolo"] if s in col]
            if len(riga_mese.get(m, [])) and ii:
                ins[np.ix_(riga_mese[m], ii)] = True
        self.INS = ins
        tit = dc.elenco_titoli().set_index("simbolo")
        self.VEND = np.array([bool(tit["vendibile_scoperto"].get(s, False)) for s in self.simboli])
        # SPY a 30 minuti e giornaliero (in cache, nessuno scarico)
        sp = dc.barre_alpaca("SPY", "30Min", "2016-01-01", "2024-12-31")
        minuti = sp.index.hour * 60 + sp.index.minute - 570
        giorno = sp.index.tz_localize(None).normalize()
        pick = lambda slot, c: pd.Series(sp[c].to_numpy()[minuti == slot * 30], index=giorno[minuti == slot * 30]).reindex(cal)
        self.sp_o0, self.sp_c11 = pick(0, "Open"), pick(SLOT_SEGNALE, "Close")
        self.sp_o12, self.sp_c12 = pick(SLOT_ENTRATA, "Open").to_numpy(float), pick(SLOT_ENTRATA, "Close").to_numpy(float)
        sd = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
        sd.index = sd.index.tz_localize(None).normalize()
        self.sp_open_dopo = sd["Open"].reindex(cal).shift(-1).to_numpy(float)
        self.n = len(cal)


# ------------------------------------------------------------------ cuore: scelta dei titoli (usa solo barre fino allo slot 11)
def seleziona(R: np.ndarray, elig: np.ndarray, q: int, casuale: np.ndarray | None = None):
    """R, elig: (giorni, simboli). Ritorna (lunghi, corti) booleani: i n//q con R piu' basso (lunghi) e piu' alto (corti) fra i validi del giorno.
    Parita': ordine alfabetico (ordinamento stabile; i simboli sono in ordine alfabetico). Giorni con meno di MIN_TITOLI validi: nessuno.
    casuale: chiavi casuali al posto di R (controllo a caso: equivale a mescolare i R)."""
    n = elig.sum(1)
    nq = np.where(n >= MIN_TITOLI, n // q, 0)
    chiave = np.where(elig, R if casuale is None else casuale, np.inf)
    ordine = np.argsort(chiave, axis=1, kind="stable")
    rango = np.empty_like(ordine)
    np.put_along_axis(rango, ordine, np.arange(chiave.shape[1])[None, :].repeat(chiave.shape[0], 0), axis=1)
    lunghi = (rango < nq[:, None]) & elig
    corti = (rango >= (n - nq)[:, None]) & (rango < n[:, None]) & elig & (nq[:, None] > 0)
    return lunghi, corti


def portafoglio(M: Mondo, lunghi, corti, uscita_dopo: bool, giorno_ok: np.ndarray | None = None) -> pd.DataFrame:
    """Guadagno lordo e costi giornalieri sul conto, dalle gambe. uscita_dopo: uscita all'apertura del giorno dopo."""
    uscita = M.OPEN_DOPO if uscita_dopo else M.C12
    sp_usc = M.sp_open_dopo if uscita_dopo else M.sp_c12
    pos = np.isfinite(M.O12) & (M.O12 > 0) & np.isfinite(uscita) & (uscita > 0)
    if giorno_ok is not None:
        lunghi, corti = lunghi & giorno_ok[:, None], corti & giorno_ok[:, None]
    L = lunghi & pos
    S = corti & pos & M.VEND[None, :]
    nl, ns = L.sum(1), S.sum(1)
    wl = np.where(nl > 0, GAMBA / np.maximum(nl, 1), 0.0)
    ws = np.where(ns > 0, GAMBA / np.maximum(ns, 1), 0.0)
    with np.errstate(divide="ignore", invalid="ignore"):
        ret = np.where(pos, uscita / M.O12 - 1.0, 0.0)
    lordo_t = wl * (ret * L).sum(1) - ws * (ret * S).sum(1)
    beta = np.nan_to_num(M.BETA, nan=1.0)
    esp = wl * (beta * L).sum(1) - ws * (beta * S).sum(1)               # beta netto dei titoli (frazione del conto)
    sp_ok = np.isfinite(M.sp_o12) & np.isfinite(sp_usc) & (M.sp_o12 > 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        r_spy = np.where(sp_ok, sp_usc / M.sp_o12 - 1.0, 0.0)
    h = np.where(sp_ok, -esp, 0.0)                                        # posizione SPY: opposta al beta netto
    lordo = lordo_t + h * r_spy
    lordo_spy_solo = h * r_spy
    vt = wl * nl + ws * ns                                                # valore dei titoli scambiati
    vend = ws * ns + wl * nl                                              # vendite titoli: corti all'entrata, lunghi all'uscita
    costo = {}
    for nome, comm in (("m", COMM_M), ("l", COMM_L)):
        costo[nome] = 2 * (comm + SLIP_T) * vt + SEC * vend + np.abs(h) * (2 * (COMM_M * 0 + comm + SLIP_S) + SEC)
    pres = {k: (ws * ns * v + np.where(h < 0, -h, 0.0) * v) / GIORNI for k, v in PREST.items()}
    return pd.DataFrame({"lordo": lordo, "lordo_titoli": lordo_t, "lordo_spy": lordo_spy_solo, "costo_m": costo["m"], "costo_l": costo["l"],
                         "prest_2": pres["2%"], "prest_0": pres["0%"], "prest_3": pres["3%"], "n_lunghi": nl, "n_corti": ns, "esp_beta": esp,
                         "valore": vt}, index=M.cal)


def base_variante(M: Mondo, v: str):
    R = M.C11 / M.O0 - 1.0
    ok_sig = np.isfinite(R) & (M.O0 > 0) & (M.C11 > 0) & np.isfinite(M.PREV) & (M.PREV > 0)
    gap = np.where(ok_sig, M.O0 / M.PREV - 1.0, np.nan)
    elig = M.INS & ok_sig & (np.abs(gap) <= GAP_MAX)
    giorno_ok = None
    if v == "V3":
        med = M.VM.rolling(20, min_periods=15).median().shift(1).to_numpy(float)
        elig = elig & (M.VM.to_numpy(float) > med)
    if v == "V4":
        mossa = (M.sp_c11 / M.sp_o0 - 1.0).to_numpy(float)
        giorno_ok = np.isfinite(mossa) & (np.abs(mossa) < SOGLIA_SPY)
    q = 10 if v == "V2" else 5
    return np.nan_to_num(R, nan=0.0), elig, q, giorno_ok


def serie_variante(M: Mondo, v: str) -> pd.DataFrame:
    R, elig, q, giorno_ok = base_variante(M, v)
    L, S = seleziona(R, elig, q)
    d = portafoglio(M, L, S, uscita_dopo=(v == "V5"), giorno_ok=giorno_ok)
    d = d.iloc[1:]
    return d.iloc[:-1] if v == "V5" else d


# ------------------------------------------------------------------ esame
def sconto_e_confronto(nome, x, c, spy_r, tutti) -> dict:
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
    tot = (1 + x).prod() ** (GIORNI / len(x)) - 1
    xo, so = x - c.reindex(x.index), spy_r.reindex(x.index) - c.reindex(x.index)
    beta = float(np.cov(xo, so)[0, 1] / np.var(so, ddof=1))
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": float(tot), "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "volatilita": m["volatilita"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"],
            "giorni_efficaci": n_eff, "prob_sconto10": p10, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"], "prob_battere_spy": p_spy,
            "prob_battere_spy_con_sconto": p_spy_s, "soglia_sconto": sconto, "sharpe_spy": msp["sharpe"], "annuo_composto_spy_oltre": msp["annuo_composto"],
            "discesa_spy": msp["discesa_max"], "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": neg,
            "beta_spy": beta, "motivi": motivi, "passa": not motivi}


def misure_xo(x_netto: pd.Series) -> dict:
    m = E.misure(x_netto)
    return {"sharpe": m["sharpe"], "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"]}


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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 97, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": seme}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]),
            "prob_sconto10": _f(r["prob_sconto10"]), "prob_N6": _f(r["prob_altri_N"]["N=6"]), "prob_N94": _f(r["prob_altri_N"]["N=94"]),
            "prob_battere_spy": _f(r["prob_battere_spy"]), "prob_battere_spy_con_sconto": _f(r["prob_battere_spy_con_sconto"]),
            "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True, n_caso: int = N_CASO):
    RIS.mkdir(exist_ok=True)
    M = Mondo()
    cal = M.cal
    c_all = contanti_giornalieri(cal)
    vault.controlla_serie(c_all)
    spy_r = M.spy_r.iloc[1:]
    sim, errori = {}, {}
    for v in ("V1", "V2", "V3", "V4", "V5"):
        try:
            sim[v] = serie_variante(M, v)
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    fin = [v for v in sim]
    netto = lambda d, cost="m", pr="2": d["lordo"] - d["costo_" + cost] - d["prest_" + pr]
    # controllo a caso (seme 7)
    caso = None
    try:
        rng = np.random.default_rng(SEME)
        R, elig, q, _ = base_variante(M, "V1")
        sh_caso = np.empty(n_caso)
        for k in range(n_caso):
            chiave = rng.random(R.shape, dtype=np.float32)
            L, S = seleziona(R, elig, q, casuale=chiave)
            d = portafoglio(M, L, S, uscita_dopo=False).iloc[1:]
            sh_caso[k] = E.sharpe(netto(d))
        sh = {v: E.sharpe(netto(sim[v])) for v in fin}
        p95 = float(np.percentile(sh_caso, 95))
        caso = {"mediana": float(np.median(sh_caso)), "p5": float(np.percentile(sh_caso, 5)), "p95": p95, "min": float(sh_caso.min()), "max": float(sh_caso.max()),
                "sharpe": sh, "rango": {v: float((sh_caso < s).mean()) for v, s in sh.items()}, "estrazioni": n_caso,
                "migliore_1_5": max(sh, key=sh.get), "migliore_sopra_p95": bool(max(sh.values()) > p95)}
        pd.DataFrame({"sharpe_oltre_contanti": sh_caso}).to_csv(RIS / "controllo_a_caso.csv", index_label="estrazione")
    except Exception as e:
        errori["V6"] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    tutti = [{"sharpe": E.sharpe(netto(sim[v])), "giorni": len(sim[v])} for v in fin]
    ris, accanto = {}, {}
    for v in fin:
        try:
            d = sim[v]
            c_v = c_all.reindex(d.index)
            x = c_v + netto(d)
            ris[v] = sconto_e_confronto(v, x, c_v, spy_r, tutti)
            if caso and v == caso["migliore_1_5"] and not caso["migliore_sopra_p95"]:
                ris[v]["motivi"].append(f"la migliore fra 1 e 5 ({v}) non supera il 95 percentile del controllo ({ris[v]['sharpe']:.2f} contro {caso['p95']:.2f})")
                ris[v]["passa"] = False
            ris[v]["controllo_p95"] = caso["p95"] if caso else None
            ris[v]["rango_controllo"] = caso["rango"][v] if caso else None
            # lordo contro costi, ordine limite, prestito, anni critici
            spy_o = spy_r.reindex(d.index) - c_v
            ann = lambda s: float(s.mean() * GIORNI)
            costi = d["costo_m"] + d["prest_2"]
            accanto[v] = {
                "operazioni_titoli": int((d["n_lunghi"] + d["n_corti"]).sum()), "giorni_operativi": int(((d["n_lunghi"] + d["n_corti"]) > 0).sum()),
                "titoli_medi_per_gamba": float(d.loc[d["n_lunghi"] > 0, "n_lunghi"].mean()),
                "lordo_sharpe": E.sharpe(d["lordo"]), "lordo_annuo_somma": ann(d["lordo"]), "lordo_solo_titoli_annuo": ann(d["lordo_titoli"]),
                "costo_annuo": ann(d["costo_m"]), "prestito_annuo": ann(d["prest_2"]), "costo_bp_giorno": float(costi.mean() * 1e4),
                "costo_medio_bp_per_valore": float(d["costo_m"].sum() / d["valore"].sum() * 1e4) if d["valore"].sum() > 0 else float("nan"),
                "lordo_bp_per_valore": float(d["lordo_titoli"].sum() / d["valore"].sum() * 1e4) if d["valore"].sum() > 0 else float("nan"),
                "limite": misure_xo(netto(d, "l")), "prestito_0": misure_xo(netto(d, "m", "0")), "prestito_3": misure_xo(netto(d, "m", "3")),
                "per_anno": {int(a): {"lordo": float(g["lordo"].sum()), "costi": float((g["costo_m"] + g["prest_2"]).sum()), "netto": float(netto(g).sum())}
                             for a, g in d.groupby(d.index.year)},
                "anni_2018_2020_2022": {y: {"variante": float((1 + netto(d)[d.index.year == y]).prod() - 1), "spy": float((1 + spy_o[spy_o.index.year == y]).prod() - 1)}
                                        for y in (2018, 2020, 2022)},
                "beta_netto_medio_titoli": float(d["esp_beta"].mean())}
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # correlazione con le serie delle prove 4 e 14 (solo lettura, accanto)
    corr = {}
    for nome, f, col in (("prova_4", QUI.parent / "prova_004/risultati/variante1_giornaliero.csv", "rendimento"),
                         ("prova_14", QUI.parent / "prova_014/risultati/serie_variante_1.csv", "netto")):
        try:
            a = pd.read_csv(f, index_col=0, parse_dates=True)[col]
            a = vault.taglia(a)
            b = netto(sim["V1"])
            j = pd.concat([a, b], axis=1, join="inner").dropna()
            corr[nome] = {"correlazione": float(j.corr().iloc[0, 1]), "giorni": len(j)}
        except Exception as e:
            corr[nome] = {"errore": repr(e)}
    ser = pd.DataFrame(index=cal[1:])
    for v in fin:
        ser[f"oltre_contanti_{v}"] = netto(sim[v])
        ser[f"lordo_{v}"] = sim[v]["lordo"]
        ser[f"costo_{v}"] = sim[v]["costo_m"] + sim[v]["prest_2"]
    ser["SPY_tenuto_oltre_contanti"] = spy_r - c_all.reindex(spy_r.index)
    ser["contanti"] = c_all.reindex(spy_r.index)
    vault.controlla_serie(ser)
    ser.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    controlli = {"giorni": len(cal), "simboli": len(M.simboli), "ultimo_giorno": str(cal[-1].date()),
                 "giorni_con_barre_slot12": int((np.isfinite(M.O12).sum(1) > 50).sum()),
                 "rendimenti_slot12_oltre_50pct": int((np.abs(M.C12 / M.O12 - 1) > 0.5).sum()),
                 "mediana_rapporto_apertura_giornaliera_su_slot0": float(np.nanmedian(M.PREV[1:] / M.O0[1:])),
                 "giorni_con_titoli_validi_sotto_100": int((base_variante(M, "V1")[1].sum(1) < MIN_TITOLI).sum())}
    (RIS / "varianti.json").write_text(json.dumps({"risultati": ris, "caso": caso, "accanto": accanto, "correlazioni": corr, "controlli": controlli, "errori": errori},
                                                   indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    for v in VARIANTI:
        par = {"descrizione": VARIANTI[v], "commissione": COMM_M, "scarto_titoli": SLIP_T, "scarto_spy": SLIP_S, "sec_vendite": SEC, "prestito": PREST["2%"],
               "gamba": GAMBA, "N_sconto": N_SCONTO, "seme": SEME}
        if v == "V6":
            if caso is None:
                if registrare:
                    registra(riga_da(v, par, None, 0, errore=errori.get("V6", "?")))
                continue
            rg = {"giorni": len(cal) - 1, "sharpe": caso["mediana"], "annuo_composto_oltre": float("nan"), "annuo_composto_conto": float("nan"),
                  "discesa_max": float("nan"), "t_robusto": float("nan"), "prob_sconto10": float("nan"), "prob_altri_N": {"N=6": float("nan"), "N=94": float("nan")},
                  "prob_battere_spy": float("nan"), "prob_battere_spy_con_sconto": float("nan"), "anni_non_positivi": [], "motivi": [], "passa": False}
            nota = (f"Sharpe mediano delle {n_caso} estrazioni; p5 {caso['p5']:.3f}; p95 {caso['p95']:.3f}; min {caso['min']:.3f}; max {caso['max']:.3f}; "
                    + "; ".join(f"{k} rango {r:.3f}" for k, r in caso["rango"].items()))
            if registrare:
                registra(riga_da(v, par, rg, 0, seme=str(SEME), controllo=True, note=nota))
        elif v in ris:
            if registrare:
                a = accanto[v]
                note = f"limite Sharpe {a['limite']['sharpe']:.2f}; prestito 0% {a['prestito_0']['sharpe']:.2f}, 3% {a['prestito_3']['sharpe']:.2f}; lordo Sharpe {a['lordo_sharpe']:.2f}"
                registra(riga_da(v, par, ris[v], a["operazioni_titoli"], note=note))
        elif registrare:
            registra(riga_da(v, par, None, 0, errore=errori.get(v, "?")))
    for v, rs in ris.items():
        a = accanto[v]
        print(f"{v}: sharpe {rs['sharpe']:.2f} (lordo {a['lordo_sharpe']:.2f}) annuo oltre {rs['annuo_composto_oltre']*100:.1f}% dd {rs['discesa_max']*100:.0f}% t {rs['t_robusto']:.2f} "
              f"p10 {rs['prob_sconto10']:.2f} spy {rs['prob_battere_spy']:.2f}/{rs['prob_battere_spy_con_sconto']:.2f} neg {rs['anni_non_positivi']} {'passa' if rs['passa'] else 'no'}")
    if ris:
        r0 = ris[next(iter(ris))]
        print(f"SPY: sharpe {r0['sharpe_spy']:.2f} annuo oltre {r0['annuo_composto_spy_oltre']*100:.1f}% dd {r0['discesa_spy']*100:.0f}%")
    if caso:
        print(f"caso ({n_caso}): mediana {caso['mediana']:.2f} p95 {caso['p95']:.2f} rango {({k: round(r, 2) for k, r in caso['rango'].items()})}")
    print("errori", errori)


if __name__ == "__main__":
    poche = "--poche" in sys.argv
    principale(registrare=not ("--prova" in sys.argv or poche), n_caso=20 if poche else N_CASO)
