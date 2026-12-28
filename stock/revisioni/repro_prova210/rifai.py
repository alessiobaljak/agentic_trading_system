"""Revisione della prova 210: le operazioni della V0 e il conto rifatti da zero (niente codice della prova).
Conto in quote di SPY (prezzo = chiusura rettificata) piu' le offerte aperte. Uso: python3 rifai.py"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
QUI = Path(__file__).resolve().parent
P = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p210_revisione/prezzi")
T = pd.Timestamp
SEC, CS, CM, CR = 20.60e-6, 0.0002, 0.0002, 0.0005

def _y(s): return pd.read_csv(P / f"y_{s}.csv", index_col=0, parse_dates=True)
def yraw(s):
    d = _y(s); f = d["Stock Splits"].where(d["Stock Splits"] > 0, 1.0); k = pd.Series([f.iloc[i + 1:].prod() for i in range(len(f))], d.index)
    return d.Close * k, (d.Dividends * k)[d.Dividends > 0]
def araw(s, a): return pd.read_csv(P / f"a_{s}_{a}.csv", index_col=0, parse_dates=True).query("v>0").c
SPYT = _y("SPY")["Adj Close"]; CAL = SPYT.index

# nome: madre, ricevuta, primo modulo, scadenze note [(dal, data)], sconto, tetti noti [(dal, valore)], rapporto finale, moltiplicatore classe B, dividendo straordinario (importo, stacco), inizio dei file Alpaca
OFF = {
 "MCD06": ("MCD", "CMG", "2006-09-08", [("", "2006-10-05")], .10, [("", .9157)], .8879, .95, None, None),
 "HAL07": ("HAL", "KBR", "2007-03-02", [("", "2007-03-29"), ("2007-03-29", "2007-04-02")], .075, [("", 1.5905)], 1.5905, 1, None, None),
 "PG08": ("PG", "SJM", "2008-10-08", [("", "2008-11-05")], .12, [("", 1.7213)], 1.6342, 1, None, None),
 "PFE13": ("PFE", "ZTS", "2013-05-22", [("", "2013-06-19"), ("2013-06-19", "2013-06-21")], .07, [("", .9898)], .9898, 1, None, None),
 "DHR15": ("DHR", "NTCT", "2015-05-14", [("", "2015-07-08"), ("2015-06-25", "2015-07-09"), ("2015-07-09", "2015-07-13")], .07, [("", 2.2522), ("2015-06-25", 2.4)], 2.4, 1, None, None),
 "GE15": ("GE", "SYF", "2015-10-19", [("", "2015-11-16")], .07, [("", 1.1308)], 1.0505, 1, None, None),
 "BAX16": ("BAX", "BXLT", "2016-04-21", [("", "2016-05-18")], .07, [("", 1.4026)], 1.1591, 1, None, ("2016-04-01", "2016-04-01")),
 "LMT16": ("LMT", "LDOS", "2016-07-11", [("", "2016-08-16")], .10, [("", 8.2136)], 8.2136, 1, (13.64, "2016-08-17"), ("2016-06-20", "2016-06-20")),
 "PG16": ("PG", "COTY", "2016-09-01", [("", "2016-09-29")], .07, [("", 3.9033)], 3.9033, 1, None, ("2016-08-15", "2016-08-15")),
 "CBS17": ("CBS", "ETM", "2017-10-19", [("", "2017-11-16")], .07, [("", 5.7466)], 5.6796, 1, None, ("2017-10-02", "2017-10-02")),
 "FTV18": ("FTV", "AIMC", "2018-08-28", [("", "2018-09-26")], .08, [("", 2.3203)], 2.2117, 1, None, ("2018-08-10", "2018-08-10")),
 "LLY19": ("LLY", "ELAN", "2019-02-08", [("", "2019-03-08")], .07, [("", 4.5262)], 4.5121, 1, None, ("2019-01-20", "2019-01-20")),
 "DHR19": ("DHR", "NVST", "2019-11-15", [("", "2019-12-13")], .07, [("", 5.5784)], 5.5784, 1, None, ("2019-11-01", "2019-11-01")),
 "MCK20": ("MCK", "CHNG", "2020-02-10", [("", "2020-03-09")], .07, [("", 11.4086)], 11.4086, 1, None, ("2020-01-20", "2020-01-20")),
 "ECL20": ("ECL", "APY+CHX", "2020-05-01", [("", "2020-06-03")], .10, [("", 24.6667)], 24.6667, 1, None, ("2020-04-15", "2020-04-15")),
 "DD20": ("DD", "IFF", "2020-12-31", [("", "2021-01-29")], .07, [("", .7180)], .7180, 1, None, ("2020-12-15", "2020-12-15")),
 "MMM22": ("MMM", "NEOG", "2022-08-04", [("", "2022-08-31")], .07, [("", 7.3515)], 6.7713, 1, None, ("2022-07-20", None)),
 "JNJ23": ("JNJ", "KVUE", "2023-07-24", [("", "2023-08-18")], .07, [("", 8.0549)], 8.0324, 1, None, ("2023-07-10", "2023-07-10")),
 "CMI24": ("CMI", "ATMU", "2024-02-14", [("", "2024-03-13")], .07, [("", 13.3965)], 12.0298, 1, None, ("2024-02-01", "2024-02-01"))}

def carica(n):
    m, r, mod, sc, sco, tt, fin, kb, st, al = OFF[n]; md, dv = yraw(m) if m != "CBS" else (None, pd.Series(dtype=float, index=pd.DatetimeIndex([])))      # CBS: stacchi 14/9 e 8/12/2017, fuori dalla finestra
    if al:
        md = araw(m, al[0])
        if r == "APY+CHX":
            a, b = araw("APY", al[1]), araw("CHX", al[1]); ric = pd.concat([a[a.index < b.index[0]], b]) if a.index[0] < b.index[0] else b
        else: ric = araw(r, al[1]) if al[1] else yraw(r)[0]
        if m in ("FTV", "DD"): dv = dv[:0]          # Yahoo li rimette in scala con gli scorpori di dopo; dividendi controllati a parte
    else: ric = yraw(r)[0]
    val = ric * kb
    if st: val = val - st[0] * (val.index < T(st[1]))
    return dict(n=n, m=md, v=val, dv=dv, mod=T(mod), sc=[(T(a or "1900-01-01"), T(b)) for a, b in sc], tt=[(T(a or "1900-01-01"), b) for a, b in tt], sco=sco, fin=fin)

def ultimo(l, g): return [b for a, b in l if a <= g][-1]

def ingresso(o, k=8):
    """Primo giorno in cui oggi e' la k-esima seduta prima della scadenza nota oggi; mai prima della seduta dopo il modulo."""
    for g in CAL[CAL > o["mod"]]:
        s = ultimo(o["sc"], g); mancano = int(((CAL >= g) & (CAL < s)).sum())
        if mancano <= k: return g

def prepara(n, k=8, attesa=5, consegna=None, primo=False, soglia=.03):
    o = carica(n); e = CAL[CAL > o["mod"]][0] if primo else ingresso(o, k); s = o["sc"][-1][1]; x = CAL[CAL > s][attesa - 1] if consegna is None else T(consegna)
    pm, pv, cap = o["m"][e], o["v"][e], ultimo(o["tt"], e); rap = min(cap, pm / (1 - o["sco"]) / pv); prem = rap * pv / pm - 1
    return dict(o, e=e, s=s, x=x, pm=pm, pv=pv, prem=prem, presa=prem >= soglia - 1e-12)

def conto(L, per, quota=1., iniz=10_000., spesa=100., tetto_az=99, base=None):
    SPYT = globals()['SPYT'] if base is None else base          # base: al posto dello SPY, un altro conto (indice)
    a, b = ((T("2006-07-03"), T("2015-12-31")), (T("2016-01-01"), T("2024-12-31")))[per - 1]
    gg = CAL[(CAL >= a) & (CAL <= b)]; q0 = iniz / (SPYT.shift(1)[gg[0]] if base is None else 1.); q = q0; ap = []; ops = []; eq = []
    valore = lambda p, g: p["n_az"] * (p["m"][g] if g <= p["s"] else p["fin"] * p["v"][:g].iloc[-1])
    compra_spy = lambda usd, g: usd * (1 - CS) / SPYT[g]
    for g in gg:
        for p in list(ap):
            if p["e"] < g <= p["s"] and g in p["dv"].index: d = p["n_az"] * p["dv"][g]; p["divid"] += d; q += compra_spy(d, g)
            if g == p["x"]:
                inc = valore(p, g) * (1 - CR - SEC) - spesa; p["inc"] = inc; q += compra_spy(inc, g) if inc > 0 else inc / (1 - CS - SEC) / SPYT[g]; ap.remove(p); ops.append(p)
        nuove = [p for p in L if p["presa"] and p["e"] == g]
        for p in nuove:
            tot = q * SPYT[g] + sum(valore(z, g) for z in ap); qt = quota / (2 if ap or len(nuove) > 1 else 1); n = min(tetto_az, int(qt * tot / p["pm"]))
            costo = lambda n: n * p["pm"] * (1 + CM) / (1 - CS - SEC)
            while n and costo(n) > q * SPYT[g]: n -= 1
            if n: q -= costo(n) / SPYT[g]; ap.append(dict(p, n_az=n, tot=tot, divid=0.))
        eq.append(q * SPYT[g] + sum(valore(z, g) for z in ap))
    E = pd.Series(eq, gg); r = E / E.shift(1).fillna(iniz) - 1; spy = (SPYT / SPYT.shift(1) - 1)[gg].fillna(0.)
    f = lambda z: ((1 + z).prod() ** (252 / len(z)) - 1, float(((1 + z).cumprod() / np.maximum((1 + z).cumprod().cummax(), 1) - 1).min()))
    righe = []
    for p in ops:
        imp = p["n_az"] * p["pm"]; c = imp * (1 + CM); net = p["inc"] + p["divid"] - c - c * (CS + SEC) - max(p["inc"], 0) * CS; rs = SPYT[p["x"]] / SPYT[p["e"]] - 1
        righe.append(dict(nome=p["n"], entrata=p["e"].date(), uscita=p["x"].date(), azioni=p["n_az"], quota=imp / p["tot"], dividendi=p["divid"], netto=net, resa=net / imp, oltre=net / imp - rs))
    return f(r), f(spy), righe, r, spy

if __name__ == "__main__":
    L = [prepara(n) for n in OFF]; R = {}
    for p in L:
        if not p["presa"]: print("non presa", p["n"], p["e"].date(), round(p["prem"], 4))
    tutte = []
    for per in (1, 2):
        sel = [p for p in L if (p["mod"].year < 2016) == (per == 1)]; v, s, rr, r, spy = conto(sel, per); tutte += rr
        print(per, "V0 %.4f %.4f  SPY %.4f %.4f" % (*v, *s)); R[per] = (v, s); r.rename("V0").to_frame().assign(SPY=spy).to_csv(QUI / f"serie_{per}.csv", float_format="%.10f")
    d = pd.DataFrame(tutte); d.to_csv(QUI / "operazioni.csv", index=False, float_format="%.6f"); ex = d.oltre
    print(len(d), "media oltre %.4f t %.3f sopra %d" % (ex.mean(), ex.mean() / (ex.std() / len(ex) ** .5), (ex > 0).sum()))
    o = pd.read_csv("/home/user/agentic_trading_system/stock/ricerca/prova_210/risultati/operazioni_V0.csv"); print("scarto massimo resa", np.abs(d.resa.values - o.resa.values).max(), "oltre", np.abs(d.oltre.values - o.oltre_spy.values).max(), "date e azioni uguali", (d.entrata.astype(str).values == o.entrata.values).all(), (d.uscita.astype(str).values == o.uscita.values).all(), (d.azioni.values == o.azioni.values).all())
    z = pd.read_csv("/home/user/agentic_trading_system/stock/ricerca/prova_210/risultati/serie.csv.gz", index_col=0, parse_dates=True); m = pd.concat([pd.read_csv(QUI / f"serie_{p}.csv", index_col=0, parse_dates=True) for p in (1, 2)])
    print("scarto massimo giornaliero V0 %.1e SPY %.1e" % ((z.V0 - m.V0).abs().max(), (z.SPY - m.SPY).abs().max()))
