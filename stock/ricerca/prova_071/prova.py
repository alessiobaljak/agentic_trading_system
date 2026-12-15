"""Prova 71: fondi chiusi quotati a sconto insolito sul NAV, coperti con SPY e AGG (regole: REGOLE.md; letture: VERIFICA.md).

    python3 -m stock.ricerca.prova_071.prova            # 6 varianti, registrate in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_071.prova --prova    # come sopra senza registrare
Nessun caso casuale: nessun seme. Dati fino al 31/12/2024 (vault). Rendimenti sui prezzi «aggiustati» (distribuzioni reinvestite).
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
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

QUI = Path(__file__).parent
DATI = QUI.parent / "dati" / "p71"
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
COMMIT_REGOLE = "8ddff89"
CAPITALE = 100_000.0
INIZIO = "2016-01-04"
FINESTRA, MIN_VALIDI = 252, 240
PESO, MAX_FONDI = 0.05, 20
PREZZO_MIN, VALORE_MIN, FINESTRA_VALORE = 5.0, 1_000_000.0, 60
COMMISSIONE = 0.0005
SCARTO_BASE, SCARTO_COP = 0.0010, 0.0002        # scarto per lato sui fondi chiusi; costo per lato su SPY e AGG (tutto compreso)
PRESTITO = 0.003
SEC = 20.60 / 1_000_000
BETA_MIN, BETA_MAX, MIN_RIGHE_BETA = -0.5, 1.5, 200
CORR_MIN = 0.10
N_SCONTO = 8
N_ALTRI = {"N=6": 6, "N=75": 75}
SCALA = "giorni di borsa; segnale alla chiusura di t, ordine all'apertura di t+1; z su 252 giorni; copertura ogni lunedi; conto su 252 giorni"
# livelli di costo (scarto sui fondi, scarto di copertura): base e sensibilita'
LIVELLI = {"base": (0.0010, 0.0002), "scarto_005": (0.0005, 0.0002), "scarto_020": (0.0020, 0.0002), "scarto_025": (0.0025, 0.0002),
           "scarti_raddoppiati": (0.0020, 0.0004)}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni",
           "operazioni", "fondi_universo", "sharpe_oltre_contanti", "annuo_composto_conto", "annuo_composto_oltre_contanti", "discesa_max", "t_robusto",
           "giorni_efficaci_tetto", "prob_sconto8", "prob_N6", "prob_N75", "prob_senza_sconto", "prob_battere_copertura_tenuta", "prob_battere_spy",
           "prob_battere_paniere_non_coperto", "anni_non_positivi", "marzo2020", "anno_2022", "anno_2018", "correlazione_spy",
           "sharpe_scarto025", "annuo_composto_scarto025", "t_scarto025", "prob_sconto8_scarto025", "prob_spy_scarto025", "esito_scarto025", "esito", "note"]

# nome -> (Z, Zu, H, coperta, assoluto, modo)
VARIANTI = {
    "V1": (-2.0, 0.0, 126, True, False, "segnale"),
    "V2": (-2.0, 0.0, 126, False, False, "segnale"),
    "V3": (-1.5, 0.0, 126, True, False, "segnale"),
    "V4": (-1.0, 0.0, 126, True, True, "segnale"),
    "V5": (-2.0, -0.5, 63, True, False, "segnale"),
    "V6": (None, None, None, True, False, "controllo"),
}
# controllo senza copertura (confronto 3 per la variante 2): non e' una variante, non conta in N
PANIERE_NON_COPERTO = (None, None, None, False, False, "controllo")


# ------------------------------------------------------------------ dati
class Dati:
    """Matrici giorni x fondi (NaN dove manca). O, C = apertura e chiusura aggiustate (distribuzioni reinvestite); CR = chiusura non aggiustata
    del prezzo; NR = chiusura non aggiustata del NAV; NA = chiusura aggiustata del NAV; V = volume. SO, SC, AO, AC = SPY e AGG aggiustati."""


def costruisci(date, prezzi: dict, navs: dict, spy: pd.DataFrame, agg: pd.DataFrame, c: pd.Series, spostamento: int | None = None) -> Dati:
    """prezzi/navs: {simbolo: DataFrame(Open, Close, AdjClose, Volume)}; spy/agg: DataFrame(Open, Close, AdjClose) con indice = date.
    spostamento: giorni di spostamento del NAV (se None si misura una volta per tutti i fondi)."""
    D = Dati()
    D.date = pd.DatetimeIndex(date)
    D.n = len(D.date)
    D.fondi = sorted(set(prezzi) & set(navs))
    D.F = len(D.fondi)
    ix = D.date

    def mat(dic, col):
        return pd.DataFrame({s: dic[s][col].reindex(ix) for s in D.fondi}, index=ix)
    P_open, P_close, P_adj, P_vol = (mat(prezzi, k) for k in ("Open", "Close", "AdjClose", "Volume"))
    N_close, N_adj = mat(navs, "Close"), mat(navs, "AdjClose")
    f = P_adj / P_close
    D.O = (P_open * f)
    D.C = P_adj
    D.CR = P_close
    D.V = P_vol
    # spostamento del NAV scelto UNA volta per tutti: ritardi -1, 0, +1 della correlazione mediana fra rendimento del NAV e del prezzo
    D.corr_ritardi = {}
    rp, rn = P_adj.pct_change(fill_method=None), N_adj.pct_change(fill_method=None)
    per_fondo = {}
    for k in (-1, 0, 1):
        cc = rn.shift(-k).corrwith(rp)           # rendimento del NAV a t+k contro il prezzo a t
        per_fondo[k] = cc
        D.corr_ritardi[k] = float(cc.median())
    if spostamento is None:
        spostamento = max(D.corr_ritardi, key=lambda k: D.corr_ritardi[k])
    D.spostamento = int(spostamento)
    D.corr_nav_prezzo = per_fondo[0] if D.spostamento == 0 else rn.shift(-D.spostamento).corrwith(rp)
    NR, NA = N_close.shift(-D.spostamento), N_adj.shift(-D.spostamento)
    D.NR, D.NA = NR, NA
    s = D.CR / NR - 1.0
    s = s.where(s.abs() <= 0.60)
    D.sconto = s
    D.RN = NA.pct_change(fill_method=None)
    m = s.rolling(FINESTRA, min_periods=MIN_VALIDI).mean()
    sd = s.rolling(FINESTRA, min_periods=MIN_VALIDI).std()
    z = (s - m) / sd.where(sd > 0)
    eta = s.notna().cumsum()
    D.z = z.where(eta >= FINESTRA)
    valore = (D.CR * D.V)
    liq = valore.rolling(FINESTRA_VALORE, min_periods=40).median()
    D.universo = (D.z.notna() & (D.CR >= PREZZO_MIN) & (liq >= VALORE_MIN)).to_numpy()
    for nome, df in (("SO", spy["Open"] * spy["AdjClose"] / spy["Close"]), ("SC", spy["AdjClose"]), ("AO", agg["Open"] * agg["AdjClose"] / agg["Close"]), ("AC", agg["AdjClose"])):
        setattr(D, nome, df.reindex(ix).ffill().to_numpy(float))
    D.rs = pd.Series(D.SC, index=ix).pct_change().to_numpy(float)
    D.ra = pd.Series(D.AC, index=ix).pct_change().to_numpy(float)
    D.c = c.reindex(ix).fillna(0.0).to_numpy(float)
    D.arr = {k: getattr(D, k).to_numpy(float) for k in ("O", "C", "CR", "z", "sconto", "RN", "NA")}
    D.arr["Cf"] = D.C.ffill().to_numpy(float)
    D.ultimo = np.array([int(np.flatnonzero(np.isfinite(D.arr["C"][:, j]))[-1]) if np.isfinite(D.arr["C"][:, j]).any() else -1 for j in range(D.F)])
    D.cache_beta = {}
    return D


def beta_fondo(D: Dati, j: int, i: int) -> tuple[float, float]:
    """Beta del NAV verso SPY e AGG con le sole righe fino a i compreso (ultimi 252 giorni), limitati a [-0,5; 1,5]."""
    k = (j, i)
    if k in D.cache_beta:
        return D.cache_beta[k]
    a = max(1, i - FINESTRA + 1)
    y, xs, xa = D.arr["RN"][a:i + 1, j], D.rs[a:i + 1], D.ra[a:i + 1]
    ok = np.isfinite(y) & np.isfinite(xs) & np.isfinite(xa)
    if ok.sum() < MIN_RIGHE_BETA:
        r = (0.0, 0.0)
    else:
        X = np.column_stack([np.ones(ok.sum()), xs[ok], xa[ok]])
        b = np.linalg.lstsq(X, y[ok], rcond=None)[0]
        r = (float(np.clip(b[1], BETA_MIN, BETA_MAX)), float(np.clip(b[2], BETA_MIN, BETA_MAX)))
    D.cache_beta[k] = r
    return r


def lunedi(D: Dati, d: int) -> bool:
    """Primo giorno di borsa della settimana (ricalcolo della copertura)."""
    return d == 0 or D.date[d].isocalendar()[:2] != D.date[d - 1].isocalendar()[:2]


def primo_del_mese(D: Dati, d: int) -> bool:
    return d == 0 or D.date[d].month != D.date[d - 1].month


# ------------------------------------------------------------------ simulazione
def simula(D: Dati, cfg: tuple, scarto: float = SCARTO_BASE, scarto_cop: float = SCARTO_COP) -> dict:
    Z, Zu, H, coperta, assoluto, modo = cfg
    cf = COMMISSIONE + scarto            # costo per lato sui fondi
    cc = scarto_cop                      # costo per lato sulla copertura
    A = D.arr
    i0 = int(np.searchsorted(D.date.values, np.datetime64(INIZIO)))
    K = CAPITALE
    pos = {}                             # j -> dict(n, e, bs, ba, z, sconto, nav0, p0, k0)
    s_spy = s_agg = 0.0
    ops = []
    eq = np.full(D.n, np.nan)
    eq[i0 - 1] = CAPITALE
    comp = {k: np.zeros(D.n) for k in ("prezzo", "nav", "copertura", "costi", "interessi")}   # prezzo = residuo, calcolato alla fine
    in_pos = np.zeros(D.n)
    attesa_uscita, attesa_entrata = {}, []
    univ_giorni = []
    saltate = 0

    Cf = A["Cf"]

    def val(j, d):
        return Cf[d, j]

    def chiudi(j, d, prezzo_exec, motivo, quando):
        nonlocal K
        p = pos.pop(j)
        incasso = p["n"] * prezzo_exec * (1 - cf) - p["n"] * prezzo_exec * SEC
        K += incasso
        comp["costi"][d] -= p["n"] * prezzo_exec * (cf + SEC)
        rn = A["NA"][d - 1 if quando == "apertura" else d, j] / p["nav0"] - 1 if np.isfinite(p["nav0"]) else np.nan
        ops.append({"fondo": D.fondi[j], "ingresso": D.date[p["e"]].date(), "uscita": D.date[d].date(), "motivo": motivo, "giorni": d - p["e"] + 1,
                    "z_entrata": round(p["z"], 3), "sconto_entrata": round(p["sconto"], 4), "sconto_uscita": round(float(A["sconto"][d - 1 if quando == "apertura" else d, j]), 4)
                    if np.isfinite(A["sconto"][d - 1 if quando == "apertura" else d, j]) else np.nan,
                    "rend_prezzo_lordo": prezzo_exec / p["p0"] - 1, "rend_nav": rn, "pnl_fondo_netto": p["n"] * prezzo_exec * (1 - cf - SEC) - p["n"] * p["p0"] * (1 + cf)})

    def ricopri(d, prezzo_spy, prezzo_agg, valore_pos, costo_quota=1.0):
        """Porta la copertura (aggregata) al valore beta x valore del fondo; costo 0,02% per lato sul valore scambiato; tassa SEC sul venduto."""
        nonlocal K, s_spy, s_agg
        if not coperta:
            return
        t_s = -sum(p["bs"] * valore_pos[j] for j, p in pos.items()) / prezzo_spy
        t_a = -sum(p["ba"] * valore_pos[j] for j, p in pos.items()) / prezzo_agg
        for nome, tgt, px in (("s", t_s, prezzo_spy), ("a", t_a, prezzo_agg)):
            cur = s_spy if nome == "s" else s_agg
            dv = (tgt - cur) * px
            K -= abs(dv) * cc + (abs(dv) * SEC if dv < 0 else 0.0)
            comp["costi"][d] -= abs(dv) * cc + (abs(dv) * SEC if dv < 0 else 0.0)
            if nome == "s":
                s_spy = tgt
            else:
                s_agg = tgt

    for d in range(i0, D.n):
        K_prima = eq[d - 1]
        interesse = K * D.c[d]
        K += interesse
        comp["interessi"][d] += interesse
        prestito = PRESTITO / 252 * (-(s_spy * D.SC[d - 1] + s_agg * D.AC[d - 1]))
        K -= prestito
        comp["costi"][d] -= prestito
        drift = s_spy * (D.SO[d] - D.SC[d - 1]) + s_agg * (D.AO[d] - D.AC[d - 1])
        K += drift
        comp["copertura"][d] += drift
        cambiato = False
        # --- fondi finiti: venduti all'apertura al loro ultimo prezzo
        for j in list(pos):
            if d > D.ultimo[j] and D.ultimo[j] >= 0:
                chiudi(j, d, A["C"][D.ultimo[j], j], "fine dei dati", "apertura"); cambiato = True
        # --- uscite decise ieri alla chiusura (z), all'apertura di oggi
        for j in list(attesa_uscita):
            if j not in pos:
                attesa_uscita.pop(j); continue
            o = A["O"][d, j]
            if not np.isfinite(o):
                continue                       # nessun prezzo oggi: resta in attesa
            chiudi(j, d, o, "z", "apertura"); attesa_uscita.pop(j); cambiato = True
        # --- entrate decise ieri alla chiusura, all'apertura di oggi
        if modo == "segnale":
            for j, zz, sc in attesa_entrata:
                o = A["O"][d, j]
                if j in pos or len(pos) >= MAX_FONDI or not np.isfinite(o) or o <= 0:
                    saltate += 1; continue
                capitale = eq[d - 1]
                n = PESO * capitale / val(j, d - 1)
                K -= n * o * (1 + cf)
                comp["costi"][d] -= n * o * cf
                pos[j] = {"n": n, "e": d, "z": zz, "sconto": sc, "nav0": A["NA"][d - 1, j], "p0": o, "bs": 0.0, "ba": 0.0}
                pos[j]["bs"], pos[j]["ba"] = beta_fondo(D, j, d - 1)
                cambiato = True
            attesa_entrata = []
        else:
            if primo_del_mese(D, d):
                univ = np.flatnonzero(D.universo[d - 1])
                n_u = len(univ)
                obiettivo = {int(j): eq[d - 1] / n_u / val(j, d - 1) for j in univ} if n_u else {}
                for j in list(pos):
                    if j not in obiettivo:
                        o = A["O"][d, j]
                        if np.isfinite(o):
                            chiudi(j, d, o, "uscito dall'universo", "apertura"); cambiato = True
                for j, nt in obiettivo.items():
                    o = A["O"][d, j]
                    if not np.isfinite(o) or o <= 0:
                        continue
                    if j in pos:
                        dn = nt - pos[j]["n"]
                        pos[j]["n"] = pos[j]["n"] + dn
                        K -= dn * o * (1 + cf) if dn > 0 else dn * o * (1 - cf - SEC)
                        comp["costi"][d] -= abs(dn) * o * (cf + (SEC if dn < 0 else 0))
                        pos[j]["nav0"] = A["NA"][d - 1, j]
                    else:
                        K -= nt * o * (1 + cf)
                        comp["costi"][d] -= nt * o * cf
                        pos[j] = {"n": nt, "e": d, "z": np.nan, "sconto": float(A["sconto"][d - 1, j]), "nav0": A["NA"][d - 1, j], "p0": o, "bs": 0.0, "ba": 0.0}
                    cambiato = True
        # --- copertura all'apertura: ogni lunedi (beta su dati fino a ieri) o se le posizioni sono cambiate
        entrate_oggi = [j for j, p in pos.items() if p["e"] == d]
        if coperta and (lunedi(D, d) or primo_del_mese(D, d) or cambiato):
            for j, p in pos.items():
                if lunedi(D, d) or p["e"] == d or p["bs"] == 0.0 and p["ba"] == 0.0:
                    p["bs"], p["ba"] = beta_fondo(D, j, d - 1)
            vpos = {j: p["n"] * (A["O"][d, j] if np.isfinite(A["O"][d, j]) else val(j, d - 1)) for j, p in pos.items()}
            ricopri(d, D.SO[d], D.AO[d], vpos)
        # --- dalla apertura alla chiusura
        for j, p in pos.items():
            c_ = val(j, d)
            o_ = A["O"][d, j] if np.isfinite(A["O"][d, j]) else val(j, d - 1)
            base = o_ if p["e"] == d else val(j, d - 1)
            rn = A["RN"][d, j]
            comp["nav"][d] += p["n"] * base * (rn if np.isfinite(rn) else 0.0)
        # (le uscite all'apertura hanno gia' preso il loro tratto prima dell'apertura)
        gcop = s_spy * (D.SC[d] - D.SO[d]) + s_agg * (D.AC[d] - D.AO[d])
        K += gcop
        comp["copertura"][d] += gcop
        # --- uscita a H alla chiusura
        if modo == "segnale":
            usciti = False
            for j in list(pos):
                if d - pos[j]["e"] + 1 >= H:
                    c_ = val(j, d)
                    chiudi(j, d, c_, "H", "chiusura"); usciti = True
            if usciti and coperta:
                vpos = {j: p["n"] * val(j, d) for j, p in pos.items()}
                ricopri(d, D.SC[d], D.AC[d], vpos)
        # --- valore del conto alla chiusura
        pv = sum(p["n"] * val(j, d) for j, p in pos.items())
        eq[d] = K + pv
        in_pos[d] = len(pos)
        # --- segnali per domani (solo dati fino alla chiusura di oggi)
        if modo == "segnale":
            for j, p in pos.items():
                zj = A["z"][d, j]
                if j not in attesa_uscita and np.isfinite(zj) and zj >= Zu and p["e"] <= d:
                    attesa_uscita[j] = d
            liberi = MAX_FONDI - (len(pos) - len(attesa_uscita))
            if liberi > 0:
                zc, sc = A["z"][d], A["sconto"][d]
                ok = D.universo[d] & np.isfinite(zc) & (zc <= Z) & (sc <= 0)
                if assoluto:
                    ok &= sc <= -0.08
                cand = [(zc[j], int(j)) for j in np.flatnonzero(ok) if int(j) not in pos]
                cand.sort()
                attesa_entrata = [(j, zz, float(sc[j])) for zz, j in cand[:liberi]]
        univ_giorni.append(int(D.universo[d].sum()))
    s = pd.Series(eq, index=D.date)
    rend = s.pct_change().iloc[i0:]
    rend.iloc[0] = s.iloc[i0] / CAPITALE - 1
    for j, p in list(pos.items()):
        ops.append({"fondo": D.fondi[j], "ingresso": D.date[p["e"]].date(), "uscita": "", "motivo": "aperta a fine campione", "giorni": D.n - p["e"], "z_entrata": round(p["z"], 3) if np.isfinite(p["z"]) else np.nan,
                    "sconto_entrata": round(p["sconto"], 4), "sconto_uscita": np.nan, "rend_prezzo_lordo": val(j, D.n - 1) / p["p0"] - 1, "rend_nav": np.nan, "pnl_fondo_netto": np.nan})
    prev = pd.Series(eq, index=D.date).shift(1)
    delta = pd.Series(eq, index=D.date).diff()
    comp["prezzo"] = (delta - comp["interessi"] - comp["copertura"] - comp["costi"]).to_numpy()      # residuo: il fondo (prezzo con distribuzioni)
    div = prev.iloc[i0:]
    compf = pd.DataFrame({k: pd.Series(v, index=D.date).iloc[i0:] / div for k, v in comp.items()})
    return {"rend": rend, "ops": ops, "equity": s.iloc[i0:], "comp": compf, "in_pos": pd.Series(in_pos, index=D.date).iloc[i0:], "saltate": saltate,
            "universo_medio": float(np.mean(univ_giorni)) if univ_giorni else 0.0}


# ------------------------------------------------------------------ dati veri
def carica():
    stato = pd.read_csv(DATI / "stato.csv", dtype={"simbolo": str}, keep_default_na=False)
    cand = pd.read_csv(DATI / "candidati.csv", dtype=str, keep_default_na=False).set_index("simbolo")
    ok = stato[(stato["esito"] == "ok")]
    navs, prezzi = {}, {}
    for s in ok["simbolo"]:
        fn, fp = DATI / f"nav_{s}.csv", DATI / f"prezzo_{s}.csv"
        if int(ok.loc[ok["simbolo"] == s, "righe"].iloc[0]) >= 500 and fp.exists():
            navs[s] = vault.taglia(pd.read_csv(fn, index_col=0, parse_dates=True))
            prezzi[s] = vault.taglia(pd.read_csv(fp, index_col=0, parse_dates=True))
    spy = vault.taglia(pd.read_csv(QUI.parent / "dati" / "SPY.csv", index_col=0, parse_dates=True)).rename(columns={"Adj Close": "AdjClose"})
    agg = vault.taglia(pd.read_csv(DATI / "prezzo_AGG.csv", index_col=0, parse_dates=True))
    return stato, cand, navs, prezzi, spy, agg


def scarta_fondi(stato, cand, navs, prezzi):
    """Controlli sui fondi PRIMA di ogni rendimento della strategia: serie, buchi e correlazione prezzo-NAV. Restituisce (tenuti, tabella)."""
    righe, tenuti_n, tenuti_p = [], {}, {}
    for s in cand.index:
        r = stato[stato["simbolo"] == s].iloc[0] if (stato["simbolo"] == s).any() else None
        riga = {"simbolo": s, "nome": cand.loc[s, "nome"], "stato_elenco": cand.loc[s, "stato"], "nav_giorni": 0, "giorni_comuni": 0, "sconto_medio": np.nan, "mancanti": np.nan, "corr_nav_prezzo": np.nan, "esito": "", "motivo": ""}
        if r is None or r["esito"] != "ok":
            riga.update(esito="scartato", motivo="senza NAV su Yahoo (" + (r["esito"] if r is not None else "non scaricato") + ")")
        else:
            riga["nav_giorni"] = int(r["righe"])
            if int(r["righe"]) < 500:
                riga.update(esito="scartato", motivo=f"NAV con {r['righe']} giorni (meno di 500)")
            elif s not in prezzi:
                riga.update(esito="scartato", motivo="senza prezzo su Yahoo")
            else:
                n, p = navs[s], prezzi[s]
                comuni = n.index.intersection(p.index)
                riga["giorni_comuni"] = len(comuni)
                if len(comuni) < 300:
                    riga.update(esito="scartato", motivo=f"solo {len(comuni)} giorni in comune fra NAV e prezzo")
                else:
                    sc = p["Close"].reindex(comuni) / n["Close"].reindex(comuni) - 1
                    cal = p.index[(p.index >= comuni[0]) & (p.index <= comuni[-1])]
                    bad = sc.reindex(cal).where(lambda x: x.abs() <= 0.60).isna().mean()
                    riga["sconto_medio"] = float(sc.where(sc.abs() <= 0.60).mean()); riga["mancanti"] = float(bad)
                    rp_, rn_ = p["AdjClose"].pct_change(), n["AdjClose"].pct_change()
                    cs = [rp_.corr(rn_.shift(-k)) for k in (-1, 0, 1)]
                    riga["corr_nav_prezzo"] = float(np.nanmax(cs)) if np.isfinite(cs).any() else np.nan
                    if bad > 0.05:
                        riga.update(esito="scartato", motivo=f"{bad:.1%} di giorni mancanti o con sconto oltre il 60% (limite 5%)")
                    elif not (riga["corr_nav_prezzo"] >= CORR_MIN):
                        riga.update(esito="scartato", motivo=f"correlazione fra rendimento del NAV e del prezzo {riga['corr_nav_prezzo']:.2f} sotto {CORR_MIN} (NAV non suo o simbolo riusato)")
                    else:
                        riga.update(esito="tenuto"); tenuti_n[s], tenuti_p[s] = n, p
        righe.append(riga)
    return tenuti_n, tenuti_p, pd.DataFrame(righe)


# ------------------------------------------------------------------ misure e valutazione
def discesa(x: pd.Series) -> float:
    eq = (1 + x).cumprod()
    return float((eq / eq.cummax() - 1).min())


def finestra(x: pd.Series, a: str, b: str) -> float:
    s = x[(x.index >= a) & (x.index <= b)]
    return float((1 + s).prod() - 1) if len(s) else float("nan")


def mesi_2022(x: pd.Series) -> dict:
    s = x[x.index.year == 2022]
    return {int(m): float((1 + g).prod() - 1) for m, g in s.groupby(s.index.month)}


def serie_di(sim: dict, c: pd.Series) -> pd.Series:
    return sim["rend"]


def valuta(nome: str, sim: dict, c: pd.Series, spy: pd.Series, tutti: list, cop_tenuta: pd.Series | None, paniere_nc: pd.Series | None) -> dict:
    x = sim["rend"]
    ex = E.esame(x, spy, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    t_rob = m["sharpe"] * math.sqrt(n_eff / E.GIORNI)
    v_lista = C.v_simmetrica(tutti)
    sr_prove = [g["sharpe"] for g in tutti] if len(v_lista) < 2 else v_lista
    p8 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()}
    p0 = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"])
    msp = ex["confronto_spy"]["misure"]
    p_spy = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=msp["sharpe"])
    p_cop = p_nc = float("nan")
    msc = mnc = None
    if cop_tenuta is not None:
        msc = E.misure((cop_tenuta - c).reindex(x.index).dropna())
        p_cop = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=msc["sharpe"])
    if paniere_nc is not None:
        mnc = E.misure((paniere_nc - c).reindex(x.index).dropna())
        p_nc = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=mnc["sharpe"])
    neg = ex["esame"]["anni_non_positivi"]
    controllo = nome == "V6"
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("oltre i contanti non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if t_rob < E.SOGLIA_T:
        motivi.append(f"t robusto {t_rob:.2f} sotto 3")
    if not (p8 >= E.SOGLIA_PROBABILITA):
        motivi.append(f"probabilita' con sconto N={N_SCONTO} {p8:.2f} sotto 0,80")
    if not controllo:
        if p_spy < E.SOGLIA_PROBABILITA:
            motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f})")
        if nome == "V2":
            if not (p_nc >= E.SOGLIA_PROBABILITA):
                motivi.append(f"non batte il paniere non coperto (probabilita' {p_nc:.2f})")
        elif not (p_cop >= E.SOGLIA_PROBABILITA):
            motivi.append(f"non batte la copertura tenuta + fondo tenuto, variante 6 (probabilita' {p_cop:.2f})")
    ops = [o for o in sim["ops"] if o["motivo"] != "aperta a fine campione"]
    tot = (1 + x).prod() ** (E.GIORNI / len(x)) - 1
    return {"variante": nome, "giorni": m["giorni"], "operazioni": len(sim["ops"]), "universo_medio": sim["universo_medio"], "sharpe": m["sharpe"],
            "annuo_composto_conto": float(tot), "annuo_composto_oltre": m["annuo_composto"], "annuo_somma_oltre": m["annuo_somma"], "discesa_max": discesa(x),
            "t_robusto": float(t_rob), "t_senza_tetto": iv["t_robusto"], "giorni_efficaci_tetto": n_eff, "prob_sconto8": p8, "prob_altri_N": altri, "prob_senza_sconto": p0,
            "prob_battere_copertura_tenuta": p_cop, "prob_battere_spy": p_spy, "prob_battere_paniere_non_coperto": p_nc,
            "sharpe_spy": msp["sharpe"], "annuo_composto_spy": msp["annuo_composto"], "sharpe_copertura_tenuta": msc["sharpe"] if msc else float("nan"),
            "annuo_composto_copertura_tenuta": msc["annuo_composto"] if msc else float("nan"), "sharpe_paniere_nc": mnc["sharpe"] if mnc else float("nan"),
            "annuo_composto_paniere_nc": mnc["annuo_composto"] if mnc else float("nan"), "per_anno_composto": ex["per_anno_composto"], "per_anno_somma": ex["per_anno"],
            "anni_non_positivi": neg, "correlazione_spy": float(x.corr(spy.reindex(x.index))),
            "marzo2020": {"20feb-31mar": finestra(x, "2020-02-20", "2020-03-31"), "aprile-giugno": finestra(x, "2020-04-01", "2020-06-30"), "spy_20feb-31mar": finestra(spy, "2020-02-20", "2020-03-31")},
            "anno2018": finestra(x, "2018-01-01", "2018-12-31"), "dicembre2018": finestra(x, "2018-12-01", "2018-12-31"), "mesi2022": mesi_2022(x), "anno2022": finestra(x, "2022-01-01", "2022-12-31"),
            "guadagno_medio_per_operazione": float(np.nanmean([o["pnl_fondo_netto"] for o in ops])) if ops else float("nan"),
            "rend_lordo_medio_per_operazione": float(np.nanmean([o["rend_prezzo_lordo"] for o in ops])) if ops else float("nan"),
            "tenuta_media_giorni": float(np.mean([o["giorni"] for o in ops])) if ops else float("nan"),
            "scomposizione_annua": {k: float(v.mean() * E.GIORNI) for k, v in sim["comp"].items()},
            "quota_tempo_con_posizione": float((sim["in_pos"] > 0).mean()), "posizioni_medie": float(sim["in_pos"].mean()), "saltate": sim["saltate"],
            "motivi": motivi, "passa": (not motivi) and not controllo, "controllo": controllo}


def impronta(v) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True, default=str).encode()).hexdigest()[:10]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def _f(x):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)


def registra(riga: dict) -> None:
    RIS.mkdir(exist_ok=True)
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def riga_da(nome: str, par: dict, r: dict | None, r25: dict | None, errore: str | None = None) -> dict:
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 71, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, **{k: _f(r[k]) for k in ("giorni", "operazioni", "discesa_max", "t_robusto", "giorni_efficaci_tetto", "prob_sconto8", "prob_senza_sconto",
                                              "prob_battere_copertura_tenuta", "prob_battere_spy", "prob_battere_paniere_non_coperto", "correlazione_spy")}}
    riga["fondi_universo"] = _f(r["universo_medio"])
    riga["sharpe_oltre_contanti"] = _f(r["sharpe"]); riga["annuo_composto_conto"] = _f(r["annuo_composto_conto"]); riga["annuo_composto_oltre_contanti"] = _f(r["annuo_composto_oltre"])
    riga["marzo2020"] = _f(r["marzo2020"]["20feb-31mar"]); riga["anno_2022"] = _f(r["anno2022"]); riga["anno_2018"] = _f(r["anno2018"])
    riga["prob_N6"] = _f(r["prob_altri_N"]["N=6"]); riga["prob_N75"] = _f(r["prob_altri_N"]["N=75"])
    riga["anni_non_positivi"] = ",".join(map(str, r["anni_non_positivi"]))
    riga["esito"] = "controllo (non conta fra le varianti da giudicare)" if r["controllo"] else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"])
    if r25:
        riga.update({"sharpe_scarto025": _f(r25["sharpe"]), "annuo_composto_scarto025": _f(r25["annuo_composto_oltre"]), "t_scarto025": _f(r25["t_robusto"]),
                     "prob_sconto8_scarto025": _f(r25["prob_sconto8"]), "prob_spy_scarto025": _f(r25["prob_battere_spy"]),
                     "esito_scarto025": "controllo" if r25["controllo"] else ("passa esame" if r25["passa"] else "non promettente: " + "; ".join(r25["motivi"]))[:200]})
    return riga


def esegui_livello(D: Dati, livello: str, c: pd.Series, spy: pd.Series):
    sc, scc = LIVELLI[livello]
    sim, falliti = {}, {}
    lavori = dict(VARIANTI); lavori["PNC"] = PANIERE_NON_COPERTO
    for n, cfg in lavori.items():
        try:
            sim[n] = simula(D, cfg, sc, scc)
            vault.controlla_serie(sim[n]["rend"])
        except Exception as e:
            falliti[n] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    principali = [n for n in VARIANTI if n in sim]
    tutti = [{"sharpe": E.sharpe(sim[n]["rend"] - c.reindex(sim[n]["rend"].index)), "giorni": len(sim[n]["rend"])} for n in principali]
    out = {}
    for n in principali:
        cop = sim["V6"]["rend"] if "V6" in sim and n not in ("V2", "V6") else None
        pnc = sim["PNC"]["rend"] if "PNC" in sim and n == "V2" else None
        try:
            out[n] = valuta(n, sim[n], c, spy, tutti, cop, pnc)
        except Exception as e:
            falliti[n] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    return sim, out, falliti


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    stato, cand, navs, prezzi, spy_df, agg = carica()
    tn, tp, tab = scarta_fondi(stato, cand, navs, prezzi)
    cal = spy_df.index[(spy_df.index >= "2015-01-01")]
    ultimo_dato = max(p.index.max() for p in tp.values())
    cal = cal[cal <= ultimo_dato]
    c = contanti_giornalieri(cal)
    vault.controlla_serie(c)
    D = costruisci(cal, tp, tn, spy_df, agg, c)
    spy = spy_df["AdjClose"].pct_change().reindex(cal)
    spy_i = spy[spy.index >= INIZIO]
    c_i = c[c.index >= INIZIO]
    tab["tenuto_nel_conto"] = tab["simbolo"].isin(D.fondi)
    tipi = {}
    for j, s_ in enumerate(D.fondi):
        y = D.arr["RN"][:, j]
        ok = np.isfinite(y) & np.isfinite(D.rs) & np.isfinite(D.ra)
        r2s = float(np.corrcoef(y[ok], D.rs[ok])[0, 1] ** 2); r2a = float(np.corrcoef(y[ok], D.ra[ok])[0, 1] ** 2)
        tipi[s_] = "azioni" if r2s >= r2a and r2s >= 0.3 else ("obbligazioni" if r2a > r2s and r2a >= 0.3 else "altro")
    tab["tipo"] = tab["simbolo"].map(tipi).fillna("")
    tab.to_csv(RIS / "fondi.csv", index=False)
    risultati = {}
    sims = {}
    fall = {}
    for liv in LIVELLI:
        sims[liv], risultati[liv], fall[liv] = esegui_livello(D, liv, c_i, spy_i)
    out = []
    for n, cfg in VARIANTI.items():
        par = {"Z": cfg[0], "Zu": cfg[1], "H": cfg[2], "coperta": cfg[3], "sconto_assoluto_8": cfg[4], "modo": cfg[5], "scarto_fondi": SCARTO_BASE, "commissione": COMMISSIONE,
               "scarto_copertura": SCARTO_COP, "prestito": PRESTITO, "N_sconto": N_SCONTO, "spostamento_NAV": D.spostamento}
        r = risultati["base"].get(n)
        r25 = risultati["scarto_025"].get(n)
        if r is None:
            err = fall["base"].get(n, "?")
            out.append({"variante": n, "errore": err})
            if registrare:
                registra(riga_da(n, par, None, None, err))
            continue
        out.append(r)
        if registrare:
            registra(riga_da(n, par, r, r25))
    (RIS / "varianti.json").write_text(json.dumps({"base": out, "sensibilita": {liv: [v for v in risultati[liv].values()] for liv in LIVELLI if liv != "base"},
                                                   "falliti": fall, "corr_ritardi": D.corr_ritardi, "spostamento_NAV": D.spostamento}, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    pd.DataFrame({n: sims["base"][n]["rend"] for n in sims["base"]}).to_csv(RIS / "rendimenti_giornalieri_conto.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri_conto.csv", index_col=0, parse_dates=True))
    righe = []
    for n in VARIANTI:
        for o in sims["base"].get(n, {}).get("ops", []):
            righe.append({"variante": n, **o})
    pd.DataFrame(righe).to_csv(RIS / "operazioni.csv", index=False)
    pd.DataFrame({n: sims["base"][n]["in_pos"] for n in sims["base"]}).to_csv(RIS / "posizioni_giornaliere.csv")
    print("fondi nel conto", D.F, "spostamento NAV", D.spostamento, {k: round(v, 3) for k, v in D.corr_ritardi.items()}, "falliti", {k: list(v) for k, v in fall.items() if v})
    for liv in ("base", "scarto_025"):
        for n, r in risultati[liv].items():
            print(f"{liv} {n}: op {r['operazioni']} sharpe {r['sharpe']:.2f} annuo {r['annuo_composto_oltre']*100:.1f}% dd {r['discesa_max']*100:.0f}% t {r['t_robusto']:.2f} "
                  f"p8 {r['prob_sconto8']:.2f} cop {r['prob_battere_copertura_tenuta']:.2f} spy {r['prob_battere_spy']:.2f} neg {r['anni_non_positivi']} {'passa' if r['passa'] else 'no'}")


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
