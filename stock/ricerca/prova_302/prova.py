"""Prova 302: tre versioni, controllo a finestra chiusa, segnale rimescolato, esame intero. Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_302.prova      (registro in varianti.csv, numeri in dati/p302/esiti.json, serie in serie.csv)"""
import contextlib, csv, glob, hashlib, io, json, math, sys, traceback, warnings
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_302.prepara import tavole, sedute, comunicati
from stock.ricerca.prova_302.conto import gira
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.giudizio import giudizio
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.vault import controlla_serie

warnings.filterwarnings("ignore", category=DeprecationWarning)
QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_302")
D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
C = D / "p302"
VERSIONI = {"V1": dict(peso=0.025, modo="iwm"), "V2": dict(peso=0.05, modo="iwm"), "V3": dict(peso=0.025, modo="zero")}
ACCANTO = {"_prestito0": dict(prestito=0.0), "_compensato": dict(compensa=True), "_frazioni": dict(frazioni=True)}
GIRI, SEME = 100, 302
CAMPI = "ora_utc,prova,variante,tipo,parametri,impronta,scala,commit,seme,giorni,totale_pct,annuo_pct,discesa_pct,sharpe_oltre_contanti,esito,note".split(",")


def composto(x):
    return float(np.prod(1 + np.asarray(x)) - 1)


def discesa(x):
    eq = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x))])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def registra(variante, tipo, parametri, x=None, c=None, esito="", note=""):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    impronta = hashlib.sha1((QUI / "conto.py").read_bytes() + (QUI / "prova.py").read_bytes() + (QUI / "prepara.py").read_bytes()).hexdigest()[:10]
    num = ["", "", "", "", ""]
    if x is not None:
        num = [len(x), round(100 * composto(x), 2), round(100 * ((1 + composto(x)) ** (252 / len(x)) - 1), 2), round(100 * discesa(x), 2), round(E.sharpe(x - c), 3)]
    with open(f, "a", newline="") as h:
        w = csv.writer(h)
        if nuovo:
            w.writerow(CAMPI)
        w.writerow([datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), 302, variante, tipo, json.dumps(parametri), impronta, "giorni", "non letto", SEME, *num, esito, note])


def prepara():
    K = sedute()
    with contextlib.redirect_stdout(io.StringIO()):
        T, nome = tavole(K)
    cols = list(T["c_a"].columns)
    ix = {c: j for j, c in enumerate(cols)}
    barra = T["c_a"].notna().to_numpy()
    P = T["c_a"].ffill().to_numpy(); RAW = T["c_r"].ffill().to_numpy()
    cr = T["c_r"].to_numpy(); ca = T["c_a"].to_numpy()
    # aste: quelle in casa e quelle nuove
    L = [pd.read_parquet(f, columns=["sim", "g", "ch"]) for cart in ("aste500", "aste1500", "aste1500x", "p302/aste") for f in glob.glob(str(D / cart / "*.parquet"))]
    a = pd.concat(L).dropna()
    a["g"] = pd.to_datetime(a.g)
    a = a[a.g <= "2024-12-31"].drop_duplicates(["sim", "g"], keep="last")
    asta = a.pivot(index="g", columns="sim", values="ch").reindex(K)
    vuota = np.full(len(K), np.nan)
    ch = np.column_stack([asta[nome[c]].to_numpy() if nome[c] in asta.columns else vuota for c in cols])
    buona = barra & (ch > 0) & (np.abs(ch / cr - 1) <= 0.05)
    AR = np.where(buona, ch, np.where(barra, cr, np.nan))
    A = AR * ca / cr
    iwm = pd.read_csv(C / "IWM.csv", parse_dates=["Date"]).set_index("Date").reindex(K)
    spy = pd.read_csv(D / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"].reindex(K)
    assert iwm.Adj.notna().all() and spy.notna().all()
    M = dict(cols=cols, K=K, P=P, RAW=RAW, A=A, AR=AR, cont=contanti_giornalieri(K).to_numpy(), iwm_a=iwm.Adj.to_numpy(), iwm_g=iwm.Close.to_numpy(), buona=buona, barra=barra)
    Ev = pd.read_parquet(C / "eventi.parquet")
    Ev["c"] = Ev.col.map(ix)
    return M, Ev, spy, nome


def per_giorno(x, inten):
    out = {}
    for i, p, c, cik, iu in zip(x.i, inten, x.c, x.cik, x.iu):
        out.setdefault(int(i), []).append((float(p), int(c), int(cik), int(iu)))
    return out


def chiusa(M, Ev, d):
    """Stesse società, dal giorno d'uscita alla loro entrata successiva."""
    with contextlib.redirect_stdout(io.StringIO()):
        com = comunicati(M["K"])
    giorni = {k: np.sort(g.i.to_numpy()) for k, g in com.groupby("cik")}
    out = {}
    for o in d["ops"]:
        if o["lato"] < 0 or o["iu"] >= len(M["K"]):
            continue
        g = giorni.get(o["cik"], np.array([]))
        dopo = g[g > o["iu"]]
        out.setdefault(int(o["iu"]), []).append((o["intensita"], o["col"], o["cik"], int(dopo[0]) if len(dopo) else len(M["K"])))
    return out


def rimescolati(Ev):
    v = Ev[Ev.iu >= 0].reset_index(drop=True)
    rng = np.random.default_rng(SEME)
    mese = v.ora.dt.to_period("M")
    gruppi = [(x.index.to_numpy(), x.intensita[x.intensita >= 0.01].to_numpy()) for _, x in v.groupby(mese)]
    for _ in range(GIRI):
        p = np.full(len(v), np.nan)
        for idx, veri in gruppi:
            p[rng.choice(idx, len(veri), replace=False)] = rng.permutation(veri)
        s = v[~np.isnan(p)]
        yield per_giorno(s, p[~np.isnan(p)])


def main():
    M, Ev, spyc, nome = prepara()
    K = M["K"]
    v = Ev[Ev.iu >= 0]
    r = v[v.intensita >= 0.01]
    ev = per_giorno(r, r.intensita)
    z = Ev[Ev.q == 0].sort_values(["i", "med"], ascending=[True, False])
    zeri = {int(i): list(zip(g.c.astype(int), g.cik.astype(int))) for i, g in z.groupby("i")}
    i0 = min(ev)
    idx = K[i0:]
    spy = spyc.iloc[i0:] / spyc.iloc[i0:].shift(1) - 1
    spy.iloc[0] = 0.0
    c = contanti_giornalieri(idx); c.iloc[0] = 0.0
    serie, diari = {"SPY": spy}, {}
    for nv, p in VERSIONI.items():
        for suf, extra in [("", {})] + list(ACCANTO.items()):
            try:
                out, d = gira(M, ev, i0, zeri=zeri, **p, **extra)
            except Exception:
                registra(nv + suf, "versione" if not suf else "accanto", {**p, **extra}, esito="errore", note=traceback.format_exc()[-200:])
                raise
            x = pd.Series(out, index=idx); controlla_serie(x)
            serie[nv + suf] = x; diari[nv + suf] = d
            registra(nv + suf, "versione" if not suf else "accanto", {**p, **extra, "posti": 40}, x, c, esito="calcolata")
    evc = chiusa(M, Ev, diari["V1"])
    out, d = gira(M, evc, i0, peso=0.025, modo="iwm")
    serie["chiusa"] = pd.Series(out, index=idx); diari["chiusa"] = d
    registra("finestra_chiusa", "controllo", VERSIONI["V1"], serie["chiusa"], c, esito="calcolata")
    pd.DataFrame(serie).to_csv(QUI / "serie.csv", float_format="%.8f", index_label="data")
    cambio = lambda o: {**o, "data_entrata": str(K[o["ii"]].date()), "data_uscita": str(K[o["iu"]].date()) if o["iu"] < len(K) else "aperta", "simbolo": nome[M["cols"][o["col"]]]}
    ops = pd.concat([pd.DataFrame([cambio(o) for o in diari[k]["ops"]]).assign(versione=k) for k in VERSIONI])
    ops.to_csv(C / "operazioni.csv", index=False)
    esiti = dict(periodo=[str(idx[0].date()), str(idx[-1].date())], versioni={})
    anni = sorted(set(idx.year))
    for k, x in serie.items():
        e = dict(totale=composto(x), annuo=(1 + composto(x)) ** (252 / len(x)) - 1, discesa=discesa(x), sharpe=E.sharpe(x), sharpe_oltre=E.sharpe(x - c),
                 per_anno={int(y): composto(x[x.index.year == y]) for y in anni},
                 oltre_interessi_per_anno={int(y): composto(x[x.index.year == y]) - composto(c[c.index.year == y]) for y in anni})
        if k in diari:
            d = diari[k]
            e["diario"] = {a: float(b) for a, b in d.items() if a != "ops"}
            for lato, nomel in ((1, "lunghe"), (-1, "corte")):
                pnl = [o["pnl"] / o["valore"] for o in d["ops"] if o["lato"] == lato]
                if pnl:
                    e["media_" + nomel] = float(np.mean(pnl)); e["mediana_" + nomel] = float(np.median(pnl)); e["in_guadagno_" + nomel] = float(np.mean(np.array(pnl) > 0))
        esiti["versioni"][k] = e
    # esame intero sulle tre versioni
    sh = [E.sharpe(serie[k] - c) for k in VERSIONI]
    shd = [E.sharpe(serie[k] - spy) for k in VERSIONI]
    for k in VERSIONI:
        x = serie[k]
        a = E.esame(x, confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3)
        df = E.esame(x - spy, sharpe_versioni=shd, n_versioni=3)
        g = giudizio(a)
        n = len(x); iv = a["in_vigore"]; m = a["misure"]; n_eff = min(iv["giorni_efficaci"], n)
        md = df["misure"]; idv = df["in_vigore"]; nd = min(idv["giorni_efficaci"], n)
        esiti["versioni"][k]["esame"] = dict(
            scritta=g["scritta"], motivi=g["motivi"], anni_in_perdita=g["anni_in_perdita"], t=iv["t_robusto"], giorni_efficaci=iv["giorni_efficaci"], giorni=n,
            sconto=a["esame"]["sconto"], p_batte=a["confronto_spy"]["probabilita_di_battere_lo_spy"], sharpe_spy_oltre=a["confronto_spy"]["misure"]["sharpe"],
            diff_p=df["esame"]["sconto"], diff_t=idv["t_robusto"], diff_sharpe=md["sharpe"], per_anno_somma=a["per_anno"], per_anno_composto=a["per_anno_composto"],
            tetto=dict(n_eff=n_eff, t=m["sharpe"] * math.sqrt(n_eff / 252), p_senza=E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"]),
                       p_batte=E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=a["confronto_spy"]["misure"]["sharpe"]),
                       p_diff_senza=E.prob_non_fortuna(md["sharpe"], nd, md["asimmetria"], md["curtosi"])))
    # segnale rimescolato
    s_tot, s_dd = composto(spy), discesa(spy)
    R = []
    for n, e_ in enumerate(rimescolati(Ev)):
        out, d = gira(M, e_, i0, **VERSIONI["V1"])
        R.append((composto(out), discesa(out), d["operazioni"]))
    R = np.array(R)
    passa = (R[:, 0] > s_tot) & (R[:, 1] >= s_dd)
    pd.DataFrame(R, columns=["totale", "discesa", "operazioni"]).to_csv(QUI / "rimescolato.csv", index_label="giro")
    esiti["caso"] = dict(giri=GIRI, passano=int(passa.sum()), piu_dello_spy=int((R[:, 0] > s_tot).sum()), totale_mediano=float(np.median(R[:, 0])),
                         totale_q05=float(np.quantile(R[:, 0], .05)), totale_q95=float(np.quantile(R[:, 0], .95)), discesa_mediana=float(np.median(R[:, 1])),
                         almeno_v1=int((R[:, 0] >= composto(serie["V1"])).sum()), operazioni_mediane=float(np.median(R[:, 2])))
    registra("segnale_rimescolato", "controllo", {"giri": GIRI, "seme": SEME}, esito=f"criterio 1 passa {int(passa.sum())} su {GIRI}")
    # quota di aste vere sulle entrate e uscite di V1
    q = [M["buona"][o["ii"], o["col"]] for o in diari["V1"]["ops"]] + [M["buona"][o["iu"], o["col"]] for o in diari["V1"]["ops"] if o["iu"] < len(K)]
    esiti["aste_vere_V1"] = float(np.mean(q))
    (C / "esiti.json").write_text(json.dumps(esiti, indent=1, default=float))
    print("periodo", esiti["periodo"], "aste vere", round(esiti["aste_vere_V1"], 3))
    for k, e in esiti["versioni"].items():
        print(f"{k:15s} tot {e['totale']:.4f} annuo {e['annuo']:.4f} dd {e['discesa']:.4f} sharpe {e['sharpe']:.3f} oltre {e['sharpe_oltre']:.3f}")
    for k in VERSIONI:
        e = esiti["versioni"][k]["esame"]
        print(k, "t", round(e["t"], 2), "p sconto", round(e["sconto"]["probabilita"], 3), "p batte", round(e["p_batte"], 3), "p diff", round(e["diff_p"]["probabilita"], 3), e["scritta"])
    print("caso", esiti["caso"]["passano"], "su", GIRI)


if __name__ == "__main__":
    main()
