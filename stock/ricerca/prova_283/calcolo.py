"""Prova 283: il conto da 10.000 $ sulle tre versioni, la lettura scritta prima e l'esame. Solo fino al 31/12/2024.
  python3 -m stock.ricerca.prova_283.calcolo   ->  dati/p283/risultati.json, serie.csv (le scelte sono in AMBIGUITA.md)"""
import json, math
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_283 import segnale as G

R = Path("/home/user/agentic_trading_system/stock/ricerca")
P = R / "dati/p283"
BASE, ASTA, REGISTRO = 10_000.0, 0.0043, 0.000003
SEC, FINRA, FINRA_MAX = 20.60e-6, 0.000166, 8.30
DEBITO, PRESTITO = 0.0675, 0.03
INIZIO, FINE = pd.Timestamp("2016-01-04"), pd.Timestamp("2024-12-31")
SEME, GIRI = 283, 100


def mercato():
    y = pd.read_csv(R / "dati/SPY.csv", parse_dates=["Date"]).set_index("Date")
    a = pd.read_parquet(R / "dati/p234/aste_SPY.parquet"); a.index = pd.to_datetime(a.g)
    m = y[["Close", "Adj Close", "Open"]].loc[INIZIO:FINE].join(a[["ap", "ch"]])
    assert m.ap.notna().all() and len(m) == 2264 and (m.ap / m.Open - 1).abs().max() < 0.02, "asta di SPY"
    prima = y.loc[: INIZIO - pd.Timedelta(1, "D")].iloc[-1:]
    z = pd.concat([prima[["Close", "Adj Close"]], m[["Close", "Adj Close"]]])
    f = z["Adj Close"] / z.Close
    d = z.Close.shift(1) * (1 - f.shift(1) / f)                      # dividendo alla data ex
    m["div"] = d.reindex(m.index).where(lambda s: s > 0.05, 0.0)
    spy = m["Adj Close"].pct_change()
    spy.iloc[0] = m["Adj Close"].iloc[0] / (m.ap.iloc[0] * m["Adj Close"].iloc[0] / m.Close.iloc[0]) - 1
    return m, spy, list(y.index)


def bersagli(m, sedute, S):
    """Peso scelto per ogni seduta: la data FINRA d è nota alla chiusura della seduta s+n (s = ultima seduta fino a d), si scambia all'apertura di s+n+1."""
    rit = pd.read_csv(P / "ritardo_pubblicazione.csv", parse_dates=["regolamento"]).set_index("regolamento").sedute.to_dict()
    pos = pd.DatetimeIndex(sedute); quando = []
    for d in S.data:
        s = int(pos.searchsorted(d, side="right")) - 1
        n = max(11, int(rit.get(d, 0) if rit.get(d, 0) == rit.get(d, 0) else 0))
        quando.append(pos[s + n + 1] if s + n + 1 < len(pos) else pd.Timestamp("2100-01-01"))
    out = {}
    for v in "ABC":
        w = pd.Series(1.0, index=m.index)
        for g, x in zip(quando, S[v]):
            w[w.index >= g] = x
        out[v] = w
    return out, quando[G.PRIMA]


def conto(m, w, cash_r, prestito=PRESTITO):
    ap, ch, div, peso = m.ap.to_numpy(), m.Close.to_numpy(), m["div"].to_numpy(), w.to_numpy()
    giorni = [(m.index[i + 1] - m.index[i]).days if i + 1 < len(m) else 1 for i in range(len(m))]
    cassa, q, prec, valori, pesi_veri = BASE, 0, None, [], []
    tot = dict(scambi=0, spese=0.0, debito=0.0, prestito=0.0, interessi=0.0, dividendi=0.0, margine=0)
    for i in range(len(m)):
        cassa += q * div[i]; tot["dividendi"] += q * div[i]
        if prec is None or peso[i] != prec or (i > 0 and div[i - 1] > 0):
            e = cassa + q * ap[i]
            n = int(peso[i] * e / (ap[i] + ASTA + REGISTRO))
            dq = n - q
            if dq:
                c = (ASTA + REGISTRO) * abs(dq)
                if dq < 0: c += SEC * (-dq) * ap[i] + min(FINRA * (-dq), FINRA_MAX)
                cassa -= dq * ap[i] + c; q = n; tot["scambi"] += 1; tot["spese"] += c
            prec = peso[i]
        corto = max(0, -q) * ch[i]
        interesse = cash_r[i] * max(0.0, cassa - corto)
        debito = max(0.0, -cassa) * DEBITO * giorni[i] / 360.0
        affitto = corto * prestito * giorni[i] / 360.0
        cassa += interesse - debito - affitto
        tot["interessi"] += interesse; tot["debito"] += debito; tot["prestito"] += affitto
        e = cassa + q * ch[i]
        if (q > 0 and e < 0.30 * q * ch[i]) or (q < 0 and e < max(5 * -q, 0.30 * corto)): tot["margine"] += 1
        valori.append(e); pesi_veri.append(q * ch[i] / e)
    v = pd.Series(valori, index=m.index)
    r = v / v.shift(1).fillna(BASE) - 1
    return r, tot, float(v.iloc[-1])


def composto(r):
    return float(np.prod(1 + r.to_numpy()) ** (es.GIORNI / len(r)) - 1)


def discesa(r):
    e = np.concatenate([[1.0], np.cumprod(1 + r.to_numpy())])
    return float((e / np.maximum.accumulate(e) - 1).min())


def criterio(r, spy):
    return bool(composto(r) > composto(spy) and discesa(r) >= discesa(spy))


def lettura(S3, spy, c):
    """S3 = serie dei rendimenti delle tre versioni sullo stesso tratto. Punti 1, 2 e 4 per ognuna."""
    sh = [es.sharpe(S3[v] - c) for v in "ABC"]
    shd = [es.sharpe(S3[v] - spy) for v in "ABC"]
    out = {}
    for v in "ABC":
        r = S3[v]
        a = es.esame(r, spy, contanti=c, sharpe_versioni=sh, n_versioni=3)
        b = es.esame(r - spy, sharpe_versioni=shd, n_versioni=3)
        g = giudizio(a); mm = a["misure"]; n = mm["giorni"]; ne = a["in_vigore"]["giorni_efficaci"]
        sh_spy = a["confronto_spy"]["misure"]["sharpe"]
        sd = b["misure"]["sharpe"]; nd = b["in_vigore"]["giorni_efficaci"]
        dentro = [x for x in shd if abs(x * math.sqrt(n / es.GIORNI)) <= 3]
        from stock.ricerca.prova_018 import conto as C
        anni_comp = {int(y): float((1 + g_).prod() - (1 + c[g_.index]).prod()) for y, g_ in r.groupby(r.index.year)}
        out[v] = dict(
            annuo=composto(r), discesa=discesa(r), sharpe=mm["sharpe"], sharpe_spy=sh_spy, punto1=criterio(r, spy),
            p_spy=a["confronto_spy"]["probabilita_di_battere_lo_spy"],
            p_spy_capata=es.prob_non_fortuna(mm["sharpe"], min(ne, n), mm["asimmetria"], mm["curtosi"], sh_spy),
            p_diff=b["esame"]["sconto"]["probabilita"],
            p_diff_capata=C.sharpe_corretto(sd, min(nd, n), b["misure"]["asimmetria"], b["misure"]["curtosi"], dentro if len(dentro) >= 2 else shd, 3),
            sharpe_diff=sd, t=a["in_vigore"]["t_robusto"], t_capato=mm["sharpe"] * math.sqrt(min(ne, n) / es.GIORNI), p=a["esame"]["sconto"]["probabilita"],
            p_capata=C.sharpe_corretto(mm["sharpe"], min(ne, n), mm["asimmetria"], mm["curtosi"], [x for x in sh if abs(x * math.sqrt(n / es.GIORNI)) <= 3] if sum(abs(x * math.sqrt(n / es.GIORNI)) <= 3 for x in sh) >= 2 else sh, 3),
            giorni=n, giorni_efficaci=ne, t_65=a["controllo_65_ritardi"]["t_robusto"], esame=g["scritta"],
            anni_in_perdita_somma=g["anni_in_perdita"], anni_in_perdita_composto=[y for y, x in anni_comp.items() if not x > 0],
            anni_strategia={int(y): float((1 + g_).prod() - 1) for y, g_ in r.groupby(r.index.year)}, anni_oltre_contanti=anni_comp)
    return out


def main():
    m, spy, sedute = mercato()
    S = G.serie()
    W, primo = bersagli(m, sedute, S)
    c = contanti_giornalieri(m.index); cr = c.to_numpy()
    sim, extra = {}, {}
    for v in "ABC":
        sim[v], tot, fine = conto(m, W[v], cr)
        extra[v] = dict(tot, fine=fine, cambi_di_peso=int((W[v].diff().fillna(0) != 0).sum()), peso_medio=float(W[v].mean()))
        if v != "A":
            z, _, f0 = conto(m, W[v], cr, prestito=0.0)
            extra[v]["prestito_zero"] = dict(annuo=composto(z), discesa=discesa(z), fine=f0, sharpe=es.sharpe(z - c))
    tutto = lettura(sim, spy, c)
    dal = m.index[m.index >= primo]
    dopo = lettura({v: sim[v].loc[dal] for v in "ABC"}, spy.loc[dal], c.loc[dal])
    # punto 3: la serie dei pesi dal primo segnale in poi fatta scorrere in cerchio
    rng = np.random.default_rng(SEME); i0 = int(m.index.searchsorted(primo)); L = len(m) - i0
    passa, annui = 0, []
    for _ in range(GIRI):
        k = int(rng.integers(126, L - 126 + 1))
        w = W["A"].copy(); w.iloc[i0:] = np.roll(W["A"].to_numpy()[i0:], k)
        r = conto(m, w, cr)[0]; passa += criterio(r, spy); annui.append(composto(r))
    passa_dopo = 0; rng = np.random.default_rng(SEME)
    for _ in range(GIRI):
        k = int(rng.integers(126, L - 126 + 1))
        w = W["A"].copy(); w.iloc[i0:] = np.roll(W["A"].to_numpy()[i0:], k)
        passa_dopo += criterio(conto(m, w, cr)[0].loc[dal], spy.loc[dal])
    sempre = conto(m, pd.Series(1.0, index=m.index), cr)[0]
    ris = dict(primo_scambio=str(primo.date()), giorni=len(m),
               spy=dict(annuo=composto(spy), discesa=discesa(spy), sharpe=es.sharpe(spy - c),
                        anni={int(y): float((1 + g).prod() - 1) for y, g in spy.groupby(spy.index.year)},
                        annuo_dal=composto(spy.loc[dal]), discesa_dal=discesa(spy.loc[dal])),
               contanti={int(y): float((1 + g).prod() - 1) for y, g in c.groupby(c.index.year)},
               sempre_dentro=dict(annuo=composto(sempre), discesa=discesa(sempre)),
               versioni=tutto, dal_primo_segnale=dopo, extra=extra,
               rimescolato=dict(passa=int(passa), passa_dal_primo=int(passa_dopo), annuo_mediano=float(np.median(annui)), annuo_95=float(np.quantile(annui, .95)),
                                quanti_sopra_A=int(sum(a >= tutto["A"]["annuo"] for a in annui))))
    (P / "risultati.json").write_text(json.dumps(ris, indent=1, default=float))
    pd.DataFrame(dict(spy=spy, contanti=c, **sim, **{"peso_" + v: W[v] for v in "ABC"})).to_csv(P / "serie.csv")
    print("primo scambio", ris["primo_scambio"], "| SPY annuo %.4f discesa %.4f sharpe %.3f | sempre dentro %.4f" % (ris["spy"]["annuo"], ris["spy"]["discesa"], ris["spy"]["sharpe"], ris["sempre_dentro"]["annuo"]))
    for v in "ABC":
        x = tutto[v]
        print(v, "annuo %.4f disc %.4f sh %.3f p1 %d | p_spy %.3f(%.3f) p_diff %.3f(%.3f) t %.2f(%.2f) p %.3f(%.3f)" % (x["annuo"], x["discesa"], x["sharpe"], x["punto1"], x["p_spy"], x["p_spy_capata"],
              x["p_diff"], x["p_diff_capata"], x["t"], x["t_capato"], x["p"], x["p_capata"]), "| anni-", x["anni_in_perdita_somma"], x["anni_in_perdita_composto"])
        print("  ", x["esame"], "| neff", x["giorni_efficaci"], "su", x["giorni"])
    print("rimescolato:", ris["rimescolato"])


if __name__ == "__main__":
    main()
