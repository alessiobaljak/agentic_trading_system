"""Riproduzione della prova 88 (revisore, 17 dicembre 2026). Solo dati fino al 31/12/2024; non scrive nella cartella della prova.

    python3 -m stock.revisioni.repro_prova088      (dalla radice del repo)

1. Rilancia il codice della prova con le uscite deviate nella cartella temporanea e confronta con risultati/varianti.csv.
2. Rifa' la V3 da zero (calendario, costi, contanti, Sharpe, t di Newey e West, anni, sconto) senza usare prova.py.
3. Diagnosi (non varianti nuove): costi, tetto ai giorni efficaci, dispersione V senza placebo, finestre vicine, mesi migliori.
"""
from __future__ import annotations

import json
import math
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

RADICE = Path(__file__).resolve().parents[2]
DATI = RADICE / "stock" / "ricerca" / "dati"
ESITO = Path(__file__).with_name("repro_prova088_esito.json")
G = 252
INI, FIN = pd.Timestamp("2016-01-04"), pd.Timestamp("2024-12-31")


# ---------------------------------------------------------------- 1. codice della prova, uscite deviate
def ufficiale():
    sys.path.insert(0, str(RADICE))
    from stock.ricerca.prova_088 import prova as P
    tmp = Path(tempfile.mkdtemp(prefix="repro088_"))
    P.RIS, P.REGISTRO = tmp, tmp / "varianti.csv"
    P.principale(registrare=False)
    j = json.loads((tmp / "varianti.json").read_text())
    salvati = pd.read_csv(RADICE / "stock/ricerca/prova_088/risultati/varianti.csv")
    diff = {}
    for v in ("V1", "V2", "V3", "V4", "V5"):
        r = j["risultati"][v]; s = salvati[salvati.variante == v].iloc[-1]
        diff[v] = {"sharpe": abs(r["sharpe"] - s.sharpe_oltre_contanti), "prob8": abs(r["prob_sconto8"] - s.prob_sconto8),
                   "t": abs(r["t_robusto"] - s.t_robusto)}
    ser_nuove = pd.read_csv(tmp / "rendimenti_giornalieri.csv", index_col=0)
    ser_salv = pd.read_csv(RADICE / "stock/ricerca/prova_088/risultati/rendimenti_giornalieri.csv", index_col=0)
    return {"differenze_massime": diff, "serie_giornaliere_max_diff": float((ser_nuove - ser_salv).abs().max().max()),
            "giorni_efficaci_V3": j["risultati"]["V3"]["giorni_efficaci"], "per_variante": j["per_variante"]}


# ---------------------------------------------------------------- 2. da zero
def leggi(nome, col):
    d = pd.read_csv(DATI / nome, index_col=0, parse_dates=True)
    d = d[d.index <= FIN]
    return d[col].astype(float)


def contanti(indice):
    d = pd.read_csv(DATI / "p61_fred_DTB3.csv")
    s = pd.Series(pd.to_numeric(d.iloc[:, 1], errors="coerce").values, index=pd.to_datetime(d.iloc[:, 0])).dropna()
    s = s[s.index <= FIN]
    s = s.reindex(s.index.union(indice)).ffill().shift(1)       # tasso del giorno prima
    return (s.reindex(indice) / 100 / G).fillna(0.0)


def nw_rapporto(x, L=20):
    u = x - x.mean(); n = len(u); s = u @ u / n
    for k in range(1, L + 1):
        s += 2 * (1 - k / (L + 1)) * (u[k:] @ u[:-k]) / n
    return (x.var() / s)


def prob(sr_a, n, sk, ku, sr0_a=0.0):
    sr, sr0 = sr_a / math.sqrt(G), sr0_a / math.sqrt(G)
    den = math.sqrt(max(1e-12, 1 - sk * sr + (ku - 1) / 4 * sr * sr))
    return float(stats.norm.cdf((sr - sr0) * math.sqrt(n - 1) / den))


def sr0_sconto(sharpes, N):
    sd = np.std(np.array(sharpes) / math.sqrt(G), ddof=1); g = 0.5772156649
    return sd * ((1 - g) * stats.norm.ppf(1 - 1 / N) + g * stats.norm.ppf(1 - 1 / (N * math.e))) * math.sqrt(G)


def serie(prezzo, c, primo, ultimo, lato=0.0001, sec=0.0000206, sposta=0):
    """Lungo dalla chiusura del giorno (T0+primo-1) alla chiusura di (T0+ultimo): rendimenti dei giorni T0+primo .. T0+ultimo."""
    r = prezzo.pct_change()
    cal = prezzo.index
    t0 = pd.Series(np.arange(len(cal)), index=cal).groupby(cal.to_period("M")).max().to_numpy()
    tenuto = np.zeros(len(cal), bool); costo = np.zeros(len(cal))
    for t in t0:
        a, b = t + primo - 1 + sposta, t + ultimo + sposta        # a = giorno dell'acquisto, b = giorno della vendita
        if a < 0 or b > len(cal) - 1:
            continue
        tenuto[a + 1:b + 1] = True
        costo[a] += lato; costo[b] += lato + sec
    x = np.where(tenuto, r.to_numpy(), c.to_numpy()) - costo
    return pd.Series(x, index=cal).iloc[1:], pd.Series(tenuto, index=cal).iloc[1:]


def misura(x, c, spy, sharpes_v=None, N=8, tetto=True):
    e = (x - c.reindex(x.index)).loc[INI:FIN]
    v = e.to_numpy()
    sh = v.mean() / v.std(ddof=1) * math.sqrt(G)
    rap = nw_rapporto(v); n_eff = int(round(len(v) * rap)); n_cap = min(n_eff, len(v))
    sk, ku = float(pd.Series(v).skew()), float(pd.Series(v).kurt() + 3)
    se = (spy - c.reindex(spy.index)).loc[INI:FIN].to_numpy()
    sh_spy = se.mean() / se.std(ddof=1) * math.sqrt(G)
    anni = {int(a): float(s.mean() * G) for a, s in e.groupby(e.index.year)}
    eq = np.cumprod(1 + v)
    out = {"giorni": len(v), "sharpe": sh, "annuo_composto_oltre": float(eq[-1] ** (G / len(v)) - 1),
           "discesa": float((eq / np.maximum.accumulate(eq) - 1).min()),
           "giorni_efficaci": n_eff, "t_senza_tetto": sh * math.sqrt(n_eff / G), "t_con_tetto": sh * math.sqrt(n_cap / G),
           "t_semplice": sh * math.sqrt(len(v) / G),
           "prob_spy_senza_tetto": prob(sh, n_eff, sk, ku, sh_spy), "prob_spy_con_tetto": prob(sh, n_cap, sk, ku, sh_spy),
           "sharpe_spy": sh_spy, "anni_somma_oltre": anni, "anni_non_positivi": [a for a, s in anni.items() if not s > 0]}
    if sharpes_v is not None:
        out["sr0"] = sr0_sconto(sharpes_v, N)
        out["prob_sconto"] = prob(sh, n_cap, sk, ku, out["sr0"])
    return out, e


def da_zero():
    ief, tlt = leggi("p28_yahoo_IEF.csv", "AdjClose"), leggi("p28_yahoo_TLT.csv", "AdjClose")
    spy = leggi("SPY.csv", "Adj Close").reindex(ief.index)
    c = contanti(ief.index)
    spy_r = spy.pct_change().iloc[1:]
    S = {}
    # primo/ultimo = primo e ultimo giorno di rendimento rispetto a T0 (acquisto alla chiusura del giorno prima del primo)
    S["V1"], _ = serie(ief, c, -4, 0); S["V2"], _ = serie(tlt, c, -4, 0); S["V3"], ten3 = serie(ief, c, -2, 0)
    S["V4"], _ = serie(ief, c, -4, 2); S["V5"], _ = serie(ief, c, -4, 0, sposta=10)
    sh_all = {k: misura(s, c, spy_r)[0]["sharpe"] for k, s in S.items()}
    t_semp = {k: misura(s, c, spy_r)[0]["t_semplice"] for k, s in S.items()}
    v_sim = [sh_all[k] for k in S if abs(t_semp[k]) <= 3.0]                 # V simmetrica: fuori chi ha |t| sopra 3
    v_senza_placebo = [sh_all[k] for k in ("V1", "V2", "V4")]
    v_tutte_senza_placebo = [sh_all[k] for k in ("V1", "V2", "V3", "V4")]
    out = {"sharpe_varianti": sh_all, "t_semplice": t_semp, "V_usata": v_sim}
    m3, e3 = misura(S["V3"], c, spy_r, v_sim, 8)
    out["V3"] = m3
    out["V3_sconto"] = {f"N={N} V con placebo": prob(m3["sharpe"], min(m3["giorni_efficaci"], m3["giorni"]),
                                                      float(pd.Series(e3).skew()), float(pd.Series(e3).kurt() + 3), sr0_sconto(v_sim, N))
                        for N in (6, 8, 85)}
    sk, ku = float(e3.skew()), float(e3.kurt() + 3); n_cap = min(m3["giorni_efficaci"], m3["giorni"])
    out["V3_sconto"].update({f"N={N} V senza placebo (V1,V2,V4)": prob(m3["sharpe"], n_cap, sk, ku, sr0_sconto(v_senza_placebo, N)) for N in (8, 85)})
    out["V3_sconto"].update({f"N={N} V con V1-V4": prob(m3["sharpe"], n_cap, sk, ku, sr0_sconto(v_tutte_senza_placebo, N)) for N in (8, 85)})
    out["V3_sconto"]["sr0_con_placebo_N8"] = sr0_sconto(v_sim, 8)
    out["V3_sconto"]["sr0_senza_placebo_N8"] = sr0_sconto(v_senza_placebo, 8)
    # costi
    out["V3_costi"] = {}
    for lato in (0.0, 0.0001, 0.0002, 0.0005):
        s, _ = serie(ief, c, -2, 0, lato=lato, sec=0.0000206 if lato else 0.0)
        m, _ = misura(s, c, spy_r, v_sim, 8)
        out["V3_costi"][f"{lato*100:.2f}%"] = {k: m[k] for k in ("sharpe", "annuo_composto_oltre", "t_con_tetto", "prob_sconto", "prob_spy_con_tetto", "anni_non_positivi")}
    # finestre vicine (diagnosi): rendimenti dei giorni T0+primo .. T0+ultimo
    vic = {}
    for nome, p, u in (("T0 solo (1 giorno)", 0, 0), ("T-1..T0 (2)", -1, 0), ("T-2..T0 (3, la V3)", -2, 0), ("T-3..T0 (4)", -3, 0),
                       ("T-4..T0 (5, la V1)", -4, 0), ("T-5..T0 (6)", -5, 0), ("T-3..T-1 (3, un giorno prima)", -3, -1),
                       ("T-1..T+1 (3, un giorno dopo)", -1, 1), ("T-2..T-1 (senza T0)", -2, -1), ("T-2..T+1 (4)", -2, 1)):
        s, _ = serie(ief, c, p, u)
        m, _ = misura(s, c, spy_r)
        vic[nome] = {"sharpe": round(m["sharpe"], 3), "t_con_tetto": round(m["t_con_tetto"], 2), "annuo_oltre": round(m["annuo_composto_oltre"], 4),
                     "anni_non_positivi": m["anni_non_positivi"]}
    out["finestre_vicine_IEF"] = vic
    # TLT a 3 giorni come diagnosi
    s, _ = serie(tlt, c, -2, 0); m, _ = misura(s, c, spy_r)
    out["TLT_3_giorni"] = {"sharpe": m["sharpe"], "anni_non_positivi": m["anni_non_positivi"]}
    # concentrazione: mesi e giorni migliori della V3 (oltre i contanti)
    mesi = e3.groupby(e3.index.to_period("M")).sum().sort_values(ascending=False)
    tot = e3.sum()
    giorni = e3.sort_values(ascending=False)
    out["V3_concentrazione"] = {"somma_oltre_totale": float(tot), "mesi_positivi": int((mesi > 0).sum()), "mesi": int(len(mesi)),
                                "quota_3_mesi_migliori": float(mesi.iloc[:3].sum() / tot), "3_mesi_migliori": [str(p) for p in mesi.index[:3]],
                                "quota_5_giorni_migliori": float(giorni.iloc[:5].sum() / tot),
                                "quota_10_mesi_migliori": float(mesi.iloc[:10].sum() / tot),
                                "sharpe_senza_3_mesi_migliori": float(e3[~e3.index.to_period("M").isin(mesi.index[:3])].pipe(lambda z: z.mean() / z.std() * math.sqrt(G)))}
    # sottoperiodi e lordo
    for nome, a, b in (("2016-2020", "2016-01-04", "2020-12-31"), ("2021-2024", "2021-01-01", "2024-12-31")):
        z = e3.loc[a:b]; out.setdefault("V3_sottoperiodi", {})[nome] = float(z.mean() / z.std() * math.sqrt(G))
    # 2002-2015 (contanti 0 prima del 2006)
    z = (S["V3"] - c.reindex(S["V3"].index)).loc[:"2015-12-31"]
    out["V3_2002_2015"] = {"sharpe": float(z.mean() / z.std() * math.sqrt(G)),
                           "anni_non_positivi": [int(a) for a, s in z.groupby(z.index.year) if not s.sum() > 0]}
    # interessi contati una volta: in finestra x = IEF (niente contanti), fuori x = contanti; oltre = x - c
    dentro = ten3.loc[INI:FIN].to_numpy()
    xs = S["V3"].loc[INI:FIN]; cs = c.reindex(xs.index)
    out["interessi"] = {"fuori_finestra_oltre_contanti_max_abs": float((xs - cs)[~dentro].abs().max()),
                        "nota": "fuori dalla finestra la serie oltre i contanti e' zero salvo i costi dei giorni d'ordine"}
    return out


if __name__ == "__main__":
    o = {"ufficiale": ufficiale(), "da_zero": da_zero()}
    ESITO.write_text(json.dumps(o, indent=1, default=str, ensure_ascii=False))
    d = o["da_zero"]
    print("diff max codice della prova:", o["ufficiale"]["differenze_massime"]["V3"], "serie:", o["ufficiale"]["serie_giornaliere_max_diff"])
    print("V3 da zero:", {k: d["V3"][k] for k in ("sharpe", "t_senza_tetto", "t_con_tetto", "prob_sconto", "prob_spy_senza_tetto", "prob_spy_con_tetto", "anni_non_positivi")})
    print("sconto:", d["V3_sconto"])
    print("costi:", d["V3_costi"])
    print("vicine:", d["finestre_vicine_IEF"])
    print("concentrazione:", d["V3_concentrazione"], d["V3_sottoperiodi"], d["V3_2002_2015"], d["TLT_3_giorni"], d["interessi"])
