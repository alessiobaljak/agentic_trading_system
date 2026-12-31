"""Prova 258: il conto (REGOLE.md, AMBIGUITA.md), le sette condizioni e l'esame. Uso: python3 -m stock.ricerca.prova_258.conto prima | rimescolati"""
import hashlib
import json
import sys
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from stock.ricerca.prova_258 import comune as co
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176.conto_finale import pulita
from stock.ricerca.prova_176.conto_vero import conto, riga
from stock.ricerca.prova_193.misura import con_commissione

K, N, EXTRA, AZIONE, FINRA, FINRA_MAX = 1e4, 25, 1e-4, .0043, .000166, 8.30


def tavola():
    Z = pd.read_parquet(co.DATI / "p176d" / "tavola.parquet")
    assert Z.g.max() <= co.FINE
    return Z


def previsioni(Z, gruppo, passo):
    """passo in mesi: 12 = originale, 6, 3, 1. L'originale G1 e' la colonna salvata."""
    if gruppo == 1 and passo == 12:
        return Z.V2.to_numpy().copy()
    p = np.full(len(Z), np.nan)
    g = Z.g.to_numpy()
    for s in co.inizi(passo):
        d = pd.read_parquet(co.PRED / f"g{gruppo}_{s:%Y-%m}.parquet")
        i = d.i.to_numpy()
        dentro = g[i] < np.datetime64(s + pd.DateOffset(months=passo), "ns")
        p[i[dentro]] = d.p.to_numpy()[dentro]
    assert not np.isnan(p).any(), (gruppo, passo)
    return p


def mio(P, extra=EXTRA, prestito=Q.PRESTITO, azione=AZIONE, finra=FINRA):
    """P = tavola gia' pulita. Rende serie, commissione d'asta e FINRA in dollari per giorno, posizioni."""
    cal = pd.DatetimeIndex(np.sort(P.g.unique()))
    c = pd.Series(np.asarray(contanti_giornalieri(cal)), index=cal).ffill().fillna(0)
    fetta = K / 2 / N
    z = P[P.P1 * 1.01 <= fetta]
    f = Q.posizioni(z, z.V2, N)
    q = np.floor(fetta / (f.P1 * 1.01))
    v = q * f.ch
    r = f.lato * f.y.fillna(0) - Q.SEC - np.where(f.lato < 0, prestito / 360 * f.giorni, 0) - 2 * extra
    com = 2 * azione * q + np.minimum(finra * q, FINRA_MAX)

    def per(s):
        return s.groupby(f.g).sum().reindex(cal).fillna(0)

    return per(v * r - com) / K + c * .5, per(com), f.assign(q=q)


def pronta(Z, p):
    P = pulita(Z.assign(V2=p))
    return P[P.g < co.FINE]


def spy(cal):
    y = pd.read_csv(co.DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    y = y[y.index <= co.FINE]
    s = (y.shift(-1) / y - 1).reindex(cal)
    assert s.notna().all(), "SPY Yahoo: giorni mancanti"
    a = pd.read_parquet(co.DATI / "p172_sviluppo.parquet", columns=["g", "spy_cc"]).drop_duplicates("g").set_index("g").spy_cc.reindex(cal)
    return s, a


def annuo(x):
    return float((1 + x).prod() ** (252 / len(x)) - 1)


def discesa(x):
    v = (1 + x).cumprod()
    return float((v / v.cummax().clip(lower=1) - 1).min())


def composti(x):
    return {int(a): float((1 + v).prod() - 1) for a, v in x.groupby(x.index.year)}


def t_legati(d):
    lunga = E.varianza_lunga(d, 20)
    semplice = float(d.mean() / d.std() * len(d) ** .5)
    return float(d.mean() / np.sqrt(lunga / len(d))), semplice


def esame_intero(x, spy_, c, sharpe_v):
    """esame + i numeri coi giorni efficaci limitati ai veri e gli anni col guadagno composto oltre gli interessi."""
    r = E.esame(x, confronto=spy_, contanti=c, sharpe_versioni=sharpe_v, n_versioni=3)
    j = giudizio(r)
    m = r["misure"]
    n = min(r["in_vigore"]["giorni_efficaci"], m["giorni"])
    cap = {"giorni_efficaci": n, "t": m["sharpe"] * (n / 252) ** .5, "probabilita": E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"]),
           "prob_battere_spy": E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], soglia_annua=r["confronto_spy"]["misure"]["sharpe"])}
    a, b = composti(x - c), composti(x)
    bc = composti(c)
    conto_meno = {k: b[k] - bc[k] for k in b}
    perdita = sorted({k for k in a if a[k] <= 0 or conto_meno[k] <= 0})
    return r, j, cap, {"composto_di_x_meno_contanti": a, "composto_conto_meno_composto_contanti": conto_meno, "anni_in_perdita": perdita}


def registra(righe):
    f = co.QUI / "varianti.csv"
    d = pd.DataFrame(righe)
    d.to_csv(f, mode="a", header=not f.exists(), index=False)


def prima():
    Z = tavola()
    vol = pd.read_parquet(co.D / "righe.parquet", columns=["g", "sim", "volume"])
    vol = vol.drop_duplicates(["g", "sim"]).set_index(["g", "sim"]).volume
    nomi = [("originale", g, 12) for g in co.GRUPPI] + [("V0", g, 3) for g in co.GRUPPI] + [("V1", 1, 6), ("V2", 1, 1)]
    assert np.abs(previsioni(Z, 1, 1)[(Z.g.dt.month == 1).to_numpy()] - Z.V2.to_numpy()[(Z.g.dt.month == 1).to_numpy()]).max() < 1e-6
    S, F, info = {}, {}, {}
    for nome, g, passo in nomi:
        k = f"{nome}_G{g}"
        P = pronta(Z, previsioni(Z, g, passo))
        x, com, f = mio(P)
        S[k] = x
        if g == 1:
            a, _, _ = mio(P, finra=0.0)
            assert np.allclose(a, con_commissione(P, K, 1, AZIONE)[0]), "diverso da con_commissione"
            assert np.allclose(mio(P, finra=0.0, azione=0.0)[0], conto(P, K, 1, N, EXTRA)[0]), "diverso da conto"
            S[k + "|scarto 0,02%"] = mio(P, extra=2e-4)[0]
            S[k + "|prestito zero"] = mio(P, prestito=0.0)[0]
            F[nome] = f
            v0 = vol.reindex(pd.MultiIndex.from_frame(f[["g", "sim"]])).to_numpy()
            info[nome] = {"posizioni": len(f), "commissione_dollari_anno": float(com.mean() * 252), "prezzo_medio": float(f.P1.mean()),
                          "investito": float((f.q * f.ch).groupby(f.g).sum().mean() / K), "posizioni_volume_zero": int((v0 == 0).sum()),
                          "posizioni_senza_rendimento": int(f.y.isna().sum())}
        print(k, round(100 * annuo(x), 2), flush=True)
    S = pd.DataFrame(S)
    cal = S.index
    assert cal.max() < co.FINE
    s, sa = spy(cal)
    c = pd.Series(np.asarray(contanti_giornalieri(cal)), index=cal).ffill().fillna(0)
    S.assign(SPY=s, SPY_alpaca=sa, contanti=c).to_csv(co.RIS / "serie.csv.gz")

    a, b = F["originale"], F["V0"]
    ka, kb = (pd.MultiIndex.from_frame(f[["g", "sim", "lato"]]) for f in (a, b))
    diversi = pd.Series(~kb.isin(ka), index=b.g.to_numpy()).groupby(level=0).sum()
    info["nomi_diversi_al_giorno"] = {"medio": float(diversi.mean()), "mediano": float(diversi.median()), "di": 50,
                                      "per_trimestre": diversi.groupby(diversi.index.quarter).mean().round(2).to_dict()}

    T = {}
    for k in list(S.columns) + ["SPY", "SPY_alpaca"]:
        x = s if k == "SPY" else sa if k == "SPY_alpaca" else S[k]
        d = riga(x)
        T[k] = {"giorni": len(x), "annuo_composto": 100 * annuo(x), "discesa": 100 * discesa(x), "sharpe_252": float(x.mean() / x.std() * 252 ** .5),
                "sharpe_oltre_contanti": E.sharpe(x - c), "anni_neg_somma": d["anni_neg"], **{str(y): round(100 * v, 2) for y, v in composti(x).items()}}
    pd.DataFrame(T).T.to_csv(co.RIS / "tabella.csv")

    q = (1 + S["V0_G1"]).groupby(cal.to_period("Q")).prod() - (1 + S["originale_G1"]).groupby(cal.to_period("Q")).prod()
    q.rename("V0_meno_originale").to_csv(co.RIS / "trimestri.csv")
    info["differenza_per_trimestre_somma_punti"] = (100 * q.groupby(q.index.quarter).sum()).round(2).to_dict()
    info["primo_trimestre_differenza_massima"] = float((S["V0_G1"] - S["originale_G1"])[cal.quarter == 1].abs().max())

    G = pd.DataFrame([{"gruppo": g, "originale": annuo(S[f"originale_G{g}"]), "V0": annuo(S[f"V0_G{g}"]),
                       "discesa_originale": discesa(S[f"originale_G{g}"]), "discesa_V0": discesa(S[f"V0_G{g}"])} for g in co.GRUPPI])
    G["differenza"] = G.V0 - G.originale
    G.to_csv(co.RIS / "gruppi.csv", index=False)
    media = sum(S[f"V0_G{g}"] - S[f"originale_G{g}"] for g in co.GRUPPI) / 5
    tl, ts = t_legati(media)

    v0, o = S["V0_G1"], S["originale_G1"]
    sh = [E.sharpe(S[f"{v}_G1"] - c) for v in ("V0", "V1", "V2")]
    esami = {}
    for v in ("V0", "V1", "V2", "originale"):
        r, j, cap, comp = esame_intero(S[f"{v}_G1"], s, c, sh)
        esami[v] = {"misure": r["misure"], "in_vigore": r["in_vigore"], "sconto": r["esame"]["sconto"], "giudizio": j, "capped": cap, "composti": comp,
                    "per_anno_somma": r["per_anno"], "prob_battere_spy": r["confronto_spy"]["probabilita_di_battere_lo_spy"], "sharpe_spy": r["confronto_spy"]["misure"]["sharpe"]}
    diff = [S[f"{v}_G1"] - s for v in ("V0", "V1", "V2")]
    rd = E.esame(diff[0], sharpe_versioni=[E.sharpe(d) for d in diff], n_versioni=3)
    md = rd["misure"]
    differenza_spy = {"probabilita_con_sconto": rd["esame"]["sconto"]["probabilita"], "probabilita_senza": rd["in_vigore"]["probabilita"], "giorni_efficaci": rd["in_vigore"]["giorni_efficaci"],
                      "probabilita_capped_senza": E.prob_non_fortuna(md["sharpe"], min(rd["in_vigore"]["giorni_efficaci"], md["giorni"]), md["asimmetria"], md["curtosi"]), "sharpe": md["sharpe"]}
    senza = ~cal.year.isin([2020, 2021])
    g1 = G.iloc[0]
    p1, p2 = esami["V0"]["prob_battere_spy"], differenza_spy["probabilita_con_sconto"]
    j = esami["V0"]["giudizio"]
    cond = {
        "1": {"passa": bool(annuo(v0) > annuo(s) and discesa(v0) >= discesa(s)), "V0": annuo(v0), "SPY": annuo(s), "discesa_V0": discesa(v0), "discesa_SPY": discesa(s)},
        "2": {"passa": bool(annuo(v0) > annuo(o) and discesa(v0) >= discesa(o) - .01), "V0": annuo(v0), "originale": annuo(o), "discesa_V0": discesa(v0), "discesa_originale": discesa(o)},
        "3a": {"passa": bool((G.differenza > 0).all()), "gruppi_in_cui_V0_vince": int((G.differenza > 0).sum())},
        "3b": {"passa": bool(G.differenza.median() > G.originale.max() - G.originale.min()), "mediana_differenze": float(G.differenza.median()), "distanza_originali": float(G.originale.max() - G.originale.min())},
        "3c": {"passa": bool(tl >= 2), "t_20_ritardi": tl, "t_semplice": ts, "t_capped": min(tl, ts), "media_annua_somma": float(media.mean() * 252)},
        "4": {"passa": bool(p1 >= .8 and p2 >= .8), "prob_sharpe_sopra_spy": p1, "prob_sharpe_sopra_spy_capped": esami["V0"]["capped"]["prob_battere_spy"], "differenza": differenza_spy},
        "6": {"passa": bool(j["passa"] and len(esami["V0"]["composti"]["anni_in_perdita"]) <= 1), "scritta": j["scritta"], "anni_composti_in_perdita": esami["V0"]["composti"]["anni_in_perdita"],
              "t": esami["V0"]["in_vigore"]["t_robusto"], "t_capped": esami["V0"]["capped"]["t"], "prob_sconto": esami["V0"]["sconto"]["probabilita"], "prob_capped": esami["V0"]["capped"]["probabilita"]},
        "7": {"passa": bool(annuo(v0[senza]) > annuo(o[senza])), "V0": annuo(v0[senza]), "originale": annuo(o[senza])},
    }
    (co.RIS / "condizioni.json").write_text(json.dumps(cond, indent=1, default=float))
    (co.RIS / "esami.json").write_text(json.dumps(esami, indent=1, default=float))
    (co.RIS / "info.json").write_text(json.dumps(info, indent=1, default=float))

    ora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    R = []
    for nome, g, passo in nomi:
        k = f"{nome}_G{g}"
        x = S[k]
        par = {"riaddestramento_mesi": passo, "semi": list(co.GRUPPI[g]), "per_lato": N, "conto": K, "scarto": EXTRA, "asta_per_azione": AZIONE, "finra": FINRA, "prestito": Q.PRESTITO}
        R.append(dict(ora_utc=ora, prova=258, variante=nome, gruppo=f"G{g}", parametri=json.dumps(par), impronta=hashlib.sha256(json.dumps(par, sort_keys=True).encode()).hexdigest()[:12],
                      scala="notte (chiusura-apertura), giornaliera", commit="non letto", seme=co.GRUPPI[g][0], giorni=len(x), annuo_composto=round(annuo(x), 4), discesa=round(discesa(x), 4),
                      sharpe=round(float(x.mean() / x.std() * 252 ** .5), 3), esito="fissata, decide" if (nome, g) == ("V0", 1) else "accanto", note="sviluppo 2018-2024, netto di tutti i costi"))
    registra(R)
    for k, v in cond.items():
        print(k, v["passa"], end="; ")
    print()


def rimescolati():
    Z = tavola()
    S = pd.read_csv(co.RIS / "serie.csv.gz", index_col=0, parse_dates=True)
    soglia = annuo(S["V0_G1"])
    rng = np.random.default_rng(258)
    f = co.RIS / "rimescolati.csv"
    R = []
    for i in range(100):
        x, _, _ = mio(pronta(Z, rng.random(len(Z))))
        R.append(dict(giro=i, annuo=annuo(x), discesa=discesa(x)))
        pd.DataFrame(R).to_csv(f, index=False)
    a = pd.DataFrame(R).annuo
    print("condizione 5: giri >= V0", int((a >= soglia).sum()), "su 100; mediana", round(100 * a.median(), 2), "massimo", round(100 * a.max(), 2), "V0", round(100 * soglia, 2))


if __name__ == "__main__":
    {"prima": prima, "rimescolati": rimescolati}[sys.argv[1]]()
