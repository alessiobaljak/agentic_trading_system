"""Prova 288, il calcolo. Solo dopo i controlli (controlli.py). Niente dopo il 31/12/2024.
Uso: python3 -m stock.ricerca.prova_288.prova"""
import json, math, os, sys, time, datetime as dt
import numpy as np, pandas as pd, requests
from stock.ricerca.serie_complete import barre
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.vault import controlla_serie
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.prova_018 import conto as C18
from stock.ricerca.prova_288 import legami as L
from stock.ricerca.prova_288.conto import gira

QUI, TAB, P, D = L.QUI, L.TAB, L.P, L.QUI.parent / "dati"
FINE = pd.Timestamp("2024-12-31")
N_TITOLI, GIRI, SEME = 50, 500, 288
_ULTIMA = [0.0]


def chiedi(par):
    """Aste di Alpaca, al massimo 14 richieste al minuto."""
    for k in range(40):
        time.sleep(max(0.0, _ULTIMA[0] + 4.3 - time.time())); _ULTIMA[0] = time.time()
        try:
            r = requests.get("https://data.alpaca.markets/v2/stocks/auctions", params=par, timeout=90)
        except requests.RequestException:
            time.sleep(10); continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(5 + k); continue
        raise ValueError(f"{r.status_code} {r.text[:120]}")
    raise RuntimeError("troppi tentativi")


def aste(giorno, simboli):
    """Asta di chiusura grezza di quel giorno, con il simbolo di allora (asof)."""
    R = {}
    for k in range(0, len(simboli), 100):
        gruppo, tok = simboli[k:k + 100], None
        while True:
            par = dict(symbols=",".join(gruppo), start=f"{giorno:%Y-%m-%d}", end=f"{giorno:%Y-%m-%d}T23:59:00Z", limit=10000, feed="sip", asof=f"{giorno:%Y-%m-%d}")
            if tok: par["page_token"] = tok
            try:
                j = chiedi(par)
            except ValueError:
                if len(gruppo) == 1: break
                for s in gruppo: R.update(aste(giorno, [s]))
                break
            for s, x in (j.get("auctions") or {}).items():
                for r in x:
                    if r["d"] == f"{giorno:%Y-%m-%d}":
                        p = scegli(r.get("c"))[0]
                        if p: R[s] = p
            tok = j.get("next_page_token")
            if not tok: break
    return R


def scelte():
    """Per ogni anno della scelta: tabella delle società che spendono, con intensità, e le prime 50."""
    U = pd.read_parquet(P / "universo.parquet")
    t = L.spese(L.lega(L.moduli(), U))
    t = t[t.cik.notna() & (t.spesa > 0)].assign(cik=lambda x: x.cik.astype("int64"), anno=lambda x: x.anno + 1)
    S = U.merge(t[["anno", "cik", "spesa", "proprio", "ha_proprio", "moduli"]], on=["anno", "cik"], how="inner")
    S["intensita"] = S.spesa / S.attivo
    S = S.sort_values(["anno", "intensita", "cik"], ascending=[True, False, True])
    return U, S, S.groupby("anno").head(N_TITOLI)


def prezzi(S):
    spy = pd.read_csv(D / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    spy = spy[(spy.index >= "2015-12-31") & (spy.index <= FINE)]
    K = spy.index
    col = sorted(S.col.unique())
    b = barre()
    b = b[b.col.isin(col) & b.data.isin(K)]
    T = {k: b.pivot(index="data", columns="col", values=k).reindex(index=K, columns=col).astype(float) for k in ("o_a", "c_a", "c_r")}
    nome = b.groupby("col").simbolo.last()
    ril = pd.read_csv(ELENCO, keep_default_na=False)
    mappa = {}
    for s, g in ril[["simbolo", "giorno"]].itertuples(index=False):
        g = pd.Timestamp(g)
        if g in K:
            for c in col:
                if nome.get(c) == s and T["c_a"].at[g, c] > 0:
                    mappa.setdefault(s, c)
    if mappa:
        cc = pd.DataFrame({s: T["c_a"][c] for s, c in mappa.items()}); oo = pd.DataFrame({s: T["o_a"][c] for s, c in mappa.items()})
        cc, oo = correggi(cc, oo)
        for s, c in mappa.items():
            T["c_a"][c] = cc[s]; T["o_a"][c] = oo[s]
    controlla_serie(T["c_a"])
    Pm = T["c_a"].ffill().to_numpy(); RAW = T["c_r"].ffill().to_numpy()
    fatt = spy["Adj Close"] / spy["Close"]
    M = dict(K=K, P=Pm, RAW=RAW, spy=spy["Adj Close"].to_numpy(float), spy_raw=spy["Close"].to_numpy(float), col=col, entrate={})
    giorni = {}
    f = P / "aste.json"
    note = json.loads(f.read_text()) if f.exists() else {}
    conta = dict(asta=0, barra=0, senza=0)
    for anno in range(2016, 2025):
        g = K[(K >= pd.Timestamp(anno, 4, 1))][0]; i = K.get_loc(g); giorni[anno] = i
        x = S[S.anno == anno]
        chiavi = [c for c in x.col if f"{anno}|{c}" not in note]
        if chiavi:
            sim = {c: nome.get(c, c.split("~")[0]) for c in chiavi}
            a = aste(g, sorted(set(sim.values())))
            for c in chiavi:
                note[f"{anno}|{c}"] = a.get(sim[c])
            f.write_text(json.dumps(note))
        ap, ag = np.full(len(col), np.nan), np.full(len(col), np.nan)
        for j, c in enumerate(col):
            ca, cr = T["c_a"].at[g, c], T["c_r"].at[g, c]
            if not (ca > 0 and cr > 0):
                conta["senza"] += c in set(x.col); continue
            p = note.get(f"{anno}|{c}")
            if p and abs(p / cr - 1) <= 0.10:
                ap[j], ag[j] = ca * p / cr, p; conta["asta"] += c in set(x.col)
            else:
                ap[j], ag[j] = ca, cr; conta["barra"] += c in set(x.col)
        M["entrate"][i] = (ap, ag)
    print("acquisti con asta, con la barra, senza prezzo:", conta)
    return M, giorni, nome, conta


def pesi_di(M, giorni, sel, anni_insieme=1):
    """sel: {anno: R x n indici di colonna}. Rende {i: R x N} con la media dei pesi uguali delle ultime `anni_insieme` scelte."""
    N = len(M["col"]); W, storia = {}, []
    for anno in sorted(sel):
        idx = sel[anno]; R = idx.shape[0]
        w = np.zeros((R, N)); w[np.arange(R)[:, None], idx] = 1.0 / idx.shape[1]
        storia.append(w); W[giorni[anno]] = sum(storia[-anni_insieme:]) / len(storia[-anni_insieme:])
    return W


def disc(x):
    eq = np.cumprod(1 + np.asarray(x, float)); eq = np.concatenate([[1.0], eq])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def annuo(x):
    return float(np.prod(1 + np.asarray(x, float)) ** (252 / len(x)) - 1)


def valuta(x, spy, cont, sh, shd):
    """L'esame di una versione più i numeri prudenti (giorni efficaci mai sopra i giorni veri)."""
    r = E.esame(x, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3)
    g = giudizio(r)
    d = E.esame(x - spy, sharpe_versioni=shd, n_versioni=3)
    iv = r["in_vigore"]; m = r["misure"]; n = min(iv["giorni_efficaci"], len(x))
    mc = r["confronto_spy"]["misure"]
    tp = m["sharpe"] * math.sqrt(n / 252)
    pp = E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], soglia_annua=mc["sharpe"])
    dentro = [v for v in sh if abs(v * math.sqrt(len(x) / 252)) <= 3]
    lungo = C18.sharpe_corretto(m["sharpe"], n, m["asimmetria"], m["curtosi"], dentro if len(dentro) >= 2 else sh, 3)
    ex = x - cont
    comp = {int(a): float((1 + x[x.index.year == a]).prod() - (1 + cont[x.index.year == a]).prod()) for a in sorted(set(x.index.year))}
    return dict(scritta=g["scritta"], passa=g["passa"], anni_in_perdita=g["anni_in_perdita"], per_anno_oltre_contanti=r["per_anno"], per_anno_composto_oltre_contanti=comp,
                t=iv["t_robusto"], t_prudente=tp, giorni_efficaci=iv["giorni_efficaci"], giorni=len(x), prob_sconto=r["esame"]["sconto"]["probabilita"], prob_sconto_prudente=lungo,
                prob_sharpe_sopra_spy=r["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_sharpe_sopra_spy_prudente=pp,
                prob_differenza=d["esame"]["sconto"]["probabilita"], sharpe_oltre_contanti=m["sharpe"], sharpe_spy_oltre_contanti=mc["sharpe"], sharpe_252=E.sharpe(x))


def main():
    U, S, V = scelte()
    V.to_csv(TAB / "scelte.csv", index=False)
    M, giorni, nome, conta = prezzi(S)
    K = M["K"]; giorno = K[1:]
    pos = {c: j for j, c in enumerate(M["col"])}
    sel = {a: np.array([[pos[c] for c in V[V.anno == a].col]]) for a in range(2016, 2025)}
    zero = {0: 1.0, giorni[2016]: 0.0}
    corto = {giorni[a]: -1.0 for a in range(2016, 2025)}
    spy = pd.Series(M["spy"][1:] / M["spy"][:-1] - 1, index=giorno)
    cont = contanti_giornalieri(giorno)
    X, DD = {}, {}
    for nomev, w, ws in (("V1", pesi_di(M, giorni, sel), zero), ("V2", pesi_di(M, giorni, sel), corto), ("V3", pesi_di(M, giorni, sel, 3), zero)):
        out, diar = gira(M, w, ws)
        X[nomev] = pd.Series(out[:, 0], index=giorno); DD[nomev] = diar
    pd.DataFrame(X).assign(SPY=spy, contanti=cont).to_csv(QUI / "serie.csv")
    sh = [E.sharpe(x - cont) for x in X.values()]; shd = [E.sharpe(x - spy) for x in X.values()]
    ris = {"spy": dict(annuo=annuo(spy), discesa=disc(spy), sharpe=E.sharpe(spy), per_anno={int(a): float((1 + s).prod() - 1) for a, s in spy.groupby(spy.index.year)}),
           "aste": {k: int(v) for k, v in conta.items()}}
    for n, x in X.items():
        ris[n] = dict(annuo=annuo(x), discesa=disc(x), per_anno={int(a): float((1 + s).prod() - 1) for a, s in x.groupby(x.index.year)},
                      **{k: float(v) if isinstance(v, (float, np.floating)) else v for k, v in DD[n].items()}, **valuta(x, spy, cont, sh, shd))
    # segnale rimescolato: l'intensità passa a caso fra le società che spendono nello stesso anno, cioè 50 a caso fra loro
    rng = np.random.default_rng(SEME)
    caso = {a: np.array([rng.choice([pos[c] for c in S[S.anno == a].col], N_TITOLI, replace=False) for _ in range(GIRI)]) for a in range(2016, 2025)}
    out, _ = gira(M, pesi_di(M, giorni, caso), zero, R=GIRI)
    a_caso = np.array([annuo(out[:, r]) for r in range(GIRI)]); d_caso = np.array([disc(out[:, r]) for r in range(GIRI)])
    passano = int(((a_caso > ris["spy"]["annuo"]) & (d_caso >= ris["spy"]["discesa"])).sum())
    ris["rimescolato"] = dict(giri=GIRI, passano=passano, annuo_mediano=float(np.median(a_caso)), quota_sotto_V1=float((a_caso < ris["V1"]["annuo"]).mean()), discesa_mediana=float(np.median(d_caso)))
    ris["criteri"] = {"1_piu_dello_spy_con_discesa_non_peggiore": bool(ris["V1"]["annuo"] > ris["spy"]["annuo"] and ris["V1"]["discesa"] >= ris["spy"]["discesa"]),
                      "2_due_probabilita": [ris["V1"]["prob_sharpe_sopra_spy"], ris["V1"]["prob_differenza"]], "3_rimescolato_passano": passano, "4_esame": ris["V1"]["scritta"]}
    (QUI / "risultati.json").write_text(json.dumps(ris, indent=1, default=str))
    nuovo = not (QUI / "varianti.csv").exists()
    with open(QUI / "varianti.csv", "a") as f:
        if nuovo: f.write("ora_utc,versione,operazioni,annuo,discesa,sharpe_252,spese_dollari,annuo_spy,discesa_spy,esame\n")
        for n in X:
            r = ris[n]
            f.write(f"{dt.datetime.utcnow():%Y-%m-%d %H:%M},{n},{r['acquisti'] + r['vendite']},{r['annuo']:.5f},{r['discesa']:.5f},{r['sharpe_252']:.3f},{r['spese']:.1f},{ris['spy']['annuo']:.5f},{ris['spy']['discesa']:.5f},\"{r['scritta']}\"\n")
    for n in X:
        r = ris[n]
        print(n, f"annuo {r['annuo']:.3f} disc {r['discesa']:.3f} sh {r['sharpe_252']:.2f} spese {r['spese']:.0f} op {r['acquisti'] + r['vendite']} | {r['scritta']}")
    print("SPY", round(ris["spy"]["annuo"], 3), round(ris["spy"]["discesa"], 3), "| criteri", ris["criteri"])


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
