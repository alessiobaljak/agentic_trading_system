"""Prova 200 (REGOLE.md, AMBIGUITA.md). Uso: python3 -m stock.ricerca.prova_200.prova controlli | scarto | corri"""
import json, sys, traceback
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_200 import base as K, dati

QUI = Path(__file__).parent; RIS = QUI / "risultati"
VERSIONI = {"V0": dict(sotto=0.02, H=10), "V1": dict(sotto=0.01, H=10), "V2": dict(sotto=0.04, H=10), "V3": dict(sotto=0.02, H=5)}
ORDINE, QUANTI, TETTO, C_ASTA, C_ALTA, SEME, GIRI = 500.0, 20, 10000.0, 0.0005, 0.003, 200, 200


def sedute_del_mese(T):
    s = pd.Series(range(len(T.cal)), index=T.cal)[T.i0:]
    return [g.to_numpy() for _, g in s.groupby([s.index.year, s.index.month])]


def ammessi(T, t):
    p = T.prima[t]
    ok = np.isfinite(p) & (p >= 15) & (p <= 30) & (T.storia_prima[t] >= 60) & (np.nan_to_num(T.med[t]) >= 50000)
    return np.flatnonzero(ok)


def scelti(T, t):
    return sorted(ammessi(T, t), key=lambda j: (T.med[t, j], T.sim[j]))[:QUANTI]


def limite(T, t, j, sotto):
    return float(np.floor((T.prima[t, j] - T.DIV[t, j]) * (1 - sotto) * 100 + 1e-7) / 100)


def ordini(T, giorni, sotto):
    """Ordini mandati nelle sedute `giorni` e quelli eseguiti (solo prezzi e quantità dell'asta di quel giorno)."""
    mandati, eseguiti = [], {}
    for t in giorni:
        for j in scelti(T, t):
            lim = limite(T, t, j, sotto); q = int(ORDINE // lim); px = T.AP[t, j]
            ok = bool(q > 0 and np.isfinite(px) and px <= lim - 0.01 + 1e-9 and T.AQ[t, j] >= 10 * q)
            mandati.append((t, j, lim, q, ok))
            if ok: eseguiti.setdefault(t, []).append((int(j), float(px), int(j), 0, dict(limite=lim, quote_ordine=q)))
    return mandati, eseguiti


def corsa(T, es, H, h, alte=False):
    if alte: compra, vendi = (lambda p, a: p * (1 + C_ALTA)), (lambda p, a: p * (1 - C_ALTA))
    else: compra, vendi = (lambda p, a: p * (1 + C_ASTA)), (lambda p, a: p * (1 - (C_ASTA if a else h)))
    return K.simula(T, es, H, lambda val, pagato, prezzo, d: d["quote_ordine"], compra, vendi, tetto=TETTO)


def tutte(T, giorni, h):
    sims, alte, cache = {}, {}, {}
    for v, p in VERSIONI.items():
        es = cache.setdefault(p["sotto"], ordini(T, giorni, p["sotto"]))[1]
        sims[v] = corsa(T, es, p["H"], h); alte[v] = corsa(T, es, p["H"], h, True)
    return sims, alte


def controlli():
    RIS.mkdir(exist_ok=True); T = K.Tavola(); M = sedute_del_mese(T); ultime = [m[-1] for m in M]; nomi = dati.candidati().set_index("simbolo").nome
    out = {}
    mai = sorted({int(j) for t in ultime for j in ammessi(T, t)}, key=lambda j: T.sim[j]); rng = np.random.default_rng(SEME)
    c1 = pd.DataFrame([dict(sim=T.sim[j], nome=nomi.get(T.sim[j], ""), chiusura_mediana=float(np.nanmedian(T.C[:, j]))) for j in rng.choice(mai, 30, replace=False)]); c1.to_csv(RIS / "controllo1.csv", index=False)
    out["titoli_in_tavola"] = len(T.sim); out["titoli_mai_ammessi_a_fine_mese"] = len(mai)
    # 2: la spinta (solo quantità)
    R = []
    for m in M:
        u, d = m[-1], m[9]; anno = T.cal[u].year; ordinati = set(scelti(T, u))
        for j in ammessi(T, u): R.append((anno, T.AQ[u, j], T.AQ[d, j], j in ordinati))
    R = pd.DataFrame(R, columns=["anno", "ultima", "decima", "ordinato"])
    for nome, x in (("dal_2020", R[R.anno >= 2020]), ("2017_2019", R[R.anno < 2020])):
        a = x[(x.ultima > 0) & (x.decima > 0)]; o = x[x.ordinato]
        out[f"spinta_{nome}"] = dict(coppie_con_due_aste=len(a), mediana_ultima=float(a.ultima.median()), mediana_decima=float(a.decima.median()), rapporto=float(a.ultima.median() / a.decima.median()),
                                     coppie_tutte=len(x), asta_ultima_quota=float((x.ultima > 0).mean()), asta_decima_quota=float((x.decima > 0).mean()), mediana_con_zeri=[float(x.ultima.median()), float(x.decima.median())],
                                     ordinati=len(o), ordinati_con_asta=[int((o.ultima > 0).sum()), int((o.decima > 0).sum())], ordinati_mediana_con_zeri=[float(o.ultima.median()), float(o.decima.median())],
                                     ordinati_due_aste=[int(((o.ultima > 0) & (o.decima > 0)).sum()), float(o[(o.ultima > 0) & (o.decima > 0)].ultima.median()), float(o[(o.ultima > 0) & (o.decima > 0)].decima.median())])
    # 3: conteggi e salti
    mandati, es = ordini(T, ultime, VERSIONI["V0"]["sotto"])
    per = pd.DataFrame([(T.cal[t].year, ok, np.isfinite(T.AP[t, j])) for t, j, _, _, ok in mandati], columns=["anno", "eseguito", "con_asta"])
    out["per_anno"] = {int(a): dict(ammessi_medi=float(np.mean([len(ammessi(T, t)) for t in ultime if T.cal[t].year == a])), ordini=len(g), con_asta=int(g.con_asta.sum()), eseguiti=int(g.eseguito.sum())) for a, g in per.groupby("anno")}
    out["eseguiti_V0"] = int(per.eseguito.sum()); out["cedole_nel_giorno_ordine"] = int(sum(T.DIV[t, j] > 0 for t, j, *_ in mandati))
    col = sorted({int(j) for _, j, *_ in mandati}); J = []
    for j in col:
        idx = np.flatnonzero(T.B[:, j])
        for k in range(1, len(idx)):
            a, b = idx[k - 1], idx[k]
            if b - a - 1 > 20: continue
            r = T.C[b, j] / T.C[a, j] - 1
            if abs(r) > 0.30:
                dopo = idx[k + 1:k + 6]; J.append(dict(sim=T.sim[j], giorno=str(T.cal[b].date()), prima=float(T.C[a, j]), dopo=float(T.C[b, j]), salto=float(r), quantita=float(T.V[b, j]), asta=float(T.AP[b, j]),
                                                     poi=";".join(f"{T.C[i, j]:.2f}" for i in dopo), tiene=bool(len(dopo) == 0 or abs(T.C[dopo[-1], j] / T.C[b, j] - 1) < abs(T.C[a, j] / T.C[b, j] - 1) / 2),
                                                     crollo_2020=bool(pd.Timestamp("2020-02-20") <= T.cal[b] <= pd.Timestamp("2020-04-30")), cedola=float(T.DIV[b, j])))
    J = pd.DataFrame(J); J.to_csv(RIS / "salti.csv", index=False)
    out["serie_con_ordini"] = len(col); out["salti"] = len(J); out["salti_2020"] = int(J.crollo_2020.sum()) if len(J) else 0; out["salti_fuori_2020_che_rientrano"] = int((~J.crollo_2020 & ~J.tiene).sum()) if len(J) else 0
    out["data_massima"] = str(T.cal.max().date())
    c = K.cedole(); out["cedole"] = dict(totale=len(c), da_alpaca=int((c.fonte == "alpaca").sum()), solo_yahoo=int((c.fonte == "yahoo").sum()), titoli_senza=int(len(set(T.sim) - set(c.sim))))
    # cedole mancanti: trimestri interi senza stacco dentro la storia di un titolo che ne ha
    att = man = 0
    for j, s in enumerate(T.sim):
        g = c[c.sim == s].g.sort_values(); b = np.flatnonzero(T.B[:, j])
        if not len(b): continue
        anni = (T.cal[b[-1]] - T.cal[b[0]]).days / 365.25
        passo = g.diff().dt.days.median() if len(g) > 2 else 91
        n_att = int(anni * 365.25 / (30.4 if passo < 45 else 91.3)); att += n_att; man += max(0, n_att - int(((g >= T.cal[b[0]]) & (g <= T.cal[b[-1]])).sum()))
    out["cedole_attese_stima"] = att; out["cedole_mancanti_stima"] = man
    json.dump(out, open(RIS / "controlli.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "per_anno"}, indent=None))
    for a, v in out["per_anno"].items(): print(a, v)


def scarto():
    T = K.Tavola(); ultime = [m[-1] for m in sedute_del_mese(T)]; casi = []
    for v, p in VERSIONI.items():
        for t, L in ordini(T, ultime, p["sotto"])[1].items():
            for j, *_ in L:
                x, forzata, aperta = T.uscita(t, j, p["H"])
                if not forzata and not aperta: casi.append((j, int(x)))
    d = K.mezzo_scarto(T, casi, SEME); d.to_csv(RIS / "scarto_casi.csv", index=False)
    m = float(d.mezzo.median()); h = max(m, 0.0025)
    json.dump(dict(casi_possibili=len(set(casi)), estratti=len(d), con_quotazione=int(d.mezzo.notna().sum()), mediana=m, media=float(d.mezzo.mean()), quartili=[float(d.mezzo.quantile(.25)), float(d.mezzo.quantile(.75))], usato=h), open(RIS / "scarto.json", "w"), indent=1)
    print(open(RIS / "scarto.json").read())


def corri():
    try:
        T = K.Tavola(); h = json.load(open(RIS / "scarto.json"))["usato"]; M = sedute_del_mese(T); ultime = [m[-1] for m in M]
        idx = T.cal[T.i0:]; spy_r = (pd.Series(T.spy, index=T.cal).pct_change()).loc[idx]; cont = contanti_giornalieri(idx)
        sims, alte = tutte(T, ultime, h)
        for s in sims.values(): vault.controlla_serie(s[0])
        Mis, sh, sh_d = K.valuta(sims, alte, spy_r, cont, 4)
        calmo = tutte(T, [m[9] for m in M], h)[0]
    except Exception:
        for v, p in VERSIONI.items(): K.registra(QUI, "200", v, p, {}, "FALLITA", traceback.format_exc(limit=4).replace("\n", " | ")[:500])
        raise
    extra = {}
    for v, s in sims.items():
        t = K.tabella_operazioni(T, s[3]); t.to_csv(RIS / f"operazioni_{v}.csv", index=False)
        tc = K.tabella_operazioni(T, calmo[v][3]); tc.to_csv(RIS / f"operazioni_calmo_{v}.csv", index=False)
        extra[v] = dict(sopra_pff=K.con_errore(t, "sopra_pff"), netto=K.con_errore(t, "netto"), netto_medio_mediana=float(t.netto.median()), vinte=float((t.netto > 0).mean()), sopra_pff_mediana=float(t.sopra_pff.median()),
                        calmo_sopra_pff=K.con_errore(tc, "sopra_pff") if len(tc) else None, calmo_operazioni=len(tc), per_anno={a: dict(n=len(g), sopra_pff=float(g.sopra_pff.mean()), netto=float(g.netto.mean()), dollari=float(g.dollari.sum())) for a, g in t.groupby(t.entrata.str[:4])},
                        aperte=sum(p["aperta"] for p in s[3]), forzate=int(t.forzata.sum()), uscite_senza_asta=int((~t.asta_uscita).sum()), cedole_incassate=int((t.cedole > 0).sum()), dollari=float(t.dollari.sum()), interessi=float(t.interesse.sum()),
                        spesa_media=float(t.spesa_dollari.mean()))
    for v, r in Mis.items():
        r["sopra_pff"] = extra[v]["sopra_pff"]["media"]; r["sopra_pff_errore"] = extra[v]["sopra_pff"]["errore"]
        calmo_m = extra[v]["calmo_sopra_pff"]; r["sopra_pff_calmo"] = calmo_m["media"] if calmo_m else float("nan")
        r["c6"] = bool(r["sopra_pff"] > 0 and calmo_m is not None and r["sopra_pff"] > r["sopra_pff_calmo"])
        r["passa"] = all(r[f"c{i}"] for i in range(1, 7))
        K.registra(QUI, "200", v, dict(VERSIONI[v], mezzo_scarto=h, ordine=ORDINE, quanti=QUANTI), r, ("passa" if r["passa"] else "non passa") if v == "V0" else "solo riportata", "condizioni 1-6 " + "".join(str(int(r[f"c{i}"])) for i in range(1, 7)))
    anni = pd.DataFrame({v: s[0].groupby(idx.year).apply(K.comp) for v, s in sims.items()} | {"SPY": spy_r.groupby(idx.year).apply(K.comp)})
    anni.to_csv(RIS / "anni.csv")
    serie = pd.DataFrame({v: s[0] for v, s in sims.items()} | {f"{v}_gamba": s[1] for v, s in sims.items()} | {"SPY": spy_r, "contanti": cont}); vault.controlla_serie(serie); serie.to_csv(RIS / "serie.csv.gz")
    intero = E.esame(sims["V0"][0], spy_r, contanti=cont, sharpe_versioni=sh, n_versioni=4)
    json.dump(dict(versioni=Mis, operazioni=extra, esame_V0=intero, sharpe=sh, sharpe_differenze=sh_d), open(RIS / "misure.json", "w"), indent=1, default=float)
    rng = np.random.default_rng(SEME); Z = []
    for k in range(1, GIRI + 1):
        giorni = [int(rng.choice(m)) for m in M]
        s, a = tutte(T, giorni, h); m = K.valuta(s, a, spy_r, cont, 4)[0]["V0"]
        m["passa_1_5"] = all(m[f"c{i}"] for i in range(1, 6))
        Z.append(dict(giro=k, **{c: m[c] for c in ("annuo", "discesa", "annuo_in_piu", "anni_sopra", "prob_sharpe_con_sconto", "prob_differenza_con_sconto", "c1", "c2", "c3", "c4", "c5", "passa_1_5", "operazioni")}))
        K.registra(QUI, "200", f"rimescolati_{k}", dict(VERSIONI["V0"], seduta="a caso nel mese"), m, "passa 1-5" if m["passa_1_5"] else "non passa 1-5", "controllo a caso, non è una versione", SEME)
    Z = pd.DataFrame(Z); Z.to_csv(RIS / "rimescolati.csv", index=False)
    r = dict(giri=len(Z), passano=int(Z.passa_1_5.sum()), annuo_medio=float(Z.annuo.mean()), annuo_95=float(Z.annuo.quantile(.95)), annuo_V0=Mis["V0"]["annuo"], giri_sopra_V0=int((Z.annuo >= Mis["V0"]["annuo"]).sum()), operazioni_medie=float(Z.operazioni.mean()))
    json.dump(r, open(RIS / "rimescolati.json", "w"), indent=1)
    print(pd.DataFrame(Mis).T[["annuo", "annuo_spy", "discesa", "discesa_spy", "anni_sopra", "prob_sharpe_con_sconto", "prob_differenza_con_sconto", "annuo_alte", "c1", "c2", "c3", "c4", "c5", "c6"]].to_string())
    print(r)


if __name__ == "__main__":
    RIS.mkdir(exist_ok=True)
    {"controlli": controlli, "scarto": scarto, "corri": corri}[sys.argv[1]]()
