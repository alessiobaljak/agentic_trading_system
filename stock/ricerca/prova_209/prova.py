"""Prova 209 (REGOLE.md con l'aggiunta, AMBIGUITA.md): le 4 versioni, l'esame, le 6 condizioni, le righe «accanto». Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_209.prova"""
import csv, hashlib, json, traceback
from datetime import datetime, timezone
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import dati_comuni as dc, vault, rettifiche
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C18
from stock.ricerca.prova_184.scarica import moduli
from stock.ricerca.prova_206.conto import uscite
from stock.ricerca.prova_209 import conto as K, eventi as V

QUI = Path(__file__).parent; RIS = V.RIS
VERSIONI = {"V0": dict(entra="dopo", H=252), "V1": dict(entra="dopo", H=63), "V2": dict(entra="dopo", H="frazionamento"), "V3": dict(entra="frazionamento", H=252)}
C_TITOLI, C_ALTA, GIRI, SEME = 0.0005, 0.0010, 200, 209
T = {}


def _uno(s):
    cal = V.calendario(); a, g = V.leggi(s, "all"), V.leggi(s, "raw")
    if a is None or g is None or len(a) == 0 or len(g) == 0: return s, None
    a, g = a.reindex(cal), g.reindex(cal)
    return s, (a.Close.to_numpy("float64"), g.Close.to_numpy("float64"), g.Volume.to_numpy("float64"))


def indice(nome):
    vecchio = dc.DATI
    for adj in ("all", "raw"):
        if not V.percorso(nome, adj).exists():
            dc.DATI = V.D
            try: dc.barre_alpaca(nome, "1Day", "2015-01-01", "2024-12-31", adj)
            finally: dc.DATI = vecchio
    return V.leggi(nome, "all").Close.reindex(V.calendario())


def carica():
    cal = V.calendario(); ev = pd.read_csv(RIS / "eventi_operabili2.csv"); ev = ev[ev.stato == "ok"].reset_index(drop=True)
    na = pd.Series(V.nomi_alpaca())
    fondi = set(na[na.str.contains(V.FONDI.pattern.replace("(", "(?:", 1), case=False)].index)
    societa = (set(V.simboli()) & set(moduli().sim)) - fondi - {"SPY", "MTUM", "IWM"}
    nomi = sorted(societa | set(ev.sim))
    with Pool(4) as p: R = [(s, x) for s, x in p.map(_uno, nomi, chunksize=25) if x is not None]
    col = [s for s, _ in R]
    C, G, Q = (pd.DataFrame(np.array([x[i] for _, x in R]).T, index=cal, columns=col) for i in range(3))
    spy = indice("SPY"); mtum = indice("MTUM"); r_spy = spy.pct_change()
    C = rettifiche.correggi(C, mercato=r_spy); neutri = []
    for s in col:
        j = pd.concat([C[s], G[s]], axis=1, keys=["a", "r"]).dropna()
        for giorno, corr, grezzo, fattore in rettifiche.sospetti(j.a, j.r):
            d = pd.Timestamp(giorno); prima = C.loc[C.index < d, s].dropna()
            C.loc[C.index < d, s] *= C.at[d, s] / (1 + r_spy[d]) / prima.iloc[-1]; neutri.append((s, giorno, corr, grezzo, fattore, s in set(ev.sim)))
    if "BHVN" in col:
        d = cal.searchsorted(pd.Timestamp("2022-10-04")); C.iloc[d:d + 12, C.columns.get_loc("BHVN")] = np.nan
    pd.DataFrame(neutri, columns=["simbolo", "giorno", "corretto", "grezzo", "fattore", "fra_gli_eventi"]).to_csv(RIS / "giorni_neutralizzati.csv", index=False)
    assert cal.max() <= vault.FINE_SVILUPPO and mtum.iloc[63:].notna().all()
    Cx = C.to_numpy(); Gx = G.to_numpy(); B = np.isfinite(Cx) & (Cx > 0)
    P = pd.DataFrame(np.where(B, Cx, np.nan)).ffill().to_numpy()
    mediana = pd.DataFrame(Gx * Q.to_numpy()).rolling(63).median().to_numpy()             # 63 sedute fino alla seduta compresa
    primo = np.where(B.any(0), B.argmax(0), len(cal))
    T.update(cal=cal, col={s: i for i, s in enumerate(col)}, nomi=col, B=B, P=P, G=Gx, mediana=mediana, primo=primo, fine=uscite(B),
             SPY=spy.to_numpy(float), MTUM=mtum.bfill().to_numpy(float), cont=contanti_giornalieri(cal), i0=63,
             pool=np.array([i for i, s in enumerate(col) if s in societa]))
    return ev


def lista(ev):
    cal = T["cal"]; L = []
    for r in ev.itertuples():
        ent = int(cal.searchsorted(pd.Timestamp(r.entrata)))
        L.append(dict(sim=r.sim, col=T["col"][r.sim], dep=ent - 1, ent=ent, split=int(cal.searchsorted(pd.Timestamp(r.frazionamento))), mediana=float(r.mediana), anno=int(r.entrata[:4])))
    assert all(x["ent"] >= T["i0"] and x["split"] > x["ent"] for x in L)
    return L


def per_versione(L, v, costo):
    p = VERSIONI[v]; out = []
    for x in L:
        e = x["ent"] if p["entra"] == "dopo" else x["split"]
        fine = x["split"] if p["H"] == "frazionamento" else e + p["H"]
        if fine > e: out.append(dict(x, e=e, x=fine, costo=costo))
    return out


def corsa(L, v, indice_="SPY", costo=C_TITOLI):
    r, a, o, peso = K.simula(per_versione(L, v, costo), T["P"], T["B"], T["fine"], T[indice_])
    i0, cal = T["i0"], T["cal"]
    return pd.Series(r[i0:], index=cal[i0:]), pd.Series(a[i0:], index=cal[i0:]), o, peso


def rend_indice(nome): return pd.Series(T[nome], index=T["cal"]).pct_change().iloc[T["i0"]:]


def comp(x): return float((1 + x).prod() - 1)


def annuo(x): return float((1 + comp(x)) ** (252 / len(x)) - 1)


def discesa(x):
    q = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x, float))])
    return float((q / np.maximum.accumulate(q) - 1).min())


def valuta(sims, alte, base) -> dict:
    cont = T["cont"].iloc[T["i0"]:]
    sh = [E.sharpe(s[0] - cont) for s in sims.values()]
    diff = {v: s[0] - base for v, s in sims.items()}
    sh_d = [E.sharpe(d) for d in diff.values()]
    out = {}
    for v, (x, aperti, oper, peso) in sims.items():
        ex = E.esame(x, base, contanti=cont, sharpe_versioni=sh, n_versioni=4)
        ed = E.esame(diff[v], sharpe_versioni=sh_d, n_versioni=4)
        m, iv = ex["misure"], ex["in_vigore"]
        dentro = [z for z in sh if abs(z * np.sqrt(len(x) / 252)) <= 3]; dentro = dentro if len(dentro) >= 2 else sh
        sh_spy = ex["confronto_spy"]["misure"]["sharpe"]
        p_a = E.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=sh_spy + C18.soglia_sharpe(dentro, 4))
        anni = x.groupby(x.index.year).apply(comp) - base.groupby(base.index.year).apply(comp)
        r = dict(annuo=annuo(x), annuo_confronto=annuo(base), discesa=discesa(x), discesa_confronto=discesa(base), anni_sopra=int((anni > 0).sum()), anni=len(anni),
                 prob_sharpe_con_sconto=p_a, prob_differenza_con_sconto=ed["esame"]["sconto"]["probabilita"], prob_sharpe_senza_sconto=ex["confronto_spy"]["probabilita_di_battere_lo_spy"],
                 annuo_alte=annuo(alte[v][0]), discesa_alte=discesa(alte[v][0]), sharpe_oltre_contanti=m["sharpe"], sharpe_confronto=sh_spy, t_robusto=iv["t_robusto"],
                 t_differenza=ed["in_vigore"]["t_robusto"], beta=float(np.cov(x, base)[0, 1] / base.var()), aperti_medi=float(aperti.mean()), aperti_max=int(aperti.max()),
                 peso_max=float(peso), operazioni=len(oper), giorni=len(x), spariti=int(sum(o["sparito"] for o in oper)), aperte_alla_fine=int(sum(not o["chiusa"] for o in oper)),
                 esame_intero_passa=ex["esame"]["passa_esame_e_confronto"], motivi_esame="; ".join(ex["esame"]["motivi"]))
        r["c1"] = bool(r["annuo"] > r["annuo_confronto"] and abs(r["discesa"]) <= abs(r["discesa_confronto"]) + 1e-9)
        r["c2"] = bool(r["anni_sopra"] >= int(np.ceil(0.75 * r["anni"])))
        r["c3"] = bool(min(r["prob_sharpe_con_sconto"], r["prob_differenza_con_sconto"]) >= 0.80)
        r["c4"] = bool(r["annuo_alte"] > r["annuo_confronto"] and abs(r["discesa_alte"]) <= abs(r["discesa_confronto"]) + 1e-9)
        out[v] = r
    return out


def per_operazione(oper, M):
    R = []
    for o in oper:
        r = o["valore_uscita"] / T["P"][o["e"], o["col"]] - 1; m = M[o["x"]] / M[o["e"]] - 1
        netto = (1 + r) * (1 - o["costo"] - K.TASSA) / (1 + o["costo"]) - 1
        R.append(dict(sim=o["sim"], entrata=str(T["cal"][o["e"]].date()), uscita=str(T["cal"][o["x"]].date()), anno=o["anno"], e=o["e"], mediana=o["mediana"],
                      chiusa=o["chiusa"], sparito=o["sparito"], titolo=r, indice_stessi_giorni=m, dopo=netto - m))
    return pd.DataFrame(R)


def con_errore(t):
    """Media per operazione ed errore raggruppando le operazioni entrate lo stesso giorno."""
    g = (t.dopo - t.dopo.mean()).groupby(t.e).sum(); n = len(g)
    es = float(np.sqrt(n / (n - 1) * (g ** 2).sum()) / len(t))
    return dict(media=float(t.dopo.mean()), mediana=float(t.dopo.median()), vinte=float((t.dopo > 0).mean()), errore=es, t=float(t.dopo.mean() / es), n=len(t))


def storia(i):
    """Per la seduta di deposito i: rendimento degli ultimi 12 mesi (almeno 126 sedute di storia) di ogni titolo."""
    L = np.minimum(252, i - T["primo"]); r = np.full(len(L), np.nan); ok = L >= 126; j = np.flatnonzero(ok)
    r[j] = T["P"][i, j] / T["P"][i - L[j], j] - 1
    return r


def candidati(L):
    """Per ogni evento: i titoli dello stesso decimo, operabili quel giorno, con controvalore da metà al doppio."""
    out = []; pool = T["pool"]
    for x in L:
        d, e = x["dep"], x["ent"]; ret = storia(d); med = T["mediana"][d]
        op = pool[(T["G"][d, pool] >= 20) & (med[pool] >= 2e7) & T["B"][e, pool] & np.isfinite(ret[pool])]
        if not np.isfinite(ret[x["col"]]): out.append(None); continue
        tagli = np.quantile(ret[op], np.arange(1, 10) / 10)
        q = np.searchsorted(tagli, ret[op], "right"); q0 = np.searchsorted(tagli, ret[x["col"]], "right")
        out.append(op[(q == q0) & (med[op] >= x["mediana"] / 2) & (med[op] <= x["mediana"] * 2) & (op != x["col"])])
    return out


def _giro(k):
    rng = np.random.default_rng([SEME, k]); out = []; fino = {}
    for x, c in sorted(zip(T["L"], T["cand"]), key=lambda z: z[0]["ent"]):
        if c is None: continue
        liberi = np.array([j for j in c if fino.get(j, -1) <= x["ent"]])
        if not len(liberi): continue
        j = int(rng.choice(liberi)); fino[j] = x["ent"] + 252
        out.append(dict(x, col=j, sim=T["nomi"][j]))
    s = corsa(out, "V0")[0]
    return dict(giro=k, annuo=annuo(s), discesa=discesa(s), operazioni=len(out))


def registra(v, mis, esito, note):
    f = QUI / "varianti.csv"
    codice = hashlib.sha1(b"".join((QUI / n).read_bytes() for n in ("eventi.py", "operazioni.py", "conto.py", "prova.py"))).hexdigest()[:10]
    regole = hashlib.sha1((QUI / "REGOLE.md").read_bytes() + (QUI / "AMBIGUITA.md").read_bytes()).hexdigest()[:10]
    par = {**VERSIONI[v], "peso_max": K.PESO_MAX, "spese_titoli": C_TITOLI, "spese_spy": K.C_INDICE, "tassa": K.TASSA}
    with f.open("a", newline="", encoding="utf-8") as g:
        csv.writer(g).writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), "209", v, json.dumps(par), hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10],
                                "1 giorno (eventi)", regole, codice, SEME, mis.get("giorni", ""), mis.get("operazioni", ""),
                                json.dumps({k: (round(float(x), 5) if isinstance(x, (float, np.floating)) else x) for k, x in mis.items()}), esito, note])


def corri():
    try:
        ev = carica(); L = lista(ev)
        sims = {v: corsa(L, v) for v in VERSIONI}; alte = {v: corsa(L, v, costo=C_ALTA) for v in VERSIONI}
        spy_r = rend_indice("SPY")
        for s in sims.values(): vault.controlla_serie(s[0])
        M = valuta(sims, alte, spy_r)
        t0 = per_operazione(sims["V0"][2], T["SPY"])
        # condizione 5: senza i 3 titoli migliori
        migliori = t0.groupby("sim").dopo.sum().sort_values(ascending=False).head(3)
        senza3 = corsa([x for x in L if x["sim"] not in set(migliori.index)], "V0")[0]
        # condizione 6: i rimescolati
        T["L"] = L; T["cand"] = candidati(L)
        with Pool(4) as p: R = pd.DataFrame(p.map(_giro, range(GIRI), chunksize=5))
        R.to_csv(RIS / "rimescolati.csv", index=False); p95 = float(np.percentile(R.annuo, 95))
        M["V0"]["c5"] = bool(annuo(senza3) - annuo(spy_r) > 0); M["V0"]["c6"] = bool(M["V0"]["annuo"] > p95)
        M["V0"]["passa"] = all(M["V0"][f"c{i}"] for i in range(1, 7))
        # accanto
        mt = {v: corsa(L, v, "MTUM") for v in VERSIONI}; mt_alte = {v: corsa(L, v, "MTUM", C_ALTA) for v in VERSIONI}
        M_mtum = valuta(mt, mt_alte, rend_indice("MTUM"))["V0"]
        grandi = list(dict.fromkeys(x["sim"] for x in sorted(L, key=lambda x: -x["mediana"])))[:10]          # 10 titoli, con tutti i loro eventi
        sg = corsa([x for x in L if x["sim"] not in set(grandi)], "V0")[0]
        accanto = dict(mtum=M_mtum, senza_i_10_piu_grandi=dict(annuo=annuo(sg), discesa=discesa(sg), in_piu=annuo(sg) - annuo(spy_r), tolti=grandi),
                       senza_i_3_migliori=dict(titoli={k: float(v) for k, v in migliori.items()}, annuo=annuo(senza3), in_piu=annuo(senza3) - annuo(spy_r)),
                       rimescolati=dict(giri=GIRI, media=float(R.annuo.mean()), mediana=float(R.annuo.median()), p95=p95, sotto_la_V0=float((R.annuo < M["V0"]["annuo"]).mean()),
                                        operazioni_medie=float(R.operazioni.mean()), eventi_senza_storia=sum(c is None for c in T["cand"]),
                                        eventi_senza_candidati=sum(c is not None and len(c) == 0 for c in T["cand"]), candidati_mediani=float(np.median([len(c) for c in T["cand"] if c is not None]))),
                       operazioni={}, titoli_in_tavola=len(T["nomi"]), candidati_possibili=len(T["pool"]))
        for v, s in sims.items():
            t = per_operazione(s[2], T["SPY"]); t.drop(columns="e").to_csv(RIS / f"operazioni_{v}.csv", index=False)
            accanto["operazioni"][v] = dict(con_errore(t), per_anno={int(a): dict(n=len(g), media=float(g.dopo.mean())) for a, g in t.groupby("anno")})
        anni = pd.DataFrame({v: s[0].groupby(s[0].index.year).apply(comp) for v, s in sims.items()} | {"SPY": spy_r.groupby(spy_r.index.year).apply(comp)})
        anni.to_csv(RIS / "anni.csv")
        serie = pd.DataFrame({v: s[0] for v, s in sims.items()} | {f"{v}_aperti": s[1] for v, s in sims.items()} | {"SPY": spy_r})
        vault.controlla_serie(serie); serie.to_csv(RIS / "serie.csv.gz")
        json.dump(dict(versioni=M, accanto=accanto, dal=str(spy_r.index[0].date()), al=str(spy_r.index[-1].date())), open(RIS / "misure.json", "w"), indent=1, default=float)
    except Exception:
        for v in VERSIONI: registra(v, {}, "FALLITA", traceback.format_exc(limit=4).replace("\n", " | ")[:500])
        raise
    for v, r in M.items():
        registra(v, r, ("PASSA le 6 condizioni" if r["passa"] else "non passa") if v == "V0" else "solo riportata", "condizioni " + " ".join(f"{k}={int(r[k])}" for k in r if k[0] == "c" and len(k) == 2))
    print(pd.DataFrame(M).T[["annuo", "annuo_confronto", "discesa", "discesa_confronto", "anni_sopra", "prob_sharpe_con_sconto", "prob_differenza_con_sconto", "annuo_alte", "operazioni"]].to_string())
    print({k: M["V0"][k] for k in ("c1", "c2", "c3", "c4", "c5", "c6", "passa")}, "| p95", round(p95, 4), "| senza 3", round(annuo(senza3) - annuo(spy_r), 4), "| dal", spy_r.index[0].date())


if __name__ == "__main__": corri()
