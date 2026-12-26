"""Prova 195: le 4 versioni, l'esame, le 5 condizioni e 200 rimescolati. Solo fino al 31/12/2024. Uso: python3 -m stock.ricerca.prova_195.prova"""
import csv, hashlib, json, math, traceback
from datetime import datetime, timezone
from multiprocessing import get_context
import numpy as np, pandas as pd
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.rettifiche import correggi
from stock.ricerca.prova_190 import conto as K
from stock.ricerca.prova_190.prova import valuta, comp, discesa, per_giorno
from stock.ricerca.prova_195 import dati as A

RIS = A.QUI / "risultati"; GIRI, SEME = 200, 195; PRIMO, ULTIMO = 2017, 2024
S_ = {}


def leggi_chiusure(sim, cal, p167):
    f = A.DATI / f"alpaca_{sim}_1Day_2015-01-01_2024-12-31_all.csv.gz"
    if f.exists():
        d = pd.read_csv(f, usecols=["ora", "Close"]); x = pd.Series(d.Close.to_numpy(), pd.DatetimeIndex(pd.to_datetime(d.ora.astype(str).str[:10])))
    else: x = p167.get(sim, pd.Series(dtype=float, index=pd.DatetimeIndex([])))
    return x[~x.index.duplicated()].reindex(cal)


def prezzi(sims, cal):
    d = pd.concat([pd.read_csv(f, usecols=["simbolo", "ora", "Close"], dtype={"simbolo": str}, keep_default_na=False) for f in sorted((A.DATI / "p167").glob("all_*.csv.gz"))])
    d = d[d.simbolo.isin(set(sims))]; d["ora"] = pd.to_datetime(d.ora.astype(str).str[:10]); p167 = {s: x.set_index("ora").Close for s, x in d.groupby("simbolo")}
    C = pd.DataFrame({s: leggi_chiusure(s, cal, p167) for s in sims}, index=cal).astype("float64")
    S = leggi_chiusure("SPY", cal, {}); assert S.notna().all()
    C = correggi(C, mercato=S.pct_change())
    B = C.notna().to_numpy() & (C.to_numpy() > 0); P = C.where(C > 0).ffill().to_numpy()
    return S, P, B


def simula(eventi, P, B, S, i0, costo=K.C_TITOLI):
    """Come prova_190.conto.simula, con l'uscita scritta in ogni evento (x)."""
    n = len(S); per = {}
    for ev in eventi: per.setdefault(ev["e"], []).append(ev)
    spy = (1.0 - K.C_SPY) / S[i0]; pos = {}; prec = 1.0; rend = np.zeros(n - i0); aperti = np.zeros(n - i0); oper = []
    for t in range(i0, n):
        for col in [c for c, z in pos.items() if z[1] == t]:
            q = pos.pop(col)[0]; v = q * P[t, col]; spy += v * (1 - costo - K.TASSA) / (S[t] * (1 + K.C_SPY))
        for ev in sorted(per.get(t, []), key=lambda z: (-z["ordine"], z["col"])):
            col = ev["col"]
            if col in pos or len(pos) >= K.POSTI or not B[t, col]: continue
            tot = spy * S[t] + sum(z[0] * P[t, c] for c, z in pos.items()); v = min(K.PESO * tot, spy * S[t])
            if v <= 1e-12: continue
            spy -= v / S[t]; q = v * (1 - K.C_SPY - K.TASSA) / (1 + costo) / P[t, col]
            assert ev["x"] > t
            pos[col] = (q, ev["x"]); oper.append(dict(ev, x=min(ev["x"], n - 1), chiusa=ev["x"] <= n - 1))
        tot = spy * S[t] + sum(z[0] * P[t, c] for c, z in pos.items())
        assert spy >= -1e-12
        rend[t - i0] = tot / prec - 1; prec = tot; aperti[t - i0] = len(pos)
    return rend, aperti, oper


def corsa(L, costo=K.C_TITOLI):
    out = {}
    for v in A.VERSIONI:
        r, a, o = simula(L[v], S_["P"], S_["B"], S_["S"], S_["i0"], costo); idx = S_["cal"][S_["i0"]:]
        out[v] = (pd.Series(r, index=idx), pd.Series(a, index=idx), o)
    return out


def rimescola(k):
    """Al posto di ogni titolo uno a caso fra gli attesi della stessa settimana; stesse sedute di entrata e uscita."""
    rng = np.random.default_rng(SEME * 1000 + k); L = {}
    for v in A.VERSIONI:
        L[v] = []
        for x in S_["L"][v]:
            scelta = [c for c in S_["pool"][v][x["settimana"]] if c != x["col"]]
            if scelta: L[v].append(dict(x, col=int(scelta[rng.integers(len(scelta))])))
    return L


def un_giro(k):
    L = rimescola(k); return k, valuta(corsa(L), corsa(L, K.C_ALTA), S_["spy_r"], S_["cont"])["V0"]


def registra(v, mis, esito, note):
    f = A.QUI / "varianti.csv"; nuovo = not f.exists()
    codice = hashlib.sha1(b"".join((A.QUI / n).read_bytes() for n in ("dati.py", "prova.py"))).hexdigest()[:10]
    regole = hashlib.sha1((A.QUI / "REGOLE.md").read_bytes()).hexdigest()[:10]
    par = {**A.VERSIONI.get(v, {}), "peso": K.PESO, "posti": K.POSTI, "spese_titoli": K.C_TITOLI, "spese_spy": K.C_SPY}
    with f.open("a", newline="", encoding="utf-8") as g:
        w = csv.writer(g)
        if nuovo: w.writerow(["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "impronta_regole", "impronta_codice", "seme", "giorni", "operazioni", "misure", "esito", "note"])
        w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), "195", v, json.dumps(par), hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10], "1 giorno (eventi)",
                    regole, codice, SEME if v.startswith("rimescolati") else "nessuno", mis.get("giorni", ""), mis.get("operazioni", ""),
                    json.dumps({k: (round(float(x), 5) if isinstance(x, (float, np.floating)) else x) for k, x in mis.items()}, default=float), esito, note])


def prepara():
    cal, _ = A.calendario(); E = {v: pd.read_parquet(A.D / f"attesi_{v}.parquet") for v in A.VERSIONI}
    sims = sorted({s for x in E.values() for s in x[x.anno.between(PRIMO, ULTIMO)].sim}); S, P, B = prezzi(sims, cal); col = {s: j for j, s in enumerate(sims)}
    i0 = int(cal.searchsorted(pd.Timestamp(f"{PRIMO}-01-01"))); L, pool = {}, {}
    for v, X in E.items():
        X = X[X.anno.between(PRIMO, ULTIMO) & (X.e < len(cal))].copy(); X["col"] = X.sim.map(col); X["settimana"] = X.atteso.map(lambda t: "%d-%02d" % tuple(t.isocalendar()[:2]))
        pool[v] = {k: sorted(set(g.col)) for k, g in X.groupby("settimana")}
        L[v] = [dict(e=int(r.e), x=int(r.x), col=int(r.col), ordine=float(r.punti), settimana=r.settimana, simbolo=r.sim, cik=int(r.cik), anno=int(r.anno), punti=float(r.punti), soglia=float(r.soglia),
                     atteso=str(r.atteso.date())) for r in X[X.alto & ~X.gia_uscito].itertuples()]
    spy_r = S.iloc[i0:].pct_change().fillna(0.0)                 # primo giorno zero, come nella 190
    S_.update(cal=cal, S=S.to_numpy(float), P=P, B=B, i0=i0, L=L, pool=pool, spy_r=spy_r, cont=contanti_giornalieri(cal[i0:]))
    return col


def corri():
    RIS.mkdir(exist_ok=True); anni_n = ULTIMO - PRIMO + 1
    def lettura(r): r["c2"] = bool(r["anni_sopra"] >= math.ceil(0.75 * anni_n)); r["passa"] = all(r[f"c{i}"] for i in range(1, 6)); return r
    try:
        col = prepara(); cal = S_["cal"]; spy_r, cont = S_["spy_r"], S_["cont"]
        sims = corsa(S_["L"]); alte = corsa(S_["L"], K.C_ALTA)
        for x, _, _ in sims.values(): vault.controlla_serie(x)
        M = {v: lettura(r) for v, r in valuta(sims, alte, spy_r, cont).items()}
    except Exception:
        for v in A.VERSIONI: registra(v, {}, "FALLITA", traceback.format_exc(limit=4).replace("\n", " | ")[:500])
        raise
    for v, r in M.items():
        registra(v, r, ("passa 1-5" if r["passa"] else "non passa") if v == "V0" else "solo riportata", "condizioni " + "".join(str(int(r[f"c{i}"])) for i in range(1, 6)))
    extra = {}; P, Sa = S_["P"], S_["S"]
    for v, (x, a, o) in sims.items():
        t = K.operazioni(o, P, Sa); t["entrata"] = [str(cal[i].date()) for i in t.e]; t["uscita"] = [str(cal[i].date()) for i in t.x]
        t["prezzo_entrata"] = P[t.e, t.col]; t["prezzo_uscita"] = P[t.x, t.col]; t["spy_entrata"] = Sa[t.e]; t["spy_uscita"] = Sa[t.x]
        t.drop(columns=["col", "e", "x", "settimana", "ordine"]).to_csv(RIS / f"operazioni_{v}.csv", index=False)
        def riga(g): return dict(n=len(g), **{f"{c}_{k}": float(f(g[c])) for c in ("prima", "dopo", "dopo_con_spy") for k, f in (("media", np.mean), ("mediana", np.median), ("vinte", lambda z: (z > 0).mean()))})
        extra[v] = dict(segnali=len(S_["L"][v]), operazioni=len(o), tutte=riga(t), per_anno={int(an): riga(g) for an, g in t.groupby("anno")}, con_errore={c: per_giorno(t, c) for c in ("prima", "dopo", "dopo_con_spy")},
                        capitale_medio=float(a.mean() * K.PESO), capitale_max=float(a.max() * K.PESO), giorni_senza_posizioni=float((a == 0).mean()), giorni_pieni=float((a == K.POSTI).mean()),
                        durata_media=float((t.x - t.e).mean()), aperte_alla_fine=int((~t.chiusa).sum()), mosse_oltre_50=int((t.titolo.abs() > 0.5).sum()))
    anni = pd.DataFrame({v: x.groupby(x.index.year).apply(comp) for v, (x, _, _) in sims.items()} | {"SPY": spy_r.groupby(spy_r.index.year).apply(comp)})
    disc = pd.DataFrame({v: x.groupby(x.index.year).apply(discesa) for v, (x, _, _) in sims.items()} | {"SPY": spy_r.groupby(spy_r.index.year).apply(discesa)})
    anni.to_csv(RIS / "anni.csv"); disc.to_csv(RIS / "discesa_per_anno.csv")
    serie = pd.DataFrame({v: x for v, (x, _, _) in sims.items()} | {f"{v}_aperti": a for v, (_, a, _) in sims.items()} | {"SPY": spy_r, "contanti": cont})
    vault.controlla_serie(serie); serie.to_csv(RIS / "serie.csv.gz")
    json.dump(dict(versioni=M, operazioni=extra, titoli_in_tavola=len(col)), open(RIS / "misure.json", "w"), indent=1, default=float)
    print(pd.DataFrame(M).T[["annuo", "annuo_spy", "discesa", "discesa_spy", "anni_sopra", "prob_sharpe_con_sconto", "prob_differenza_con_sconto", "annuo_alte", "c1", "c2", "c3", "c4", "c5"]].to_string(), flush=True)
    R = []
    with get_context("fork").Pool(3) as p:
        for k, m in p.imap(un_giro, range(1, GIRI + 1)):
            m = lettura(m)
            R.append(dict(giro=k, **{c: m[c] for c in ("annuo", "discesa", "annuo_in_piu", "anni_sopra", "prob_sharpe_con_sconto", "prob_differenza_con_sconto", "c1", "c2", "c3", "c4", "c5", "passa", "operazioni")}))
            registra(f"rimescolati_{k}", m, "passa 1-5" if m["passa"] else "non passa", "controllo a caso, non è una versione")
            if k % 25 == 0: print("giri", k, flush=True)
    R = pd.DataFrame(R); R.to_csv(RIS / "rimescolati.csv", index=False)
    print("rimescolati che passano", int(R.passa.sum()), "su", len(R), "| annuo medio", round(R.annuo.mean(), 4), "95° centile", round(R.annuo.quantile(.95), 4), "| V0", round(M["V0"]["annuo"], 4), "quota sotto la V0", round(float((R.annuo < M["V0"]["annuo"]).mean()), 3))


if __name__ == "__main__": corri()
