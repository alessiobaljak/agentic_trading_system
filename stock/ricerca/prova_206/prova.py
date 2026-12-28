"""Prova 206 (REGOLE.md, AMBIGUITA.md): le 4 versioni, l'esame, le condizioni 1-5 della V0, spese doppie, rimescolati. Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_206.prova corri"""
import csv, hashlib, json, sys, traceback
from datetime import datetime, timezone
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C18
from stock.ricerca.prova_206 import conto as K, dati as D

QUI = Path(__file__).parent; RIS = QUI / "risultati"
VERSIONI = {"V0": dict(grandi=False, H=252), "V1": dict(grandi=False, H=126), "V2": dict(grandi=False, H=504), "V3": dict(grandi=True, H=252)}
GIRI, SEME = 200, 206
C_GRANDI, C_600 = 0.0005, 0.0015
T = {}                                                   # tavole condivise con i processi figli


def carica():
    z = np.load(D.FILE, allow_pickle=False); cal = pd.DatetimeIndex(z["cal"]); col = [str(c) for c in z["col"]]
    Cx = z["C"].astype("float64"); G = z["G"].astype("float64"); Q = z["Q"].astype("float64")
    B = np.isfinite(Cx) & (Cx > 0)
    P = pd.DataFrame(np.where(B, Cx, np.nan)).ffill().to_numpy()
    prima = pd.DataFrame(G).shift(1).to_numpy()
    mediana = pd.DataFrame(G * Q).rolling(20).median().shift(1).to_numpy()
    anno = pd.DataFrame(Cx).shift(1); ret = (anno / anno.shift(252) - 1).to_numpy()          # 252 sedute fino a E-1
    T.update(cal=cal, col={s: i for i, s in enumerate(col)}, B=B, P=P, fine=K.uscite(B), prima=prima, mediana=mediana, ret=ret,
             SPY=z["spy"], IWM=z["iwm"], cont=contanti_giornalieri(cal), i0=int(cal.searchsorted(pd.Timestamp("2017-01-01"))))
    assert cal.max() <= vault.FINE_SVILUPPO


def lista():
    e = pd.read_csv(RIS / "eventi_prezzi.csv", dtype={"indice": str}); e = e[e.stato == "ok"].reset_index(drop=True)
    return [dict(n=k, e=int(r.iE), col=T["col"][r.esce], simbolo=r.esce, indice=r.indice, classe=r.classe, costo=C_600 if r.indice == "600" else C_GRANDI,
                 cancellato=r.esce in D.CANCELLATI) for k, r in enumerate(e.itertuples())]


def corsa(L, indice="SPY", moltiplica=1.0, taglio=0.0):
    out = {}; cal, i0 = T["cal"], T["i0"]
    for v, p in VERSIONI.items():
        sel = [x for x in L if x["indice"] in ("500", "400") or not p["grandi"]]
        r, a, o, peso = K.simula(sel, T["P"], T["B"], T["fine"], T[indice], p["H"], moltiplica, taglio)
        out[v] = (pd.Series(r[i0:], index=cal[i0:]), pd.Series(a[i0:], index=cal[i0:]), o, peso)
    return out


def rend_indice(nome):
    return pd.Series(T[nome], index=T["cal"]).pct_change().iloc[T["i0"]:]


def comp(x): return float((1 + x).prod() - 1)


def annuo(x): return float((1 + comp(x)) ** (252 / len(x)) - 1)


def discesa(x):
    q = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x, float))])
    return float((q / np.maximum.accumulate(q) - 1).min())


def valuta(sims, alte, base_r) -> dict:
    cont = T["cont"].iloc[T["i0"]:]
    sh = [E.sharpe(s[0] - cont) for s in sims.values()]
    diff = {v: s[0] - base_r for v, s in sims.items()}
    sh_d = [E.sharpe(d) for d in diff.values()]
    out = {}
    for v, (x, aperti, oper, peso) in sims.items():
        ex = E.esame(x, base_r, contanti=cont, sharpe_versioni=sh, n_versioni=4)
        ed = E.esame(diff[v], sharpe_versioni=sh_d, n_versioni=4)
        m, iv = ex["misure"], ex["in_vigore"]
        dentro = [z for z in sh if abs(z * np.sqrt(len(x) / 252)) <= 3]; dentro = dentro if len(dentro) >= 2 else sh
        sh_base = ex["confronto_spy"]["misure"]["sharpe"]
        p_a = E.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=sh_base + C18.soglia_sharpe(dentro, 4))
        anni = x.groupby(x.index.year).apply(comp) - base_r.groupby(base_r.index.year).apply(comp)
        fuori = ~x.index.year.isin([2020, 2021])
        xa = alte[v][0]
        r = dict(annuo=annuo(x), annuo_base=annuo(base_r), totale=comp(x), totale_base=comp(base_r), discesa=discesa(x), discesa_base=discesa(base_r),
                 annuo_in_piu=annuo(x) - annuo(base_r), anni_sopra=int((anni > 0).sum()), anni=len(anni),
                 prob_sharpe_con_sconto=p_a, prob_sharpe_senza_sconto=ex["confronto_spy"]["probabilita_di_battere_lo_spy"],
                 prob_differenza_con_sconto=ed["esame"]["sconto"]["probabilita"], prob_differenza_senza_sconto=ed["in_vigore"]["probabilita"],
                 annuo_alte=annuo(xa), discesa_alte=discesa(xa), in_piu_senza_2020_2021=annuo(x[fuori]) - annuo(base_r[fuori]),
                 sharpe_oltre_contanti=m["sharpe"], sharpe_base=sh_base, t_robusto=iv["t_robusto"], t_differenza=ed["in_vigore"]["t_robusto"],
                 beta=float(np.cov(x, base_r)[0, 1] / base_r.var()), aperti_medi=float(aperti.mean()), aperti_max=int(aperti.max()), peso_max=float(peso),
                 operazioni=len(oper), giorni=len(x), esame_intero_passa=ex["esame"]["passa_esame_e_confronto"], motivi_esame="; ".join(ex["esame"]["motivi"]))
        r["c1"] = bool(r["annuo"] > r["annuo_base"] and abs(r["discesa"]) <= abs(r["discesa_base"]) + 1e-9)
        r["c2"] = bool(r["anni_sopra"] >= 6)
        r["c3"] = bool(min(r["prob_sharpe_con_sconto"], r["prob_differenza_con_sconto"]) >= 0.80)
        r["c4"] = bool(r["annuo_alte"] > r["annuo_base"] and abs(r["discesa_alte"]) <= abs(r["discesa_base"]) + 1e-9)
        r["c5"] = bool(r["in_piu_senza_2020_2021"] > 0)
        r["passa"] = all(r[f"c{i}"] for i in range(1, 6))
        out[v] = r
    return out


def scegli(L, rng, B, prima, mediana, fine, ret=None, fondo=None):
    """Al posto di ogni evento un titolo a caso con controvalore mediano (20 sedute fino a E-1) da metà al doppio, barra a E, prezzo di E-1 almeno 1 $.
    Con `ret`: anche rendimento delle 252 sedute fino a E-1 entro 15 punti. Usa solo dati fino a E. `fondo`: colonne ammesse. Niente titolo ripreso entro 504 sedute."""
    out, presi, cache = [], {}, {}
    for x in L:
        e, j = x["e"], x["col"]
        if e not in cache:
            ok = B[e] & (prima[e] >= 1) & np.isfinite(mediana[e])
            if fondo is not None: ok = ok & fondo
            cache[e] = np.flatnonzero(ok)
        idx = cache[e]; m = mediana[e, j]
        c = idx[(mediana[e, idx] >= 0.5 * m) & (mediana[e, idx] <= 2 * m) & (idx != j)]
        if ret is not None:
            if not np.isfinite(ret[e, j]): continue
            c = c[np.abs(ret[e, c] - ret[e, j]) <= 0.15]
        c = [k for k in c if e - presi.get(int(k), -10_000) > 504]
        if not c: continue
        k = int(c[int(rng.integers(len(c)))]); presi[k] = e
        out.append(dict(x, col=k, cancellato=False))
    return out


def un_giro(arg):
    k, simile = arg
    rng = np.random.default_rng([SEME, k, int(simile)])
    LR = scegli(T["L"], rng, T["B"], T["prima"], T["mediana"], T["fine"], T["ret"] if simile else None, T["fondo"])
    spy = rend_indice("SPY"); sims = corsa(LR); m = valuta(sims, corsa(LR, moltiplica=2.0), spy)["V0"]
    ops = K.operazioni(sims["V0"][2], T["P"], T["SPY"])
    return dict(giro=k, eventi=len(LR), media_operazione=float(ops.dopo.mean()), **{c: m[c] for c in ("annuo", "discesa", "annuo_in_piu", "anni_sopra", "prob_sharpe_con_sconto",
                "prob_differenza_con_sconto", "in_piu_senza_2020_2021", "c1", "c2", "c3", "c4", "c5", "passa", "operazioni", "giorni", "sharpe_oltre_contanti")})


def registra(v, mis, esito, note):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    codice = hashlib.sha1(b"".join((QUI / n).read_bytes() for n in ("eventi.py", "dati.py", "conto.py", "prova.py"))).hexdigest()[:10]
    regole = hashlib.sha1((QUI / "REGOLE.md").read_bytes()).hexdigest()[:10]
    par = {**VERSIONI.get(v.split(" ")[0], {}), "peso_max": K.PESO_MAX, "scarto_ribilancio": K.SCARTO, "spese_500_400": C_GRANDI, "spese_600": C_600, "spese_indice": K.C_INDICE, "tassa": K.TASSA}
    with f.open("a", newline="", encoding="utf-8") as g:
        w = csv.writer(g)
        if nuovo: w.writerow(["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "impronta_regole", "impronta_codice", "seme", "giorni", "operazioni", "misure", "esito", "note"])
        w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), "206", v, json.dumps(par), hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10], "1 giorno (eventi)",
                    regole, codice, SEME if "caso" in v else "nessuno", mis.get("giorni", ""), mis.get("operazioni", ""),
                    json.dumps({k: (round(float(x), 5) if isinstance(x, (float, np.floating)) else x) for k, x in mis.items()}), esito, note])


def per_trimestre(t, c, cal):
    """Media per operazione ed errore raggruppato per trimestre d'ingresso."""
    q = cal[t.e].to_period("Q").astype(str); x = t[c] - t[c].mean(); g = x.groupby(q).sum(); n, G = len(t), len(g)
    es = float(np.sqrt(G / (G - 1) * (g ** 2).sum()) / n)
    return dict(n=n, media=float(t[c].mean()), errore=es, t=float(t[c].mean() / es), trimestri=G, mediana=float(t[c].median()), vinte=float((t[c] > 0).mean()))


def corri():
    try:
        carica(); L = lista(); cal = T["cal"]; spy, iwm = rend_indice("SPY"), rend_indice("IWM")
        sims = corsa(L); alte = corsa(L, moltiplica=2.0)
        for s in sims.values(): vault.controlla_serie(s[0])
        M = valuta(sims, alte, spy)
        M30 = valuta(corsa(L, taglio=0.30), corsa(L, moltiplica=2.0, taglio=0.30), spy)
        MI = valuta(corsa(L, "IWM"), corsa(L, "IWM", moltiplica=2.0), iwm)
    except Exception:
        for v in VERSIONI: registra(v, {}, "FALLITA", traceback.format_exc(limit=4).replace("\n", " | ")[:500])
        raise
    for v in VERSIONI:
        r = M[v]; registra(v, r, ("passa 1-5" if r["passa"] else "non passa") if v == "V0" else "solo riportata", "condizioni " + "".join(str(int(r[f"c{i}"])) for i in range(1, 6)))
        registra(f"{v} accanto: cancellati -30%", M30[v], "accanto", "non è una versione"); registra(f"{v} accanto: IWM", MI[v], "accanto", "non è una versione")
    extra = {}
    for v, (x, a, o, _) in sims.items():
        ts, ti = K.operazioni(o, T["P"], T["SPY"]), K.operazioni(o, T["P"], T["IWM"])
        ts = ts.assign(oltre_iwm_prima=ti.prima, oltre_iwm_dopo=ti.dopo, entrata=[str(cal[i].date()) for i in ts.e], uscita=[str(cal[i].date()) for i in ts.x])
        ts.drop(columns=["col", "n"]).to_csv(RIS / f"operazioni_{v}.csv", index=False)
        extra[v] = dict(**{n: per_trimestre(ts, c, cal) for n, c in (("spy_prima", "prima"), ("spy_dopo", "dopo"), ("iwm_prima", "oltre_iwm_prima"), ("iwm_dopo", "oltre_iwm_dopo"), ("titolo", "titolo"))},
                        per_anno={int(k): dict(n=len(g), spy_dopo=float(g.dopo.mean()), iwm_dopo=float(g.oltre_iwm_dopo.mean())) for k, g in ts.groupby(cal[ts.e].year)},
                        sparite=int(ts.sparito.sum()), sparite_cancellate=int((ts.sparito & ts.cancellato).sum()), aperte_al_31_12_2024=int((~ts.chiusa).sum()),
                        giorni_con_oltre_25=float((a > 25).mean()), quota_titoli_media=float(np.minimum(a * K.PESO_MAX, 1).mean()), aperti_per_anno={int(k): float(g.mean()) for k, g in a.groupby(a.index.year)})
    anni = pd.DataFrame({v: s[0].groupby(s[0].index.year).apply(comp) for v, s in sims.items()} | {"SPY": spy.groupby(spy.index.year).apply(comp), "IWM": iwm.groupby(iwm.index.year).apply(comp)})
    disc = pd.DataFrame({v: s[0].groupby(s[0].index.year).apply(discesa) for v, s in sims.items()} | {"SPY": spy.groupby(spy.index.year).apply(discesa), "IWM": iwm.groupby(iwm.index.year).apply(discesa)})
    anni.to_csv(RIS / "anni.csv"); disc.to_csv(RIS / "discesa_per_anno.csv")
    serie = pd.DataFrame({v: s[0] for v, s in sims.items()} | {f"{v}_aperti": s[1] for v, s in sims.items()} | {"SPY": spy, "IWM": iwm, "contanti": T["cont"].iloc[T["i0"]:]})
    vault.controlla_serie(serie); serie.to_csv(RIS / "serie.csv.gz")
    json.dump(dict(versioni=M, cancellati_meno_30=M30, iwm=MI, operazioni=extra, eventi_ammessi=len(L), titoli_in_tavola=len(T["col"])), open(RIS / "misure.json", "w"), indent=1, default=float)
    print(pd.DataFrame(M).T[["annuo", "annuo_base", "discesa", "discesa_base", "anni_sopra", "prob_sharpe_con_sconto", "prob_differenza_con_sconto", "annuo_alte", "in_piu_senza_2020_2021", "c1", "c2", "c3", "c4", "c5"]].to_string(), flush=True)

    from stock.ricerca.prova_184.scarica import moduli
    insider = set(moduli().sim); fondo = np.array([s in insider for s in T["col"]])
    T["L"], T["fondo"] = L, fondo
    for simile, nome in ((False, "rimescolati"), (True, "rimescolati_simili")):
        with Pool(3) as p: R = p.map(un_giro, [(k, simile) for k in range(1, GIRI + 1)], chunksize=2)
        R = pd.DataFrame(R); R.to_csv(RIS / f"{nome}.csv", index=False)
        for r in R.to_dict("records"):
            registra(f"V0 a caso {'con rendimento simile ' if simile else ''}giro {r['giro']}", r, "passa 1-5" if r["passa"] else "non passa", "controllo a caso, non è una versione")
        print(nome, "che passano 1-5:", int(R.passa.sum()), "su", len(R), "| annuo medio", round(R.annuo.mean(), 4), "95° centile", round(R.annuo.quantile(0.95), 4),
              "| V0", round(M["V0"]["annuo"], 4), "supera il", round(float((R.annuo < M["V0"]["annuo"]).mean()), 3), "| eventi medi", round(R.eventi.mean(), 1), flush=True)


if __name__ == "__main__":
    {"corri": corri}[sys.argv[1]]()
