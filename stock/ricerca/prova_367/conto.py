"""Prova 367: il conto (versioni A e B, segnale rimescolato, esame). Si lancia dopo `scarica.py tutto`. Scritto il 2 gennaio 2027, MAI ESEGUITO.
Costi e scelte: AMBIGUITA.md. Scrive varianti.csv (in coda), esito.json, serie.csv e operazioni.parquet."""
import csv, json, math, os, sys, time
os.environ["OMP_NUM_THREADS"] = os.environ["OPENBLAS_NUM_THREADS"] = "1"
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system")
sys.path.insert(0, str(Path(__file__).parent))
from scarica import entrata, D, P                                   # noqa: E402
from stock.ricerca.contanti import contanti_giornalieri             # noqa: E402
from stock.ricerca.giudizio import giudizio                         # noqa: E402
from stock.ricerca.prova_001 import esame as E                      # noqa: E402

QUI = Path(__file__).parent


def mese(c, m):
    return pd.read_parquet(P / c / f"{m}.parquet")


def prepara():
    """Una riga per acquisto (A), con il prezzo d'uscita di A e di B; e per ogni giorno i prezzi del gruppo a caso ai minuti degli acquisti veri."""
    S = pd.read_parquet(P / "scelti.parquet"); G = pd.read_parquet(P / "gruppo.parquet"); op, caso, conta = [], {}, {}
    for per, sm in S.groupby(S["T"].dt.to_period("M")):
        M, Q, A = mese("minuti", per), mese("gruppo", per), mese("aste", per).drop_duplicates(["sim", "T"])
        ch = {(r.sim, r.T): r.ch for r in A.itertuples()}
        M = dict(tuple(M.sort_values("m").groupby(["T", "sim"]))); Q = dict(tuple(Q.sort_values("m").groupby(["T", "sim"])))
        for t, x in sm.groupby("T"):
            oggi = []
            for r in x.itertuples():
                b = M.get((t, r.sim))
                if b is None:
                    conta["senza barre al minuto"] = conta.get("senza barre al minuto", 0) + 1; continue
                esito, i = entrata(b, r.lp)
                conta[esito] = conta.get(esito, 0) + 1
                if esito != "comprato":
                    continue
                o, l, c, m = (b[k].to_numpy(float) for k in ("o", "l", "c", "m"))
                f = r.c_r / r.cp; px = max(r.lp, o[i]); a = ch.get((r.sim, t), np.nan); asta = bool(a > 0)
                esce = a / f if asta else c[-1]
                stop = min(l[:i].min() if i else np.inf, o[i]); giu = np.flatnonzero(l[i + 1:] <= stop * (1 + 1e-9))
                if len(giu):
                    j = i + 1 + int(giu[0]); eb, stoppato = min(stop, o[j]), True
                else:
                    eb, stoppato = esce, False
                op.append((t, r.sim, r.posto, f, r.lp, px, esce, asta, eb, stoppato, int(m[i]), bool(l[i] < stop)))
                oggi.append(int(m[i]))
            if not oggi:
                continue
            g = G[G["T"] == t]; righe = []
            for r in g.itertuples():
                b = Q.get((t, r.sim)); a = ch.get((r.sim, t), np.nan)
                if b is None or not a > 0:
                    continue
                f = r.c_r / r.cp; m = b.m.to_numpy(); o = b.o.to_numpy(float)
                idx = np.searchsorted(m, oggi)
                prezzi = [o[k] * f if k < len(m) else np.nan for k in idx]
                if np.isfinite(prezzi).all():
                    righe.append((prezzi, a, r.posto))
            caso[t] = righe
    col = ["T", "sim", "posto", "f", "livello", "px", "esce", "asta", "esce_b", "stoppato", "minuto", "minimo_barra_sotto"]
    return pd.DataFrame(op, columns=col), caso, conta, pd.DatetimeIndex(sorted(G["T"].unique()))


def spese(q, compra, vende, scarto, in_asta):
    """Prezzi grezzi. Rende il guadagno netto in dollari (vettori)."""
    cst = compra * (1 + scarto); vnd = vende * np.where(in_asta, 1.0, 1 - scarto)
    tasse = q * vnd * 20.60e-6 + np.minimum(q * 0.000166, 8.30) + q * 0.000003 * 2 + np.where(in_asta, q * 0.0043, 0.0)
    return np.where(q > 0, q * (vnd - cst) - tasse, 0.0), np.where(q > 0, q * (vnd - cst) - tasse - q * (vende - compra), 0.0)


def conto(op, giorni, versione, doppio=1, interessi=False):
    tasso = contanti_giornalieri(giorni); per = dict(tuple(op.groupby("T"))); eq = 10000.0; serie, fatte = [], []; speso = 0.0; nq = 0; max_inv = 0.0
    for t in giorni:
        x = per.get(t); pnl = 0.0
        if x is not None:
            f = x.f.to_numpy(float); q = np.floor(0.10 * eq / (x.livello.to_numpy(float) * f))
            uscita = x.esce.to_numpy(float) if versione == "A" else x.esce_b.to_numpy(float)
            inasta = x.asta.to_numpy(bool) & (True if versione == "A" else ~x.stoppato.to_numpy(bool))
            scarto = np.where(x.posto.to_numpy(float) <= 100, 0.0002, 0.0005) * doppio
            g, s = spese(q, x.px.to_numpy(float) * f, uscita * f, scarto, inasta)
            pnl = g.sum(); speso += -s.sum(); nq += int((q == 0).sum()); max_inv = max(max_inv, float((q * x.px * f).sum() / eq))
            y = x.assign(q=q, guadagno=g, spese=-s, uscita=uscita, peso=q * x.px.to_numpy(float) * f / eq); fatte.append(y[y.q > 0])
        r = pnl / eq + (float(tasso.loc[t]) if interessi else 0.0)
        serie.append(r); eq *= 1 + r
        if eq <= 0:
            raise SystemExit("conto sotto zero")
    return pd.Series(serie, index=giorni), pd.concat(fatte), {"spese_dollari": round(speso), "conto_finale": round(eq), "titoli_oltre_la_quota": nq, "massimo_investito": round(max_inv, 2)}


def spy(giorni):
    d = pd.read_csv(D / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    return d.pct_change().reindex(giorni).fillna(0.0)


def cagr_discesa(x):
    v = np.asarray(x, float); q = np.concatenate([[1.0], np.cumprod(1 + v)])
    return float(q[-1] ** (252 / len(v)) - 1), float((q / np.maximum.accumulate(q) - 1).min())


def mesi(x):
    g = x.groupby(x.index.to_period("M")); v = g.apply(lambda s: (1 + s).prod() - 1)[g.size() >= 10]
    return round(float(100 * (v > 0).mean()), 1)


def rimescolato(op, caso, giorni, giri=200):
    rng = np.random.default_rng(367); eq = np.full(giri, 10000.0); R = np.zeros((len(giorni), giri)); quanti = op.groupby("T").size(); corti = 0
    for n, t in enumerate(giorni):
        righe = caso.get(t); k = int(quanti.get(t, 0))
        if not k or not righe:
            corti += k; continue
        M = np.array([r[0] for r in righe], float); ch = np.array([r[1] for r in righe], float); posto = np.array([r[2] for r in righe], float)
        u = min(k, len(righe)); corti += k - u
        idx = rng.random((giri, len(righe))).argsort(axis=1)[:, :u]
        colonna = np.stack([rng.permutation(k)[:u] for _ in range(giri)])
        compra = M[idx, colonna]; q = np.floor(0.10 * eq[:, None] / compra)
        g, _ = spese(q, compra, ch[idx], np.where(posto[idx] <= 100, 0.0002, 0.0005), np.ones_like(compra, bool))
        R[n] = g.sum(axis=1) / eq; eq *= 1 + R[n]
    return R, corti


def main():
    op, caso, conta, giorni = prepara()
    sp = spy(giorni); c = contanti_giornalieri(giorni)
    a19 = int((op["T"].dt.year == 2019).sum()); asta = float(op.asta.mean())
    print("acquisti", len(op), "| 2019", a19, "| con asta di chiusura", round(asta, 4), "|", conta)
    if asta < 0.97 or not 1163 <= a19 <= 2326:
        raise SystemExit("CONTROLLO DEI DATI FALLITO: non si calcolano rendimenti")
    serie, det, info = {}, {}, {}
    for v in ("A", "B"):
        serie[v], det[v], info[v] = conto(op, giorni, v)
    ex = [E.sharpe(serie[v] - c) for v in ("A", "B")]; diff = [E.sharpe(serie[v] - sp) for v in ("A", "B")]
    out = {"controlli": {"acquisti": len(op), "acquisti_2019": a19, "quota_con_asta": asta, **conta, "dopo_le_15_50": int((op.minuto >= 380).sum()),
                         "barra_acquisto_con_minimo_sotto_lo_stop": int(op.minimo_barra_sotto.sum())}}
    cs, ds = cagr_discesa(sp)
    out["spy"] = {"annuo": cs, "discesa": ds, "sharpe": E.sharpe(sp), "mesi_in_guadagno": mesi(sp), "per_anno": {int(a): float((1 + s).prod() - 1) for a, s in sp.groupby(sp.index.year)}}
    for v in ("A", "B"):
        x = serie[v]; r = E.esame(x, confronto=sp, contanti=c, sharpe_versioni=ex, n_versioni=2); g = giudizio(r)
        d = E.esame(x - sp, sharpe_versioni=diff, n_versioni=2)
        iv, n = r["in_vigore"], len(x); ne = min(iv["giorni_efficaci"], n); m = r["misure"]
        ca, dd = cagr_discesa(x)
        doppio = conto(op, giorni, v, doppio=2)[0]; con_int = conto(op, giorni, v, interessi=True)[0]
        o = det[v]
        lordo = float((o.uscita / o.px - 1).mean()); netto = float((o.guadagno / (o.q * o.px * o.f)).mean())
        out[v] = {"operazioni": len(o), "annuo": ca, "discesa": dd, "sharpe": E.sharpe(x), "sharpe_oltre_contanti": E.sharpe(x - c), **info[v], "mesi_in_guadagno": mesi(x),
                  "lordo_medio": lordo, "netto_medio": netto,
                  "criterio": bool((1 + x).prod() > (1 + sp).prod() and dd >= ds),
                  "p_sharpe_sopra_spy": r["confronto_spy"]["probabilita_di_battere_lo_spy"], "p_differenza_con_sconto": d["esame"]["sconto"]["probabilita"],
                  "p_esame_con_sconto": r["esame"]["sconto"]["probabilita"], "t_robusto": iv["t_robusto"], "giorni_efficaci": iv["giorni_efficaci"], "giorni": n,
                  "t_con_tetto": m["sharpe"] * math.sqrt(ne / 252), "p_con_tetto": E.prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"]),
                  "anni_in_perdita": g["anni_in_perdita"], "anni_in_perdita_composto": [a for a, val in r["per_anno_composto"].items() if not val > 0], "scritta": g["scritta"],
                  "per_anno": {int(a): float((1 + s).prod() - 1) for a, s in x.groupby(x.index.year)}, "per_anno_oltre_contanti": r["per_anno"],
                  "operazioni_per_anno": {int(a): int(s) for a, s in o.groupby(o["T"].dt.year).size().items()},
                  "scarto_doppio": dict(zip(("annuo", "discesa"), cagr_discesa(doppio))), "con_interessi_sui_contanti": dict(zip(("annuo", "discesa"), cagr_discesa(con_int)))}
    R, corti = rimescolato(det["A"], caso, giorni); tot_spy = float((1 + sp).prod()); passa = 0; annui = []
    for j in range(R.shape[1]):
        ca, dd = cagr_discesa(R[:, j]); annui.append(ca); passa += bool(np.prod(1 + R[:, j]) > tot_spy and dd >= ds)
    out["rimescolato"] = {"giri": int(R.shape[1]), "passa_il_criterio": int(passa), "annuo_mediano": float(np.median(annui)), "annuo_massimo": float(max(annui)), "acquisti_senza_titolo_a_caso": int(corti)}
    (QUI / "esito.json").write_text(json.dumps(out, indent=1, default=float))
    pd.DataFrame({"A": serie["A"], "B": serie["B"], "SPY": sp, "contanti": c}).to_csv(QUI / "serie.csv")
    pd.concat([det[v].assign(versione=v) for v in ("A", "B")]).to_parquet(QUI / "operazioni.parquet", index=False)
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    with f.open("a", newline="") as h:
        w = csv.writer(h)
        if nuovo:
            w.writerow(["ora", "versione", "stato", "operazioni", "annuo", "discesa", "sharpe", "esito"])
        for v in ("A", "B"):
            w.writerow([time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), v, "eseguita", out[v]["operazioni"], round(out[v]["annuo"], 4), round(out[v]["discesa"], 4), round(out[v]["sharpe"], 2), out[v]["scritta"]])
    for v in ("A", "B"):
        print(v, {k: out[v][k] for k in ("operazioni", "annuo", "discesa", "sharpe", "mesi_in_guadagno", "scritta")})
    print("SPY", out["spy"]["annuo"], out["spy"]["discesa"], "| rimescolato", out["rimescolato"])


if __name__ == "__main__":
    main()
