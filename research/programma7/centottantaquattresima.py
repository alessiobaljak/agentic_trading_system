"""Prova 184 (CENTOTTANTAQUATTRESIMA.md, regole f78610e): la tendenza a piu' orizzonti (canali di Donchian a 9 orizzonti) sulle 20 monete
piu' scambiate, pesi dalla volatilita'. Solo periodo di sviluppo (1 gennaio 2021 - 31 dicembre 2024), dati solo con research/src/vault.py.
Uso (dalla radice del repo):  python3 -m research.programma7.centottantaquattresima
Scrive in research/programma7/risultati_centottantaquattresima/ e in research/trials/centottantaquattresima.csv.
Letture delle regole: elenco in RISULTATI_CENTOTTANTAQUATTRESIMA.md (ultima sezione)."""
from __future__ import annotations

import json
import sys
import traceback
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

from research.programma5.strumenti import motore5 as m5
from research.programma6 import asticella as ast
from research.programma6 import seconda as sc
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centottantaquattresima"
ID, SEME = "centottantaquattresima", 184
ORIZZONTI = (5, 10, 20, 30, 60, 90, 150, 250, 360)
N_MONETE, GIORNI_VOLUME, GIORNI_VOL, STORIA = 20, 30, 30, 365
TETTO_MONETA, SOGLIA_RIBILANCIO = 0.25, 0.01
TAKER, MAKER = m5.TAKER, m5.MAKER
INIZIO = sc.giorno(2021, 1, 1)          # primo giorno del conto (giorno dall'epoca)


@njit(cache=True)
def _stato(c, entra, mid, esce_se_sopra):
    """Stato 0/1: entra quando `entra`; resta finche' la chiusura non attraversa il punto di mezzo del canale (non si ricalcola)."""
    n = len(c)
    out = np.zeros(n, np.int8)
    on = False
    for t in range(n):
        if on:
            if mid[t] == mid[t]:
                if (esce_se_sopra and c[t] > mid[t]) or ((not esce_se_sopra) and c[t] < mid[t]):
                    on = False
        elif entra[t] and mid[t] == mid[t]:
            on = True
        out[t] = 1 if on else 0
    return out


def stati(pan: dict) -> tuple:
    """(lunghi, corti): per ogni giorno e moneta il numero di orizzonti (0-9) con lo stato dentro. La decisione del giorno t usa la
    chiusura di t e i canali dei L giorni prima (t-L..t-1): niente dopo t."""
    C, H, L = pan["close"], pan["high"], pan["low"]
    T, S = C.shape
    lung = np.zeros((T, S), np.int8)
    cor = np.zeros((T, S), np.int8)
    for j in range(S):
        ok = np.isfinite(C[:, j]) & np.isfinite(H[:, j]) & np.isfinite(L[:, j])
        if ok.sum() < min(ORIZZONTI) + 2:
            continue
        c, h, l = C[ok, j], pd.Series(H[ok, j]), pd.Series(L[ok, j])
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            for per in ORIZZONTI:
                mx = h.rolling(per).max().shift(1).to_numpy()
                mn = l.rolling(per).min().shift(1).to_numpy()
                mid = (mx + mn) / 2
                with np.errstate(invalid="ignore"):
                    su = c > mx
                    giu = c < mn
                lung[ok, j] += _stato(c, su, mid, False)       # lungo: esce se la chiusura scende sotto il punto di mezzo
                cor[ok, j] += _stato(c, giu, mid, True)         # corto: esce se la chiusura sale sopra il punto di mezzo
    return lung, cor


def universo_e_sigma(pan: dict) -> tuple:
    """Maschera (T,S) delle 20 monete con piu' dollari scambiati nei 30 giorni fino a t (compreso), con almeno 365 giorni di storia e
    la candela del giorno t; sigma = deviazione standard (ddof=1) dei rendimenti giornalieri dei 30 giorni fino a t."""
    C, V = pan["close"], pan["quote_volume"]
    T, S = C.shape
    ok = np.isfinite(C)
    primo = np.where(ok.any(axis=0), ok.argmax(axis=0), T)
    cs = np.vstack([np.zeros((1, S)), np.cumsum(np.nan_to_num(V), axis=0)])
    vol30 = np.full((T, S), np.nan)
    for t in range(GIORNI_VOLUME - 1, T):
        vol30[t] = cs[t + 1] - cs[t + 1 - GIORNI_VOLUME]
    r = pd.DataFrame(C).pct_change(fill_method=None)
    sigma = r.rolling(GIORNI_VOL, min_periods=GIORNI_VOL).std().to_numpy()
    U = np.zeros((T, S), bool)
    for t in range(T):
        amm = ok[t] & (t - primo + 1 >= STORIA) & (np.nan_to_num(vol30[t]) > 0) & np.isfinite(sigma[t]) & (sigma[t] > 0)
        cand = np.flatnonzero(amm)
        if len(cand):
            U[t, cand[np.argsort(-vol30[t, cand], kind="stable")][:N_MONETE]] = True
    return U, sigma


def pesi(pan: dict, lung, cor, U, sigma, corto: bool) -> np.ndarray:
    """Pesi obiettivo decisi alla chiusura di t per il giorno t+1: quota (n.orizzonti dentro / 9) x (1/sigma) / somma(1/sigma sulle 20),
    tetto 25% a moneta (taglio, il resto resta in contanti); zero se manca la candela del giorno dopo."""
    quota = (lung.astype(float) - (cor if corto else 0)) / len(ORIZZONTI)
    with np.errstate(divide="ignore", invalid="ignore"):
        inv = np.where(U, 1.0 / sigma, 0.0)
    somma = inv.sum(axis=1, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        W = np.where(somma > 0, quota * inv / somma, 0.0)
    W = np.clip(W, -TETTO_MONETA, TETTO_MONETA)
    ass = np.abs(W).sum(axis=1, keepdims=True)
    W = np.where(ass > 1, W / ass, W)                                   # somma dei valori assoluti al massimo 100% (non scatta mai)
    O = pan["open"]
    domani = np.vstack([np.isfinite(O[1:]), np.zeros((1, O.shape[1]), bool)])
    return np.where(domani, W, 0.0)


def conto(pan: dict, W: np.ndarray, r0: int) -> pd.DataFrame:
    """Il conto giornaliero dal giorno di indice r0. Ribilancio per moneta solo se |obiettivo - peso attuale| > 1 punto (o se l'obiettivo
    e' zero e c'e' ancora qualcosa); gli altri pesi derivano con i prezzi. Costi: commissione a mercato + scarto della moneta sul
    valore scambiato; in piu' la versione con ordine limite (0,02%). Funding vero sulla posizione tenuta."""
    r = sc.rendimenti(pan)
    F = np.nan_to_num(pan["funding"])
    costo = np.array([TAKER + m5.scarto(s) for s in pan["simboli"]])
    costo_lim = np.array([MAKER + m5.scarto(s) for s in pan["simboli"]])
    T, S = W.shape
    att = np.zeros(S)
    righe = []
    for h in range(r0, T):
        obj = W[h - 1]
        d = obj - att
        tratta = (np.abs(d) > SOGLIA_RIBILANCIO) | ((obj == 0) & (att != 0))
        nuovo = np.where(tratta, obj, att)
        scambio = np.abs(nuovo - att)
        sp, sp_l = float(scambio @ costo), float(scambio @ costo_lim)
        lo = float(nuovo @ r[h])
        fu = float(nuovo @ F[h])
        netto = lo - sp - fu
        entr = int(((att == 0) & (nuovo != 0)).sum())
        usc = int(((att != 0) & (nuovo == 0)).sum())
        righe.append((pan["t0"] + h, lo, sp, sp_l, fu, netto, lo - sp_l - fu, scambio.sum(), np.abs(nuovo).sum(), nuovo.sum(), entr, usc,
                      int((nuovo != 0).sum())))
        att = nuovo * (1 + r[h]) / (1 + netto) if 1 + netto > 0 else np.zeros(S)
    return pd.DataFrame(righe, columns=["giorno", "lordo", "spese", "spese_limite", "funding", "netto", "netto_limite", "giro",
                                        "esposizione", "netta", "entrate", "uscite", "monete"]).set_index("giorno")


def settimane(d: pd.DataFrame, colonna="netto") -> pd.Series:
    """Settimane lunedi'-domenica intere nel periodo di sviluppo (la prima parte dal 1 gennaio 2021: si tiene dal primo lunedi' in poi)."""
    g = d[colonna]
    lun = ast._lunedi(g.index)
    s = g.groupby(lun).sum()
    n = g.groupby(lun).size()
    s = s[(n == 7) & (s.index >= INIZIO) & (s.index + 6 <= vault.GIORNO_FINE)]
    return s


def misure(d: pd.DataFrame, s: pd.Series) -> dict:
    eq = (1 + d["netto"]).cumprod()
    dd = float((eq / eq.cummax() - 1).min())
    anno = pd.to_datetime(d.index.values * 86400, unit="s").year
    comp = {int(a): float((1 + d["netto"][anno == a]).prod() - 1) for a in sorted(set(anno))}
    sh = float(s.mean() / s.std(ddof=1) * np.sqrt(52)) if s.std(ddof=1) > 0 else float("nan")
    spese_anno = {int(a): float(d["spese"][anno == a].sum()) for a in sorted(set(anno))}
    return {"giorni": int(len(d)), "settimane": int(len(s)), "rendimento_composto": float(eq.iloc[-1] - 1), "discesa_max": dd,
            "sharpe_settimanale_52": sh, "per_anno_composto": comp, "spese_anno": spese_anno,
            "spese_totali": float(d["spese"].sum()), "spese_limite_totali": float(d["spese_limite"].sum()),
            "funding_totale": float(d["funding"].sum()), "lordo_totale": float(d["lordo"].sum()),
            "giro_medio_giorno": float(d["giro"].mean()), "esposizione_media": float(d["esposizione"].mean()),
            "quota_giorni_in_contanti": float((d["esposizione"] < 1e-12).mean()),
            "entrate_anno": {int(a): int(d["entrate"][anno == a].sum()) for a in sorted(set(anno))},
            "uscite_anno": {int(a): int(d["uscite"][anno == a].sum()) for a in sorted(set(anno))},
            "rendimento_netto_limite": float((1 + d["netto_limite"]).prod() - 1),
            "costo_medio_per_giro": float(d["spese"].sum() / d["giro"].sum()) if d["giro"].sum() > 0 else float("nan")}


def main() -> None:
    RIS.mkdir(exist_ok=True)
    cfg = {"orizzonti": ORIZZONTI, "monete": N_MONETE, "tetto": TETTO_MONETA, "ribilancio": SOGLIA_RIBILANCIO, "taker": TAKER,
           "maker": MAKER, "giorni_vol": GIORNI_VOL, "giorni_volume": GIORNI_VOLUME, "storia": STORIA, "inizio": "2021-01-01",
           "fine": "2024-12-31"}
    out, serie = {}, {}
    try:
        pan = vault.pannello_sviluppo()
        assert pan["t0"] + pan["close"].shape[0] - 1 == vault.GIORNO_FINE, "il pannello non finisce al 31 dicembre 2024"
        lung, cor = stati(pan)
        U, sigma = universo_e_sigma(pan)
        r0 = INIZIO - pan["t0"]
        print(f"pannello {pan['close'].shape}, universo medio {U[r0:].sum(1).mean():.1f} monete, inizio riga {r0}")
    except Exception as e:  # noqa: BLE001
        traceback.print_exc()
        for v in ("A", "B"):
            prove.registra(ID, v, {**cfg, "variante": v}, "1 giorno", 0, {}, "ERRORE", f"interrotta: {e!r}", seme=SEME)
        sys.exit(1)
    for v, corto in (("A", False), ("B", True)):
        par = {**cfg, "variante": v, "corto": corto}
        try:
            W = pesi(pan, lung, cor, U, sigma, corto)
            d = conto(pan, W, r0)
            vault.controlla_serie(d["netto"], "giorni")
            s = settimane(d)
            vault.controlla_serie(s, "settimane")
            d.to_csv(RIS / f"giorni_{v}.csv.gz")
            s.rename("netto").to_frame().to_csv(RIS / f"settimane_{v}.csv.gz")
            sl = settimane(d, "netto_limite")
            sl.rename("netto").to_frame().to_csv(RIS / f"settimane_{v}_limite.csv.gz")
            m = misure(d, s)
            serie[f"184 {v}"] = s
            out[v] = m
            print(v, f"rend {m['rendimento_composto']:+.1%} dd {m['discesa_max']:.1%} sharpe {m['sharpe_settimanale_52']:.2f} "
                     f"spese {m['spese_totali']:.3f} esp {m['esposizione_media']:.2f} contanti {m['quota_giorni_in_contanti']:.0%}")
            out[v]["_par"] = par
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            prove.registra(ID, v, par, "1 giorno", 0, {}, "ERRORE", f"interrotta: {e!r}", seme=SEME)
            continue
    if serie:
        # correlazione con F5 e G1 sugli stessi giorni (settimane del periodo di sviluppo)
        ref = {"G1": QUI / "risultati_prima" / "settimane_G1.csv.gz", "F5": QUI / "risultati_ventiquattresima" / "settimane_F5.csv.gz"}
        rs = {k: pd.read_csv(f, index_col=0)["netto"] for k, f in ref.items()}
        ex = ast.esame(serie, list(serie))
        for v in ("A", "B"):
            if v not in out:
                continue
            s = serie[f"184 {v}"]
            m = out[v]
            for k, x in rs.items():
                j = pd.concat([s, x], axis=1, join="inner").dropna()
                m[f"correlazione_{k}"] = float(j.corr().iloc[0, 1])
                m[f"settimane_comuni_{k}"] = int(len(j))
            c = ex["candidate"][f"184 {v}"]
            m["esame"] = {"esito": c["in_vigore"]["esito"], "probabilita": c["in_vigore"]["probabilita"], "t": c["in_vigore"]["t"],
                          "settimane_efficaci": c["in_vigore"]["settimane_efficaci"], "per_anno": c["in_vigore"]["per_anno"],
                          "ogni_anno_positivo": c["in_vigore"]["ogni_anno_positivo"], "annuo": c["misure"]["annuo"],
                          "regola_prima": c["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"],
                          "gruppo": c["gruppo"], "famiglie": ex["in_vigore"]["famiglie"]}
            par = m.pop("_par")
            esito = m["esame"]["esito"] + ("; correlazione sopra 0,3" if max(abs(m["correlazione_G1"]), abs(m["correlazione_F5"])) > 0.3 else "")
            prove.registra(ID, v, par, "1 giorno (settimane lun-dom per l'esame)", m["giorni"],
                           {"rend": m["rendimento_composto"], "dd": m["discesa_max"], "sharpe": m["sharpe_settimanale_52"],
                            "t": m["esame"]["t"], "p": m["esame"]["probabilita"], "corr_F5": m["correlazione_F5"],
                            "corr_G1": m["correlazione_G1"], "spese": m["spese_totali"]}, esito, "", seme=SEME)
    (RIS / "esame.json").write_text(json.dumps(out, indent=1, default=str, ensure_ascii=False))
    print("fatto")


if __name__ == "__main__":
    main()
