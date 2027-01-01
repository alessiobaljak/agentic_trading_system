"""Prova 337: la notte dopo la spinta dei fondi a leva di settore. Solo 2016-2024. Uso: python3 -m stock.ricerca.prova_337.prova
Regole in REGOLE.md, letture in AMBIGUITA.md. Prima serve `scarica.py`."""
import datetime as dt
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import giudizio as G
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.vault import controlla_serie, taglia

ETF = ["SOXX", "XBI", "XLF", "XLE", "XLK", "XOP", "GDX", "GDXJ", "IYR"]
TUTTI = ETF + ["SPY"]
QUI = Path(__file__).parent
D = QUI.parent / "dati" / "p337"
VERSIONI = {"V1": dict(soglia=0.02, solo_cali=False), "V2": dict(soglia=0.03, solo_cali=False), "V3": dict(soglia=0.02, solo_cali=True)}
BASE = dict(prestito=0.03, scarto=0.0)
ESITO = "calcolata (rapporto XLF 2016 corretto)"
ACCANTO = {"scarto 0,02% per lato": dict(prestito=0.03, scarto=0.0002), "prestito zero": dict(prestito=0.0, scarto=0.0),
           "prestito 15%": dict(prestito=0.15, scarto=0.0)}


def carica():
    cal = json.loads((D / "calendario.json").read_text())
    giorni = pd.DatetimeIndex([c["date"] for c in cal])
    giorni = giorni[(giorni >= "2016-01-01") & (giorni <= "2024-12-31")]
    corto = pd.DatetimeIndex([c["date"] for c in cal if c["close"] < "16:00"])
    tab = lambda d, col, idx: d.pivot(index="g", columns="sim", values=col).reindex(index=idx, columns=TUTTI).astype(float)
    A = pd.read_parquet(D / "aste.parquet").drop_duplicates(["sim", "g"], keep="last")
    B = pd.read_parquet(D / "giorni.parquet").drop_duplicates(["sim", "g"], keep="last")
    tutti = pd.DatetimeIndex(sorted(set(B.g[B.g < giorni[0]]))[-1:]).append(giorni)          # il 31/12/2015 davanti
    ach, aap = tab(A, "ch", tutti), tab(A, "ap", tutti)
    bo, bl, bc = tab(B, "o", tutti), tab(B, "l", tutti), tab(B, "c", tutti)
    M = pd.read_parquet(D / "minuti.parquet")
    M["g"] = M.t.dt.normalize()
    M = M[M.t.dt.hour == np.where(M.g.isin(corto), 12, 15)]
    p = tab(M.drop_duplicates(["sim", "g"], keep="last"), "p", tutti)
    Y = json.loads((D / "yahoo.json").read_text())
    yc = pd.DataFrame({s: pd.Series(Y[s]["close"]) for s in TUTTI}); yc.index = pd.to_datetime(yc.index); yc = yc.reindex(tutti)
    rapporti = sorted({a * b for a in (1, 2, 3, 4, 1 / 2, 1 / 3, 1 / 4) for b in (1, 2, 3, 4, 1 / 2, 1 / 3, 1 / 4)} | {r for s in TUTTI for r in Y[s]["split"].values()})   # anche i rapporti strani di Yahoo (XLF 2016: 1,231)
    grezzo = ach.where(ach.notna(), bc) / yc
    F = grezzo.apply(lambda c: c.map(lambda x: min(rapporti, key=lambda r: abs(math.log(x / r))) if x > 0 else np.nan)).ffill().bfill()
    scarto_f = (grezzo / F - 1).abs()
    C = ach.where(ach.notna(), yc * F)                                  # chiusura grezza del giorno
    S = F.shift(1) / F; S.iloc[0] = 1.0                                 # azioni nuove per ogni vecchia, al giorno di stacco
    div = pd.DataFrame(0.0, index=tutti, columns=TUTTI)
    persi = 0
    for s in TUTTI:
        for g, v in Y[s]["div"].items():
            g = pd.Timestamp(g)
            if g in div.index:
                div.loc[g, s] += v * F.loc[g, s]
            elif g > tutti[0] and g <= tutti[-1]:
                persi += 1
    prima = C.shift(1) / S - div
    O = aap.where(aap.notna(), bo)
    return dict(giorni=giorni, t=tutti, p=p, C=C, Cok=ach.notna(), O=O, Ook=aap.notna(), div=div, S=S, F=F, prima=prima, bl=bl, bo=bo,
                scarto_f=scarto_f, Y=Y, persi=persi, corto=corto, A=A, ach=ach, aap=aap, bc=bc)


def prepara(X):
    g = X["giorni"]
    ok = X["p"].notna() & X["Cok"] & X["Ook"]
    cop = ok.loc[g].groupby(g.year).mean()
    tolti = [(int(a), s) for a in cop.index for s in TUTTI if cop.loc[a, s] < 0.95]
    if any(s == "SPY" for _, s in tolti):
        raise SystemExit("SPY sotto il 95%: ci si ferma")
    rel = X["p"] / X["prima"] - 1
    d = (rel[ETF].sub(rel["SPY"], axis=0)).loc[g]
    valido = d.notna()
    for a, s in tolti:
        valido.loc[valido.index.year == a, s] = False
    valido.iloc[-1] = False                                              # l'ultima sera non si entra
    calo_oggi = X["p"] <= 0.9 * X["prima"]
    calo_ieri = (X["bl"] <= 0.9 * X["prima"]).shift(1, fill_value=False)
    v = lambda m: m.loc[g, TUTTI].to_numpy()
    Z = dict(g=g, d=d.to_numpy(), valido=valido.to_numpy(), blocco=v(calo_oggi | calo_ieri), p=v(X["p"]), C=v(X["C"]), O=v(X["O"]),
             div=v(X["div"]), S=v(X["S"]), Cok=v(X["Cok"]), Ook=v(X["Ook"]), contanti=contanti_giornalieri(g).to_numpy(),
             passo=np.r_[np.diff(g.values).astype("timedelta64[D]").astype(int), 0])
    return Z, cop, tolti


def segni(Z, soglia, solo_cali):
    """+1 si compra il settore (d negativo), -1 si vende (d positivo), 0 niente."""
    d = np.where(Z["valido"], Z["d"], 0.0)
    m = np.where(d >= soglia, -1, np.where(d <= -soglia, 1, 0))
    return np.where(m < 0, 0, m) if solo_cali else m


def simula(Z, M, prestito, scarto, senza=(), conti=False):
    n = len(Z["g"]); r = np.empty(n); r[0] = Z["contanti"][0]; eq = 10000.0
    K = dict(sere=0, settori=0, coperture=0, comprati=0, venduti=0, sec=0.0, finra=0.0, quota=0.0, scarto=0.0, prestito=0.0, dividendi=0.0,
             zero=0, max_lordo=0.0, max_lunghi=0.0, voluto_v=0.0, vero_v=0.0, blocco_settore=0, blocco_spy=0, senza_asta_in=0, senza_asta_out=0,
             lordo_notte=[])
    P, C, O, div, S, blocco = Z["p"], Z["C"], Z["O"], Z["div"], Z["S"], Z["blocco"]
    for t in range(n - 1):
        u = t + 1
        casi = [i for i in np.flatnonzero(M[t]) if ETF[i] not in senza]
        gambe = []
        if casi:
            w = 0.5 if len(casi) <= 2 else 1.0 / len(casi)
            netto = 0.0
            for i in casi:
                verso = int(M[t, i])
                if verso < 0 and blocco[t, i]:
                    K["blocco_settore"] += 1; continue
                q = math.floor(w * eq / P[t, i])
                if verso < 0:
                    K["voluto_v"] += w * eq; K["vero_v"] += q * P[t, i]
                if q == 0:
                    K["zero"] += 1; continue
                gambe.append((i, verso, q)); netto += verso * q * P[t, i]
            K["settori"] += len(gambe)
            j = 9
            if gambe and netto != 0:
                verso = -1 if netto > 0 else 1
                q = math.floor(abs(netto) / P[t, j])
                if verso < 0 and blocco[t, j]:
                    K["blocco_spy"] += 1
                else:
                    if verso < 0:
                        K["voluto_v"] += abs(netto); K["vero_v"] += q * P[t, j]
                    if q > 0:
                        gambe.append((j, verso, q)); K["coperture"] += 1
        if not gambe:
            r[u] = Z["contanti"][u]; eq *= 1 + r[u]; continue
        tot = 0.0; lordo = 0.0; lunghi = 0.0; prezzi = 0.0; nozionale_settori = 0.0
        for i, verso, q in gambe:
            ce, ou, q2 = C[t, i], O[u, i], q * S[u, i]
            prezzo = verso * q * (ou * S[u, i] - ce)
            dv = verso * q * div[u, i] * S[u, i]
            vend_val, vend_n = (q2 * ou, q2) if verso > 0 else (q * ce, q)
            sec = 20.6e-6 * vend_val; finra = min(0.000166 * vend_n, 8.30)
            quota = 0.0043 * (q + q2); sc = scarto * (q * ce + q2 * ou)
            pr = prestito * q * ce * Z["passo"][t] / 360 if verso < 0 else 0.0
            tot += prezzo + dv - sec - finra - quota - sc - pr
            prezzi += prezzo + dv
            K["sec"] += sec; K["finra"] += finra; K["quota"] += quota; K["scarto"] += sc; K["prestito"] += pr; K["dividendi"] += dv
            K["comprati" if verso > 0 else "venduti"] += 1
            K["senza_asta_in"] += int(not Z["Cok"][t, i]); K["senza_asta_out"] += int(not Z["Ook"][u, i])
            lordo += q * P[t, i]; lunghi += q * P[t, i] if verso > 0 else 0.0
            if i < 9:
                nozionale_settori += q * ce
        K["sere"] += 1
        K["max_lordo"] = max(K["max_lordo"], lordo / eq); K["max_lunghi"] = max(K["max_lunghi"], lunghi / eq)
        if conti:
            K["lordo_notte"].append((Z["g"][u], prezzi / nozionale_settori, len(casi), int(np.sum(M[t] > 0)), int(np.sum(M[t] < 0))))
        r[u] = tot / eq; eq += tot
    return pd.Series(r, index=Z["g"]), K


def riga(x, spy, cont):
    m = E.misure(x); ms = E.misure(spy)
    return dict(annuo=m["annuo_composto"], discesa=m["discesa_max"], sharpe=m["sharpe"], sharpe_oltre=E.sharpe(x - cont),
                spy_annuo=ms["annuo_composto"], spy_discesa=ms["discesa_max"], spy_sharpe=ms["sharpe"], spy_sharpe_oltre=E.sharpe(spy - cont),
                finale=float(10000 * np.prod(1 + x)), punto1=bool(m["annuo_composto"] > ms["annuo_composto"] and m["discesa_max"] >= ms["discesa_max"]))


def per_anno(x, spy, cont):
    anni = x.index.year
    comp = lambda s: (1 + s).groupby(anni).prod() - 1
    return pd.DataFrame(dict(strategia=comp(x), spy=comp(spy), contanti=comp(cont), oltre_composto=comp(x) - comp(cont),
                             oltre_somma=(x - cont).groupby(anni).mean() * 252))


def esami(serie, spy, cont):
    sh = [E.sharpe(x - cont) for x in serie.values()]
    shd = [E.sharpe(x - spy) for x in serie.values()]
    out = {}
    for v, x in serie.items():
        a = E.esame(x, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3)
        b = E.esame(x - spy, sharpe_versioni=shd, n_versioni=3)
        m, iv = a["misure"], a["in_vigore"]
        n = min(iv["giorni_efficaci"], len(x))
        capati = dict(giorni=n, t=m["sharpe"] * math.sqrt(n / 252),
                      prob_spy=E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], soglia_annua=a["confronto_spy"]["misure"]["sharpe"]),
                      prob_da_sola=a["esame"]["sconto"]["probabilita"])
        out[v] = dict(giudizio=G.giudizio(a), giorni_efficaci=iv["giorni_efficaci"], giorni=len(x), t=iv["t_robusto"],
                      prob_con_sconto=a["esame"]["sconto"]["probabilita"], prob_senza_sconto=iv["probabilita"],
                      prob_spy=a["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_differenza=b["esame"]["sconto"]["probabilita"],
                      sharpe_differenza=b["misure"]["sharpe"], capati=capati)
    return out


def registra(righe):
    f = QUI / "varianti.csv"
    d = pd.DataFrame(righe)
    d.to_csv(f, mode="a", header=not f.exists(), index=False)


def main():
    X = carica(); Z, cop, tolti = prepara(X)
    g = Z["g"]
    sp = taglia(pd.read_csv(QUI.parent / "dati" / "SPY.csv", index_col=0, parse_dates=True))["Adj Close"].pct_change()
    spy = sp.reindex(g)
    if spy.isna().any():
        raise SystemExit("SPY di Yahoo incompleto")
    cont = pd.Series(Z["contanti"], index=g)
    titoli = json.loads((D / "titoli.json").read_text())
    difficili = [s for s in TUTTI if not titoli[s].get("easy_to_borrow")]
    serie, conti, righe, anni, accanto = {}, {}, {}, {}, {}
    for v, par in VERSIONI.items():
        M = segni(Z, **par)
        serie[v], conti[v] = simula(Z, M, conti=True, **BASE)
        controlla_serie(serie[v], prova=337)
        righe[v] = riga(serie[v], spy, cont); anni[v] = per_anno(serie[v], spy, cont)
        accanto[v] = {}
        prove = dict(ACCANTO)
        if difficili:
            prove["senza i non facili: " + ",".join(difficili)] = dict(BASE, senza=tuple(difficili))
        for nome, kw in prove.items():
            x, _ = simula(Z, M, **kw)
            accanto[v][nome] = dict(riga(x, spy, cont), anni_in_perdita=[int(a) for a, q in per_anno(x, spy, cont).oltre_somma.items() if not q > 0])
        ora = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        K = conti[v]
        registra([dict(ora=ora, versione=v, esito=ESITO, soglia=par["soglia"], solo_cali=par["solo_cali"], sere=K["sere"],
                       operazioni_settori=K["settori"], coperture=K["coperture"], annuo=righe[v]["annuo"], discesa=righe[v]["discesa"],
                       sharpe=righe[v]["sharpe"], sharpe_oltre=righe[v]["sharpe_oltre"], spy_annuo=righe[v]["spy_annuo"],
                       finale=righe[v]["finale"])])
    es = esami(serie, spy, cont)
    # segnale rimescolato, solo V1
    M = segni(Z, **VERSIONI["V1"]); rng = np.random.default_rng(337); finti = []
    anno = g.year.to_numpy()
    for giro in range(100):
        R = np.zeros_like(M)
        for a in range(2016, 2025):
            for i in range(9):
                liberi = np.flatnonzero((anno == a) & Z["valido"][:, i])
                kc, kv = int(np.sum(M[anno == a, i] > 0)), int(np.sum(M[anno == a, i] < 0))
                if kc + kv:
                    s = rng.choice(liberi, kc + kv, replace=False)
                    R[s[:kc], i] = 1; R[s[kc:], i] = -1
        x, _ = simula(Z, R, **BASE)
        finti.append(riga(x, spy, cont))
    rim = dict(giri=100, passano_punto1=int(sum(f["punto1"] for f in finti)),
               annuo_sopra_il_vero=int(sum(f["annuo"] >= righe["V1"]["annuo"] for f in finti)),
               annuo_medio=float(np.mean([f["annuo"] for f in finti])), annuo_max=float(np.max([f["annuo"] for f in finti])),
               annuo_min=float(np.min([f["annuo"] for f in finti])))
    # diagnosi: guadagno di prezzo per sera (prima delle spese) sul valore dei settori
    L = pd.DataFrame(conti["V1"]["lordo_notte"], columns=["g", "r", "n", "compri", "vendi"])
    diag = dict(media=float(L.r.mean()), per_anno={int(a): float(q) for a, q in L.r.groupby(L.g.dt.year).mean().items()},
                solo_compri=[int(((L.vendi == 0)).sum()), float(L.r[L.vendi == 0].mean())],
                solo_vendi=[int(((L.compri == 0)).sum()), float(L.r[L.compri == 0].mean())],
                miste=int(((L.compri > 0) & (L.vendi > 0)).sum()),
                sere_per_anno={int(a): int(q) for a, q in L.r.groupby(L.g.dt.year).size().items()})
    for K in conti.values():
        K.pop("lordo_notte")
    Xg = X["giorni"]
    anomalie = dict(
        tolti=tolti,
        copertura={int(a): {s: round(float(cop.loc[a, s]), 4) for s in TUTTI} for a in cop.index},
        senza_asta_chiusura={s: int((~X["Cok"].loc[Xg, s]).sum()) for s in TUTTI},
        senza_asta_apertura={s: int((~X["Ook"].loc[Xg, s]).sum()) for s in TUTTI},
        senza_minuto={s: int(X["p"].loc[Xg, s].isna().sum()) for s in TUTTI},
        fattore_lontano_oltre_3pct={s: int((X["scarto_f"].loc[Xg, s] > 0.03).sum()) for s in TUTTI},
        frazionamenti_trovati={s: {str(k.date()): round(float(q), 4) for k, q in X["S"].loc[Xg, s].items() if abs(q - 1) > 1e-6} for s in TUTTI},
        frazionamenti_yahoo={s: X["Y"][s]["split"] for s in TUTTI}, dividendi_persi=X["persi"],
        apertura_asta_lontana_1pct={s: int(((X["aap"] / X["bo"] - 1).abs().loc[Xg, s] > 0.01).sum()) for s in TUTTI},
        chiusura_asta_lontana_1pct={s: int(((X["ach"] / X["bc"] - 1).abs().loc[Xg, s] > 0.01).sum()) for s in TUTTI},
        borse_asta={s: X["A"][X["A"].sim == s].ch_x.value_counts().head(3).to_dict() for s in TUTTI}, titoli_oggi=titoli)
    out = dict(righe=righe, esami=es, conti=conti, accanto=accanto, rimescolato=rim, diagnosi=diag,
               anni={v: a.to_dict(orient="index") for v, a in anni.items()}, anomalie=anomalie)
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    pd.DataFrame(dict(serie, SPY=spy, contanti=cont)).to_csv(QUI / "serie.csv", index_label="data")
    for v in VERSIONI:
        q, e = righe[v], es[v]
        print(v, f"annuo {q['annuo']:.2%} discesa {q['discesa']:.1%} sharpe {q['sharpe']:.2f} SPY {q['spy_annuo']:.2%} {q['spy_discesa']:.1%}",
              f"p_spy {e['prob_spy']:.3f} p_diff {e['prob_differenza']:.3f} t {e['t']:.2f}", e["giudizio"]["scritta"])
    print("rimescolato", rim)
    print("tolti", tolti, "difficili", difficili)
    print("media lorda per sera", diag["media"])


if __name__ == "__main__":
    main()
