"""Revisione avversariale della prova 34 (13 dicembre 2026): conti rifatti da zero, senza importare prova.py.
Lancio: python3 -m stock.revisioni.repro_prova034   (scrive repro_prova034_esito.json; a schermo poche righe)."""
from __future__ import annotations
import json, math
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

DATI = Path(__file__).resolve().parents[1] / "ricerca" / "dati"
FINE = pd.Timestamp("2024-12-31")          # periodo chiuso: nulla dopo questa data entra in memoria
INIZIO = pd.Timestamp("2008-01-02")
G = 252
OUT = Path(__file__).with_name("repro_prova034_esito.json")


def leggi(nome):
    d = pd.read_csv(DATI / nome, index_col=0, parse_dates=True)
    d = d[d.index <= FINE]                 # taglio immediato, prima di qualsiasi uso
    return d


def controlli_dati(spy, vix, v3):
    r = {}
    for n, d in (("SPY", spy), ("VIX", vix), ("VIX3M", v3)):
        idx = d.index
        r[n] = {"righe": len(d), "primo": str(idx[0].date()), "ultimo": str(idx[-1].date()), "ordinato": bool(idx.is_monotonic_increasing),
                "duplicati": int(idx.duplicated().sum()), "con_ora": bool((idx != idx.normalize()).any()),
                "nan_close": int(d["Close"].isna().sum()), "close_non_positivo": int((d["Close"] <= 0).sum()),
                "sabati_domeniche": int((idx.dayofweek >= 5).sum())}
    per = spy.index[(spy.index >= INIZIO)]
    # giorni feriali senza SPY (feste di borsa e chiusure), per anno
    feriali = pd.bdate_range(INIZIO, FINE)
    manca = feriali.difference(spy.index)
    r["SPY_feriali_mancanti_per_anno"] = pd.Series(manca.year).value_counts().sort_index().to_dict()
    r["SPY_feriali_mancanti_fuori_feste_tipiche"] = [str(x.date()) for x in manca if not (
        (x.month, x.day) in {(1, 1), (7, 4), (12, 25), (1, 2), (7, 5), (7, 3), (12, 26), (12, 24), (12, 31)} or
        (x.month in (1, 2, 5, 9, 11) and x.dayofweek in (0, 3, 4)) or x.month in (3, 4))]
    for n, d in (("VIX", vix), ("VIX3M", v3)):
        c = d["Close"].reindex(per)
        r[n + "_mancanti_su_giorni_SPY"] = int(c.isna().sum())
        extra = d.index[(d.index >= INIZIO)].difference(spy.index)
        r[n + "_giorni_senza_SPY"] = [str(x.date()) for x in extra]
        cc = d["Close"][d.index >= INIZIO]
        r[n + "_chiusure_uguali_al_giorno_prima"] = int((cc.diff() == 0).sum())
        lr = np.log(cc).diff().abs()
        r[n + "_salti_oltre_40pct"] = {str(k.date()): round(float(v), 3) for k, v in lr[lr > np.log(1.4)].items()}
        hl = d[(d.index >= INIZIO)]
        r[n + "_giorni_OHLC_identici"] = int(((hl["Open"] == hl["High"]) & (hl["High"] == hl["Low"]) & (hl["Low"] == hl["Close"])).sum())
    # allineamento delle date: variazione del VIX contro rendimento dello SPY nello stesso giorno e spostato di un giorno
    s = spy["Adj Close"].pct_change(); dv = vix["Close"].pct_change().reindex(s.index)
    m = s.index >= INIZIO
    r["corr_dVIX_SPY_stesso_giorno"] = float(s[m].corr(dv[m]))
    r["corr_dVIX_SPY_VIX_un_giorno_dopo"] = float(s[m].corr(dv.shift(-1)[m]))
    r["corr_dVIX_SPY_VIX_un_giorno_prima"] = float(s[m].corr(dv.shift(1)[m]))
    # dividendi: cambi del rapporto Adj/Close per anno (circa 4 l'anno attesi)
    rap = (spy["Adj Close"] / spy["Close"])[spy.index >= INIZIO]
    salti = rap.pct_change().abs() > 1e-4
    r["SPY_cambi_rapporto_adj_close_per_anno"] = pd.Series(rap.index[salti].year).value_counts().sort_index().to_dict()
    return r


def premio(spy_adj, vix, R, scala=252.0):
    ret = spy_adj.pct_change().to_numpy()
    n = len(ret); real = np.full(n, np.nan)
    for i in range(R, n):
        w = ret[i - R + 1:i + 1]
        if np.isnan(w).any():
            continue
        real[i] = np.std(w, ddof=1) * math.sqrt(scala) * 100
    return vix.to_numpy() ** 2 - real ** 2


def serie(pos, ret, giorni_cal, lato=1e-4, sec=0.0000206, prestito=0.003):
    """pos[i] = esposizione sul rendimento del giorno i (da chiusura i-1 a chiusura i). Costo del cambio pos[i]->pos[i+1] nel giorno i."""
    n = len(pos); net = np.zeros(n); lordo = np.zeros(n)
    for i in range(n):
        lordo[i] = pos[i] * ret[i]
        c = 0.0
        if i + 1 < n:
            dv = pos[i + 1] - pos[i]
            c = lato * abs(dv) + sec * max(-dv, 0.0)
        c += prestito / 365.0 * giorni_cal[i] * max(-pos[i], 0.0)
        net[i] = lordo[i] - c
    return net, lordo


def nw_rapporto(v, L=20):
    u = v - v.mean(); n = len(u); s = u @ u / n; s0 = s
    for k in range(1, L + 1):
        s += 2 * (1 - k / (L + 1)) * (u[k:] @ u[:-k]) / n
    return s0 / s


def psr(sr_a, n, sk, ku, sr0_a=0.0):
    sr, s0 = sr_a / math.sqrt(G), sr0_a / math.sqrt(G)
    return float(stats.norm.cdf((sr - s0) * math.sqrt(n - 1) / math.sqrt(max(1e-12, 1 - sk * sr + (ku - 1) / 4 * sr * sr))))


def sr0_atteso(sharpes, N):
    sd = np.std(np.array(sharpes) / math.sqrt(G), ddof=1); g = 0.5772156649
    return sd * ((1 - g) * stats.norm.ppf(1 - 1 / N) + g * stats.norm.ppf(1 - 1 / (N * math.e))) * math.sqrt(G)


def misure(x: pd.Series, spyr: pd.Series, pos: pd.Series | None = None) -> dict:
    v = x.to_numpy(); eq = np.cumprod(1 + v); picco = np.maximum.accumulate(eq); dd = eq / picco - 1
    sh = v.mean() / v.std(ddof=1) * math.sqrt(G)
    giu = v[v < 0]; sortino = v.mean() / math.sqrt((np.minimum(v, 0) ** 2).mean()) * math.sqrt(G)
    # durata della discesa più lunga (giorni di borsa sotto il massimo)
    sotto = dd < 0; lunga = cur = 0
    for b in sotto:
        cur = cur + 1 if b else 0; lunga = max(lunga, cur)
    imin = int(dd.argmin()); ipic = int(np.argmax(eq[:imin + 1]))
    rec = np.where(eq[imin:] >= eq[ipic])[0]
    rapporto = nw_rapporto(v); neff = max(3, int(round(len(v) * rapporto)))
    sk = float(pd.Series(v).skew()); ku = float(pd.Series(v).kurt() + 3)
    anni = {int(a): float((1 + s).prod() - 1) for a, s in x.groupby(x.index.year)}
    guad = v.sum()
    top5 = np.sort(v)[-5:].sum()
    mesi = x.groupby([x.index.year, x.index.month]).sum().sort_values()
    out = {"giorni": len(v), "sharpe": float(sh), "sortino": float(sortino), "annuo_composto": float(eq[-1] ** (G / len(v)) - 1),
           "discesa_max": float(dd.min()), "discesa_picco": str(x.index[ipic].date()), "discesa_fondo": str(x.index[imin].date()),
           "discesa_recupero": str(x.index[imin + rec[0]].date()) if len(rec) else "mai", "giorni_sotto_massimo_piu_lunghi": int(lunga),
           "t_semplice": float(sh * math.sqrt(len(v) / G)), "rapporto_nw": float(rapporto), "giorni_efficaci": neff,
           "t_robusto": float(sh * math.sqrt(neff / G)), "t_robusto_con_tetto": float(sh * math.sqrt(min(neff, len(v)) / G)),
           "asim": sk, "curt": ku, "anni": anni, "anni_non_positivi": [a for a, r in anni.items() if not r > 0],
           "quota_5_giorni_migliori": float(top5 / guad), "quota_3_mesi_migliori": float(mesi.iloc[-3:].sum() / guad),
           "mesi_migliori": [f"{a}-{m:02d}" for a, m in mesi.index[-3:]]}
    out["psr_senza_sconto"] = psr(sh, neff, sk, ku)
    if pos is not None:
        p = pos.to_numpy()
        out["esposizione"] = float((p != 0).mean())
        # operazioni: tratti consecutivi di posizione lunga
        entra = np.flatnonzero((p[1:] > 0) & (p[:-1] <= 0)) + 1
        if p[0] > 0: entra = np.r_[0, entra]
        esce = np.flatnonzero((p[1:] <= 0) & (p[:-1] > 0)) + 1
        tr = []
        for e in entra:
            f = esce[esce > e]; f = f[0] if len(f) else len(p)
            tr.append(float(np.prod(1 + v[e:f]) - 1))
        tr = np.array(tr)
        out["operazioni"] = int(len(tr)); out["rendimento_medio_operazione"] = float(tr.mean())
        out["costo_medio_operazione_ida_e_ritorno"] = 2 * 1e-4 + 0.0000206
        out["profit_factor"] = float(tr[tr > 0].sum() / -tr[tr < 0].sum())
        out["operazioni_vincenti"] = float((tr > 0).mean())
        out["durata_media_giorni"] = float(p[p > 0].size / max(1, len(tr)))
    # clima: rendimento dello SPY sui 252 giorni precedenti (fino a ieri, solo per il rapporto): rialzo > +10%, ribasso < -10%, laterale fra
    return out


def main():
    spyd, vixd, v3d = leggi("SPY.csv"), leggi("p34_yahoo_VIX.csv"), leggi("p34_yahoo_VIX3M.csv")
    esito = {"dati": controlli_dati(spyd, vixd, v3d)}
    spy = spyd["Adj Close"].astype(float); idx = spy.index
    vix = vixd["Close"].reindex(idx); v3 = v3d["Close"].reindex(idx)
    ret = spy.pct_change().to_numpy()
    cal = np.r_[1, np.diff(idx.values).astype("timedelta64[D]").astype(int)]
    fin = (idx >= INIZIO) & (idx <= FINE)
    spyr = pd.Series(ret, index=idx)[fin]
    sma200 = spy.rolling(200).mean().to_numpy(); vm10 = vix.rolling(10).mean().to_numpy()

    def da_segnale(sig, lag=2, corto=False, tenuta=None):
        s = np.asarray(sig, float); n = len(s); p = np.zeros(n)
        for i in range(n):
            if tenuta:
                ok = [s[j] for j in range(i - lag - tenuta + 1, i - lag + 1) if j >= 0]
                p[i] = max(ok) if ok else 0.0
            else:
                j = i - lag
                if j < 0: p[i] = np.nan; continue
                p[i] = 1.0 if s[j] > 0 else (-1.0 if corto else 0.0)
        return p

    def gira(sig, lag=2, corto=False, tenuta=None, lato=1e-4, prestito=0.003):
        p = da_segnale(sig, lag, corto, tenuta)
        net, lordo = serie(p, ret, cal, lato=lato, prestito=prestito)
        return pd.Series(net, index=idx)[fin], pd.Series(lordo, index=idx)[fin], pd.Series(p, index=idx)[fin]

    vix_np, v3_np = vix.to_numpy(), v3.to_numpy()
    tutte = {}
    for soglia in (0.90, 0.95, 1.00):
        sig = (vix_np / v3_np) < soglia
        for corto in (False, True):
            tutte[f"A|{soglia}|{'lungo_o_corto' if corto else 'lungo_o_fuori'}"] = gira(sig, corto=corto)[0]
    for R in (10, 21):
        pv = premio(spy, vix, R)
        med = np.full(len(pv), np.nan)
        for i in range(252, len(pv)):
            med[i] = np.nanmedian(pv[i - 252:i]) if not np.isnan(pv[i - 252:i]).any() else np.nan
        for regola, sig in (("positivo", pv > 0), ("sopra_mediana_252", pv > med)):
            for corto in (False, True):
                tutte[f"B|{R}|{regola}|{'lungo_o_corto' if corto else 'lungo_o_fuori'}"] = gira(sig, corto=corto)[0]
    for X in (0.10, 0.15):
        for T in (1, 5):
            sig = ((vix_np / vm10 - 1) >= X) & (spy.to_numpy() > sma200)
            tutte[f"C|{X}|{T}"] = gira(sig, tenuta=T)[0]
    sh = {k: float(v.mean() / v.std(ddof=1) * math.sqrt(G)) for k, v in tutte.items()}
    esito["sharpe_18"] = sh
    s0 = sr0_atteso(list(sh.values()), 18)
    esito["soglia_sconto_N18"] = float(s0)

    best = "B|10|positivo|lungo_o_fuori"
    pv10 = premio(spy, vix, 10)
    x, lordo, pos = gira(pv10 > 0)
    m = misure(x, spyr, pos); ms = misure(spyr, spyr)
    m["psr_sconto_N18"] = psr(m["sharpe"], m["giorni_efficaci"], m["asim"], m["curt"], s0)
    m["psr_sconto_N18_giorni_veri"] = psr(m["sharpe"], m["giorni"], m["asim"], m["curt"], s0)
    m["p_batte_spy"] = psr(m["sharpe"], m["giorni_efficaci"], m["asim"], m["curt"], ms["sharpe"])
    m["p_batte_spy_giorni_veri"] = psr(m["sharpe"], m["giorni"], m["asim"], m["curt"], ms["sharpe"])
    m["sharpe_senza_costi"] = float(lordo.mean() / lordo.std(ddof=1) * math.sqrt(G))
    m["beta"] = float(np.cov(x, spyr)[0, 1] / spyr.var()); m["corr"] = float(np.corrcoef(x, spyr)[0, 1])
    m["cambi_anno"] = float((pos.diff().abs() > 0).sum() / 17)
    # clima di mercato: SPY sui 252 giorni prima (solo per il rapporto)
    r252 = spy.pct_change(252).shift(1)[fin]
    clima = pd.cut(r252, [-9, -0.10, 0.10, 9], labels=["ribasso", "laterale", "rialzo"])
    m["per_clima"] = {str(c): {"giorni": int((clima == c).sum()), "annuo_strategia": float(x[clima == c].mean() * G),
                               "annuo_spy": float(spyr[clima == c].mean() * G),
                               "sharpe_strategia": float(x[clima == c].mean() / x[clima == c].std() * math.sqrt(G))} for c in ["rialzo", "laterale", "ribasso"]}
    esito["migliore"] = m; esito["spy"] = {k: ms[k] for k in ("sharpe", "annuo_composto", "discesa_max", "anni")}
    # rendimento dei giorni fuori (lo SPY quando la strategia è fuori) e dentro
    esito["spy_quando_dentro_annuo"] = float(spyr[pos > 0].mean() * G); esito["spy_quando_fuori_annuo"] = float(spyr[pos == 0].mean() * G)
    esito["vol_spy_dentro"] = float(spyr[pos > 0].std() * math.sqrt(G)); esito["vol_spy_fuori"] = float(spyr[pos == 0].std() * math.sqrt(G))

    def riass(x):
        v = x.to_numpy(); a = {int(k): float((1 + s).prod() - 1) for k, s in x.groupby(x.index.year)}
        return {"sharpe": round(float(v.mean() / v.std(ddof=1) * math.sqrt(G)), 3), "annuo": round(float(np.prod(1 + v) ** (G / len(v)) - 1), 4),
                "anni_neg": [k for k, r in a.items() if not r > 0]}
    sens = {}
    for R in (8, 9, 10, 11, 12):
        sens[f"R={R}"] = riass(gira(premio(spy, vix, R) > 0)[0])
    for k in (-40, -20, -10, 10, 20, 40):
        sens[f"PV>{k}"] = riass(gira(pv10 > k)[0])
    for f in (0.8, 0.9, 1.1, 1.2):
        sens[f"VIX x{f}"] = riass(gira((vix.to_numpy() * f) ** 2 - (np.sqrt(np.maximum(vix.to_numpy() ** 2 - pv10, 0))) ** 2 > 0)[0])
    sens["ritardo 1 (non eseguibile: VIX chiude 16:15)"] = riass(gira(pv10 > 0, lag=1)[0])
    sens["ritardo 3"] = riass(gira(pv10 > 0, lag=3)[0])
    sens["ritardo 4"] = riass(gira(pv10 > 0, lag=4)[0])
    sens["costi 0,02% per lato"] = riass(gira(pv10 > 0, lato=2e-4)[0])
    sens["costi 0,05% per lato"] = riass(gira(pv10 > 0, lato=5e-4)[0])
    sens["Close invece di Adj Close per la volatilità"] = riass(gira(premio(spyd["Close"].astype(float), vix, 10) > 0)[0])
    sens["volatilità annualizzata con 365 invece di 252"] = riass(gira(premio(spy, vix, 10, 365.0) > 0)[0])
    # contanti al tasso dei titoli di stato non disponibile qui: si segnala come prudenza
    sens["2016-2024 soli"] = riass(x[x.index >= "2016-01-01"]); sens["2008-2015 soli"] = riass(x[x.index < "2016-01-01"])
    sens["SPY 2016-2024"] = riass(spyr[spyr.index >= "2016-01-01"]); sens["SPY 2008-2015"] = riass(spyr[spyr.index < "2016-01-01"])
    esito["sensibilita"] = sens
    # confronto con la serie salvata dalla prova
    sal = pd.read_csv(Path(__file__).resolve().parents[1] / "ricerca/prova_034/risultati/serie_nette.csv.gz", index_col=0, parse_dates=True)
    col = [c for c in sal.columns if c.startswith("B premio|R=10|positivo|lungo_o_fuori")][0]
    d = (sal[col].reindex(x.index) - x).abs()
    esito["differenza_max_con_serie_della_prova"] = float(d.max())
    OUT.write_text(json.dumps(esito, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print("migliore: Sharpe %.3f annuo %.4f dd %.4f t rob %.2f (tetto %.2f) psr N18 %.3f p>SPY %.3f diff serie %.2e" % (
        m["sharpe"], m["annuo_composto"], m["discesa_max"], m["t_robusto"], m["t_robusto_con_tetto"], m["psr_sconto_N18"], m["p_batte_spy"],
        esito["differenza_max_con_serie_della_prova"]))
    print("soglia N18 %.3f; anni neg %s" % (s0, m["anni_non_positivi"]))


if __name__ == "__main__":
    main()
