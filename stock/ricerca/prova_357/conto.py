"""Prova 357: il conto giorno per giorno (venduto il titolo passato in borsa, comprato IWM). Le scelte sono in AMBIGUITA.md."""
from __future__ import annotations
import contextlib, io, sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.rettifiche import correggi

RIC = Path("/home/user/agentic_trading_system/stock/ricerca")
DATI = RIC / "dati" / "p357"
CONTO0, PESO, POSTI = 10000.0, 0.08, 12
TENUTE = {"A": 126, "B": 63, "C": 252}
SEC, FINRA, FINRA_MAX, REGISTRO, ASTA = 20.60e-6, 0.000166, 8.30, 0.000003, 0.0043
SCARTO, SCARTO_IWM, PRESTITO, DEBITO = 0.0005, 0.0002, 0.03, 0.0675

spy = pd.read_csv(RIC / "dati" / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
CAL = spy[(spy.index >= "2016-01-01") & (spy.index <= "2024-12-31")].index
SPY = spy.pct_change().reindex(CAL)
TASSO = contanti_giornalieri(CAL)
N = len(CAL)
GIORNI_CAL = np.r_[1, np.diff(CAL.values).astype("timedelta64[D]").astype(int)]
PRIMO_MESE = np.r_[False, CAL.month[1:] != CAL.month[:-1]]


def avanti(x):
    return pd.Series(x).ffill().to_numpy()


def serie(d):
    """d: tavola con g, o_a, c_a, o_r, c_r (solo barre con scambi). Rende i vettori sul calendario."""
    d = d.set_index("g").reindex(CAL)
    o, c, ro, rc = (d[k].to_numpy(float) for k in ("o_a", "c_a", "o_r", "c_r"))
    ok = np.flatnonzero(~np.isnan(c))
    return dict(o=o, c=c, ro=ro, rc=rc, cf=avanti(c), rcf=avanti(rc), ultima=int(ok[-1]) if len(ok) else -1)


def carica_casi():
    v = pd.read_parquet(DATI / "casi.parquet")
    p = pd.read_parquet(DATI / "prezzi.parquet")
    P = {k: x.copy() for k, x in p.groupby("chiave")}
    L = []
    for r in v.itertuples():
        d = P[r.chiave].set_index("g")
        with contextlib.redirect_stdout(io.StringIO()):
            C, O = correggi(d[["c_a"]].rename(columns={"c_a": r.sim}), d[["o_a"]].rename(columns={"o_a": r.sim}))
        d["c_a"], d["o_a"] = C[r.sim], O[r.sim]
        s = serie(d.reset_index())
        q = int(CAL.searchsorted(pd.Timestamp(r.quinto)))
        assert CAL[q] == pd.Timestamp(r.quinto)
        L.append(dict(s, sim=r.sim, cik=r.cik, q=q, dol=r.dol))
    return L, serie(P["IWM"])


def tasse_vendita(azioni, valore):
    return SEC * valore + min(FINRA * azioni, FINRA_MAX)


def conto(casi, iwm, tenuta=None, prestito=PRESTITO):
    """casi: lista di dict (vettori, q = giorno 5, x = uscita se gia' fissata). Rende serie del conto e registro."""
    E_serie = np.empty(N)
    vend = np.zeros(N); comp = np.zeros(N); pnl_v = np.zeros(N); pnl_i = np.zeros(N)
    cassa, qI, flusso_v, flusso_i = CONTO0, 0.0, 0.0, 0.0
    E0, S0, L0 = CONTO0, 0.0, 0.0
    spese = dict(mercato=0.0, prestito=0.0, debito=0.0); interessi = 0.0
    salta = dict(senza_scambi=0, sec201=0, caro=0, posti=0, limite200=0, fuori_periodo=0)
    aperte, fatte = [], []
    forzate = riporti = 0
    entrate = {}
    for k in casi:
        if k["q"] + 1 >= N:
            salta["fuori_periodo"] += 1
            continue
        entrate.setdefault(k["q"] + 1, []).append(k)
    io_, ic, iro, irc = iwm["o"], iwm["c"], iwm["ro"], iwm["rc"]

    def chiudi(p, t, forzata=False):
        nonlocal cassa, qI, flusso_v, flusso_i
        k = p["k"]
        tot = sum(a["q"] * a["k"]["cf"][t] for a in aperte)
        V = p["q"] * k["cf"][t]
        costo = (REGISTRO + ASTA) * V / k["rcf"][t]
        cassa -= V + costo; flusso_v -= V; spese["mercato"] += costo
        del aperte[next(i for i, a in enumerate(aperte) if a is p)]
        if aperte:
            az = min(round(qI * V / tot * ic[t] / irc[t]), round(qI * ic[t] / irc[t]))
            u = min(az * irc[t] / ic[t], qI)
        else:
            u = qI; az = u * ic[t] / irc[t]
        inc = u * ic[t]
        costo = (tasse_vendita(az, inc) + (REGISTRO + ASTA) * az) if u > 0 else 0.0
        cassa += inc - costo; flusso_i += inc; spese["mercato"] += costo; qI -= u
        fatte.append(dict(sim=k["sim"], k=k, entrata=p["e"], uscita=t, reso_titolo=k["cf"][t] / p["pe"] - 1, reso_iwm=ic[t] / p["ie"] - 1,
                          forzata=forzata))

    for t in range(N):
        if t:
            g = GIORNI_CAL[t]
            inter = tasso[t] * max(0.0, E0 - L0)
            pr = prestito / 360 * g * S0
            db = DEBITO / 360 * g * max(0.0, L0 - E0)
            cassa += inter - pr - db; interessi += inter; spese["prestito"] += pr; spese["debito"] += db
        aggiunto = 0.0
        for k in sorted(entrate.get(t, []), key=lambda z: -z["dol"]):
            q = k["q"]
            if np.isnan(k["o"][t]):
                salta["senza_scambi"] += 1; continue
            prima = k["c"][:q]; prima = prima[~np.isnan(prima)]
            if k["c"][q] / prima[-1] - 1 <= -0.10 or k["o"][t] / k["c"][q] - 1 <= -0.10:
                salta["sec201"] += 1; continue
            n = int(PESO * E0 // k["rc"][q])
            if n == 0:
                salta["caro"] += 1; continue
            if len(aperte) >= POSTI:
                salta["posti"] += 1; continue
            val = n * k["ro"][t]
            if S0 + L0 + aggiunto + 2 * val > 2 * E0:
                salta["limite200"] += 1; continue
            aggiunto += 2 * val
            costo = tasse_vendita(n, val) + (REGISTRO + ASTA) * n
            cassa += val - costo; flusso_v += val; spese["mercato"] += costo
            m = round(val / iro[t])
            costo = (REGISTRO + ASTA) * m
            cassa -= m * iro[t] + costo; flusso_i -= m * iro[t]; spese["mercato"] += costo; qI += m * iro[t] / io_[t]
            x = k.get("x", t + tenuta if tenuta else None)
            aperte.append(dict(k=k, q=val / k["o"][t], e=t, x=x, pe=k["o"][t], ie=io_[t]))
        for p in list(aperte):
            k = p["k"]
            if (t >= p["x"] and not np.isnan(k["c"][t])) or t > k["ultima"] or t == N - 1:
                chiudi(p, t)
        if PRIMO_MESE[t] and aperte:
            riporti += 1
            bersaglio = 0.0
            for p in aperte:
                k = p["k"]
                att = p["q"] * k["cf"][t - 1] / k["rcf"][t - 1]
                if p["e"] == t or np.isnan(k["c"][t]):
                    bersaglio += p["q"] * k["cf"][t - 1]; continue
                d = int(PESO * E0 // k["rcf"][t - 1]) - round(att)
                if d > 0 and (k["cf"][t] / k["cf"][t - 1] - 1 <= -0.10 or k["cf"][t - 1] / k["cf"][t - 2] - 1 <= -0.10):
                    d = 0
                bersaglio += (att + d) * k["rcf"][t - 1]
                val = d * k["rcf"][t]
                costo = SCARTO * abs(val) + REGISTRO * abs(d) + (tasse_vendita(d, val) if d > 0 else 0.0)
                p["q"] += val / k["cf"][t]; cassa += val - costo; flusso_v += val; spese["mercato"] += costo
            d = round(bersaglio / irc[t - 1]) - round(qI * ic[t - 1] / irc[t - 1])
            val = max(d * irc[t], -qI * ic[t])
            costo = SCARTO_IWM * abs(val) + REGISTRO * abs(d) + (tasse_vendita(-d, -val) if d < 0 else 0.0)
            qI += val / ic[t]; cassa -= val + costo; flusso_i -= val; spese["mercato"] += costo
        while aperte:
            rich = []
            for p in aperte:
                k = p["k"]; V = p["q"] * k["cf"][t]; az = V / k["rcf"][t]
                rich.append(max(2.5 * az, V) if k["rcf"][t] < 5 else max(5 * az, 0.30 * V))
            S = sum(p["q"] * p["k"]["cf"][t] for p in aperte)
            if cassa + qI * ic[t] - S >= sum(rich) + 0.30 * qI * ic[t]:
                break
            forzate += 1
            chiudi(aperte[int(np.argmax(rich))], t, True)
        S = sum(p["q"] * p["k"]["cf"][t] for p in aperte)
        Lg = qI * ic[t] if qI else 0.0
        E = cassa + Lg - S
        E_serie[t] = E; vend[t] = S; comp[t] = Lg; pnl_v[t] = flusso_v - S; pnl_i[t] = flusso_i + Lg
        E0, S0, L0 = E, S, Lg
    assert abs(E_serie[-1] - (CONTO0 + interessi + pnl_v[-1] + pnl_i[-1] - sum(spese.values()))) < 0.01
    assert E_serie.min() > 0
    return dict(E=pd.Series(E_serie, CAL), vend=vend / E_serie, comp=comp / E_serie, pnl_v=pd.Series(pnl_v, CAL), pnl_i=pd.Series(pnl_i, CAL),
                fatte=fatte, salta=salta, spese=spese, interessi=interessi, forzate=forzate, riporti=riporti)


tasso = TASSO.to_numpy()


def misure(E: pd.Series):
    r = E / E.shift(1).fillna(CONTO0) - 1
    curva = np.r_[1.0, np.cumprod(1 + r.to_numpy())]
    m = (1 + r).groupby([r.index.year, r.index.month])
    mesi = m.prod()[m.size() >= 10] - 1
    ecc = r - TASSO
    return dict(r=r, annuo=float(curva[-1] ** (252 / len(r)) - 1), discesa=float((curva / np.maximum.accumulate(curva) - 1).min()),
                sharpe=float(r.mean() / r.std() * np.sqrt(252)), sharpe_oltre=float(ecc.mean() / ecc.std() * np.sqrt(252)),
                mesi=float((mesi > 0).mean()))


def spy_misure():
    return misure((1 + SPY).cumprod() * CONTO0)
