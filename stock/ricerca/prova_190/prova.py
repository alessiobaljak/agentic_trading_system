"""Prova 190 (REGOLE.md, AMBIGUITA.md): le 4 versioni, l'esame, la lettura 1-5 e i 20 rimescolati. Solo fino al 31/12/2024.
Dal 26/12/2026 è la 190 bis (REGOLE_BIS.md): niente minimo di eventi e scarto dei simboli riusati.
Uso: python3 -m stock.ricerca.prova_190.prova scarto | corri"""
import csv, glob, hashlib, json, re, sys, traceback
from datetime import datetime, timezone
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import dati_comuni as dc, vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.rettifiche import correggi
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_184.scarica import moduli
from stock.ricerca.prova_190 import conto as K, eventi as V
from stock.ricerca.prova_190.scarica import D

QUI = Path(__file__).parent; RIS = QUI / "risultati"
VERSIONI = {"V0": dict(grandi=False, H=10), "V1": dict(grandi=False, H=5), "V2": dict(grandi=False, H=21), "V3": dict(grandi=True, H=10)}
GIRI, SEME, BLOCCO_GRANDE = 20, 190000, 5.0


def _uno(s):
    return s, V.leggi(s, "raw"), V.leggi(s, "all")


def dati(ev):
    """Tavole sedute x titoli per gli eventi e per le società da cui pescare nei rimescolati."""
    cal = V.calendario(); ok = ev[ev.stato == "ok"]
    casa = {re.search(r"alpaca_(.+)_1Day_2015-01-01_2024-12-31_all", f).group(1) for f in glob.glob(str(dc.DATI / "alpaca_*_1Day_2015-01-01_2024-12-31_all.csv.gz"))}
    nomi = sorted(((casa & set(moduli().sim)) | set(ok.simbolo)) - {"SPY"})
    n = len(cal); O = np.full((n, len(nomi)), np.nan, "float32"); Cl = O.copy(); CR = O.copy(); VR = O.copy(); col = {}
    with Pool(3) as p:
        for s, raw, adj in p.imap(_uno, nomi, chunksize=20):
            if raw is None or adj is None: continue
            j = len(col); col[s] = j; a = adj.reindex(cal); r = raw.reindex(cal)
            O[:, j], Cl[:, j], CR[:, j], VR[:, j] = a.Open, a.Close, r.Close, r.Volume
    nomi = list(col); O, Cl, CR, VR = (x[:, :len(nomi)] for x in (O, Cl, CR, VR))
    S = V.leggi("SPY", "all").Close.reindex(cal)
    Ct, Ot = (pd.DataFrame(x, index=cal, columns=nomi, dtype="float64") for x in (Cl, O))
    Ct, Ot = correggi(Ct, Ot, mercato=S.pct_change())
    B = Ct.notna().to_numpy() & (Ct.to_numpy() > 0); P = Ct.where(Ct > 0).ffill().to_numpy()
    mediana = pd.DataFrame((CR * VR).astype("float64")).rolling(V.SEDUTE_MEDIANA).median().shift(1).to_numpy()
    prima = pd.DataFrame(CR).shift(1).to_numpy()
    univ = (prima >= V.MIN_PREZZO) & (mediana >= V.MIN_SCAMBI)
    return cal, S.to_numpy(float), P, B, mediana, univ, col


BASSO, ALTO = 0.85, 1.15


def scarto(ev):
    """REGOLE_BIS punto 2: via gli eventi con prezzo di vendita / chiusura grezza precedente fuori da 0,85-1,15 o illeggibile."""
    ok = ev.stato == "ok"
    r = pd.to_numeric(ev.prezzo, errors="coerce") / ev.chiusura_prima
    fuori = ok & ~((r >= BASSO) & (r <= ALTO))
    ev = ev.assign(vendita_su_chiusura=r.round(4))
    ev.loc[fuori, "stato"] = "simbolo riusato"
    return ev, ev[fuori]


def leggi_eventi():
    return pd.read_csv(D / "eventi.csv", keep_default_na=False, na_values={"rapporto": [""], "mediana": [""], "chiusura_prima": [""]}, dtype={"simbolo": str})


def per_giorno(t, c):
    """Media per operazione ed errore standard raggruppando le operazioni dello stesso giorno di entrata."""
    x = t[c] - t[c].mean(); g = x.groupby(t.e).sum(); G, n = len(g), len(t)
    es = float(np.sqrt(G / (G - 1) * (g ** 2).sum()) / n)
    return dict(media=float(t[c].mean()), errore=es, t=float(t[c].mean() / es), giorni=G)


def lista(ev, col):
    ok = ev[ev.stato == "ok"]
    return [dict(e=int(r.e), col=col[r.simbolo], ordine=float(r.rapporto) if r.rapporto == r.rapporto else 0.0, grande=bool(r.rapporto >= BLOCCO_GRANDE),
                 mediana=float(r.mediana), acc=r.acc, simbolo=r.simbolo, anno=int(r.entrata[:4])) for r in ok.itertuples()]


def corsa(L, P, B, S, cal, costo=K.C_TITOLI):
    out = {}
    for v, p in VERSIONI.items():
        sel = [x for x in L if x["grande"] or not p["grandi"]]
        r, a, o = K.simula(sel, P, B, S, 0, p["H"], costo)
        out[v] = (pd.Series(r, index=cal), pd.Series(a, index=cal), o)
    return out


def comp(x): return float((1 + x).prod() - 1)


def annuo(x): return float((1 + comp(x)) ** (252 / len(x)) - 1)


def discesa(x):
    q = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x, float))])
    return float((q / np.maximum.accumulate(q) - 1).min())


def valuta(sims, alte, spy_r, cont) -> dict:
    sh = [E.sharpe(x - cont) for x, _, _ in sims.values()]
    diff = {v: x - spy_r for v, (x, _, _) in sims.items()}
    sh_d = [E.sharpe(d) for d in diff.values()]
    out = {}
    for v, (x, aperti, oper) in sims.items():
        ex = E.esame(x, spy_r, contanti=cont, sharpe_versioni=sh, n_versioni=4)
        ed = E.esame(diff[v], sharpe_versioni=sh_d, n_versioni=4)
        m, iv = ex["misure"], ex["in_vigore"]
        dentro = [z for z in sh if abs(z * np.sqrt(len(x) / 252)) <= 3]; dentro = dentro if len(dentro) >= 2 else sh
        sh_spy = ex["confronto_spy"]["misure"]["sharpe"]
        p_a = E.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=sh_spy + C.soglia_sharpe(dentro, 4))
        anni = x.groupby(x.index.year).apply(comp) - spy_r.groupby(spy_r.index.year).apply(comp)
        no20 = x.index.year != 2020
        tutto, senza = annuo(x) - annuo(spy_r), annuo(x[no20]) - annuo(spy_r[no20])
        xa = alte[v][0]
        r = dict(annuo=annuo(x), annuo_spy=annuo(spy_r), discesa=discesa(x), discesa_spy=discesa(spy_r), annuo_in_piu=tutto, anni_sopra=int((anni > 0).sum()),
                 prob_sharpe_con_sconto=p_a, prob_sharpe_senza_sconto=ex["confronto_spy"]["probabilita_di_battere_lo_spy"],
                 prob_differenza_con_sconto=ed["esame"]["sconto"]["probabilita"], annuo_alte=annuo(xa), discesa_alte=discesa(xa), in_piu_senza_2020=senza,
                 sharpe_oltre_contanti=m["sharpe"], sharpe_spy=sh_spy, t_robusto=iv["t_robusto"], t_differenza=ed["in_vigore"]["t_robusto"],
                 beta=float(np.cov(x, spy_r)[0, 1] / spy_r.var()), aperti_medi=float(aperti.mean()), aperti_max=int(aperti.max()), operazioni=len(oper), giorni=len(x),
                 esame_intero_passa=ex["esame"]["passa_esame_e_confronto"], motivi_esame="; ".join(ex["esame"]["motivi"]))
        r["c1"] = bool(r["annuo"] > r["annuo_spy"] and abs(r["discesa"]) <= abs(r["discesa_spy"]) + 1e-9)
        r["c2"] = bool(r["anni_sopra"] >= 6)
        r["c3"] = bool(min(r["prob_sharpe_con_sconto"], r["prob_differenza_con_sconto"]) >= 0.80)
        r["c4"] = bool(r["annuo_alte"] > r["annuo_spy"] and abs(r["discesa_alte"]) <= abs(r["discesa_spy"]) + 1e-9)
        r["c5"] = bool(tutto > 0 and senza >= tutto / 2)
        r["passa"] = all(r[f"c{i}"] for i in range(1, 6))
        out[v] = r
    return out


def rimescola(L, k, B, mediana, univ):
    rng = np.random.default_rng(SEME + k); out = []; cache = {}
    for x in L:
        e = x["e"]
        if e not in cache:
            idx = np.flatnonzero(univ[e] & B[e]); m = mediana[e, idx]
            tagli = np.quantile(mediana[e, np.flatnonzero(univ[e])], [0.2, 0.4, 0.6, 0.8])
            cache[e] = (idx, np.searchsorted(tagli, m, "right"), tagli)
        idx, q, tagli = cache[e]
        scelta = idx[(q == np.searchsorted(tagli, x["mediana"], "right")) & (idx != x["col"])]
        if len(scelta): out.append(dict(x, col=int(rng.choice(scelta))))
    return out


def registra(v, mis, esito, note):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    codice = hashlib.sha1(b"".join((QUI / n).read_bytes() for n in ("scarica.py", "classifica.py", "eventi.py", "conto.py", "prova.py"))).hexdigest()[:10]
    regole = hashlib.sha1((QUI / "REGOLE.md").read_bytes() + (QUI / "REGOLE_BIS.md").read_bytes()).hexdigest()[:10]
    par = {**VERSIONI.get(v, {}), "peso": K.PESO, "posti": K.POSTI, "spese_titoli": K.C_TITOLI, "spese_spy": K.C_SPY, "vendita_su_chiusura": [BASSO, ALTO]}
    with f.open("a", newline="", encoding="utf-8") as g:
        w = csv.writer(g)
        if nuovo: w.writerow(["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "impronta_regole", "impronta_codice", "seme", "giorni", "operazioni", "misure", "esito", "note"])
        w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), "190bis", v, json.dumps(par), hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10], "1 giorno (eventi)",
                    regole, codice, SEME if v.startswith("rimescolati") else "nessuno", mis.get("giorni", ""), mis.get("operazioni", ""),
                    json.dumps({k: (round(float(x), 5) if isinstance(x, (float, np.floating)) else x) for k, x in mis.items()}), esito, note])


def corri():
    RIS.mkdir(exist_ok=True)
    try:
        ev, _ = scarto(leggi_eventi())
        cal, S, P, B, mediana, univ, col = dati(ev)
        assert cal.max() <= vault.FINE_SVILUPPO
        spy_r = pd.Series(S, index=cal).pct_change().fillna(0.0); cont = contanti_giornalieri(cal)
        L = lista(ev, col)
        sims = corsa(L, P, B, S, cal); alte = corsa(L, P, B, S, cal, K.C_ALTA)
        for x, _, _ in sims.values(): vault.controlla_serie(x)
        M = valuta(sims, alte, spy_r, cont)
    except Exception:
        for v in VERSIONI: registra(v, {}, "FALLITA", traceback.format_exc(limit=4).replace("\n", " | ")[:500])
        raise
    for v, r in M.items():
        registra(v, r, ("passa 1-5" if r["passa"] else "non passa") if v == "V0" else "solo riportata", "condizioni " + "".join(str(int(r[f"c{i}"])) for i in range(1, 6)))
    extra = {}
    for v, (x, a, o) in sims.items():
        t = K.operazioni(o, P, S); t["entrata"] = [str(cal[i].date()) for i in t.e]; t["uscita"] = [str(cal[i].date()) for i in t.x]
        t.drop(columns=["col", "e", "x"]).to_csv(RIS / f"operazioni_{v}.csv", index=False)
        def riga(g): return dict(n=len(g), **{f"{c}_{k}": float(f(g[c])) for c in ("prima", "dopo", "dopo_con_spy") for k, f in (("media", np.mean), ("mediana", np.median), ("vinte", lambda z: (z > 0).mean()))})
        extra[v] = dict(tutte=riga(t), per_anno={int(a_): riga(g) for a_, g in t.groupby("anno")}, con_errore={c: per_giorno(t, c) for c in ("prima", "dopo", "dopo_con_spy")},
                        capitale_medio=float(a.mean() * K.PESO), capitale_max=float(a.max() * K.PESO), giorni_senza_posizioni=float((a == 0).mean()))
    anni = pd.DataFrame({v: x.groupby(x.index.year).apply(comp) for v, (x, _, _) in sims.items()} | {"SPY": spy_r.groupby(spy_r.index.year).apply(comp)})
    disc = pd.DataFrame({v: x.groupby(x.index.year).apply(discesa) for v, (x, _, _) in sims.items()} | {"SPY": spy_r.groupby(spy_r.index.year).apply(discesa)})
    anni.to_csv(RIS / "anni.csv"); disc.to_csv(RIS / "discesa_per_anno.csv")
    serie = pd.DataFrame({v: x for v, (x, _, _) in sims.items()} | {f"{v}_aperti": a for v, (_, a, _) in sims.items()} | {"SPY": spy_r, "contanti": cont})
    vault.controlla_serie(serie); serie.to_csv(RIS / "serie.csv.gz")
    R = []
    for k in range(1, GIRI + 1):
        LR = rimescola(L, k, B, mediana, univ)
        m = valuta(corsa(LR, P, B, S, cal), corsa(LR, P, B, S, cal, K.C_ALTA), spy_r, cont)["V0"]
        R.append(dict(giro=k, **{c: m[c] for c in ("annuo", "discesa", "annuo_in_piu", "anni_sopra", "prob_sharpe_con_sconto", "prob_differenza_con_sconto", "c1", "c2", "c3", "c4", "c5", "passa", "operazioni")}))
        registra(f"rimescolati_{k}", m, "passa 1-5" if m["passa"] else "non passa", "controllo a caso, non è una versione")
    R = pd.DataFrame(R); R.to_csv(RIS / "rimescolati.csv", index=False)
    json.dump(dict(versioni=M, operazioni=extra, titoli_in_tavola=len(col), universo_medio=float(univ[20:].sum(1).mean())), open(RIS / "misure.json", "w"), indent=1, default=float)
    print(pd.DataFrame(M).T[["annuo", "annuo_spy", "discesa", "discesa_spy", "anni_sopra", "prob_sharpe_con_sconto", "prob_differenza_con_sconto", "annuo_alte", "c1", "c2", "c3", "c4", "c5"]].to_string())
    print("rimescolati che passano", int(R.passa.sum()), "su", len(R), "| annuo medio", round(R.annuo.mean(), 4))


def conta_scarto():
    RIS.mkdir(exist_ok=True)
    ev = leggi_eventi(); n = int((ev.stato == "ok").sum()); nuovo, via = scarto(ev)
    via[["nome", "simbolo", "entrata", "prezzo", "chiusura_prima", "vendita_su_chiusura", "acc"]].to_csv(RIS / "scartati_simbolo_riusato.csv", index=False)
    resto = int((nuovo.stato == "ok").sum()); senza = int(ev.stato.isin(["senza simbolo", "senza prezzi", "senza barra di entrata"]).sum())
    print("eventi nell'universo", n, "scartati", len(via), "restano", resto, "| copertura prima", round(n / (n + senza), 4), "se gli scartati fossero senza prezzo", round(resto / (n + senza), 4))
    print("per anno", nuovo[nuovo.stato == "ok"].entrata.str[:4].value_counts().sort_index().to_dict())
    print(via[["simbolo", "entrata", "prezzo", "chiusura_prima", "vendita_su_chiusura"]].to_string(index=False))


if __name__ == "__main__":
    {"scarto": conta_scarto, "corri": corri}[sys.argv[1]]()
