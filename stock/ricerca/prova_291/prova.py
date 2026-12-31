"""Prova 291: tre versioni, segnale rimescolato, esame intero. Fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_291.prova      (scrive dati/p291/esiti.json e serie.csv, aggiunge righe a prova_291/varianti.csv)"""
import json, math, time
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.serie_complete import barre, attacca_serie
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.vault import controlla_serie
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_291.dati import C, FINE, calendario, formazioni
from stock.ricerca.prova_291.controllo import scelte
from stock.ricerca.prova_291 import aste, conto

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_291")
VERSIONI = {"A": dict(spy_corto=True, corti=False), "B": dict(spy_corto=False, corti=False), "C": dict(spy_corto=False, corti=True)}
GIRI, SEME = 100, 291
ERRORI = {(2017, "DVMT"), (2019, "BE"), (2020, "LYFT"), (2020, "PINS"), (2022, "AI")}   # numero di azioni di una classe sola o di prima della quotazione (controllo delle 20 misure più alte)


def prepara():
    U = pd.read_parquet(C / "universo.parquet"); U = U[~U.fuori_nota].copy()
    su, giu = scelte(U)
    cal = calendario()
    g1 = formazioni(cal.index)[0]
    K = cal.index[cal.index >= g1]
    b = barre(["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"])
    b = b[(b.data >= g1) & (b.data <= FINE)]
    cols = set(U.col)
    # continuazione: un'altra serie con la stessa chiusura grezza nell'ultimo giorno di quella che finisce, e che va avanti
    vita = b.groupby("col").data.max(); passa_n = {}
    finite = b[b.col.isin(cols) & (b.data == b.col.map(vita)) & (b.data < K[-1])]
    cik_di = U.drop_duplicates("col").set_index("col").cik
    for r in finite.itertuples():
        x = b[(b.data == r.data) & (b.col != r.col) & ((b.c_r / r.c_r - 1).abs() < 0.002)]
        x = x[x.col.map(vita) > r.data]
        if len(x):
            x = attacca_serie(x[["data", "col", "c_r"]])
            x = x[x.cik == cik_di[r.col]]
            if len(x):
                passa_n[r.col] = x.col.iloc[0]
    cols |= set(passa_n.values())
    b = b[b.col.isin(cols)]
    cols = sorted(cols); ix = {c: i for i, c in enumerate(cols)}
    nome = b.groupby("col").simbolo.first().reindex(cols)
    nome = nome.fillna(U.drop_duplicates("col").set_index("col").simbolo)
    T = {k: b.pivot(index="data", columns="col", values=k).reindex(index=K, columns=cols) for k in ("o_a", "c_a", "c_r")}
    # correggi() lavora per simbolo: si passano le colonne che hanno giorni sbagliati con il loro simbolo (anche quello vecchio)
    R = pd.read_csv(ELENCO, keep_default_na=False); colonne = {}
    for s, g in R[["simbolo", "giorno"]].itertuples(index=False):
        g = pd.Timestamp(g)
        if g > FINE or g not in K:
            continue
        for c in cols:
            if nome[c].split("~")[0] == {"UTX": "RTX"}.get(s, s) and T["c_r"].at[g, c] > 0:
                colonne.setdefault(s, c)
    if colonne:
        cc = pd.DataFrame({s: T["c_a"][c] for s, c in colonne.items()}); oo = pd.DataFrame({s: T["o_a"][c] for s, c in colonne.items()})
        cc2, _ = correggi(cc, oo)
        for s, c in colonne.items():
            T["c_a"][c] = cc2[s]
    for k in T:
        controlla_serie(T[k])
    barra_ok = T["c_r"].notna()
    viva = np.array([np.flatnonzero(barra_ok[c].values)[-1] if barra_ok[c].any() else -1 for c in cols])
    P = T["c_a"].ffill(); RAW = T["c_r"].ffill()
    mese = set(pd.Series(np.arange(len(K)), index=K).groupby([K.year, K.month]).max())
    form = formazioni(cal.index)
    # prezzi d'asta nei giorni di ribilancio: si scaricano quelli che mancano per le scelte di A/B e C
    di_anno = {g: set(su[su.g == g].col) | set(giu[giu.g == g].col) for g in form}
    servono, prima = {}, set()
    for i in sorted(mese - {len(K) - 1}):
        g = K[i]
        att = next(f for f in reversed(form) if f <= g)
        servono[g] = sorted(di_anno[att] | (prima if g == att else set()))
        prima = di_anno[att]
    giorni = pd.DatetimeIndex(sorted(servono))
    A, conta = aste.pannello(giorni, cols, {c: nome[c].split("~")[0] for c in cols}, T["c_r"], servono)
    px = P.copy(); pg = RAW.copy()
    f = (P / RAW)
    g_ = A.reindex(index=giorni, columns=cols)
    px.loc[giorni] = (g_ * f.loc[giorni]).where(g_.notna(), P.loc[giorni])
    pg.loc[giorni] = g_.where(g_.notna(), RAW.loc[giorni])
    spy = cal.reindex(K)
    M = dict(K=K, P=np.nan_to_num(P.values), RAW=np.nan_to_num(RAW.values, nan=1.0), viva=viva, passa={ix[a]: ix[z] for a, z in passa_n.items()},
             px=np.nan_to_num(px.values), pg=np.nan_to_num(pg.values, nan=1.0), barra=barra_ok.values, mese=mese,
             spy=spy["Adj Close"].values, spy_g=spy["Close"].values, rf=contanti_giornalieri(K).values)
    return M, U, su, giu, ix, cols, conta


def per_formazione(M, x, ix):
    return {M["K"].get_loc(g): np.array([[ix[c] for c in y.col]]) for g, y in x.groupby("g")}


def composto(x):
    return float(np.prod(1 + np.asarray(x)) - 1)


def discesa(x):
    eq = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x))])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def riassunto(x, spy, c):
    a = x.index.year; anni = sorted(set(a))
    return dict(giorni=len(x), totale=composto(x), annuo=float((1 + composto(x)) ** (252 / len(x)) - 1), discesa=discesa(x), sharpe=E.sharpe(x), sharpe_oltre=E.sharpe(x - c),
                per_anno={int(y): composto(x[a == y]) for y in anni}, spy_per_anno={int(y): composto(spy[a == y]) for y in anni},
                oltre_interessi={int(y): composto(x[a == y]) - composto(c[a == y]) for y in anni})


def registra(nome, z, nota):
    f = QUI / "varianti.csv"
    if not f.exists():
        f.write_text("ora_utc,versione,nota,totale,annuo,discesa,sharpe,operazioni,spese_dollari,finale_dollari\n")
    d = z.get("diario", {})
    with f.open("a") as h:
        h.write(f"{time.strftime('%Y-%m-%d %H:%M', time.gmtime())},{nome},{nota},{z.get('totale', '')},{z.get('annuo', '')},{z.get('discesa', '')},{z.get('sharpe', '')},{d.get('operazioni', '')},{d.get('spese', '')},{d.get('finale', '')}\n")


def esame_di(x, spy, c, sh, shd):
    a = E.esame(x, confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3)
    d = E.esame(x - spy, sharpe_versioni=shd, n_versioni=3)
    n = len(x); iv = a["in_vigore"]; mis = a["misure"]; ne = min(iv["giorni_efficaci"], n)
    md = d["misure"]; idd = d["in_vigore"]; ned = min(idd["giorni_efficaci"], n)
    tetto = dict(giorni=ne, t=mis["sharpe"] * math.sqrt(ne / 252), p_sconto=a["esame"]["sconto"]["probabilita"],      # lo sconto dell'esame usa già min(efficaci, veri)
                 p_batte=E.prob_non_fortuna(mis["sharpe"], ne, mis["asimmetria"], mis["curtosi"], soglia_annua=a["confronto_spy"]["misure"]["sharpe"]),
                 p_diff_sconto=d["esame"]["sconto"]["probabilita"], giorni_diff=ned)
    return dict(t=iv["t_robusto"], giorni_efficaci=iv["giorni_efficaci"], giorni=n, p_sconto=a["esame"]["sconto"]["probabilita"], p_batte=a["confronto_spy"]["probabilita_di_battere_lo_spy"],
                p_diff_sconto=d["esame"]["sconto"]["probabilita"], anni_in_perdita=a["esame"]["anni_non_positivi"], per_anno_somma=a["per_anno"], sharpe_oltre=mis["sharpe"],
                sharpe_spy=a["confronto_spy"]["misure"]["sharpe"], scritta=giudizio(a)["scritta"], tetto=tetto)


def main():
    M, U, su, giu, ix, cols, conta = prepara()
    K = M["K"]; idx = K[1:]
    s = calendario()["Adj Close"].reindex(K)
    spy = (s / s.shift(1) - 1).iloc[1:]
    c = contanti_giornalieri(idx)
    L, S = per_formazione(M, su, ix), per_formazione(M, giu, ix)
    sc = {i: (L[i], S[i]) for i in L}
    out = dict(periodo=[str(idx[0].date()), str(idx[-1].date())], aste=conta, spy=riassunto(spy, spy, c), contanti_annuo=float(c.mean() * 252), versioni={})
    serie = {"SPY": spy}; pnl_A = None
    for v, p in VERSIONI.items():
        extra = [("", {}), ("_prestito0", dict(prestito=0.0)), ("_scarto005", dict(scarto=0.0005)), ("_compensato", dict(compensa=True))]
        if v == "C":
            extra.append(("_lotti100", dict(lotti=True)))
        if v == "B":
            extra = [e for e in extra if e[0] not in ("_prestito0", "_compensato")]
        for nome, k in extra:
            r, d, pnl = conto.gira(M, sc, **p, **k)
            x = pd.Series(r[:, 0], index=idx); controlla_serie(x)
            serie[v + nome] = x
            z = dict(riassunto(x, spy, c), diario={a: (int(b) if isinstance(b, (int, np.integer)) else float(b)) for a, b in d.items()})
            out["versioni"][v + nome] = z
            registra(v + nome, z, "versione scritta" if not nome else "solo informazione")
            if v + nome == "A":
                pnl_A = pnl
    pd.DataFrame(serie).to_csv(C / "serie.csv")
    sh = [E.sharpe(serie[v] - c) for v in VERSIONI]; shd = [E.sharpe(serie[v] - spy) for v in VERSIONI]
    for v in VERSIONI:
        out["versioni"][v]["esame"] = esame_di(serie[v], spy, c, sh, shd)
    # segnale rimescolato: 50 società a caso fra quelle con la misura
    rng = np.random.default_rng(SEME); caso = {}
    for g, y in U.groupby("g"):
        u = np.array([ix[z] for z in y.col])
        o = np.argsort(rng.random((GIRI, len(u))), axis=1)
        caso[K.get_loc(g)] = (u[o[:, :50]], u[o[:, 50:100]])
    r, d, _ = conto.gira(M, caso, **VERSIONI["A"])
    tot = np.prod(1 + r, axis=0) - 1
    eq = np.vstack([np.ones(GIRI), np.cumprod(1 + r, axis=0)])
    dd = (eq / np.maximum.accumulate(eq, axis=0) - 1).min(axis=0)
    ok = (tot > composto(spy)) & (dd >= discesa(spy))
    out["caso"] = dict(giri=GIRI, seme=SEME, passano=int(ok.sum()), piu_dello_spy=int((tot > composto(spy)).sum()), discesa_ok=int((dd >= discesa(spy)).sum()),
                       mediano=float(np.median(tot)), q05=float(np.quantile(tot, .05)), q95=float(np.quantile(tot, .95)), battono_A=int((tot >= out["versioni"]["A"]["totale"]).sum()), forzate=d["forzate"])
    registra("A_rimescolata_100", dict(totale=float(np.median(tot))), f"controllo: passano {int(ok.sum())} su {GIRI}")
    # senza i 5 titoli che hanno guadagnato di più nella A
    cik_di = U.drop_duplicates("col").set_index("col").cik
    g = pd.Series(pnl_A, index=cols); g = g.groupby(g.index.map(lambda z: cik_di.get(z, z))).sum().sort_values(ascending=False)
    top = list(g.head(5).index)
    nomi = U.drop_duplicates("cik").set_index("cik").nome
    out["migliori5"] = [(str(nomi.get(k, k)), float(g[k])) for k in top]
    out["guadagno_titoli"] = float(g.sum()); out["peggiori5"] = [(str(nomi.get(k, k)), float(g[k])) for k in g.tail(5).index]
    su5, _ = scelte(U[~U.cik.isin(top)])
    L5 = per_formazione(M, su5[su5.col.isin(ix)], ix)
    r, d, _ = conto.gira(M, {i: (L5[i], S[i]) for i in L5}, **VERSIONI["A"])
    x = pd.Series(r[:, 0], index=idx)
    out["senza5"] = dict(riassunto(x, spy, c), diario=dict(operazioni=int(d["operazioni"]), spese=float(d["spese"]), finale=float(d["finale"])))
    registra("A_senza_5_migliori", out["senza5"], "solo informazione")
    # quanto pesano le scelte col numero di azioni sbagliato trovate nel controllo (conto approssimato: rendimento del titolo nell'anno tenuto, 200 $ circa per posto)
    E_ = []
    fs = sorted(sc)
    for r_ in su.itertuples():
        if (r_.g.year, r_.simbolo) in ERRORI:
            i = K.get_loc(r_.g); j = next((f for f in fs if f > i), len(K) - 1); col = ix[r_.col]; j2 = min(j, int(M["viva"][col]))
            rt = M["P"][j2, col] / M["px"][i, col] - 1
            E_.append((r_.g.year, r_.simbolo, float(rt), float(M["spy"][j] / M["spy"][i] - 1)))
    out["errori_noti"] = E_
    (C / "esiti.json").write_text(json.dumps(out, indent=1, default=float))
    print("periodo", out["periodo"], "aste", conta, "| SPY annuo", round(out["spy"]["annuo"], 4), "discesa", round(out["spy"]["discesa"], 4), "sharpe", round(out["spy"]["sharpe"], 3))
    for v, z in out["versioni"].items():
        q = z["diario"]
        print(f"{v:14s} tot {z['totale']:.3f} annuo {z['annuo']:.4f} dd {z['discesa']:.3f} sh {z['sharpe']:.3f} op {q['operazioni']} spese {q['spese']:.0f} forz {q['forzate']}")


if __name__ == "__main__":
    main()
