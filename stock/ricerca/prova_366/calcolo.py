"""Prova 366: il calcolo (versioni A, B, C; informazioni accanto; segnale rimescolato; esame). Costi: vedi AMBIGUITA.md."""
import datetime as dt
import json
import math
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca.contanti import contanti_giornalieri  # noqa: E402
from stock.ricerca.giudizio import giudizio  # noqa: E402
from stock.ricerca.prova_001.esame import esame, prob_non_fortuna  # noqa: E402

R = Path("/home/user/agentic_trading_system/stock/ricerca")
T = R / "dati" / "p366" / "tmp"
P = R / "prova_366"
MEZZE = {pd.Timestamp(x) for x in ("2016-11-25 2017-07-03 2017-11-24 2018-07-03 2018-11-23 2018-12-24 2019-07-03 2019-11-29 "
                                   "2019-12-24 2020-11-27 2020-12-24 2021-11-26 2022-11-25 2023-07-03 2023-11-24 2024-07-03 "
                                   "2024-11-29 2024-12-24").split()}
VERSIONI = {"A": (0.70, 0.15), "B": (0.70, None), "C": (0.80, 0.15)}
CONTA = {"chiusura senza asta (chiusura del giorno)": 0, "titolo sospeso fino a sera": 0, "sospeso senza prezzo (zero)": 0,
         "asta lontana oltre 10% dall'ultimo minuto": 0}


def cent_giu(x):
    return math.floor(x * 100 + 1e-7) / 100


def cent_su(x):
    return math.ceil(x * 100 - 1e-7) / 100


def carica():
    casi = pd.read_parquet(T / "casi.parquet")
    m = pd.concat([pd.read_parquet(f) for f in sorted(T.glob("m_*.parquet"))], ignore_index=True)
    m = m.drop_duplicates(["sim", "data", "min"]).sort_values(["sim", "data", "min"])
    fine = np.where(m.data.isin(MEZZE), 780, 960)
    m = m[(m["min"] >= 570) & (m["min"] < fine)]
    A = m[["min", "o", "h", "l", "c"]].to_numpy(float)
    chiavi = list(zip(m.sim, m.data))
    barre, i0 = {}, 0
    for i in range(1, len(chiavi) + 1):
        if i == len(chiavi) or chiavi[i] != chiavi[i0]:
            barre[chiavi[i0]] = A[i0:i]
            i0 = i
    aste = pd.concat([pd.read_parquet(f) for f in sorted(T.glob("a_*.parquet"))])
    aste = {(s, d): p for s, d, p in zip(aste.sim, aste.data, aste.ch)}
    gg = {}
    for a in range(2016, 2025):
        d = pd.read_parquet(T / f"g_split_{a}.parquet")
        for s, x in d[d.v > 0].groupby("sim"):
            gg.setdefault(s, {}).update(zip(x.data, x.o))
    return casi, barre, aste, gg


def chiusura(c, b, aste, gg):
    """prezzo di vendita alla sera, (prezzo, in_asta)."""
    k = (c.sim, c.T_)
    fine = 780 if c.T_ in MEZZE else 960
    if k in aste:
        if abs(aste[k] / b[-1, 4] - 1) > 0.10:
            CONTA["asta lontana oltre 10% dall'ultimo minuto"] += 1
        return aste[k], True
    if b[-1, 0] >= fine - 15:
        CONTA["chiusura senza asta (chiusura del giorno)"] += 1
        return c.cT, True
    CONTA["titolo sospeso fino a sera"] += 1
    dopo = sorted(d for d in gg.get(c.sim, {}) if d > c.T_)
    if not dopo:
        CONTA["sospeso senza prezzo (zero)"] += 1
        return 0.0, False
    return gg[c.sim][dopo[0]] * c.fatt, False


def uscita(c, b, i, pagato, obiettivo, s, sera_cache, aste, gg):
    """indice i = barra dell'acquisto. Rende (prezzo netto di scarto, in_asta, motivo)."""
    if obiettivo:
        tg = cent_su((1 + obiettivo) * pagato)
        j = np.nonzero(b[i + 1:, 2] >= tg - 1e-9)[0]
        if len(j):
            return max(tg, b[i + 1 + j[0], 1]) * (1 - (0.005 if s == 0.005 else 0.0005)), False, "obiettivo"
    k = (c.sim, c.T_)
    if k not in sera_cache:
        sera_cache[k] = chiusura(c, b, aste, gg)
    x, asta = sera_cache[k]
    sc = s if s == 0.005 else (0.0 if asta else s)
    return x * (1 - sc), asta, "chiusura" if asta else "dopo"


def tasse(qty, incasso):
    return 20.60e-6 * incasso + min(0.000166 * qty, 8.30) + 0.000003 * qty


def ordini(casi, barre, frac, passa_di):
    """per ogni giorno la lista degli ordini mandati, in ordine di invio."""
    out = {}
    for c in casi.itertuples():
        b = barre.get((c.sim, c.T_))
        if b is None:
            continue
        L = cent_giu(frac * c.chiusura_prima)
        tocco = np.nonzero((b[:, 0] < 660) & (b[:, 3] <= L + 1e-9))[0]
        if not len(tocco):
            continue
        t = tocco[0]
        soglia = L - 0.01 if passa_di == 0 else L * (1 - passa_di)
        f = np.nonzero((b[t + 1:, 0] < 660) & (b[t + 1:, 3] <= soglia + 1e-9))[0]
        i = t + 1 + f[0] if len(f) else None
        out.setdefault(c.T_, []).append((int(b[t, 0]), -c.med, c.sim, c, b, L, i))
    for g in out:
        out[g].sort(key=lambda x: x[:3])
    return out


def simula(O, giorni, cassa, aste, gg, obiettivo, s=0.0005, salta=frozenset()):
    E, ret, ops, cache = 10000.0, np.zeros(len(giorni)), [], {}
    for n, g in enumerate(giorni):
        pnl, fermo, posti = 0.0, 0.0, 0
        for minuto, _, sim, c, b, L, i in O.get(g, []):
            if posti >= 4:
                break
            qty = math.floor(0.25 * E / (L * 1.0005))
            if qty < 1:
                continue
            posti += 1
            if i is None or (sim, g) in salta:
                continue
            p = min(L, b[i, 1])
            pagato = p * (1 + s)
            costo = qty * pagato + 0.000003 * qty
            x, asta, motivo = uscita(c, b, i, pagato, obiettivo, s, cache, aste, gg)
            incasso = qty * x
            spese = tasse(qty, incasso) + (0.0043 * qty if asta else 0.0) + 0.000003 * qty
            netto = incasso - tasse(qty, incasso) - (0.0043 * qty if asta else 0.0) - costo
            lordo_prezzo = x / (1 - (s if motivo != "chiusura" or s == 0.005 else 0.0))
            scarto = qty * (pagato - p) + qty * (lordo_prezzo - x)
            pnl += netto
            if motivo == "dopo":
                fermo += costo
            ops.append(dict(sim=sim, giorno=g, minuto=int(b[i, 0]), L=L, prezzo=p, qty=qty, uscita=x, motivo=motivo, netto=netto,
                            rendimento=netto / costo, spese=spese + scarto, investito=costo / E, E=E))
        r = pnl / E + cassa.iloc[n] * (1 - fermo / E)
        ret[n] = r
        E *= 1 + r
    return pd.Series(ret, index=giorni), pd.DataFrame(ops)


def discesa(r):
    eq = np.concatenate([[1.0], np.cumprod(1 + r.to_numpy())])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def annuo(r):
    return float(np.prod(1 + r.to_numpy()) ** (252 / len(r)) - 1)


def mesi(r, cassa=None):
    g = r.groupby(r.index.to_period("M"))
    v = [np.prod(1 + x) - 1 - (0 if cassa is None else np.prod(1 + cassa[x.index]) - 1) for _, x in g if len(x) >= 10]
    return float(100 * np.mean([a > 0 for a in v]))


def sintesi(r, ops, spy, cassa):
    ex = r - cassa
    return dict(operazioni=len(ops), annuo=annuo(r), discesa=discesa(r), sharpe=float(ex.mean() / ex.std() * math.sqrt(252)),
                spese=float(ops.spese.sum()) if len(ops) else 0.0, finale=float(10000 * np.prod(1 + r)), mesi=mesi(r),
                mesi_oltre=mesi(r, cassa), batte=bool(annuo(r) > annuo(spy) and discesa(r) >= discesa(spy)))


def registra(versione, descr, m, nota):
    f = P / "varianti.csv"
    nuovo = not f.exists()
    with open(f, "a") as h:
        if nuovo:
            h.write("ora_utc,versione,descrizione,operazioni,rendimento_anno,discesa,sharpe_oltre_contanti,nota\n")
        ora = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
        v = "" if m is None else f"{m['operazioni']},{m['annuo']:.4f},{m['discesa']:.4f},{m['sharpe']:.3f}"
        h.write(f"{ora},{versione},{descr},{v if m is not None else ',,,'},{nota}\n")


def main():
    warnings.filterwarnings("ignore")
    casi, barre, aste, gg = carica()
    casi = casi.rename(columns={"T": "T_"})
    s = pd.read_csv(R / "dati" / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    spy = s.pct_change()
    spy = spy[(spy.index >= "2016-01-01") & (spy.index <= "2024-12-31")]
    giorni = spy.index
    cassa = contanti_giornalieri(giorni)
    out = {"dati": {"casi confermati": len(casi), "casi senza barre al minuto": int(sum((c.sim, c.T_) not in barre for c in casi.itertuples()))}}
    serie, operazioni, ORD = {}, {}, {}
    for v, (frac, ob) in VERSIONI.items():
        ORD[v] = ordini(casi, barre, frac, 0)
        serie[v], operazioni[v] = simula(ORD[v], giorni, cassa, aste, gg, ob)
        operazioni[v].to_csv(P / f"operazioni_{v}.csv", index=False)
    out["conta"] = dict(CONTA)
    spym = dict(operazioni=0, annuo=annuo(spy), discesa=discesa(spy), mesi=mesi(spy), mesi_oltre=mesi(spy, cassa),
                sharpe=float((spy - cassa).mean() / (spy - cassa).std() * math.sqrt(252)))
    out["spy"] = spym
    shv = [sintesi(serie[v], operazioni[v], spy, cassa)["sharpe"] for v in VERSIONI]
    diff = {v: serie[v] - spy for v in VERSIONI}
    shd = [float(diff[v].mean() / diff[v].std() * math.sqrt(252)) for v in VERSIONI]
    anni = sorted(set(giorni.year))
    out["spy_anni"] = {a: float(np.prod(1 + spy[spy.index.year == a]) - 1) for a in anni}
    out["cassa_anni"] = {a: float(np.prod(1 + cassa[cassa.index.year == a]) - 1) for a in anni}
    for v in VERSIONI:
        r, ops = serie[v], operazioni[v]
        m = sintesi(r, ops, spy, cassa)
        e = esame(r, confronto=spy, contanti=cassa, sharpe_versioni=shv, n_versioni=3)
        g = giudizio(e)
        ed = esame(diff[v], sharpe_versioni=shd, n_versioni=3)
        iv = e["in_vigore"]
        n_ok = min(iv["giorni_efficaci"], len(r))
        mm = e["misure"]
        m.update(anni={a: float(np.prod(1 + r[r.index.year == a]) - 1) for a in anni},
                 ops_anno={a: int((ops.giorno.dt.year == a).sum()) for a in anni},
                 esame=g["scritta"], anni_in_perdita=g["anni_in_perdita"],
                 anni_composti=[a for a in anni if np.prod(1 + r[r.index.year == a]) - np.prod(1 + cassa[cassa.index.year == a]) <= 0],
                 t=iv["t_robusto"], t65=e["controllo_65_ritardi"]["t_robusto"], giorni_efficaci=iv["giorni_efficaci"], giorni=len(r),
                 t_capped=mm["sharpe"] * math.sqrt(n_ok / 252),
                 prob_fortuna=e["esame"]["sconto"]["probabilita"],
                 prob_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"],
                 prob_spy_capped=prob_non_fortuna(mm["sharpe"], n_ok, mm["asimmetria"], mm["curtosi"], soglia_annua=e["confronto_spy"]["misure"]["sharpe"]),
                 prob_differenza=ed["esame"]["sconto"]["probabilita"],
                 media_netta=float(ops.rendimento.mean()), mediana_netta=float(ops.rendimento.median()),
                 vinte=float((ops.netto > 0).mean()), peggiore=float(ops.rendimento.min()), migliore=float(ops.rendimento.max()),
                 motivi_uscita=ops.motivo.value_counts().to_dict(), investito_medio=float(ops.investito.mean()),
                 giorni_con_operazioni=int(ops.giorno.nunique()))
        out[v] = m
        registra(v, f"L={VERSIONI[v][0]:.0%} obiettivo={VERSIONI[v][1]}", m, "versione dichiarata")
    # informazioni accanto
    for v, (frac, ob) in VERSIONI.items():
        for nome, O, sc in (("scarto 0.50%", ORD[v], 0.005), ("passa L di 1%", ordini(casi, barre, frac, 0.01), 0.0005)):
            r, ops = simula(O, giorni, cassa, aste, gg, ob, s=sc)
            m = sintesi(r, ops, spy, cassa)
            m["anni_composti"] = [a for a in anni if np.prod(1 + r[r.index.year == a]) - np.prod(1 + cassa[cassa.index.year == a]) <= 0]
            out[f"{v} {nome}"] = m
            registra(v, nome, m, "solo informazione")
        top = operazioni[v].sort_values("rendimento", ascending=False).head(10)
        r, ops = simula(ORD[v], giorni, cassa, aste, gg, ob, salta=frozenset(zip(top.sim, top.giorno)))
        out[f"{v} senza le 10 migliori"] = m = sintesi(r, ops, spy, cassa)
        registra(v, "senza le 10 migliori", m, "solo informazione")
        diverso = 0
        for g, L in ORD[v].items():
            diverso += int(len(L) > 4 and sum(x[6] is not None for x in L[:4]) < min(4, sum(x[6] is not None for x in L)))
        out[v]["giorni_posti_fanno_differenza"] = diverso
        out[v]["ordini_mandati"] = int(sum(len(x) for x in ORD[v].values()))
        out[v]["ordini_non_eseguiti"] = int(sum(x[6] is None for L in ORD[v].values() for x in L))
    json.dump(out, open(P / "risultati.json", "w"), indent=1, default=float)
    rimescolato(out, casi, barre, aste, gg, operazioni["A"], spy, cassa, giorni)
    json.dump(out, open(P / "risultati.json", "w"), indent=1, default=float)
    for v in VERSIONI:
        m = out[v]
        print(v, m["operazioni"], f"{m['annuo']:.2%}", f"{m['discesa']:.1%}", f"sh {m['sharpe']:.2f}", f"mesi {m['mesi']:.0f}", m["esame"])
    print("SPY", f"{spym['annuo']:.2%}", f"{spym['discesa']:.1%}", f"mesi {spym['mesi']:.0f}")
    print("rimescolato", out["rimescolato"])
    print("conta", out["conta"])


def rimescolato(out, casi, barre, aste, gg, ops, spy, cassa, giorni, giri=200):
    rng = np.random.default_rng(366)
    liberi = []  # candidati-giorno che non toccano L fra 9:30 e 10:59
    for c in casi.itertuples():
        b = barre.get((c.sim, c.T_))
        if b is None:
            continue
        w = b[b[:, 0] < 660]
        if len(w) and w[:, 3].min() > cent_giu(0.70 * c.chiusura_prima) + 1e-9:
            liberi.append((c, b))
    per_g, per_m = {}, {}
    for x in liberi:
        per_g.setdefault(x[0].T_, []).append(x)
        per_m.setdefault(x[0].T_.to_period("M"), []).append(x)
    comprati = set(zip(ops.sim, ops.giorno))
    pool, dal_mese, senza = [], 0, 0
    for o in ops.itertuples():
        ok = lambda x: x[1][-1, 0] >= o.minuto and (x[0].sim, x[0].T_) not in comprati  # noqa: E731
        L = [x for x in per_g.get(o.giorno, []) if ok(x)]
        if not L:
            L = [x for x in per_m.get(o.giorno.to_period("M"), []) if ok(x)]
            dal_mese += 1
        senza += int(not L)
        pool.append(L)
    cache, ris, passa = {}, [], 0
    for giro in range(giri):
        usati, scelti = set(), {}
        for o, L in zip(ops.itertuples(), pool):
            lib = [x for x in L if (x[0].sim, x[0].T_) not in usati]
            if not lib:
                continue
            c, b = lib[rng.integers(len(lib))]
            usati.add((c.sim, c.T_))
            scelti.setdefault(c.T_, []).append((c, b, o.minuto))
        E, ret = 10000.0, np.zeros(len(giorni))
        for n, g in enumerate(giorni):
            pnl = fermo = 0.0
            for c, b, minuto in scelti.get(g, []):
                i = int(np.searchsorted(b[:, 0], minuto))
                pagato = b[i, 1] * 1.0005
                qty = math.floor(0.25 * E / pagato)
                if qty < 1:
                    continue
                x, asta, motivo = uscita(c, b, i, pagato, 0.15, 0.0005, cache, aste, gg)
                costo, inc = qty * pagato + 0.000003 * qty, qty * x
                pnl += inc - tasse(qty, inc) - (0.0043 * qty if asta else 0.0) - costo
                fermo += costo if motivo == "dopo" else 0.0
            ret[n] = pnl / E + cassa.iloc[n] * (1 - fermo / E)
            E *= 1 + ret[n]
        r = pd.Series(ret, index=giorni)
        ris.append((annuo(r), discesa(r)))
        passa += int(annuo(r) > annuo(spy) and discesa(r) >= discesa(spy))
    a = np.array(ris)
    out["rimescolato"] = dict(giri=giri, passa=passa, annuo_mediano=float(np.median(a[:, 0])), annuo_95=float(np.quantile(a[:, 0], 0.95)),
                              discesa_mediana=float(np.median(a[:, 1])), giri_sopra_la_vera=int((a[:, 0] >= annuo_vero(out)).sum()),
                              operazioni_dal_mese=dal_mese, operazioni_senza_sostituto=senza)
    registra("A", "segnale rimescolato 200 giri seme 366", None, f"criterio 1 passa {passa} volte su {giri}")


def annuo_vero(out):
    return out["A"]["annuo"]


if __name__ == "__main__":
    main()
