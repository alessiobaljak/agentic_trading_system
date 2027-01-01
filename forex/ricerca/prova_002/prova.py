"""Prova 002 (regole: REGOLE.md, letture: AMBIGUITA.md). Uso: python3 -m forex.ricerca.prova_002.prova. Nessun caso: risultati rifatti identici."""
import csv, subprocess, datetime as dt
from functools import lru_cache
from pathlib import Path
import numpy as np, pandas as pd
from forex.ricerca import dati, spese, esame

QUI = Path(__file__).parent; NY = "America/New_York"
COPPIE = "AUDNZD AUDCAD NZDCAD EURGBP EURCHF".split()
VERSIONI = {"A": (20, 2.0, 20), "B": (60, 2.0, 40), "C": (20, 1.5, 20)}   # giorni, soglia, durata
CAL = dati.calendario()

@lru_cache(None)
def prezzi(c):
    """Per ogni giorno di calendario: p (10:50-10:59), entrata (11:01-11:10), uscita (primo minuto dalle 11:01); ore in Greenwich."""
    m = dati.minuti(c); loc = m.index.tz_localize("UTC").tz_convert(NY).tz_localize(None)
    base = lambda h, mi: loc.searchsorted(CAL + pd.Timedelta(hours=h, minutes=mi))
    n = len(m); o, cl = m["o"].to_numpy(), m["c"].to_numpy()
    a, b, e, f = base(10, 50), base(11, 0), base(11, 1), base(11, 11)
    r = pd.DataFrame(index=CAL)
    r["p"] = np.where(b > a, cl[np.maximum(b - 1, 0)], np.nan)
    ei = np.minimum(e, n - 1); ok = (f > e)
    r["in_px"] = np.where(ok, o[ei], np.nan); r["in_t"] = m.index[ei]
    r["out_px"] = np.where(e < n, o[ei], np.nan); r["out_t"] = m.index[ei]
    r["out_rit"] = ~ok
    return r

def giorno_scambio(t):
    return (t.tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()

def operazioni(c, ver):
    n, soglia, durata = VERSIONI[ver]; r = prezzi(c)
    v = r["p"].dropna(); media = v.rolling(n).mean().shift(1); dev = v.rolling(n).std(ddof=1).shift(1)
    z = ((v - media) / dev).reindex(CAL)
    ops, pos, blocco, libero = [], None, False, pd.Timestamp("2000-01-01")
    conta = dict(senza_p=int(r.p.isna().sum()), entrate_perse=0, uscite_ritardate=0)
    for i, d in enumerate(CAL):
        zd = z.iat[i]
        if pos is not None:
            torna = not np.isnan(zd) and (zd >= 0 if pos["lato"] > 0 else zd <= 0)
            scade = i - pos["i"] >= durata
            if (torna or scade) and not np.isnan(r.out_px.iat[i]):
                pos.update(out_t=r.out_t.iat[i], x=r.out_px.iat[i], motivo="ritorno" if torna else "durata")
                conta["uscite_ritardate"] += int(r.out_rit.iat[i]); ops.append(pos); libero = r.out_t.iat[i]
                blocco = not torna; pos = None
            else:
                continue
        if blocco and not np.isnan(zd) and abs(zd) < 1: blocco = False
        if blocco or np.isnan(zd) or abs(zd) < soglia: continue
        if np.isnan(r.in_px.iat[i]): conta["entrate_perse"] += 1; continue
        if r.in_t.iat[i] < libero: continue
        pos = dict(coppia=c, i=i, lato=1 if zd < 0 else -1, z=zd, in_t=r.in_t.iat[i], e=r.in_px.iat[i], out_t=None, x=np.nan, motivo="fine periodo")
    if pos is not None: ops.append(pos)
    return ops, conta

@lru_cache(None)
def chiusure(c):
    return dati.giorni(c)["c"].reindex(CAL, method="ffill").bfill()

@lru_cache(None)
def cambio(c):
    return dati.in_dollari(c[3:]).reindex(CAL, method="ffill").bfill()

def conto(ops, mult_diff=1.0, mult_scarto=1.0):
    """Conto da 10.000 $: serie giornaliera netta, dettaglio per operazione (frazioni) e leva."""
    for k, o in enumerate(ops):
        o["k"] = k
        o["u"] = None if o["out_t"] is None else min(int(CAL.searchsorted(giorno_scambio(o["out_t"]))), len(CAL) - 1)
        fine = CAL[-1] + pd.Timedelta(days=1) if o["out_t"] is None else giorno_scambio(o["out_t"])
        inizio = giorno_scambio(o["in_t"])
        gg = pd.bdate_range(inizio, fine - pd.Timedelta(days=1))
        o["notti"] = {}
        if len(gg):
            for g, t in zip(gg, spese.notte(o["coppia"], gg, o["lato"])):
                j = min(int(CAL.searchsorted(g)), len(CAL) - 1); o["notti"].setdefault(j, []).append(float(t))
        o.update(gross=0.0, diff=0.0, scarto=0.0, int_pag=0.0, int_inc=0.0, netto=0.0, contr=0.0, ci=float(chiusure_fx(o, o["i"])))
    entr = {}
    for o in ops: entr.setdefault(o["i"], []).append(o)
    E, aperte, serie, leva, espo = 10000.0, [], np.zeros(len(CAL)), np.zeros(len(CAL)), []
    for j, d in enumerate(CAL):
        oggi = 0.0
        for o in entr.get(j, []):
            c = o["coppia"]; N = E; o.update(N=N, V=0.0, lordo_prima=0.0, int_cum=0.0)
            o["d_in"] = float(spese.differenza(c, [o["in_t"]])[0]) * mult_diff / 2; o["s"] = spese.scarto(c) * mult_scarto
            o["costo_in"] = N * (o["d_in"] + o["s"]); o["diff"] += o["d_in"]; o["scarto"] += o["s"]; aperte.append(o)
        restano, lordo_val, per_val = [], 0.0, {}
        for o in aperte:
            c = o["coppia"]; N = o["N"]; chiude = o["u"] == j
            fx = chiusure_fx(o, j) / o["ci"]
            px = o["x"] if chiude else chiusure(c).iat[j]
            lordo = N * o["lato"] * (px / o["e"] - 1) * fx
            valore = N * (px / o["e"]) * fx
            for t in o["notti"].get(j, []):              # nel giorno di uscita restano solo le notti di festa non in calendario
                o["int_cum"] += t * valore
                o["int_inc" if t > 0 else "int_pag"] += t * valore / N
            uscita = 0.0
            if chiude or (j == len(CAL) - 1):
                t_out = o["out_t"] if chiude else CAL[j] + pd.Timedelta(hours=21)
                d_out = float(spese.differenza(c, [t_out])[0])
                d_out = d_out * mult_diff / 2
                uscita = valore * (d_out + o["s"]); o["diff"] += d_out * valore / N; o["scarto"] += o["s"] * valore / N
            V = lordo - o["costo_in"] - uscita + o["int_cum"]
            dV = V - o["V"]; o["V"] = V; oggi += dV; o["contr"] += dV / E
            if chiude or j == len(CAL) - 1:
                o["gross"] = lordo / N; o["netto"] = V / N
            if not chiude:
                restano.append(o); lordo_val += abs(valore)
                per_val[c[:3]] = per_val.get(c[:3], 0) + o["lato"] * valore; per_val[c[3:]] = per_val.get(c[3:], 0) - o["lato"] * valore
        aperte = restano; serie[j] = oggi / E; E += oggi; leva[j] = lordo_val / E
        espo.append({k: v / E for k, v in per_val.items()})
    return pd.Series(serie, index=CAL), ops, pd.Series(leva, index=CAL), pd.DataFrame(espo, index=CAL).fillna(0.0), E

def chiusure_fx(o, j):
    return cambio(o["coppia"]).iat[j]
