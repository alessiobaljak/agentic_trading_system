"""Prova 316, il calcolo. Solo dopo il segnale e AMBIGUITA.md. Niente dopo il 31/12/2024.
Uso: python3 -m stock.ricerca.prova_316.prova aste | conto"""
import json, sys, datetime as dt
import numpy as np, pandas as pd
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.vault import controlla_serie
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_288.prova import chiedi, valuta, disc, annuo
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.prova_316 import dati as D
from stock.ricerca.prova_316.conto import gira

QUI, P = D.QUI, D.P
FINE = pd.Timestamp("2024-12-31")
GIRI, SEME = 1000, 316


def calendario():
    spy = pd.read_csv(D.D / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    spy = spy[(spy.index >= "2016-01-01") & (spy.index <= FINE)]
    S = pd.read_parquet(P / "segnale.parquet")
    entrate = {a: spy.index[spy.index > g][0] for a, g in S[["anno", "giorno"]].drop_duplicates().itertuples(index=False)}
    return spy[spy.index >= entrate[2016]], spy, S, entrate


def aste():
    """Aste di chiusura di ogni giorno d'entrata, per tutto l'universo di quell'anno e di quello prima (senza asof, controllate con la barra)."""
    _, _, S, entrate = calendario()
    sim = D.barre_tutte().groupby("col").simbolo.last()
    f = P / "aste.json"; note = json.loads(f.read_text()) if f.exists() else {}
    for anno, g in entrate.items():
        serve = sorted({sim[c] for c in S[S.anno.isin([anno, anno - 1])].col} - {k.split("|")[1] for k in note if k.startswith(f"{anno}|")})
        for k in range(0, len(serve), 100):
            gruppo, tok, R = serve[k:k + 100], None, {}
            while True:
                par = dict(symbols=",".join(gruppo), start=f"{g:%Y-%m-%d}", end=f"{g:%Y-%m-%d}T23:59:00Z", limit=10000, feed="sip")
                if tok: par["page_token"] = tok
                j = chiedi(par)
                for s, x in (j.get("auctions") or {}).items():
                    for r in x:
                        if r["d"] == f"{g:%Y-%m-%d}":
                            p = scegli(r.get("c"))[0]
                            if p: R[s] = p
                tok = j.get("next_page_token")
                if not tok: break
            note.update({f"{anno}|{s}": R.get(s) for s in gruppo})
            f.write_text(json.dumps(note))
        print(anno, g.date(), "con asta", sum(v is not None for k, v in note.items() if k.startswith(f"{anno}|")), flush=True)


def prezzi():
    spy, tutto, S, entrate = calendario()
    K = tutto.index
    col = sorted(S.col.unique())
    b = D.barre_tutte(); b = b[b.col.isin(col) & b.data.isin(K)]
    T = {k: b.pivot(index="data", columns="col", values=k).reindex(index=K, columns=col).astype(float) for k in ("o_a", "c_a", "c_r")}
    nome = b.groupby("col").simbolo.last()
    ril = pd.read_csv(ELENCO, keep_default_na=False); mappa = {}
    for s, g in ril[["simbolo", "giorno"]].itertuples(index=False):
        g = pd.Timestamp(g)
        if g in K:
            for c in col:
                if nome.get(c) == s and T["c_a"].at[g, c] > 0: mappa.setdefault(s, c)
    if mappa:
        cc, oo = correggi(pd.DataFrame({s: T["c_a"][c] for s, c in mappa.items()}), pd.DataFrame({s: T["o_a"][c] for s, c in mappa.items()}))
        for s, c in mappa.items(): T["c_a"][c] = cc[s]; T["o_a"][c] = oo[s]
    controlla_serie(T["c_a"])
    ca = T["c_a"].loc[spy.index]; cr = T["c_r"].loc[spy.index]
    K = spy.index
    ultimo = b.groupby("col").data.max().reindex(col)
    M = dict(K=K, P=T["c_a"].ffill().loc[K].to_numpy(), RAW=T["c_r"].ffill().loc[K].to_numpy(), col=col, entrate={},
             spy=spy["Adj Close"].to_numpy(float), spy_raw=spy["Close"].to_numpy(float),
             ultimo=np.where(ultimo >= K[-1], len(K), K.searchsorted(ultimo.to_numpy(), side="right") - 1))
    M["mese"] = np.r_[K.month[1:] != K.month[:-1], False]
    note = json.loads((P / "aste.json").read_text())
    giorni, conta = {}, dict(asta=0, barra=0, senza=0)
    for anno, g in entrate.items():
        i = K.get_loc(g); giorni[anno] = i
        usati = set(S[S.anno.isin([anno, anno - 1])].col)
        ap, ag = np.full(len(col), np.nan), np.full(len(col), np.nan)
        for j, c in enumerate(col):
            a, r = ca.at[g, c], cr.at[g, c]
            if not (a > 0 and r > 0):
                conta["senza"] += c in usati; continue
            p = note.get(f"{anno}|{nome[c]}")
            if p and abs(p / r - 1) <= 0.10:
                ap[j], ag[j] = a * p / r, p; conta["asta"] += c in usati
            else:
                ap[j], ag[j] = a, r; conta["barra"] += c in usati
        M["entrate"][i] = (ap, ag)
    return M, giorni, spy, tutto, S, conta


def prime10(S, valori):
    """Indici (righe di S) delle 10 con più candidati in ogni fascia; a parità la più scambiata (S è ordinata per scambi)."""
    return np.concatenate([g[np.argsort(-valori[g], kind="stable")[:10]] for g in GRUPPI(S)])


def GRUPPI(S):
    return [x.index.to_numpy() for _, x in S.groupby("fascia")]


def vendute(S, facile=None):
    """Le 20 senza comitato: 4 per fascia, le più scambiate con prezzo fino a 500 $."""
    x = S[~S.ha_comitato & (S.c_r <= 500)]
    if facile is not None: x = x[x.simbolo.isin(facile)]
    return x.sort_values(["dollari", "col"], ascending=[False, True]).groupby("fascia").head(4)


def pesi(M, giorni, comprate, corte=None):
    N = len(M["col"]); pos = {c: j for j, c in enumerate(M["col"])}; W = {}
    for anno, idx in comprate.items():
        w = np.zeros((idx.shape[0], N)); j = np.vectorize(pos.get)(idx)
        w[np.arange(idx.shape[0])[:, None], j] = 1.0 / 50
        if corte is not None:
            w[:, [pos[c] for c in corte[anno]]] = -1.0 / 20
        W[giorni[anno]] = w
    return W


def conto():
    M, giorni, spy, tutto, S, conta = prezzi()
    print("aste:", conta)
    anni = range(2016, 2025)
    T = {a: S[S.anno == a].sort_values(["dollari", "col"], ascending=[False, True]).reset_index(drop=True) for a in anni}
    scelte = {a: T[a].col.to_numpy()[prime10(T[a], T[a].candidati.to_numpy())] for a in anni}
    comprate = {a: scelte[a][None, :] for a in anni}
    corte = {a: vendute(T[a]).col.tolist() for a in anni}
    tit = pd.read_csv(D.D / "titoli_alpaca.csv", keep_default_na=False)
    facile = set(tit.simbolo[tit.facile_prestito.astype(str).str.lower().isin(["true", "1"])])
    corte_f = {a: vendute(T[a], facile).col.tolist() for a in anni}
    K = M["K"]
    spy_r = pd.Series(np.r_[0.0, M["spy"][1:] / M["spy"][:-1] - 1], index=K)
    cont = contanti_giornalieri(K); cont.iloc[0] = 0.0
    vers = {"A": (pesi(M, giorni, comprate), True), "B": (pesi(M, giorni, comprate), False), "C": (pesi(M, giorni, comprate, corte), False)}
    X, DD = {}, {}
    for n, (w, cop) in vers.items():
        out, d = gira(M, w, cop)
        X[n] = pd.Series(out[:, 0], index=K); DD[n] = d
    pd.DataFrame(X).assign(SPY=spy_r, contanti=cont).to_csv(QUI / "serie.csv")
    sh = [E.sharpe(x - cont) for x in X.values()]; shd = [E.sharpe(x - spy_r) for x in X.values()]
    comp = lambda s: {int(a): float((1 + v).prod() - 1) for a, v in s.groupby(s.index.year)}
    ris = {"periodo": [str(K[0].date()), str(K[-1].date())], "aste": {k: int(v) for k, v in conta.items()},
           "spy": dict(annuo=annuo(spy_r), discesa=disc(spy_r), sharpe=E.sharpe(spy_r), per_anno=comp(spy_r))}
    for n, x in X.items():
        d = DD[n]; d["gamba_venduta"] = float(np.mean(d["gamba_venduta"])) if d["gamba_venduta"] else None
        ris[n] = dict(annuo=annuo(x), discesa=disc(x), per_anno=comp(x), **d, **valuta(x, spy_r, cont, sh, shd))
        ris[n]["criterio"] = bool(ris[n]["annuo"] > ris["spy"]["annuo"] and ris[n]["discesa"] >= ris["spy"]["discesa"])
    # informazioni accanto: non decidono
    info = {}

    def accanto(nome, w, cop, **k):
        x = pd.Series(gira(M, w, cop, **k)[0][:, 0], index=K)
        v = valuta(x, spy_r, cont, sh, shd)
        info[nome] = dict(annuo=annuo(x), discesa=disc(x), criterio=bool(annuo(x) > ris["spy"]["annuo"] and disc(x) >= ris["spy"]["discesa"]),
                          esame=v["scritta"], anni=v["anni_in_perdita"])
    for n in ("A", "C"):
        accanto(f"{n} prestito zero", *vers[n], prestito=0.0)
        accanto(f"{n} prestito 15%", *vers[n], prestito=0.15)
        accanto(f"{n} debito compensato", *vers[n], compensa=True)
    accanto("C senza difficili", pesi(M, giorni, comprate, corte_f), False)
    prima = tutto.index[tutto.index < K[0]]
    lungo = pd.concat([pd.Series(0.0, index=prima), X["A"]]); s2 = tutto["Adj Close"].pct_change().fillna(0.0)
    v = valuta(lungo, s2, contanti_giornalieri(lungo.index), sh, shd)
    info["A dal gennaio 2016 in contanti fino ad aprile"] = dict(annuo=annuo(lungo), discesa=disc(lungo), criterio=bool(annuo(lungo) > annuo(s2) and disc(lungo) >= disc(s2)),
                                                                 spy_annuo=annuo(s2), spy_discesa=disc(s2), esame=v["scritta"])
    ris["accanto"] = info
    # segnale rimescolato
    rng = np.random.default_rng(SEME); caso = {}
    for a in anni:
        x = T[a]; G = GRUPPI(x); val = x.candidati.to_numpy(); col = x.col.to_numpy(); R = []
        for _ in range(GIRI):
            y = val.copy()
            for g in G: y[g] = rng.permutation(val[g])
            R.append(col[np.concatenate([g[np.argsort(-y[g], kind="stable")[:10]] for g in G])])
        caso[a] = np.array(R)
    A_, Dis = [], []
    for k in range(0, GIRI, 250):
        W = pesi(M, giorni, {a: caso[a][k:k + 250] for a in anni})
        out, _ = gira(M, W, True, R=250)
        A_ += [annuo(out[:, r]) for r in range(250)]; Dis += [disc(out[:, r]) for r in range(250)]
    A_, Dis = np.array(A_), np.array(Dis)
    passano = int(((A_ > ris["spy"]["annuo"]) & (Dis >= ris["spy"]["discesa"])).sum())
    ris["rimescolato"] = dict(giri=GIRI, passano=passano, annuo_mediano=float(np.median(A_)), discesa_mediana=float(np.median(Dis)), quota_sotto_A=float((A_ < ris["A"]["annuo"]).mean()))
    pd.DataFrame(dict(annuo=A_, discesa=Dis)).to_csv(QUI / "rimescolato.csv", index=False)
    (QUI / "risultati.json").write_text(json.dumps(ris, indent=1, default=str))
    pd.concat([T[a].iloc[prime10(T[a], T[a].candidati.to_numpy())].assign(gamba="comprata") for a in anni]
              + [T[a][T[a].col.isin(corte[a])].assign(gamba="venduta (C)") for a in anni])[["anno", "gamba", "fascia", "simbolo", "nome", "candidati", "attivo"]].to_csv(QUI / "posizioni.csv", index=False)
    nuovo = not (QUI / "varianti.csv").exists()
    with open(QUI / "varianti.csv", "a") as f:
        if nuovo: f.write("ora_utc,versione,operazioni,annuo,discesa,sharpe_252,spese_dollari,annuo_spy,discesa_spy,esame\n")
        for n in X:
            r = ris[n]
            f.write(f"{dt.datetime.now(dt.UTC):%Y-%m-%d %H:%M},{n},{r['acquisti'] + r['vendite']},{r['annuo']:.5f},{r['discesa']:.5f},{r['sharpe_252']:.3f},{r['spese']:.1f},{ris['spy']['annuo']:.5f},{ris['spy']['discesa']:.5f},\"{r['scritta']}\"\n")
    print("SPY", round(ris["spy"]["annuo"], 4), round(ris["spy"]["discesa"], 4), round(ris["spy"]["sharpe"], 2))
    for n in X:
        r = ris[n]
        print(n, f"annuo {r['annuo']:.4f} disc {r['discesa']:.4f} sh {r['sharpe_252']:.2f} spese {r['spese']:.0f} prestito {r['prestito']:.0f} int {r['interessi']:.0f} op {r['acquisti'] + r['vendite']} sparite {r['sparite']} forzate {r['forzate']} margine {r['margine_minimo']:.2f} gamba {r['gamba_venduta']} saltate {r['senza_quota']}/{r['voluti_corti']}")
        print("  ", r["scritta"], f"| t {r['t']:.2f}/{r['t_prudente']:.2f} p_sopra {r['prob_sharpe_sopra_spy']:.2f}/{r['prob_sharpe_sopra_spy_prudente']:.2f} p_diff {r['prob_differenza']:.2f} p_sconto {r['prob_sconto']:.2f}/{r['prob_sconto_prudente']:.2f}")
        print("   anni", {a: round(v, 3) for a, v in r["per_anno"].items()}, "composti oltre contanti in perdita", [a for a, v in r["per_anno_composto_oltre_contanti"].items() if v <= 0])
    print("SPY anni", {a: round(v, 3) for a, v in ris["spy"]["per_anno"].items()})
    print("rimescolato", ris["rimescolato"])
    for n, v in info.items(): print(" ", n, f"{v['annuo']:.4f} {v['discesa']:.4f} crit {v['criterio']}", v["esame"][:60])


if __name__ == "__main__":
    {"aste": aste, "conto": conto}[sys.argv[1]]()
