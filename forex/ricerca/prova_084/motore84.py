"""Motore delle ricette 84: ogni giorno, a un'ora fissa di New York, un peso per ogni valuta contro il dollaro; gli ordini passano per le coppie che costano meno.

Conti: quote per coppia in unità della prima valuta, tenute ferme fra un ribilanciamento e l'altro. Chi compra paga prezzo x (1 + differenza), chi vende riceve prezzo; lo scarto a ogni
ordine; gli interessi alle 17:00 di New York di ogni giorno (mercoledì, o giovedì per USDCAD, per tre); il guadagno nasce nella seconda valuta e si porta in dollari al cambio del momento.
Il conto si valuta ogni giorno alle 17:00 con l'ultimo prezzo. Tutto viene da `anni_di_ricerca` e `offerte`."""
from __future__ import annotations
from functools import lru_cache
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from forex.ricerca import anni_di_ricerca as ar, spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_084.base import NY, PASSO, griglia, istante, prezzi, riassunto, spesa

PASSI_ORA = 12                                     # passi di griglia in un'ora


@lru_cache(None)
def tempo():
    """Griglia di 5 minuti e, per ogni giorno di scambio, l'indice di ogni istante del giorno (minuti dalle 17:00 di New York)."""
    g = griglia(); ny = g.tz_localize("UTC").tz_convert(NY); gg = (ny.tz_localize(None) + pd.Timedelta(hours=7)).normalize(); m = np.asarray((ny.hour * 60 + ny.minute - 1020) % 1440)
    t = pd.DataFrame({"i": np.arange(len(g)), "g": gg, "m": m}).pivot_table(index="g", columns="m", values="i"); return g, t[t.index <= ar.FINE]      # il giorno che finisce dopo l'ultimo leggibile non si conta


def a_ora(ora: float) -> np.ndarray:
    """Indice di griglia di quell'ora di New York per ogni giorno di scambio (-1 se non c'è)."""
    return tempo()[1][int(round((ora * 60 - 1020) % 1440))].fillna(-1).astype(int).to_numpy()


@lru_cache(None)
def mercato(coppia: str):
    e, c = prezzi(coppia, tempo()[0]); return e, c


@lru_cache(None)
def offerta(nome: str) -> pd.DataFrame: return riassunto(nome, tempo()[0], None)


def notizie(t) -> np.ndarray:
    """Vero entro 5 minuti da una riunione di banca centrale del file comune (ora del posto)."""
    fusi = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": NY, "NORGES": "Europe/Oslo", "RBA": "Australia/Sydney", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}
    r = ar.riunioni(); u = [pd.Timestamp(f"{d} {h}").tz_localize(fusi[b]).tz_convert("UTC").tz_localize(None) for b, d, h in zip(r["banca"], r["data"], r["ora_locale"]) if ":" in h]
    u = np.sort(istante(pd.DatetimeIndex(u))); x = istante(t); k = np.searchsorted(u, x); M = 300_000_000_000
    return (np.abs(u[np.minimum(k, len(u) - 1)] - x) <= M) | (np.abs(u[np.maximum(k - 1, 0)] - x) <= M)


class Strade:
    """Le coppie fra le valute scelte (più il dollaro) e il modo che costa meno di portare le quote di oggi a quelle volute."""
    def __init__(s, valute: list, solo_dollaro: bool = False):
        s.val = list(valute); tutte = set(s.val) | {"USD"}; s.coppie = [c for c in TUTTE if c[:3] in tutte and c[3:] in tutte and (not solo_dollaro or "USD" in c)]
        s.A = np.array([[(c[:3] == v) * 1.0 - (c[3:] == v) * 1.0 for c in s.coppie] for v in s.val]); s.n = len(s.coppie)

    def porta(s, x, q, costo, libere, leva, attrito=1e-4):
        """x = quota voluta per valuta; q = quote di oggi; costo = metà giro per coppia. Le coppie senza prezzo restano come sono."""
        res = s.A @ np.where(libere, 0, q); k = np.flatnonzero(libere); m = len(k)
        if m == 0: return q
        for f in (1.0, .95, .9, .85, .8, .7, .6, .5, .4, .3, .2, .1, 0.0):                                  # se la leva non basta le quote volute si riducono tutte insieme
            # variabili: p, n >= 0 con quota = p - n; c, v >= 0 con quota - oggi = c - v
            A = np.block([[s.A[:, k], -s.A[:, k], np.zeros((len(s.val), 2 * m))], [np.eye(m), -np.eye(m), -np.eye(m), np.eye(m)]]); b = np.r_[f * x - res, q[k]]; c = np.r_[np.full(2 * m, attrito), costo[k], costo[k]]
            r = linprog(c, A_ub=np.r_[np.ones(2 * m), np.zeros(2 * m)][None], b_ub=[max(leva - np.abs(q[~libere]).sum(), 0)], A_eq=A, b_eq=b, bounds=(0, None), method="highs")
            if r.status == 0: z = q.copy(); z[k] = r.x[:m] - r.x[m:2 * m]; z[np.abs(z) < 1e-9] = 0; return z
        return q


def conto(voluti: np.ndarray, valute: list, ora: float, leva: float = 5.0, mult: float = 1.0, solo_dollaro: bool = False, lotto: float = 0.1, dentro: bool = False) -> dict:
    """voluti[giorno, valuta] = quota del conto per valuta contro il dollaro, decisa con ciò che si sa alle `ora` di New York. NaN = quel giorno non si tocca niente.
    lotto = quantità più piccola di un ordine in unità della prima valuta per ogni dollaro di conto iniziale: 0,1 = 1.000 unità su un conto che parte da 10.000 $.
    Restituisce la serie al giorno di calendario, gli ordini e le voci (lordo, differenza, scarto, interessi)."""
    g, T = tempo(); GG = T.index; st = Strade(valute, solo_dollaro); cc = st.coppie; n = st.n; i0 = a_ora(ora); i17 = T.max(axis=1).astype(int).to_numpy()                  # ultimo passo del giorno di scambio (16:55)
    ec = [mercato(c) for c in cc]; P = np.exp(pd.DataFrame(np.stack([x[1] for x in ec], 1)).ffill().to_numpy()); Ex = np.exp(np.stack([x[0] for x in ec], 1)); tt = g[np.maximum(i0, 0)] + pd.Timedelta(minutes=1); news = notizie(tt)
    D, S = np.zeros((len(GG), n)), np.zeros((len(GG), n))
    for j, c in enumerate(cc):
        d, sc = spesa(c, tt); d3 = (d - spese.RICARICO) * 3 + spese.RICARICO; D[:, j], S[:, j] = np.where(news, np.maximum(d, d3), d) * mult, np.where(news, 3 * spese.scarto(c), sc)
    nc, nv = np.stack([spese.notte(c, GG, 1) for c in cc], 1), np.stack([spese.notte(c, GG, -1) for c in cc], 1); usd = {v: next(((c, 1) if c[:3] == v else (c, -1)) for c in cc if c in (v + "USD", "USD" + v)) for v in valute}
    def in_usd(p, v): return 1.0 if v == "USD" else p[cc.index(usd[v][0])] ** usd[v][1]
    u = np.zeros(n); A = 1.0; prec = None; righe, ordini, minimi = [], [], []; pm = np.zeros(n); per_coppia = np.zeros((len(GG), n)); espo = np.zeros((len(GG), len(valute))); gambe = np.zeros((len(GG), len(valute)))
    def per_gambe(p1, p0): b1, b0, q1, q0 = (np.array([in_usd(p, c[x]) for c in cc]) for p, x in ((p1, slice(0, 3)), (p0, slice(0, 3)), (p1, slice(3, 6)), (p0, slice(3, 6)))); a_, b_ = np.nan_to_num(u * (b1 - b0)), np.nan_to_num(-u * p0 * (q1 - q0)); return np.array([a_[[c[:3] == v for c in cc]].sum() + b_[[c[3:] == v for c in cc]].sum() for v in valute])
    M17 = np.array([P[i] for i in i17]); aperto = np.zeros(n)
    for t in range(len(GG)):
        A0 = A; lor = dif = sca = inter = 0.0; k = i0[t]; dopo = M17[t]; base17 = np.array([in_usd(dopo, c[:3]) for c in cc]); quota17 = np.array([in_usd(dopo, c[3:]) for c in cc]); lev = 0.0
        if k >= 0 and np.isfinite(voluti[t]).all():
            ora_p = P[k]; buoni = np.isfinite(Ex[k]) & np.isfinite(ora_p); p = np.where(buoni, Ex[k], ora_p); bu, qu = np.array([in_usd(p, c[:3]) for c in cc]), np.array([in_usd(p, c[3:]) for c in cc])
            if prec is not None: gambe[t] += per_gambe(p, prec) / A0; per_coppia[t] += np.nan_to_num(u * (p - prec) * qu) / A0; lor += float(np.nansum(u * (p - prec) * qu))
            Ak = A + lor; q = np.nan_to_num(u * bu / Ak); 
            for giu in np.arange(0, 1.05, .1):                                                # gli arrotondamenti ai lotti non devono portare la leva oltre il massimo
                z = st.porta(voluti[t], q, D[t] / 2 + S[t], buoni, leva - giu); nuove = np.where(buoni, np.round(z * Ak / bu / lotto) * lotto if lotto else z * Ak / bu, u)
                if np.nansum(np.abs(nuove * bu)) / Ak <= leva: break
            else: nuove = np.where(buoni & (np.abs(nuove) > np.abs(u)), u, nuove)                # se non basta: quel giorno si può solo ridurre
            dq = np.nan_to_num((nuove - u) * bu / Ak); dq[np.abs(dq) < 1e-9] = 0
            dif += float((np.maximum(dq, 0) * D[t]).sum() * Ak); sca += float((np.abs(dq) * S[t]).sum() * Ak); chiusa = np.where(np.sign(dq) * np.sign(u) < 0, np.minimum(np.abs(nuove - u), np.abs(u)), 0.0); real = np.nan_to_num(np.sign(u) * chiusa * (p - pm) * qu / Ak); qc = chiusa * bu / Ak; cresce = (dq != 0) & (np.sign(dq) * np.sign(u) >= 0); gira = (dq != 0) & (np.sign(nuove) * np.sign(u) < 0); pm = np.where(cresce, (np.abs(u) * pm + np.abs(nuove - u) * p) / np.maximum(np.abs(nuove), 1e-12), np.where(gira, p, pm)); u = np.where(dq != 0, nuove, u); lev = float(np.abs(u * bu).sum() / Ak); prima = p
            for j in np.flatnonzero(dq): ordini.append((tt[t], cc[j], 1 if dq[j] > 0 else -1, abs(dq[j]), (D[t, j] if dq[j] > 0 else 0) + S[t, j], qc[j], real[j]))
        else: prima = prec
        if dentro and prima is None: minimi.append(0.0)
        if prima is not None:
            if dentro:                                                                     # perdita peggiore dentro il giorno, ogni 5 minuti
                a = k if k >= 0 else i17[t]; pp = P[a:i17[t] + 1]; qq = np.stack([np.ones(len(pp)) if c[3:] == "USD" else pp[:, cc.index(usd[c[3:]][0])] ** usd[c[3:]][1] for c in cc], 1); via = np.nansum(u * (pp - prima) * qq, 1); minimi.append(float((lor + via.min() - dif - sca) / A0))
            gambe[t] += per_gambe(dopo, prima) / A0; per_coppia[t] += np.nan_to_num(u * (dopo - prima) * quota17) / A0; lor += float(np.nansum(u * (dopo - prima) * quota17))
        q17 = np.nan_to_num(u * base17); inter = float((np.where(q17 > 0, nc[t], nv[t]) * np.abs(q17)).sum()); A = A0 + lor - dif - sca + inter; espo[t] = st.A @ (q17 / A); prec = dopo; inc = np.where(q17 > 0, nc[t], nv[t]) * np.abs(q17); righe.append((lor / A0, dif / A0, sca / A0, inter / A0, float(np.maximum(inc, 0).sum()) / A0, lev, A / A0 - 1))
    r = pd.DataFrame(righe, index=GG, columns=["lordo", "differenza", "scarto", "interessi", "interessi_incassati", "leva", "netto"]); cal = ar.calendario(); dove = np.minimum(np.searchsorted(cal, r.index), len(cal) - 1); conto_ = (1 + r["netto"]).groupby(dove).prod() - 1
    return {"serie": conto_.reindex(range(len(cal)), fill_value=0.0).set_axis(cal), "giorni": r, "ordini": pd.DataFrame(ordini, columns=["istante", "coppia", "lato", "quota", "spesa", "quota_chiusa", "guadagno_lordo"]), "per_coppia": pd.DataFrame(per_coppia, index=GG, columns=cc), "per_valuta": pd.DataFrame(gambe, index=GG, columns=valute), "quote_valute": pd.DataFrame(espo, index=GG, columns=valute), "minimi": pd.Series(minimi, index=GG) if len(minimi) == len(GG) else None}
