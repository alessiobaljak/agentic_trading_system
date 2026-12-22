"""Prova 129: quando tanti dirigenti comprano insieme, più SPY. Regole: REGOLE.md; letture: AMBIGUITA.md. Nessun dato dopo il 31/12/2024.
Dalla radice (dopo scarica.py):  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_129.prova [--senza-registro]"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.dati_comuni import giornalieri_yahoo
from stock.ricerca.prova_001 import esame as E

QUI = Path(__file__).parent
DATI, RIS, REGISTRO = QUI / "dati", QUI / "risultati", QUI / "varianti.csv"
DATI128 = QUI.parent / "prova_128" / "dati"
INIZIO, INIZIO_VECCHIO, FINE_VECCHIO = "2016-01-04", "2006-01-01", "2015-12-31"
GIORNI, SEME, N_SPOSTATE = 252, 129, 1000
FINESTRA, STORIA, BANDA, SMA = 63, 756, 3.0, 50
DEBITO, SEC = 0.0675, 0.0000206
TOLL = 1e-9                             # «discesa non peggiore»: uguale a quella dello SPY vale (il rumore di calcolo è 3e-16)
SC_SPY, SC_SSO = 0.0002, 0.0005
PROMOSSE = [13, 20, 50, 56, 88, 96, 116]
# segnale, soglia alta, quota normale SPY, quota «di più» (SPY, SSO), soglia bassa (V6), filtro media 50
VARIANTI = {
    "V1": dict(segnale="N", soglia=80, su=(1.5, 0.0), giu=None, filtro=False),
    "V2": dict(segnale="N", soglia=90, su=(2.0, 0.0), giu=None, filtro=False),
    "V3": dict(segnale="N", soglia=80, su=(0.0, 1.0), giu=None, filtro=False),
    "V4": dict(segnale="rapporto", soglia=80, su=(1.5, 0.0), giu=None, filtro=False),
    "V5": dict(segnale="N", soglia=80, su=(1.5, 0.0), giu=None, filtro=True),
    "V6": dict(segnale="N", soglia=80, su=(1.5, 0.0), giu=(0.5, 0.0), filtro=False),
}


# ------------------------------------------------------------------------------------------------ dati
def righe(tipo: str) -> pd.DataFrame:
    """tipo «P» (acquisti) o «S» (vendite): data di deposito e simbolo delle sole persone con carica."""
    file = [DATI / f"openinsider_{tipo}.csv.gz"] + ([DATI128 / "openinsider_P_2015_2024.csv.gz"] if tipo == "P" else [])
    d = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False, usecols=["Filing Date", "Ticker", "Title", "Trade Type"]) for f in file],
                  ignore_index=True)
    carica = d["Title"].str.strip().str.replace(r"\b10%|\bMember of a Group\b|[, ]", "", regex=True) != ""
    d = d[carica & d["Trade Type"].str.startswith(tipo)]
    out = pd.DataFrame({"giorno": pd.to_datetime(d["Filing Date"]).dt.normalize(), "simbolo": d["Ticker"].str.strip().str.upper()})
    out = out[out["simbolo"] != ""]
    vault.controlla_serie(pd.DatetimeIndex(out["giorno"]), prova=129)
    return out


def mercato() -> pd.DataFrame:
    px = giornalieri_yahoo(["SPY", "SSO"])
    cal = px["SPY"].index[px["SPY"].index >= "2003-07-28"]             # primo giorno con righe in OpenInsider
    m = pd.DataFrame(index=cal)
    for s in ("SPY", "SSO"):
        d = px[s].reindex(cal)
        prima = d["AdjClose"].shift(1)
        m[f"{s}_notte"] = d["AdjOpen"] / prima - 1
        m[f"{s}_giorno"] = d["AdjClose"] / d["AdjOpen"] - 1
        m[f"{s}_cc"] = d["AdjClose"] / prima - 1
        m[f"{s}_adj"] = d["AdjClose"]
    m["giorni_cal"] = np.r_[0, np.diff(cal.values).astype("timedelta64[D]").astype(int)]
    m["contanti"] = contanti_giornalieri(cal)
    vault.controlla_serie(m, prova=129)
    return m


def conta(cal: pd.DatetimeIndex, r: pd.DataFrame) -> np.ndarray:
    """Società distinte con almeno un deposito negli ultimi 63 giorni di borsa (t compreso); NaN nei primi 62 giorni."""
    t = cal.searchsorted(r["giorno"].to_numpy(), side="left")           # primo giorno di borsa >= data di deposito
    cod = pd.factorize(r["simbolo"])[0]
    ok = t < len(cal)
    A = np.zeros((len(cal), cod.max() + 1), np.int32)
    np.add.at(A, (t[ok], cod[ok]), 1)
    C = np.cumsum(A > 0, axis=0)
    C[FINESTRA:] -= C[:-FINESTRA].copy()
    n = (C > 0).sum(1).astype(float)
    n[:FINESTRA - 1] = np.nan
    return n


def rango(x: np.ndarray) -> np.ndarray:
    """Percentile (0-100) di x[t] fra i 756 valori prima di t (solo passato): minori + metà degli uguali."""
    out = np.full(len(x), np.nan)
    for t in range(STORIA, len(x)):
        p = x[t - STORIA:t]
        if np.isnan(p).any() or np.isnan(x[t]):
            continue
        out[t] = 100.0 * ((p < x[t]).sum() + 0.5 * (p == x[t]).sum()) / STORIA
    return out


def segnale(m: pd.DataFrame) -> pd.DataFrame:
    cal = m.index
    P, S = righe("P"), righe("S")
    g = pd.DataFrame(index=cal)
    g["N"] = conta(cal, P)
    g["N_vendono"] = conta(cal, S)
    g["rapporto"] = g["N"] / (g["N"] + g["N_vendono"])
    g["rango_N"] = rango(g["N"].to_numpy())
    g["rango_rapporto"] = rango(g["rapporto"].to_numpy())
    g["sopra_media"] = m["SPY_adj"] > m["SPY_adj"].rolling(SMA).mean()
    return g


def decisioni(g: pd.DataFrame) -> pd.DataFrame:
    """Una riga per settimana: ultimo giorno di borsa della settimana (decisione) e giorno dell'ordine (apertura dopo)."""
    cal = g.index
    sett = cal.to_period("W-SUN")
    ultimo = np.flatnonzero(np.r_[sett[1:] != sett[:-1], False])
    d = g.iloc[ultimo].copy()
    d["ordine"] = cal[ultimo + 1]
    d = d[d["rango_N"].notna() & d["rango_rapporto"].notna()]
    d.index.name = "decisione"
    return d


# ------------------------------------------------------------------------------------------------ stati e pesi
def banda(r: np.ndarray, soglia: float, alto: bool) -> np.ndarray:
    """alto: entra con rango >= soglia+3, esce con rango < soglia-3. basso: entra con rango <= soglia-3, esce con rango > soglia+3."""
    out, s = np.zeros(len(r), bool), False
    for i, v in enumerate(r):
        if alto:
            s = (v >= soglia - BANDA) if s else (v >= soglia + BANDA)
        else:
            s = (v <= soglia + BANDA) if s else (v <= soglia - BANDA)
        out[i] = s
    return out


def stati(d: pd.DataFrame, v: str, contrario: bool = False) -> np.ndarray:
    """+1 = quota «di più», -1 = quota «di meno» (solo V6), 0 = SPY 100%."""
    c = VARIANTI[v]
    r = d[f"rango_{c['segnale']}"].to_numpy()
    s = c["soglia"]
    alto, basso = banda(r, s, True), banda(r, 100 - s, False)
    if c["giu"] is not None:
        piu, meno = (basso, alto) if contrario else (alto, basso)
    else:
        piu, meno = (basso if contrario else alto), np.zeros(len(r), bool)
    if c["filtro"]:
        piu = piu & d["sopra_media"].to_numpy(bool)
    return np.where(piu, 1, np.where(meno, -1, 0)).astype(np.int8)


def bersagli(st: np.ndarray, v: str) -> np.ndarray:
    """st (settimane, K) -> pesi (settimane, K, 2) = SPY, SSO."""
    c = VARIANTI[v]
    w = np.zeros(st.shape + (2,))
    w[..., 0] = 1.0
    w[st == 1] = c["su"]
    if c["giu"] is not None:
        w[st == -1] = c["giu"]
    return w


# ------------------------------------------------------------------------------------------------ conto
def simula(m: pd.DataFrame, ordini: np.ndarray, w_sett: np.ndarray, w0: np.ndarray, tasso_vecchio: bool = False, cassa_rende: bool = True):
    """m = giorni da simulare; ordini = posizione in m di ogni ordine; w_sett (ordini, K, 2); w0 (K, 2) = pesi alla chiusura prima del
    primo giorno. Torna i rendimenti (T, K), i pesi alla chiusura (T, K, 2), costi e debito per giorno e le violazioni del margine."""
    T, K = len(m), w0.shape[0]
    notte = m[["SPY_notte", "SSO_notte"]].fillna(0.0).to_numpy()
    giorno = m[["SPY_giorno", "SSO_giorno"]].fillna(0.0).to_numpy()
    cont = m["contanti"].to_numpy()
    gc = m["giorni_cal"].to_numpy()
    sc = np.array([SC_SPY, SC_SSO])
    quale = np.full(T, -1)
    quale[ordini] = np.arange(len(ordini))
    w = w0.copy()
    x, pesi = np.zeros((T, K)), np.zeros((T, K, 2))
    costi, debito = np.zeros((T, K)), np.zeros((T, K))
    margine = 0
    for t in range(T):
        c = 1.0 - w.sum(1)
        tasso = (cont[t] * GIORNI + 0.015) if tasso_vecchio else DEBITO
        debito[t] = np.clip(-c, 0, None) * tasso / 360.0 * gc[t]
        c = c + (np.clip(c, 0, None) * cont[t] if cassa_rende else 0.0) - debito[t]
        p = w * (1 + notte[t])
        if quale[t] >= 0:
            eq = p.sum(1) + c
            obiettivo = w_sett[quale[t]] * eq[:, None]
            delta = obiettivo - p
            costi[t] = np.abs(delta) @ sc + np.clip(-delta, 0, None).sum(1) * SEC
            c = eq - obiettivo.sum(1) - costi[t]
            p = obiettivo
        p = p * (1 + giorno[t])
        eq = p.sum(1) + c
        margine += int((eq < 0.25 * p.sum(1)).sum())
        x[t] = eq - 1.0
        w = p / eq[:, None]
        pesi[t] = w
    return x, pesi, costi, debito, margine


def periodo(m: pd.DataFrame, d: pd.DataFrame, st: np.ndarray, v: str, da, a, **kw):
    """Simula la variante dall'inizio del segnale in continuo e taglia il periodo [da, a]."""
    inizio = d["ordine"].iloc[0]
    mm = m.loc[inizio:a]
    dd = d[d["ordine"] <= mm.index[-1]]
    w = bersagli(st[:len(dd)][:, None], v)
    x, pesi, costi, debito, margine = simula(mm, mm.index.get_indexer(dd["ordine"]), w, np.array([[1.0, 0.0]]), **kw)
    s = (mm.index >= pd.Timestamp(da))
    return (pd.Series(x[s, 0], index=mm.index[s], name=v), pesi[:, 0], costi[s, 0], debito[s, 0], margine, mm.index)


# ------------------------------------------------------------------------------------------------ misure
def annuo(x) -> float:
    return float(np.prod(1 + np.asarray(x)) ** (GIORNI / len(x)) - 1)


def discesa(x) -> float:
    eq = np.cumprod(1 + np.asarray(x))
    return float((eq / np.maximum.accumulate(np.maximum(eq, 1.0)) - 1).min())


def misure(x: pd.Series, spy: pd.Series, cont: pd.Series) -> dict:
    spy, cont = spy.reindex(x.index), cont.reindex(x.index)
    e = E.esame(x, spy, contanti=cont)                                  # serie sul conto: i contanti si tolgono una volta sola
    iv = e["in_vigore"]
    brutti = spy < -0.02
    return {"giorni": len(x), "annuo": annuo(x), "discesa": discesa(x), "annuo_spy": annuo(spy), "discesa_spy": discesa(spy),
            "sharpe": e["misure"]["sharpe"], "t": iv["t_robusto"], "p_fortuna": iv["probabilita"],
            "p_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"], "sharpe_spy": e["confronto_spy"]["misure"]["sharpe"],
            "anni_neg": ",".join(map(str, e["esame"]["anni_non_positivi"])), "esame": e["esame"]["passa_esame_e_confronto"],
            "motivi": "; ".join(e["esame"]["motivi"]), "criterio": bool(annuo(x) > annuo(spy) and discesa(x) >= discesa(spy) - TOLL),
            "beta": float(np.cov(x, spy)[0, 1] / np.var(spy, ddof=1)),
            "anni": {int(a): float((1 + g).prod() - 1) for a, g in x.groupby(x.index.year)},
            "anni_spy": {int(a): float((1 + g).prod() - 1) for a, g in spy.groupby(spy.index.year)},
            "giorni_spy_sotto_2": int(brutti.sum()), "media_quei_giorni": float(x[brutti].mean()),
            "media_spy_quei_giorni": float(spy[brutti].mean())}


def episodi(st: np.ndarray, valore: int = 1, unisci: int = 13) -> tuple[int, int, int]:
    """(episodi continui, episodi unendo i vuoti sotto 13 settimane, settimane nello stato)."""
    i = np.flatnonzero(st == valore)
    if not len(i):
        return 0, 0, 0
    buchi = np.diff(i) - 1
    return 1 + int((buchi > 0).sum()), 1 + int((buchi >= unisci).sum()), len(i)


COL = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "episodi",
       "costi_anno", "debito_anno", "annuo_conto", "discesa", "annuo_spy", "discesa_spy", "sharpe_oltre_contanti", "t_robusto",
       "anni_non_positivi", "prob_batte_spy", "criterio_proprietario", "esame", "esito", "note"]
GIRO = "secondo giro: discesa uguale a quella dello SPY ora vale «non peggiore» (nel primo giro V5 risultava bocciata per rumore di calcolo)"
SCALA = "giorni di borsa; decisione settimanale, ordine all'apertura del giorno dopo; conto su 252 giorni"


def registra(nome, par, m=None, extra=None, note="", esito="ok"):
    ps = json.dumps(par, sort_keys=True, default=str)
    r = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 129, "variante": nome, "parametri": ps,
         "impronta_parametri": hashlib.sha1(ps.encode()).hexdigest()[:10], "scala_di_tempo": SCALA,
         "commit": "non committato (regole committate dalla sessione principale)", "seme": SEME, "esito": esito, "note": note}
    if m:
        r.update({"giorni": m["giorni"], "annuo_conto": round(m["annuo"], 5), "discesa": round(m["discesa"], 5),
                  "annuo_spy": round(m["annuo_spy"], 5), "discesa_spy": round(m["discesa_spy"], 5),
                  "sharpe_oltre_contanti": round(m["sharpe"], 3), "t_robusto": round(m["t"], 2), "anni_non_positivi": m["anni_neg"],
                  "prob_batte_spy": round(m["p_spy"], 3), "criterio_proprietario": m["criterio"], "esame": m["esame"]})
    r.update(extra or {})
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COL)
        if nuovo:
            w.writeheader()
        w.writerow({k: r.get(k, "") for k in COL})


def principale(registrare: bool = True) -> dict:
    RIS.mkdir(exist_ok=True)
    def reg(nome, par, m=None, extra=None, note="", esito="ok"):
        if registrare:
            registra(nome, par, m, extra, note + "; " + GIRO, esito)
    m = mercato()
    g = segnale(m)
    d = decisioni(g)
    cont = m["contanti"]
    spy = m["SPY_cc"]
    in_svil = ((d["ordine"] >= INIZIO) & (d["ordine"] <= vault.FINE_SVILUPPO)).to_numpy()
    out: dict = {"primo_ordine": str(d["ordine"].iloc[0].date()), "varianti": {}}
    serie, settimane = {}, d[["ordine", "N", "N_vendono", "rapporto", "rango_N", "rango_rapporto", "sopra_media"]].copy()
    rng = np.random.default_rng(SEME)
    for v, c in VARIANTI.items():
        try:
            st = stati(d, v)
            settimane[f"stato_{v}"] = st
            x, pesi, costi, debito, margine, idx = periodo(m, d, st, v, INIZIO, vault.FINE_SVILUPPO)
            vault.controlla_serie(x, prova=129)
            serie[v] = x
            mm = misure(x, spy, cont)
            anni = len(x) / GIORNI
            ep = episodi(st[in_svil])
            info = {"costi_anno": float(costi.sum() / anni), "debito_anno": float(debito.sum() / anni), "margine_violato": margine,
                    "episodi": ep[0], "episodi_uniti": ep[1], "settimane_di_piu": ep[2], "settimane": int(in_svil.sum()),
                    "episodi_di_meno": episodi(st[in_svil], -1), "lordo_max_chiusura": float(pesi.sum(1).max())}
            par = {"variante": v, **c, "finestra": FINESTRA, "storia": STORIA, "banda": BANDA, "costi": [SC_SPY, SC_SSO, SEC], "debito": DEBITO}
            reg(v, par, mm, {"episodi": ep[0], "costi_anno": round(info["costi_anno"], 6), "debito_anno": round(info["debito_anno"], 5)},
                "variante dichiarata, 2016-2024" + ("; POCHI EVENTI (meno di 8 episodi)" if ep[0] < 8 else ""))
            out["varianti"][v] = {**mm, **info}

            # regola al contrario
            stc = stati(d, v, contrario=True)
            xc, *_ = periodo(m, d, stc, v, INIZIO, vault.FINE_SVILUPPO)
            mc = misure(xc, spy, cont)
            epc = episodi(stc[in_svil])
            reg(f"{v}_al_contrario", {**par, "contrario": True}, mc, {"episodi": epc[0]}, "controllo: più SPY quando i dirigenti comprano poco")
            out["varianti"][v]["contrario"] = {**mc, "episodi": epc[0], "settimane_di_piu": epc[2]}

            # 1.000 serie spostate di un numero a caso di settimane
            dd = d[in_svil]
            mm_ = m.loc[INIZIO:vault.FINE_SVILUPPO]
            base = st[in_svil]
            passi = rng.integers(1, len(base), N_SPOSTATE)
            R = np.stack([np.roll(base, k) for k in np.r_[0, passi]], axis=1)
            primo = idx.get_loc(mm_.index[0])
            w0 = np.tile(pesi[primo - 1], (R.shape[1], 1))
            xs = simula(mm_, mm_.index.get_indexer(dd["ordine"]), bersagli(R, v), w0)[0]
            assert np.abs(xs[:, 0] - x.to_numpy()).max() < 1e-12
            ann = np.prod(1 + xs, axis=0) ** (GIORNI / len(mm_)) - 1
            ecc = xs - cont.reindex(mm_.index).to_numpy()[:, None]
            sh = ecc.mean(0) / ecc.std(0, ddof=1) * np.sqrt(GIORNI)
            eq = np.cumprod(1 + xs, axis=0)
            dis = (eq / np.maximum.accumulate(np.maximum(eq, 1.0), axis=0) - 1).min(0)
            sp = {"n": N_SPOSTATE, "annuo_mediana": float(np.median(ann[1:])), "annuo_p95": float(np.percentile(ann[1:], 95)),
                  "percentile_annuo": float((ann[1:] < ann[0]).mean()), "sharpe_mediana": float(np.median(sh[1:])),
                  "sharpe_p95": float(np.percentile(sh[1:], 95)), "percentile_sharpe": float((sh[1:] < sh[0]).mean()),
                  "discesa_mediana": float(np.median(dis[1:])),
                  "quota_che_passa_il_criterio": float(((ann[1:] > mm["annuo_spy"]) & (dis[1:] >= mm["discesa_spy"] - TOLL)).mean())}
            pd.DataFrame({"spostamento": passi, "annuo": ann[1:], "sharpe": sh[1:], "discesa": dis[1:]}).to_csv(RIS / f"spostate_{v}.csv", index=False)
            reg(f"{v}_1000_spostate", {**par, "spostate": N_SPOSTATE}, None,
                {"giorni": len(mm_), "annuo_conto": round(sp["annuo_mediana"], 5), "sharpe_oltre_contanti": round(sp["sharpe_mediana"], 3),
                 "discesa": round(sp["discesa_mediana"], 5)},
                f"controllo: mediane delle 1000; p95 annuo {sp['annuo_p95']:.4f}; {v} al percentile {sp['percentile_annuo']:.3f} (annuo) "
                f"e {sp['percentile_sharpe']:.3f} (Sharpe)")
            out["varianti"][v]["spostate"] = sp

            # lettura 2006-2015 (non ufficiale)
            xv, _, cv, dv, mv, _ = periodo(m, d, st, v, INIZIO_VECCHIO, FINE_VECCHIO, tasso_vecchio=True)
            mo = misure(xv, spy, cont)
            prima = (d["ordine"] <= FINE_VECCHIO).to_numpy()
            epv = episodi(st[prima])
            reg(f"{v}_2006_2015", {**par, "debito": "DTB3 del giorno prima + 1,5%"}, mo,
                {"episodi": epv[0], "costi_anno": round(float(cv.sum() / len(xv) * GIORNI), 6), "debito_anno": round(float(dv.sum() / len(xv) * GIORNI), 5)},
                f"lettura non ufficiale {xv.index[0].date()} - 2015-12-31, solo informazione")
            out["varianti"][v]["vecchio"] = {**mo, "episodi": epv[0], "settimane_di_piu": epv[2], "margine_violato": mv,
                                             "dal": str(xv.index[0].date())}
            serie[f"{v}_2006_2015"] = xv
            if c["giu"] is not None:
                xn, *_ = periodo(m, d, st, v, INIZIO, vault.FINE_SVILUPPO, cassa_rende=False)
                mn = misure(xn, spy, cont)
                reg(f"{v}_senza_interessi_sulla_cassa", {**par, "cassa_rende": False}, mn, None,
                    "solo informazione: la parte non investita non rende")
                out["varianti"][v]["senza_interessi"] = mn
        except Exception as ex:
            reg(v, {"variante": v}, note=repr(ex)[:200], esito="errore")
            raise

    # correlazione (oltre i contanti) con le promosse
    from stock.ricerca.prova_120 import serie as S
    corr = {}
    for n in PROMOSSE:
        s = S.serie_2016_2024(n)
        if S.S20[n][2] != "E":
            s = s - cont.reindex(s.index)
        for v in VARIANTI:
            a = serie[v] - cont.reindex(serie[v].index)
            z = pd.concat([a, s], axis=1).dropna()
            corr.setdefault(v, {})[n] = float(z.iloc[:, 0].corr(z.iloc[:, 1]))
    out["correlazioni"] = corr

    g_out = pd.DataFrame({v: serie[v] for v in VARIANTI})
    g_out["SPY"], g_out["contanti"] = spy.reindex(g_out.index), cont.reindex(g_out.index)
    g_out.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="giorno")
    pd.DataFrame({v: serie[f"{v}_2006_2015"] for v in VARIANTI}).to_csv(RIS / "rendimenti_2006_2015.csv", index_label="giorno")
    settimane.to_csv(RIS / "segnale_settimanale.csv")
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    for v, r in out["varianti"].items():
        print(f"{v} annuo {r['annuo']*100:.1f}% (SPY {r['annuo_spy']*100:.1f}) discesa {r['discesa']*100:.1f} ({r['discesa_spy']*100:.1f}) "
              f"Sh {r['sharpe']:.2f} t {r['t']:.2f} pSPY {r['p_spy']:.2f} neg {r['anni_neg']} ep {r['episodi']}/{r['episodi_uniti']} "
              f"crit {r['criterio']} esame {r['esame']} | contr {r['contrario']['annuo']*100:.1f} | pct {r['spostate']['percentile_annuo']:.2f}/"
              f"{r['spostate']['percentile_sharpe']:.2f} | 06-15 {r['vecchio']['annuo']*100:.1f}/{r['vecchio']['discesa']*100:.0f} "
              f"(SPY {r['vecchio']['annuo_spy']*100:.1f}/{r['vecchio']['discesa_spy']*100:.0f})")
    return out


if __name__ == "__main__":
    principale("--senza-registro" not in sys.argv)
