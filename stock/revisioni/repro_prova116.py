"""Revisione della prova 116, V5 «quota dosata» (20 dicembre 2026): riproduzione e controlli del revisore.

Non modifica nulla della prova: importa da `stock/ricerca/prova_116/prova.py` solo i lettori e le funzioni (senza `principale`, che scrive
i risultati), rifà il conto con un motore scritto qui (quote e contanti con i prezzi, non la formula della prova) e misura:
  * riproduzione 2016-2024 (contro `risultati/rendimenti_giornalieri.csv` e `posizioni.csv`) e 2025-2026 (contro
    `risultati/chiuso_2025_2026_giornaliero.csv`), con il codice della prova e con il motore di qui;
  * dati: righe del file DIX (doppioni, ordine, fine settimana, buchi, valori fuori misura, righe contro i giorni di borsa), barre SPY di
    Alpaca contro Yahoo (dividendi), colonna price contro ^GSPC (livello dello stesso giorno);
  * il file DIX contro quanto SqueezeMetrics ha pubblicato allora («Short is Long», marzo 2018: DIX >= 45% -> 60 giorni +5,3% contro +2,8%;
    nota del 17/12/2023: molte letture sopra il 50% nel 2022-2023);
  * interessi del margine: regola della prova (3% fisso) contro Alpaca (6,75% l'anno, /360 sui giorni di calendario) e DTB3 + 2,5%;
  * esecuzione: apertura t+1 e t+2, chiusura di t+1 e t+2, prezzo delle 15:45 di New York (barre da 15 minuti di Alpaca) di t+1 e t+2;
  * misure: anni, discesa e durata, Sortino, esposizione, concentrazione (5 giorni, 3 mesi), clima di mercato, scomposizione per quota;
  * controllo a caso della V5 (stessi blocchi di quota rimescolati, 200 estrazioni, seme 116), quota fissa uguale alla media;
  * sensibilità ±10% e ±20% di finestra, percentili, quote alta e bassa (solo 2016-2024).
Lancio:  python3 -m stock.revisioni.repro_prova116
Esito: stock/revisioni/repro_prova116_esito.json (e il prezzo delle 15:45 in repro_prova116_spy_1545.csv); a schermo al massimo 20 righe.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_116 import prova as P

QUI = Path(__file__).resolve().parent
ESITO = QUI / "repro_prova116_esito.json"
CACHE_1545 = QUI / "repro_prova116_spy_1545.csv"
SCARTO, TASSA = P.SCARTO, P.TASSA_SEC
ALPACA = 0.0675 * 365 / 360          # Alpaca, «Margin Interest Rate», utenti non elite: 6,75% /360 sui giorni di calendario
SEME = 116


# ------------------------------------------------------------------ dati
def calendario(spy_b: pd.DataFrame) -> dict:
    cal_all = spy_b.index
    o, cl = spy_b["Open"].to_numpy(float), spy_b["Close"].to_numpy(float)
    rn_all = np.r_[0.0, o[1:] / cl[:-1] - 1]
    ri_all = cl / o - 1
    j0 = int(np.flatnonzero(cal_all >= P.INIZIO)[0])
    cal = cal_all[j0:]
    return {"cal": cal, "rn": rn_all[j0:], "ri": ri_all[j0:], "O": o[j0:], "Cl": cl[j0:],
            "spy": pd.Series((1 + rn_all[j0:]) * (1 + ri_all[j0:]) - 1, index=cal)}


def prezzo_1545(fine: str = "2026-12-12") -> pd.Series:
    """Ultimo prezzo prima delle 15:45 di New York (chiusura della barra da 15 minuti delle 15:30), aggiustato «all», SIP."""
    if CACHE_1545.exists():
        s = pd.read_csv(CACHE_1545, index_col=0, parse_dates=True)["p1545"]
        return s
    import requests
    righe, pagina = [], None
    while True:
        par = {"symbols": "SPY", "timeframe": "15Min", "start": "2015-12-01", "end": fine, "limit": 10000, "adjustment": "all", "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=90)
        r.raise_for_status()
        j = r.json()
        righe += (j.get("bars") or {}).get("SPY", [])
        pagina = j.get("next_page_token")
        if not pagina:
            break
    d = pd.DataFrame(righe)
    d["ora"] = pd.to_datetime(d["t"], utc=True).dt.tz_convert("America/New_York")
    d = d[d["ora"].dt.strftime("%H:%M") == "15:30"]
    s = pd.Series(d["c"].to_numpy(float), index=pd.DatetimeIndex(d["ora"].dt.tz_localize(None).dt.normalize()), name="p1545")
    s = s[~s.index.duplicated()]
    s.to_frame().to_csv(CACHE_1545, index_label="Date")
    return s


# ------------------------------------------------------------------ segnale (riscritto qui, stesso testo delle regole)
def segnali_par(dix: np.ndarray, gex: np.ndarray, finestra=504, p_d=50.0, p_g=20.0) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    sd = pd.Series(dix); sg = pd.Series(gex)
    qd = sd.rolling(finestra).quantile(p_d / 100.0, interpolation="linear").shift(1).to_numpy()   # finestra dei soli valori prima di t
    qg = sg.rolling(finestra).quantile(p_g / 100.0, interpolation="linear").shift(1).to_numpy()
    ok = ~np.isnan(qd)
    return np.where(ok, dix > qd, False), np.where(ok, gex < qg, False), ok


def quota_v5(D50, G20, ok, alta=1.25, bassa=0.5) -> np.ndarray:
    return np.where(ok, np.where(G20, bassa, np.where(D50, alta, 1.0)), np.nan)


def sul_cal(q: np.ndarray, date_dix: pd.DatetimeIndex, cal: pd.DatetimeIndex, lag: int) -> np.ndarray:
    """Quota della riga DIX t valida dal giorno di borsa t+lag (contato sul calendario dello SPY, non sulle righe del file)."""
    s = pd.Series(q, index=date_dix)
    est = date_dix[date_dix < cal[0]].append(cal)        # prima dell'inizio: le righe DIX come giorni di borsa (controllato: price = ^GSPC)
    pos = est.get_indexer(date_dix)                      # riga DIX -> giorno di borsa
    out = np.full(len(est), np.nan)
    for i, p in enumerate(pos):
        if p >= 0 and p + lag < len(est):
            out[p + lag] = s.iloc[i]
    return pd.Series(out, index=est).ffill().fillna(0.0).reindex(cal).to_numpy()


# ------------------------------------------------------------------ motore del revisore (quote e contanti)
def conto(q, X_ord, X_val, c, b_annuo, apertura=True, costi=1.0):
    """apertura=True: ordine al prezzo X_ord[t] (apertura) per la quota q[t], valutazione a X_val[t] (chiusura).
    apertura=False: ordine e valutazione allo stesso prezzo X_ord[t] (chiusura o 15:45): la quota q[t] vale da t a t+1.
    Contanti: interessi c[t] sul contante positivo, b_annuo[t]/252 sul debito. Ritorna il rendimento di ogni giorno (chiusura su chiusura)."""
    n = len(q); K, S = 1.0, 0.0; V0 = 1.0; x = np.zeros(n); lev = np.zeros(n); minimo_margine = np.inf
    for t in range(n):
        if apertura:
            E_ = K + S * X_ord[t]
            tr = q[t] * E_ - S * X_ord[t]
            cs = costi * (abs(tr) * SCARTO + max(-tr, 0.0) * TASSA)
            E_ -= cs
            S = q[t] * E_ / X_ord[t]; K = E_ - S * X_ord[t]
            K += K * c[t] if K > 0 else K * b_annuo[t] / 252
            V = K + S * X_val[t]
        else:
            if t > 0:
                K += K * c[t] if K > 0 else K * b_annuo[t] / 252
            E_ = K + S * X_ord[t]
            tr = q[t] * E_ - S * X_ord[t]
            cs = costi * (abs(tr) * SCARTO + max(-tr, 0.0) * TASSA)
            E_ -= cs
            S = q[t] * E_ / X_ord[t]; K = E_ - S * X_ord[t]
            V = E_
        x[t] = V / V0 - 1; V0 = V
        pos = S * X_val[t] if apertura else S * X_ord[t]
        lev[t] = pos / V
        if pos > 0:
            minimo_margine = min(minimo_margine, V / pos)
    return x, float(lev.max()), float(minimo_margine)


# ------------------------------------------------------------------ misure
def misura(x: pd.Series, spy: pd.Series, c: pd.Series) -> dict:
    ex = E.esame(x, spy, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    e = (x - c.reindex(x.index).fillna(0.0)).dropna()
    es = (spy - c.reindex(spy.index).fillna(0.0)).reindex(e.index)
    d = e - es
    eq = (1 + x).cumprod(); dd = eq / eq.cummax() - 1
    # durata della discesa più lunga (giorni di borsa sotto il massimo precedente)
    sotto = (dd < 0).astype(int).to_numpy(); lung = best = 0
    for s in sotto:
        lung = lung + 1 if s else 0; best = max(best, lung)
    neg = e[e < 0]
    sortino = float(e.mean() / math.sqrt((np.minimum(e, 0) ** 2).mean()) * math.sqrt(252)) if len(neg) else float("nan")
    mesi_e = e.groupby(e.index.to_period("M")).sum(); mesi_d = d.groupby(d.index.to_period("M")).sum()
    te = float(d.std(ddof=1) * math.sqrt(252))
    return {"sharpe": round(m["sharpe"], 4), "sharpe_spy": round(ex["confronto_spy"]["misure"]["sharpe"], 4),
            "differenza": round(m["sharpe"] - ex["confronto_spy"]["misure"]["sharpe"], 4),
            "t_robusto": round(iv["t_robusto"], 3), "prob_non_fortuna": round(iv["probabilita"], 3),
            "prob_battere_spy": round(ex["confronto_spy"]["probabilita_di_battere_lo_spy"], 3),
            "anni_non_positivi": ex["esame"]["anni_non_positivi"],
            "per_anno_oltre_contanti": {a: round(v, 4) for a, v in ex["per_anno_composto"].items()},
            "spy_per_anno_oltre_contanti": {int(a): round(float((1 + s).prod() - 1), 4) for a, s in es.groupby(es.index.year)},
            "annuo_conto": round(float(eq.iloc[-1] ** (252 / len(x)) - 1), 4), "volatilita": round(m["volatilita"], 4),
            "discesa_max_conto": round(float(dd.min()), 4), "durata_discesa_giorni": int(best), "sortino": round(sortino, 3),
            "giorni": int(len(e)),
            "quota_guadagno_5_giorni_migliori": round(float(e.nlargest(5).sum() / e.sum()), 3) if e.sum() > 0 else None,
            "quota_guadagno_3_mesi_migliori": round(float(mesi_e.nlargest(3).sum() / mesi_e.sum()), 3) if mesi_e.sum() > 0 else None,
            "oltre_spy_annuo_somma": round(float(d.mean() * 252), 4), "scarto_di_inseguimento": round(te, 4),
            "rapporto_informativo": round(float(d.mean() * 252 / te), 3) if te > 0 else None,
            "t_differenza_robusto": round(float(d.mean() * 252 / te * math.sqrt(max(3, round(len(d) * E.rapporto_robusto(d, 20))) / 252)), 3) if te > 0 else None,
            "quota_oltre_spy_5_giorni_migliori": round(float(d.nlargest(5).sum() / d.sum()), 3) if d.sum() > 0 else None,
            "quota_oltre_spy_3_mesi_migliori": round(float(mesi_d.nlargest(3).sum() / mesi_d.sum()), 3) if d.sum() > 0 else None}


def clima(x: pd.Series, spy: pd.Series, c: pd.Series) -> dict:
    """Clima dichiarato qui: rendimento dello SPY nei 63 giorni di borsa fino al giorno prima: oltre +5% rialzo, sotto -5% ribasso, altrimenti laterale."""
    liv = (1 + spy).cumprod()
    r63 = (liv.shift(1) / liv.shift(64) - 1)
    cc = c.reindex(x.index).fillna(0.0)
    out = {}
    for nome, m in (("rialzo", r63 > 0.05), ("ribasso", r63 < -0.05), ("laterale", (r63 >= -0.05) & (r63 <= 0.05))):
        e, s = (x - cc)[m], (spy - cc)[m]
        out[nome] = {"giorni": int(m.sum()), "v5_annuo": round(float(e.mean() * 252), 4), "spy_annuo": round(float(s.mean() * 252), 4),
                     "differenza_annua": round(float((e - s).mean() * 252), 4), "v5_sharpe": round(E.sharpe(e), 3), "spy_sharpe": round(E.sharpe(s), 3)}
    return out


def per_quota(x: pd.Series, spy: pd.Series, q: np.ndarray) -> dict:
    d = x - spy; out = {}
    for v in (0.5, 1.0, 1.25):
        m = np.isclose(q, v)
        out[str(v)] = {"giorni": int(m.sum()), "quota_giorni": round(float(m.mean()), 3), "oltre_spy_somma_annua": round(float(d[m].sum() / (len(d) / 252)), 4),
                       "spy_medio_annuo_in_quei_giorni": round(float(spy[m].mean() * 252), 4)}
    return out


def caso_v5(q: np.ndarray, args: tuple, n=200) -> np.ndarray:
    """Blocchi di quota della V5 (valore e lunghezza) rimescolati a caso: stessi giorni a ogni quota, stesse lunghezze."""
    cambi = np.flatnonzero(np.r_[True, np.abs(np.diff(q)) > 1e-12])
    blocchi = [q[a:b] for a, b in zip(cambi, np.r_[cambi[1:], len(q)])]
    rng = np.random.default_rng(SEME); out = np.empty(n)
    for k in range(n):
        idx = rng.permutation(len(blocchi))
        qq = np.concatenate([blocchi[i] for i in idx])
        out[k] = args[0](qq)
    return out


# ------------------------------------------------------------------ principale
def main() -> None:
    R: dict = {}
    # ---------------- 2016-2024
    dix = P.carica_dix(); spy_b = P.carica_spy()
    k = calendario(spy_b); cal, rn, ri, O, Cl, spy = k["cal"], k["rn"], k["ri"], k["O"], k["Cl"], k["spy"]
    c = contanti_giornalieri(cal); cv = c.to_numpy(float)
    # dati
    xd = pd.read_csv(P.DATI / "DIX_raw.csv", index_col=0, parse_dates=True)
    R["dati_dix"] = {"righe": len(xd), "doppioni": int(xd.index.duplicated().sum()), "in_ordine": bool(xd.index.is_monotonic_increasing),
                     "fine_settimana": int((xd.index.weekday >= 5).sum()), "vuoti": int(xd.isna().sum().sum()),
                     "dix_min_max": [round(float(xd["dix"].min()), 4), round(float(xd["dix"].max()), 4)],
                     "gex_min_max_mld": [round(float(xd["gex"].min()) / 1e9, 2), round(float(xd["gex"].max()) / 1e9, 2)],
                     "buchi_oltre_4_giorni": [str(i.date()) for i, v in xd.index.to_series().diff().dt.days.items() if v > 4],
                     "righe_per_anno": {int(a): int(v) for a, v in xd.groupby(xd.index.year).size().items()}}
    dd_ = dix.index[dix.index >= P.INIZIO]
    R["dati_dix"]["sviluppo_giorni_spy_senza_riga"] = int(len(set(cal) - set(dix.index)))
    R["dati_dix"]["sviluppo_righe_fuori_borsa"] = int(len(set(dd_) - set(cal)))
    # «Short is Long» (marzo 2018) e nota del 17/12/2023
    y = xd[xd.index <= "2018-02-28"]; f60 = y["price"].shift(-60) / y["price"] - 1; mm = f60.notna(); hi = (y["dix"] >= 0.45) & mm
    R["dix_contro_pubblicato"] = {"short_is_long_2018": {"pubblicato": "DIX>=45%: media a 60 giorni 5,3% contro 2,8% di tutti i giorni",
                                                         "file_di_oggi_fino_al_2018_02_28": [round(float(f60[hi].mean() * 100), 2), round(float(f60[mm].mean() * 100), 2)],
                                                         "giorni": int(mm.sum())},
                                  "nota_2023_12_17": {"pubblicato": "molte letture sopra il 50% nel 2022-2023",
                                                      "file_di_oggi_letture_sopra_50": {a: int((xd.loc[str(a), "dix"] > 0.5).sum()) for a in range(2016, 2027)}}}
    # SPY Alpaca contro Yahoo (dividendi)
    yh = pd.read_csv(Path(__file__).resolve().parents[1] / "ricerca" / "dati" / "SPY.csv", index_col=0, parse_dates=True)
    yh = vault.taglia(yh)["Adj Close"].pct_change().reindex(cal)
    dif = (spy.iloc[1:] - yh.iloc[1:]).abs()
    R["dati_spy_sviluppo"] = {"giorni": len(cal), "doppioni": int(cal.duplicated().sum()), "contro_yahoo_adj_close": {
        "correlazione": round(float(spy.iloc[1:].corr(yh.iloc[1:])), 6), "scarto_max": round(float(dif.max()), 6), "giorno_scarto_max": str(dif.idxmax().date()),
        "giorni_oltre_0_1pc": int((dif > 0.001).sum()),
        "per_anno_alpaca_meno_yahoo": {int(a): round(float((1 + spy[spy.index.year == a]).prod() - (1 + yh[yh.index.year == a].fillna(0)).prod()), 4) for a in range(2016, 2025)}},
        "rendimento_min_max": [round(float(spy.min()), 4), round(float(spy.max()), 4)]}
    # price contro ^GSPC (livello dello stesso giorno)
    try:
        import yfinance as yf
        gs = yf.download("^GSPC", start="2011-04-25", end="2026-12-12", progress=False, auto_adjust=False)
        if isinstance(gs.columns, pd.MultiIndex):
            gs.columns = gs.columns.get_level_values(0)
        lv = (xd["price"] / gs["Close"].reindex(xd.index) - 1).abs().dropna()
        lv_dopo = (xd["price"] / gs["Close"].shift(-1).reindex(xd.index) - 1).abs().dropna()
        R["price_contro_gspc"] = {"giorni": int(len(lv)), "stesso_giorno_quota_sotto_0_05pc": round(float((lv < 0.0005).mean()), 4),
                                  "giorno_dopo_quota_sotto_0_05pc": round(float((lv_dopo < 0.0005).mean()), 4),
                                  "righe_dix_non_in_gspc": int(len(set(xd.index) - set(gs.index))),
                                  "giorni_gspc_senza_riga_dix": [str(d.date()) for d in sorted(set(gs.index[(gs.index >= xd.index[0]) & (gs.index <= xd.index[-1])]) - set(xd.index))][:10]}
    except Exception as e:                                       # noqa: BLE001
        R["price_contro_gspc"] = f"non eseguito: {e!r}"[:200]
    # tempi: correlazioni del DIX e della GEX con i rendimenti prima, lo stesso giorno, dopo
    r0 = xd["price"].pct_change(); ddx = xd["dix"].diff()
    R["tempi_correlazioni"] = {f"r_t{l:+d}": {"var_dix": round(float(ddx.corr(r0.shift(-l))), 3), "gex_contro_abs": round(float(xd["gex"].corr(r0.shift(-l).abs())), 3)}
                               for l in (-1, 0, 1, 2)}

    # riproduzione con il codice della prova
    s = P.segnali(dix["dix"].to_numpy(float), dix["gex"].to_numpy(float)); s.index = dix.index
    tg = P.bersagli(s)
    salv = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    pos = pd.read_csv(P.RIS / "posizioni.csv", index_col=0, parse_dates=True)
    rip = {}
    for v in ("V1", "V2", "V3", "V4", "V5", "V6"):
        w = P.sul_calendario(tg[v], cal).fillna(0.0).to_numpy(float)
        xv = P.simula(w, rn, ri, cv)["x"]
        rip[v] = {"scarto_serie": float(np.abs(xv - salv[v].reindex(cal).to_numpy()).max()), "scarto_quote": float(np.abs(w - pos[f"{v}_quota"].reindex(cal).to_numpy()).max()),
                  "sharpe": round(E.sharpe(pd.Series(xv, index=cal) - c), 4)}
    R["riproduzione_codice_prova"] = rip
    w5 = P.sul_calendario(tg["V5"], cal).fillna(0.0).to_numpy(float)
    x5 = pd.Series(P.simula(w5, rn, ri, cv)["x"], index=cal)
    # riproduzione indipendente (segnale e motore di qui)
    D50, G20, ok = segnali_par(dix["dix"].to_numpy(float), dix["gex"].to_numpy(float))
    q_ind = sul_cal(quota_v5(D50, G20, ok), dix.index, cal, 2)
    tre = np.full(len(cal), 0.03)
    x_ind, lev, mm_ = conto(q_ind, O, Cl, cv, tre)
    R["riproduzione_indipendente"] = {"quote_diverse": int((np.abs(q_ind - w5) > 1e-12).sum()), "scarto_serie": float(np.abs(x_ind - x5.to_numpy()).max()),
                                      "leva_max": round(lev, 4), "conto_su_posizione_minimo": round(mm_, 4),
                                      "quote_presenti": sorted({round(float(v), 4) for v in np.unique(w5)}),
                                      "quota_media": round(float(w5.mean()), 4)}
    R["v5_regole"] = misura(x5, spy, c)
    R["v5_clima"] = clima(x5, spy, c)
    R["v5_per_quota"] = per_quota(x5, spy, w5)
    R["v5_per_quota"]["quota_1_25_per_anno"] = {int(a): round(float(np.isclose(w5[cal.year == a], 1.25).mean()), 3) for a in range(2016, 2025)}
    R["v5_per_quota"]["quota_0_5_per_anno"] = {int(a): round(float(np.isclose(w5[cal.year == a], 0.5).mean()), 3) for a in range(2016, 2025)}

    # interessi del margine
    def con_tasso(q, b, ap=True, Xo=O, Xv=Cl, cc=cv):
        return pd.Series(conto(q, Xo, Xv, cc, b, apertura=ap)[0], index=cal)
    alp = np.full(len(cal), ALPACA); dtb = cv * 252 + 0.025
    margine = {}
    for nome, b in (("regole_3pc", tre), ("alpaca_6_75pc", alp), ("dtb3_piu_2_5pc", dtb)):
        margine[nome] = misura(con_tasso(q_ind, b), spy, c)
    R["margine_sviluppo"] = {k2: {kk: v[kk] for kk in ("sharpe", "sharpe_spy", "differenza", "t_robusto", "anni_non_positivi", "annuo_conto")} for k2, v in margine.items()}
    # quota fissa uguale alla media della V5 (stesso motore)
    qm = float(w5.mean())
    R["quota_fissa_media"] = {nome: round(E.sharpe(con_tasso(np.full(len(cal), qm), b) - c), 4) for nome, b in (("regole_3pc", tre), ("alpaca_6_75pc", alp))}
    R["quota_fissa_1_25"] = {nome: round(E.sharpe(con_tasso(np.full(len(cal), 1.25), b) - c), 4) for nome, b in (("regole_3pc", tre), ("alpaca_6_75pc", alp))}

    # esecuzione: apertura t+1, t+3; chiusura e 15:45 di t+1 e t+2
    ese = {}
    for lag in (1, 2, 3):
        ql = sul_cal(quota_v5(D50, G20, ok), dix.index, cal, lag)
        ese[f"apertura_t+{lag}"] = {nome: round(E.sharpe(con_tasso(ql, b) - c), 4) for nome, b in (("regole_3pc", tre), ("alpaca_6_75pc", alp))}
    spy_cc = pd.Series(np.r_[0.0, Cl[1:] / Cl[:-1] - 1], index=cal)
    for lag in (1, 2):
        ql = sul_cal(quota_v5(D50, G20, ok), dix.index, cal, lag)
        ese[f"chiusura_t+{lag}"] = {nome: round(E.sharpe(con_tasso(ql, b, ap=False, Xo=Cl, Xv=Cl) - c), 4) for nome, b in (("regole_3pc", tre), ("alpaca_6_75pc", alp))}
    p15 = prezzo_1545()
    p15d = p15.reindex(cal)
    R["prezzo_1545_mancanti_sviluppo"] = int(p15d.isna().sum())
    p15v = p15d.ffill().to_numpy(float)
    spy_15 = pd.Series(np.r_[0.0, p15v[1:] / p15v[:-1] - 1], index=cal)
    for lag in (1, 2):
        ql = sul_cal(quota_v5(D50, G20, ok), dix.index, cal, lag)
        ese[f"ore_15_45_t+{lag}"] = {nome: round(E.sharpe(con_tasso(ql, b, ap=False, Xo=p15v, Xv=p15v) - c), 4) for nome, b in (("regole_3pc", tre), ("alpaca_6_75pc", alp))}
        if lag == 1:
            x15 = con_tasso(ql, alp, ap=False, Xo=p15v, Xv=p15v)
            R["demo_15_45_t+1_alpaca_contro_spy_15_45"] = misura(x15, spy_15, c)
    ese["spy_chiusura_su_chiusura"] = round(E.sharpe(spy_cc - c), 4); ese["spy_15_45_su_15_45"] = round(E.sharpe(spy_15 - c), 4)
    R["esecuzione_sviluppo"] = ese

    # controllo a caso della V5 e sensibilità (regole della prova: 3%)
    sh_caso = caso_v5(w5, (lambda qq: E.sharpe(pd.Series(conto(qq, O, Cl, cv, tre)[0], index=cal) - c),))
    sh5 = E.sharpe(x5 - c)
    R["caso_v5"] = {"mediana": round(float(np.median(sh_caso)), 4), "p95": round(float(np.percentile(sh_caso, 95)), 4), "rango_v5": round(float((sh_caso < sh5).mean()), 3),
                    "quota_estrazioni_sopra_spy": round(float((sh_caso > R["v5_regole"]["sharpe_spy"]).mean()), 3)}
    sens = {}
    base = dict(finestra=504, p_d=50.0, p_g=20.0, alta=1.25, bassa=0.5)
    varia = {"finestra": [403, 454, 554, 605], "p_d": [40.0, 45.0, 55.0, 60.0], "p_g": [16.0, 18.0, 22.0, 24.0],
             "alta": [1.20, 1.225, 1.275, 1.30], "bassa": [0.40, 0.45, 0.55, 0.60]}
    for par, vals in varia.items():
        sens[par] = {}
        for val in vals:
            p = dict(base); p[par] = val
            a, b_, o_ = segnali_par(dix["dix"].to_numpy(float), dix["gex"].to_numpy(float), int(p["finestra"]), p["p_d"], p["p_g"])
            qq = sul_cal(quota_v5(a, b_, o_, p["alta"], p["bassa"]), dix.index, cal, 2)
            sens[par][str(val)] = round(E.sharpe(pd.Series(conto(qq, O, Cl, cv, tre)[0], index=cal) - c), 4)
    R["sensibilita_sviluppo_regole_3pc"] = sens

    # ---------------- 2025-2026 (periodo già aperto per la 116; nessun ritocco: stessa V5, correzioni dei costi e dell'esecuzione)
    assert vault.aperta(116)
    g.sposta_fine()
    b = pd.read_csv(P.QUI / "dati_chiuso" / "alpaca_SPY_1Day_2015-01-01_2026-12-12_all.csv.gz", index_col=0)
    b.index = pd.DatetimeIndex(pd.to_datetime(b.index, utc=True).tz_convert("America/New_York").tz_localize(None)).normalize()
    k2 = calendario(vault.taglia(b)); cal2, O2, Cl2 = k2["cal"], k2["O"], k2["Cl"]
    dix2 = vault.taglia(pd.read_csv(P.DATI / "DIX_raw.csv", index_col=0, parse_dates=True))
    c2 = g.contanti(cal2); cv2 = c2.to_numpy(float)
    s2 = P.segnali(dix2["dix"].to_numpy(float), dix2["gex"].to_numpy(float)); s2.index = dix2.index
    w52 = P.sul_calendario(P.bersagli(s2)["V5"], cal2).fillna(0.0).to_numpy(float)
    x52 = pd.Series(P.simula(w52, k2["rn"], k2["ri"], cv2)["x"], index=cal2)
    salv2 = pd.read_csv(P.RIS / "chiuso_2025_2026_giornaliero.csv", index_col=0, parse_dates=True).iloc[:, 0]
    ch = (cal2 >= g.INI) & (cal2 <= g.FIN)
    D50b, G20b, okb = segnali_par(dix2["dix"].to_numpy(float), dix2["gex"].to_numpy(float))
    q2 = sul_cal(quota_v5(D50b, G20b, okb), dix2.index, cal2, 2)
    tre2, alp2, dtb2 = np.full(len(cal2), 0.03), np.full(len(cal2), ALPACA), cv2 * 252 + 0.025
    xi2 = conto(q2, O2, Cl2, cv2, tre2)[0]
    R["chiuso_riproduzione"] = {"scarto_contro_salvato": float((x52[ch] - salv2.reindex(cal2[ch])).abs().max()),
                                "scarto_motore_revisore": float(np.abs(xi2[ch] - x52[ch].to_numpy()).max()),
                                "quote_diverse": int((np.abs(q2 - w52) > 1e-12).sum()),
                                "dix_giorni_spy_senza_riga_2025_2026": int(len(set(cal2[ch]) - set(dix2.index))),
                                "dix_righe_fuori_borsa_2025_2026": int(len(set(dix2.index[(dix2.index >= g.INI) & (dix2.index <= g.FIN)]) - set(cal2)))}
    spy2 = k2["spy"]
    sel = lambda z: z[(z.index >= g.INI) & (z.index <= g.FIN)]
    def m2(xx, sp=spy2):
        z = misura(sel(xx), sel(sp), sel(c2))
        return {kk: z[kk] for kk in ("sharpe", "sharpe_spy", "differenza", "annuo_conto", "discesa_max_conto", "per_anno_oltre_contanti", "spy_per_anno_oltre_contanti",
                                     "quota_oltre_spy_3_mesi_migliori", "quota_oltre_spy_5_giorni_migliori", "oltre_spy_annuo_somma")}
    R["chiuso_regole"] = m2(x52)
    R["chiuso_per_quota"] = per_quota(sel(x52), sel(spy2), w52[ch])
    c2s = lambda q, bb, ap=True, Xo=O2, Xv=Cl2: pd.Series(conto(q, Xo, Xv, cv2, bb, apertura=ap)[0], index=cal2)
    R["chiuso_margine"] = {"alpaca_6_75pc": m2(c2s(q2, alp2)), "dtb3_piu_2_5pc": m2(c2s(q2, dtb2))}
    p15b = p15.reindex(cal2)
    R["prezzo_1545_mancanti_chiuso"] = int(p15b[ch].isna().sum())
    p15bv = p15b.ffill().to_numpy(float)
    spy15b = pd.Series(np.r_[0.0, p15bv[1:] / p15bv[:-1] - 1], index=cal2)
    ese2 = {}
    for lag in (1, 2):
        ql = sul_cal(quota_v5(D50b, G20b, okb), dix2.index, cal2, lag)
        ese2[f"apertura_t+{lag}_alpaca"] = m2(c2s(ql, alp2))["sharpe"]
        ese2[f"chiusura_t+{lag}_alpaca"] = m2(c2s(ql, alp2, ap=False, Xo=Cl2, Xv=Cl2))["sharpe"]
        ese2[f"ore_15_45_t+{lag}_alpaca"] = m2(c2s(ql, alp2, ap=False, Xo=p15bv, Xv=p15bv), spy15b)
    ese2["spy_15_45"] = round(E.sharpe(sel(spy15b) - sel(c2)), 4)
    R["chiuso_esecuzione"] = ese2
    # seconda fonte dei prezzi: Yahoo (apertura e chiusura ufficiali, aggiustate con il fattore della chiusura aggiustata), stessa V5
    yv = pd.read_csv(Path(__file__).resolve().parents[1] / "ricerca" / "dati" / "chiuso_g1_yahoo_SPY.csv", index_col=0, parse_dates=True)
    fa = yv["AdjClose"] / yv["Close"]
    yb = pd.DataFrame({"Open": yv["Open"] * fa, "Close": yv["AdjClose"]})
    yb = yb[yb.index >= "2015-01-01"]
    ky = calendario(yb)
    cy = g.contanti(ky["cal"]); cyv = cy.to_numpy(float)
    wy = P.sul_calendario(P.bersagli(s2)["V5"], ky["cal"]).fillna(0.0).to_numpy(float)
    xy = pd.Series(P.simula(wy, ky["rn"], ky["ri"], cyv)["x"], index=ky["cal"])
    xya = pd.Series(conto(wy, ky["O"], ky["Cl"], cyv, np.full(len(wy), ALPACA))[0], index=ky["cal"])
    sv = lambda z: z[(z.index >= P.INIZIO) & (z.index <= "2024-12-31")]
    R["seconda_fonte_yahoo"] = {"giorni_yahoo_senza_riga_dix_2016_2026": int(len(set(ky["cal"][ky["cal"] <= g.FIN]) - set(dix2.index))),
                                "sviluppo_regole": {"v5": round(E.sharpe(sv(xy) - sv(cy)), 4), "spy": round(E.sharpe(sv(ky["spy"]) - sv(cy)), 4)},
                                "sviluppo_alpaca_6_75": round(E.sharpe(sv(xya) - sv(cy)), 4),
                                "chiuso_regole": {"v5": round(E.sharpe(sel(xy) - sel(cy)), 4), "spy": round(E.sharpe(sel(ky["spy"]) - sel(cy)), 4)},
                                "chiuso_alpaca_6_75": round(E.sharpe(sel(xya) - sel(cy)), 4)}
    # V5 con il margine di Alpaca: anni e probabilità (2016-2024)
    R["v5_alpaca_sviluppo_completo"] = misura(con_tasso(q_ind, alp), spy, c)
    # sensibilità con il margine di Alpaca (2016-2024) e demo come sarà: 15:45 di t+1, margine Alpaca, nessun interesse sul contante
    sens_a = {}
    for par, vals in varia.items():
        sens_a[par] = {}
        for val in vals:
            p = dict(base); p[par] = val
            a, b_, o_ = segnali_par(dix["dix"].to_numpy(float), dix["gex"].to_numpy(float), int(p["finestra"]), p["p_d"], p["p_g"])
            qq = sul_cal(quota_v5(a, b_, o_, p["alta"], p["bassa"]), dix.index, cal, 2)
            sens_a[par][str(val)] = round(E.sharpe(pd.Series(conto(qq, O, Cl, cv, alp)[0], index=cal) - c), 4)
    R["sensibilita_sviluppo_alpaca"] = sens_a
    q1 = sul_cal(quota_v5(D50, G20, ok), dix.index, cal, 1)
    xd0 = pd.Series(conto(q1, p15v, p15v, np.zeros(len(cal)), alp, apertura=False)[0], index=cal)
    q1b = sul_cal(quota_v5(D50b, G20b, okb), dix2.index, cal2, 1)
    xd0b = pd.Series(conto(q1b, p15bv, p15bv, np.zeros(len(cal2)), alp2, apertura=False)[0], index=cal2)
    R["demo_come_sara"] = {"sviluppo": {"v5": round(E.sharpe(xd0 - c), 4), "spy_15_45": round(E.sharpe(spy_15 - c), 4)},
                           "chiuso": {"v5": round(E.sharpe(sel(xd0b) - sel(c2)), 4), "spy_15_45": round(E.sharpe(sel(spy15b) - sel(c2)), 4),
                                      "per_anno_conto": {int(a): round(float((1 + s_).prod() - 1), 4) for a, s_ in sel(xd0b).groupby(sel(xd0b).index.year)},
                                      "spy_per_anno": {int(a): round(float((1 + s_).prod() - 1), 4) for a, s_ in sel(spy15b).groupby(sel(spy15b).index.year)}}}
    json.dump(R, ESITO.open("w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
    # a schermo (massimo 20 righe)
    print("riproduzione codice prova (scarto max V1-V6):", max(v["scarto_serie"] for v in rip.values()), "| indipendente:", R["riproduzione_indipendente"]["scarto_serie"])
    print("2016-2024 regole: V5", R["v5_regole"]["sharpe"], "SPY", R["v5_regole"]["sharpe_spy"], "| Alpaca 6,75%:", R["margine_sviluppo"]["alpaca_6_75pc"]["sharpe"],
          "| DTB3+2,5%:", R["margine_sviluppo"]["dtb3_piu_2_5pc"]["sharpe"])
    print("esecuzione 2016-2024:", {k3: v for k3, v in ese.items()})
    print("caso V5:", R["caso_v5"])
    print("2025-2026 regole:", R["chiuso_regole"]["sharpe"], "SPY", R["chiuso_regole"]["sharpe_spy"], "| Alpaca:", R["chiuso_margine"]["alpaca_6_75pc"]["sharpe"],
          "| 15:45 t+1 Alpaca:", R["chiuso_esecuzione"]["ore_15_45_t+1_alpaca"]["sharpe"], "contro SPY 15:45", R["chiuso_esecuzione"]["spy_15_45"])
    print("chiuso riproduzione:", R["chiuso_riproduzione"])
    print("esito:", ESITO)


if __name__ == "__main__":
    main()
