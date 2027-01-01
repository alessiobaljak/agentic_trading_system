"""Prova 356: le tre versioni, l'esame, le righe di informazione e il segnale rimescolato. Da lanciare solo dopo casi.py e dopo il controllo a mano.
Scrive tutto in dati/p356/esito.json (le righe del registro sono in esito['registro'])."""
import json, sys
import numpy as np, pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca.prova_356 import motore as Mo
from stock.ricerca.prova_356 import scarico as S
from stock.ricerca.prova_356 import settore_universo as U
from stock.ricerca.prova_356.casi import escluso
from stock.ricerca.prova_001 import esame as Es
from stock.ricerca.giudizio import giudizio

P, D = S.P, S.D
VERSIONI = {"A": dict(tenuta=126, peso=0.05), "B": dict(tenuta=63, peso=0.05), "C": dict(tenuta=126, peso=0.025, con_spy=True)}


def semplici(x):
    eq = np.cumprod(1 + x.to_numpy())
    mesi = x.groupby([x.index.year, x.index.month]).agg(["size", lambda s: (1 + s).prod() - 1])
    mesi.columns = ["n", "r"]
    mesi = mesi[mesi.n >= 10]
    return dict(annuo=float(eq[-1] ** (252 / len(x)) - 1), discesa=float((eq / np.maximum.accumulate(np.r_[1.0, eq])[1:] - 1).min()),
                sharpe=Es.sharpe(x), mesi_su_100=round(float(100 * (mesi.r > 0).mean()), 1),
                anni={int(a): float((1 + s).prod() - 1) for a, s in x.groupby(x.index.year)})


def criterio(x, spy):
    a, b = semplici(x), semplici(spy)
    return bool(a["annuo"] > b["annuo"] and a["discesa"] >= b["discesa"])


def esame_intero(x, spy, c, sharpe_v):
    r = Es.esame(x, spy, contanti=c, sharpe_versioni=sharpe_v, n_versioni=3)
    y = x - c
    composto = [int(a) for a, s in x.groupby(x.index.year) if (1 + s).prod() <= (1 + c.reindex(s.index)).prod()]
    iv = r["in_vigore"]
    n = min(iv["giorni_efficaci"], len(y))
    m = r["misure"]
    from stock.ricerca.prova_018 import conto as C18
    dentro = [v for v in sharpe_v if abs(v * np.sqrt(len(y) / 252)) <= 3]
    tetto = dict(giorni=n, t=m["sharpe"] * np.sqrt(n / 252),
                 p_sconto=C18.sharpe_corretto(m["sharpe"], n, m["asimmetria"], m["curtosi"], dentro if len(dentro) >= 2 else sharpe_v, 3),
                 p_spy=Es.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], r["confronto_spy"]["misure"]["sharpe"]))
    return dict(giudizio=giudizio(r), t=iv["t_robusto"], giorni_efficaci=iv["giorni_efficaci"], giorni=len(y), p_sconto=r["esame"]["sconto"]["probabilita"],
                p_spy=r["confronto_spy"]["probabilita_di_battere_lo_spy"], sharpe_oltre=m["sharpe"], sharpe_spy_oltre=r["confronto_spy"]["misure"]["sharpe"],
                per_anno_somma=r["per_anno"], anni_composto_in_perdita=composto, col_tetto=tetto)


def riassunto(o):
    s = semplici(o["x"])
    s.update({k: o[k] for k in ("operazioni", "salti", "spese", "forzate", "lordo_massimo", "venduto_medio", "comprato_medio", "finale")})
    return s


def main():
    casi = pd.read_parquet(P / "casi.parquet")
    u, sett = U.universo(), U.tutti()
    M = Mo.Mercato()
    c = pd.Series(M.contanti, index=M.giorni)
    spy = pd.Series(M.spy[1], index=M.giorni).pct_change().fillna(0.0)
    usi = {k: Mo.conto(M, casi, **v) for k, v in VERSIONI.items()}
    sharpe_v = [Es.sharpe(usi[k]["x"] - c) for k in VERSIONI]
    out = {"casi": len(casi), "per_anno": {int(a): int(n) for a, n in casi.data.dt.year.value_counts().sort_index().items()},
           "spy": semplici(spy), "versioni": {}}
    for k in VERSIONI:
        out["versioni"][k] = dict(riassunto(usi[k]), criterio=criterio(usi[k]["x"], spy), **esame_intero(usi[k]["x"], spy, c, sharpe_v))
        usi[k]["x"].rename("r").to_frame().to_csv(P / f"serie_{k}.csv")
    # righe di informazione
    t = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo")
    facile = casi.simbolo.map(t.facile_prestito).astype(str).str.lower().isin(["true", "1"])
    farmaci = casi.sic.between(2833, 2836) | (casi.sic == 8731)
    info = {}
    for k, v in VERSIONI.items():
        altre = {"prestito zero": Mo.conto(M, casi, prestito=0.0, **v), "prestito x5": Mo.conto(M, casi, prestito=0.15, **v),
                 "senza difficili": Mo.conto(M, casi[facile], **v), "solo farmaci": Mo.conto(M, casi[farmaci], **v),
                 "senza farmaci": Mo.conto(M, casi[~farmaci], **v)}
        if k == "C":
            altre["debito compensato"] = Mo.conto(M, casi, compensa=True, **v)
        for n, o in altre.items():
            info[f"{k} {n}"] = dict(riassunto(o), criterio=criterio(o["x"], spy), **esame_intero(o["x"], spy, c, sharpe_v))
    out["informazione"] = info
    out["facili"] = int(facile.sum())
    # segnale rimescolato (versione A, e le altre per informazione)
    ok = u.cik.map(sett)
    ok = u[ok.notna() & ~ok.between(4900, 4999) & ~ok.between(6000, 6999)]
    per = {d: x for d, x in ok.groupby("data")}
    giorni = np.array(sorted(per))
    scelte = [per[giorni[giorni < np.datetime64(r.data)][-1]] for r in casi.itertuples()]
    gen = np.random.default_rng(356)
    giri = []
    for g in range(100):
        righe = []
        for r, x in zip(casi.itertuples(), scelte):
            while True:
                i = int(gen.integers(len(x)))
                if x.cik.iat[i] != r.cik:
                    break
            righe.append((r.data, x.col.iat[i], x.dv.iat[i]))
        rc = pd.DataFrame(righe, columns=["data", "col", "dv"])
        o = Mo.conto(M, rc, **VERSIONI["A"])
        s = semplici(o["x"])
        giri.append((s["annuo"], s["discesa"], criterio(o["x"], spy)))
    g = np.array(giri, float)
    a = out["versioni"]["A"]
    out["rimescolato"] = dict(giri=100, passano=int(g[:, 2].sum()), annuo_medio=float(g[:, 0].mean()), annuo_95=float(np.quantile(g[:, 0], 0.95)),
                              sopra_la_vera=int((g[:, 0] >= a["annuo"]).sum()), discesa_media=float(g[:, 1].mean()), universo_settore_noto=int(ok.cik.nunique()))
    out["registro"] = [",".join(str(z) for z in (k, v["tenuta"], v["peso"], int(v.get("con_spy", False)), out["versioni"][k]["operazioni"],
                       round(out["versioni"][k]["annuo"], 4), round(out["versioni"][k]["discesa"], 4), round(out["versioni"][k]["sharpe"], 3),
                       '"' + out["versioni"][k]["giudizio"]["scritta"] + '"')) for k, v in VERSIONI.items()]
    (P / "esito.json").write_text(json.dumps(out, indent=1, default=float))
    for k, v in out["versioni"].items():
        print(k, f"annuo {v['annuo']:.4f} discesa {v['discesa']:.4f} mesi {v['mesi_su_100']} crit {v['criterio']} t {v['t']:.2f} p {v['p_sconto']:.2f}/{v['p_spy']:.2f}", v["giudizio"]["scritta"])
    print("SPY", round(out["spy"]["annuo"], 4), round(out["spy"]["discesa"], 4), out["spy"]["mesi_su_100"], "| rimescolato passa", out["rimescolato"]["passano"], "su 100")


if __name__ == "__main__":
    main()
