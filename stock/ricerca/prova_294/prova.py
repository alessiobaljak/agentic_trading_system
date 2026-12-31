"""Prova 294: tre versioni, segnale rimescolato, lettura ed esame intero. Fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_294.prova   (scrive dati/p294/esiti.json e serie.csv, aggiunge righe a prova_294/varianti.csv)"""
import io, json, math, time, traceback, zipfile
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca.serie_complete import attacca_serie
from stock.ricerca.vault import controlla_serie
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_291.aste import in_casa
from stock.ricerca.prova_294.dati import C, FINE, calendario, carica_barre
from stock.ricerca.prova_294 import conto

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_294")
GIRI, SEME = 200, 294


def registra(nome, z, nota):
    f = QUI / "varianti.csv"
    if not f.exists():
        f.write_text("ora_utc,versione,nota,totale,annuo,discesa,sharpe,operazioni,spese_dollari,finale_dollari\n")
    d = z.get("diario", {})
    with f.open("a") as h:
        h.write(f"{time.strftime('%Y-%m-%d %H:%M', time.gmtime())},{nome},{nota},{z.get('totale', '')},{z.get('annuo', '')},{z.get('discesa', '')},{z.get('sharpe', '')},{d.get('operazioni', '')},{d.get('spese', '')},{d.get('finale', '')}\n")


def prepara():
    cal = calendario()
    U = pd.read_parquet(C / "universo.parquet")
    K0 = cal.index
    esec = {g: K0[K0 > g][0] for g in sorted(U.g.unique())}
    g1 = min(esec.values())
    K = K0[K0 >= g1]
    b = carica_barre(cal)
    b = b[b.data >= g1]
    cols = set(U.col[(U.n_coll_tutte > 0) & U.valore.notna()])
    # continuazione: un'altra serie della stessa società con la stessa chiusura grezza nell'ultimo giorno di quella che finisce
    cik_di = U.drop_duplicates("col").set_index("col").cik
    vita = b.groupby("col").data.max(); passa_n = {}
    for r in b[b.col.isin(cols) & (b.data == b.col.map(vita)) & (b.data < K[-1])].itertuples():
        x = b[(b.data == r.data) & (b.col != r.col) & ((b.c_r / r.c_r - 1).abs() < 0.002)]
        x = x[x.col.map(vita) > r.data]
        if len(x):
            x = attacca_serie(x[["data", "col", "c_r"]])
            x = x[x.cik == cik_di[r.col]]
            if len(x):
                passa_n[r.col] = x.col.iloc[0]
    cols = sorted(cols | set(passa_n.values()))
    ix = {c: i for i, c in enumerate(cols)}
    b = b[b.col.isin(ix)]
    T = {k: b.pivot(index="data", columns="col", values=k).reindex(index=K, columns=cols) for k in ("c_a", "c_r")}
    for k in T:
        controlla_serie(T[k])
    ok = T["c_r"].notna()
    viva = np.array([np.flatnonzero(ok[c].values)[-1] if ok[c].any() else -1 for c in cols])
    P, RAW = T["c_a"].ffill(), T["c_r"].ffill()
    # prezzi d'asta nei giorni di cambio
    casa = in_casa()
    altre = [casa, pd.read_parquet(C.parent / "p291/aste_scaricate.parquet")[["sim", "g", "ch"]], pd.read_parquet(C / "aste.parquet")]
    A = pd.concat(altre).dropna(); A["g"] = pd.to_datetime(A.g)
    giorni = pd.DatetimeIndex(sorted(esec.values()))
    A = A[A.g.isin(giorni)].drop_duplicates(["sim", "g"], keep="last").pivot(index="g", columns="sim", values="ch").reindex(index=giorni)
    sim = b.groupby("col").simbolo.first().reindex(cols).fillna("").str.split("~").str[0]
    Am = A.reindex(columns=list(sim)); Am.columns = cols
    raw_g = T["c_r"].loc[giorni]
    buona = (Am / raw_g - 1).abs() <= 0.10
    px, pg = P.copy(), RAW.copy()
    f = P / RAW
    px.loc[giorni] = (Am * f.loc[giorni]).where(buona, P.loc[giorni])
    pg.loc[giorni] = Am.where(buona, RAW.loc[giorni])
    conta = dict(titoli_giorno=int(raw_g.notna().sum().sum()), con_asta=int(buona.sum().sum()))
    M = dict(K=K, P=np.nan_to_num(P.values), RAW=np.nan_to_num(RAW.values, nan=1.0), barra=ok.values, viva=viva, passa={ix[a]: ix[z] for a, z in passa_n.items()},
             px=np.nan_to_num(px.values), pg=np.nan_to_num(pg.values, nan=1.0), rf=contanti_giornalieri(K).values)
    mesi = []
    for g, x in U.groupby("g"):
        mesi.append((K.get_loc(esec[g]), x))
    return M, cal, mesi, ix, conta, buona


def scelte(M, mesi, ix, versione="V1", rng=None, R=1):
    """{indice del giorno di cambio: pesi R x N}. rng: punteggi rimescolati fra le collegate del mese."""
    N = M["P"].shape[1]; out = {}; conta = []
    for i, x in mesi:
        col_s, col_n = ("score_tutte", "n_coll_tutte") if versione == "SENZA_SETTORE" else ("score", "n_coll")
        x = x[(x[col_n] > 0) & x[col_s].notna()].sort_values(["cik"])
        W = np.zeros((R, N)); k = len(x) // 5
        pos = np.array([ix.get(c, -1) for c in x.col]); val = x.valore.to_numpy(float); s = x[col_s].to_numpy(float)
        compra, vende = x.v3_compra.to_numpy(bool), x.v3_vende.to_numpy(bool)
        for r in range(R):
            o = np.argsort(s if rng is None else rng.permutation(s), kind="stable")
            lati = [(o[len(o) - k:], 1.0, compra)]
            if versione in ("V1", "V3"):
                lati.append((o[:k], -1.0, vende))
            for scelti, segno, filtro in lati:
                if versione == "V3":
                    scelti = scelti[filtro[scelti]]
                scelti = scelti[np.isfinite(val[scelti]) & (pos[scelti] >= 0)]
                W[r, pos[scelti]] = segno * conto.pesi(val[scelti])
            if r == 0:
                conta.append((int((W[0] > 0).sum()), int((W[0] < 0).sum())))
        out[i] = W
    return out, conta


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


def esame_di(x, spy, c, sh, shd):
    a = E.esame(x, confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3)
    d = E.esame(x - spy, sharpe_versioni=shd, n_versioni=3)
    n = len(x); iv = a["in_vigore"]; mis = a["misure"]; ne = min(iv["giorni_efficaci"], n)
    md, idd = d["misure"], d["in_vigore"]; ned = min(idd["giorni_efficaci"], n)
    spy_sh = a["confronto_spy"]["misure"]["sharpe"]
    tetto = dict(t=mis["sharpe"] * math.sqrt(ne / 252), giorni=ne, p_sconto=a["esame"]["sconto"]["probabilita"],
                 p_batte=E.prob_non_fortuna(mis["sharpe"], ne, mis["asimmetria"], mis["curtosi"], soglia_annua=spy_sh),
                 p_diff_sconto=d["esame"]["sconto"]["probabilita"], giorni_diff=ned)
    g = giudizio(a)
    return dict(t=iv["t_robusto"], giorni_efficaci=iv["giorni_efficaci"], giorni=n, p_sconto=a["esame"]["sconto"]["probabilita"],
                p_batte=a["confronto_spy"]["probabilita_di_battere_lo_spy"], p_diff_sconto=d["esame"]["sconto"]["probabilita"], anni_in_perdita=g["anni_in_perdita"],
                sharpe_oltre=mis["sharpe"], sharpe_spy=spy_sh, scritta=g["scritta"], tetto=tetto)


def fattori(x, c):
    """Regressione della serie V1 oltre i contanti su mercato, grandezza, valore, slancio (Kenneth French, giornalieri, fino al 2024)."""
    T = []
    for nome in ("F-F_Research_Data_Factors_daily_CSV.zip", "F-F_Momentum_Factor_daily_CSV.zip"):
        f = C / nome
        if not f.exists():
            r = requests.get("https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/" + nome, timeout=90, headers={"User-Agent": "ricerca-azioni"})
            r.raise_for_status(); f.write_bytes(r.content)
        with zipfile.ZipFile(f) as z:
            testo = z.read(z.namelist()[0]).decode("latin-1")
        righe = [z.split(",") for z in testo.splitlines() if z[:8].strip().isdigit() and len(z.split(",")[0].strip()) == 8]
        d = pd.DataFrame([[float(v) for v in z[1:]] for z in righe], index=pd.to_datetime([z[0].strip() for z in righe], format="%Y%m%d")) / 100
        T.append(d[d.index <= FINE])
    F = pd.concat([T[0].iloc[:, :3], T[1].iloc[:, :1]], axis=1, keys=None); F.columns = ["mercato", "grandezza", "valore", "slancio"]
    j = pd.concat([(x - c).rename("y"), F], axis=1).dropna()
    X = np.column_stack([np.ones(len(j)), j[F.columns].values]); beta = np.linalg.lstsq(X, j.y.values, rcond=None)[0]
    res = j.y.values - X @ beta; cov = np.linalg.inv(X.T @ X) * (res @ res) / (len(j) - X.shape[1])
    return dict(giorni=len(j), alfa_annuo=float(beta[0] * 252), t_alfa=float(beta[0] / math.sqrt(cov[0, 0])), **{n: float(v) for n, v in zip(F.columns, beta[1:])})


def main():
    M, cal, mesi, ix, conta, buona = prepara()
    K = M["K"]; idx = K[1:]
    s = cal["Adj Close"].reindex(K)
    spy = (s / s.shift(1) - 1).iloc[1:]
    c = contanti_giornalieri(idx)
    out = dict(periodo=[str(idx[0].date()), str(idx[-1].date())], aste=conta, spy=riassunto(spy, spy, c), contanti_annuo=float(c.mean() * 252), versioni={})
    serie = {"SPY": spy}
    prove = [("V1", "V1", {}), ("V2", "V2", {}), ("V3", "V3", {}),
             ("V1_prestito0", "V1", dict(prestito=0.0)), ("V1_corti_a_frazioni", "V1", dict(intere=False)), ("V1_scarto005", "V1", dict(scarto=0.0005)),
             ("V1_debito_compensato", "V1", dict(compensa=True)), ("V1_prestito_lotti100", "V1", dict(lotti=True)), ("V3_prestito0", "V3", dict(prestito=0.0)),
             ("quinto_alto_senza_settore", "SENZA_SETTORE", {})]
    pronte = {}
    for nome, v, k in prove:
        if v not in pronte:
            pronte[v] = scelte(M, mesi, ix, v)
        sc, q = pronte[v]
        r, d = conto.gira(M, sc, **k)
        x = pd.Series(r[:, 0], index=idx); controlla_serie(x); serie[nome] = x
        z = dict(riassunto(x, spy, c), diario={a: (int(b) if isinstance(b, (int, np.integer)) else float(b)) for a, b in d.items()})
        z["titoli_per_lato"] = dict(lunghi=[min(a for a, _ in q), float(np.median([a for a, _ in q])), max(a for a, _ in q)],
                                    corti=[min(b for _, b in q), float(np.median([b for _, b in q])), max(b for _, b in q)], mesi_corti_sotto_10=sum(b < 10 for _, b in q), mesi_lunghi_sotto_10=sum(a < 10 for a, _ in q))
        out["versioni"][nome] = z
        registra(nome, z, "versione scritta" if nome in ("V1", "V2", "V3") else "solo informazione")
    pd.DataFrame(serie).to_csv(C / "serie.csv")
    VV = ("V1", "V2", "V3")
    sh = [E.sharpe(serie[v] - c) for v in VV]; shd = [E.sharpe(serie[v] - spy) for v in VV]
    for v in VV:
        out["versioni"][v]["esame"] = esame_di(serie[v], spy, c, sh, shd)
    # segnale rimescolato
    rng = np.random.default_rng(SEME)
    sc, _ = scelte(M, mesi, ix, "V1", rng=rng, R=GIRI)
    r, d = conto.gira(M, sc, R=GIRI)
    tot = np.prod(1 + r, axis=0) - 1
    eq = np.vstack([np.ones(GIRI), np.cumprod(1 + r, axis=0)])
    dd = (eq / np.maximum.accumulate(eq, axis=0) - 1).min(axis=0)
    ok = (tot > composto(spy)) & (dd >= discesa(spy))
    out["caso"] = dict(giri=GIRI, seme=SEME, passano=int(ok.sum()), piu_dello_spy=int((tot > composto(spy)).sum()), discesa_ok=int((dd >= discesa(spy)).sum()),
                       mediano=float(np.median(tot)), q05=float(np.quantile(tot, .05)), q95=float(np.quantile(tot, .95)), battono_V1=int((tot >= out["versioni"]["V1"]["totale"]).sum()), forzate=d["forzate"])
    registra("V1_rimescolata_200", dict(totale=float(np.median(tot))), f"controllo: passano {int(ok.sum())} su {GIRI}")
    try:
        out["fattori_V1"] = fattori(serie["V1"], c)
    except Exception as e:
        out["fattori_V1"] = dict(errore=str(e)[:200])
    (C / "esiti.json").write_text(json.dumps(out, indent=1, default=float))
    s_ = out["spy"]
    print("periodo", out["periodo"], "aste", conta, "| SPY tot", round(s_["totale"], 3), "annuo", round(s_["annuo"], 4), "discesa", round(s_["discesa"], 3), "sharpe", round(s_["sharpe"], 3))
    for v, z in out["versioni"].items():
        q = z["diario"]
        print(f"{v:26s} tot {z['totale']:.3f} annuo {z['annuo']:.4f} dd {z['discesa']:.3f} sh {z['sharpe']:.3f} op {q['operazioni']} spese {q['spese']:.0f} forz {q['forzate']}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        registra("INTERROTTA", {}, "errore " + type(e).__name__ + " " + str(e)[:80].replace(",", " ").replace("\n", " "))
        traceback.print_exc()
        raise
