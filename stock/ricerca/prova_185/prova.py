"""Prova 185: versioni, lettura scritta prima, 20 rimescolati. Regole: REGOLE.md; letture: AMBIGUITA.md.
Uso: python3 -W ignore -m stock.ricerca.prova_185.prova"""
import csv, datetime, hashlib, json
import numpy as np
import pandas as pd
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001.esame import esame, sharpe, GIORNI
from stock.ricerca.prova_185 import segnale as S

RIS = S.QUI / "risultati"
SEC, DEBITO, COSTO, SEME = 0.0000206, 0.0675, 0.0001, 185
VERSIONI = {"V0": (1.8, 0.8, True), "V1": (1.5, 1.0, True), "V2": (2.0, 1.0, True), "V3": (1.8, 0.8, False)}


def prezzo(s: str) -> tuple[pd.Series, int]:
    """Asta di chiusura corretta per le distribuzioni col rapporto all/raw della barra dello stesso giorno."""
    b = {a: pd.read_csv(S.DATI / f"barre_{s}_{a}.csv", parse_dates=["g"]).set_index("g").c for a in ("raw", "all")}
    a = pd.read_csv(S.DATI / f"aste_{s}.csv", parse_dates=["g"]).set_index("g").asta.reindex(b["raw"].index)
    strani = ((a / b["raw"] - 1).abs() > 0.05) | a.isna()
    # prezzo peggiore per chi e' lungo dove asta e barra distano oltre il 5% (trappola 72)
    a = a.where(~strani, np.fmin(a, b["raw"]))
    return a * b["all"] / b["raw"], int(strani.sum())


def conto(r: pd.Series, voluto: pd.Series, c: pd.Series, costo=COSTO) -> pd.DataFrame:
    """r = rendimento del fondo da chiusura a chiusura; voluto[g] = esposizione per il giorno g, ordinata alla chiusura di g-1.
    Si ordina solo quando il voluto cambia. r comincia un giorno prima del primo giorno di voluto."""
    idx = voluto.index
    giorni = (idx - r.index[r.index.get_indexer(idx) - 1]).days
    pos, cassa, prec, ultimo, righe = 0.0, 1.0, 1.0, None, []
    for g, w, nd in zip(idx, voluto.to_numpy(float), giorni):
        e0, spese, ordine = pos + cassa, 0.0, 0
        if ultimo is None or w != ultimo:
            e = e0
            for _ in range(40):
                nuovo = w * e
                spese = abs(nuovo - pos) * costo + max(pos - nuovo, 0.0) * SEC
                e = e0 - spese
            pos, cassa, ordine = w * e, e - w * e, 1
            ultimo = w
        peso = pos / (pos + cassa)
        interessi = cassa * c[g] if cassa > 0 else cassa * DEBITO / 360 * nd
        pos *= 1 + r[g]
        cassa += interessi
        e1 = pos + cassa
        righe.append((g, e1 / prec - 1, peso, spese / prec, ordine))
        prec = e1
    return pd.DataFrame(righe, columns=["g", "x", "peso", "spese", "ordine"]).set_index("g")


def costante(r: pd.Series, e: float, c: pd.Series) -> pd.Series:
    nd = (r.index - r.index.to_series().shift(1).fillna(r.index[0] - pd.Timedelta(days=1))).dt.days
    idx = r.index
    if e <= 1:
        return e * r + (1 - e) * c.reindex(idx)
    return e * r - (e - 1) * DEBITO / 360 * nd


def comp(x):
    return float((1 + x).prod() ** (GIORNI / len(x)) - 1)


def discesa(x):
    eq = np.concatenate([[1.0], np.cumprod(1 + x.to_numpy(float))])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def anni(x, y):
    return {int(a): float((1 + g).prod() - (1 + y[g.index]).prod()) for a, g in x.groupby(x.index.year)}


def voci(x: pd.Series, spy: pd.Series) -> dict:
    d = x - spy
    a = anni(x, spy)
    senza5 = float(d.drop(d.nlargest(5).index).mean() * GIORNI)
    return {"annuo": comp(x), "annuo_spy": comp(spy), "discesa": discesa(x), "discesa_spy": discesa(spy),
            "diff_composta": comp(x) - comp(spy), "anni_positivi": sum(v > 0 for v in a.values()), "anni": a, "diff_senza_5": senza5,
            "c1": bool(comp(x) > comp(spy) and discesa(x) >= discesa(spy)),
            "c2": bool(comp(x) - comp(spy) >= 0.01 and sum(v > 0 for v in a.values()) >= 4), "c4": bool(senza5 > 0)}


def carica():
    cal = S.calendario()
    D = pd.read_csv(S.DATI / "D.csv", parse_dates=["g"]).set_index("g")
    return cal, D


def calcola_D():
    from stock.ricerca.prova_185.controlli import prepara
    cal, div, fra, U, P, cik_m, pag = prepara()
    D = S.serie_D(pag, cal, U, P, cik_m, fra)
    vault.controlla_serie(D)
    D.to_csv(S.DATI / "D.csv")
    return D


def ricchi(D, cal, escludi=True, sopra=None):
    s = S.sopra_soglia(D.D) if sopra is None else sopra
    s = s[(s.index >= S.INIZIO) & (s.index <= S.FINE)]
    return s & ~S.ultime_tre(cal).reindex(s.index) if escludi else s


def main():
    RIS.mkdir(exist_ok=True)
    cal = S.calendario()
    D = calcola_D() if not (S.DATI / "D.csv").exists() else carica()[1]
    print("D: giorni", len(D), "valore universo mediano", f"{D.valore.median():.3g}", "titoli mediana", int(D.titoli.median()),
          "D massimo", f"{D.D.max():.4%}", "D mediano", f"{D.D.median():.4%}")
    p, strani = {}, {}
    for s in ("SPY", "QQQ", "IWM"):
        p[s], strani[s] = prezzo(s)
    R = {s: p[s].pct_change(fill_method=None) for s in p}
    idx = cal[(cal >= S.INIZIO) & (cal <= S.FINE)]
    r = R["SPY"].reindex(idx)
    assert r.notna().all()
    c = contanti_giornalieri(idx)
    rich = {True: ricchi(D, cal, True), False: ricchi(D, cal, False)}
    righe, serie = [], pd.DataFrame(index=idx)
    serie["D"], serie["ricco"], serie["spy"], serie["contanti"] = D.D.reindex(idx), rich[True].astype(int), r, c

    def versione(nome, fondo="SPY", costo=COSTO, sopra=None):
        hi, lo, es = VERSIONI[nome]
        flag = ricchi(D, cal, es, sopra)
        w = pd.Series(np.where(flag, hi, lo), index=idx)
        t = conto(R[fondo], w, c, costo)
        return t, costante(R[fondo].reindex(idx), float(t.peso.mean()), c)

    T = {n: versione(n) for n in VERSIONI}
    sh = [sharpe(T[n][0].x - c) for n in VERSIONI]
    out = {}
    for n, (t, k) in T.items():
        x = t.x
        serie[n], serie[n + "_costante"], serie[n + "_peso"] = x, k, t.peso
        v = voci(x, r)
        e_spy = esame(x, confronto=r, contanti=c, sharpe_versioni=sh, n_versioni=4)
        e_cost = esame(x, confronto=k, contanti=c, sharpe_versioni=sh, n_versioni=4)
        sd = [sharpe(T[m][0].x - T[m][1]) for m in VERSIONI]
        e_diff = esame(x - k, sharpe_versioni=sd, n_versioni=4)
        v.update(sharpe_oltre=sharpe(x - c), sharpe_spy=sharpe(r - c), peso_medio=float(t.peso.mean()), ordini=int(t.ordine.sum()),
                 spese_annue=float(t.spese.mean() * GIORNI), diff_cost=comp(x) - comp(k), anni_cost=anni(x, k),
                 t_diff_spy=esame(x - r, sharpe_versioni=[sharpe(T[m][0].x - r) for m in VERSIONI], n_versioni=4)["in_vigore"]["t_robusto"],
                 t_diff_cost=e_diff["in_vigore"]["t_robusto"], p_diff_sconto=e_diff["esame"]["sconto"]["probabilita"],
                 p_batte_cost=e_cost["confronto_spy"]["probabilita_di_battere_lo_spy"],
                 p_sconto_spy=e_spy["esame"]["sconto"]["probabilita"], p_batte_spy=e_spy["confronto_spy"]["probabilita_di_battere_lo_spy"],
                 t_robusto=e_spy["in_vigore"]["t_robusto"], motivi_esame=e_spy["esame"]["motivi"])
        v["c3"] = bool(v["p_diff_sconto"] >= 0.80 and v["p_batte_cost"] >= 0.80)
        v["passa"] = bool(v["c1"] and v["c2"] and v["c3"] and v["c4"])
        out[n] = v
        righe.append((n, "SPY", COSTO, "versione", v))
    for n in VERSIONI:
        for costo in (0.00005, 0.0002):
            t, _ = versione(n, costo=costo)
            righe.append((n, "SPY", costo, "altre spese", voci(t.x, r)))
    altri = {}
    for f in ("QQQ", "IWM"):
        t, k = versione("V0", fondo=f)
        altri[f] = voci(t.x, R[f].reindex(idx))
        altri[f]["diff_cost"] = comp(t.x) - comp(k)
        serie[f"V0_{f}"] = t.x
        righe.append(("V0", f, COSTO, "conferma", altri[f]))
    # rimescolati: la serie sopra soglia si sposta in cerchio dentro l'anno
    rng = np.random.default_rng(SEME)
    base = S.sopra_soglia(D.D).reindex(idx)
    misti = []
    for i in range(20):
        sp = base.copy()
        for a, g in base.groupby(base.index.year):
            k = int(rng.integers(5, len(g) - 4))
            sp.loc[g.index] = np.roll(g.to_numpy(), k)
        t, _ = versione("V0", sopra=sp)
        v = voci(t.x, r)
        misti.append(v)
        righe.append((f"rimescolato_{i + 1}", "SPY", COSTO, "rimescolato", v))
    dm = np.array([m["diff_composta"] for m in misti])
    mix = {"passano_1_2_4": int(sum(m["c1"] and m["c2"] and m["c4"] for m in misti)), "diff_mediana": float(np.median(dm)),
           "diff_p95": float(np.percentile(dm, 95)), "diff_min": float(dm.min()), "diff_max": float(dm.max()),
           "vero": out["V0"]["diff_composta"], "rimescolati_sopra_il_vero": int((dm >= out["V0"]["diff_composta"]).sum())}
    mix["vale"] = bool(mix["passano_1_2_4"] <= 1 and mix["vero"] > mix["diff_p95"])
    # informazioni
    fl = rich[True]
    mesi = pd.Series(idx, index=idx).groupby(idx.to_period("M"))
    primi = set(cal.to_series().groupby(cal.to_period("M")).first())
    meta = set(cal[cal.day >= 15].to_series().groupby(cal[cal.day >= 15].to_period("M")).first())
    info = {"giorni": len(idx), "ricchi": int(fl.sum()), "spy_ricchi_bp": float(r[fl].mean() * 1e4), "spy_altri_bp": float(r[~fl].mean() * 1e4),
            "ricchi_primo_del_mese": int(sum(g in primi for g in idx[fl])), "ricchi_meta_mese": int(sum(g in meta for g in idx[fl])),
            "blocchi": int((fl & ~fl.shift(1, fill_value=False)).sum()), "prezzi_strani": strani,
            "ricchi_per_anno": {int(a): int(g.sum()) for a, g in fl.groupby(fl.index.year)},
            "spy_ricchi_bp_per_anno": {int(a): round(float(g.mean() * 1e4), 1) for a, g in r[fl].groupby(r[fl].index.year)}}
    vault.controlla_serie(serie)
    serie.to_csv(RIS / "serie.csv.gz", index_label="data", float_format="%.8g")
    (RIS / "esito.json").write_text(json.dumps({"versioni": out, "altri": altri, "rimescolati": mix, "info": info}, indent=1))
    f = RIS / "varianti.csv"
    nuovo = not f.exists()
    impronta = hashlib.sha256((S.QUI / "prova.py").read_bytes() + (S.QUI / "segnale.py").read_bytes()).hexdigest()[:12]
    ora = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    with f.open("a", newline="") as o:
        w = csv.writer(o)
        if nuovo:
            w.writerow(["ora_utc", "prova", "variante", "fondo", "costo_per_lato", "tipo", "impronta_codice", "seme", "giorni", "annuo",
                        "annuo_confronto", "diff_composta", "discesa", "discesa_confronto", "anni_positivi", "diff_senza_5", "c1", "c2", "c3",
                        "c4", "note"])
        for n, fo, co, tipo, v in righe:
            w.writerow([ora, 185, n, fo, co, tipo, impronta, SEME, len(idx), *(round(v[k], 6) for k in ("annuo", "annuo_spy", "diff_composta", "discesa", "discesa_spy")),
                        v["anni_positivi"], round(v["diff_senza_5"], 6), v["c1"], v["c2"], v.get("c3", ""), v["c4"], ""])
    for n, v in out.items():
        print(n, f"annuo {v['annuo']:.2%} spy {v['annuo_spy']:.2%} diff {v['diff_composta']:+.2%} cost {v['diff_cost']:+.2%} dd {v['discesa']:.1%}/{v['discesa_spy']:.1%} "
              f"anni+ {v['anni_positivi']} t {v['t_diff_cost']:.2f} P {v['p_diff_sconto']:.2f}/{v['p_batte_cost']:.2f} s5 {v['diff_senza_5']:+.2%} c {int(v['c1'])}{int(v['c2'])}{int(v['c3'])}{int(v['c4'])}")
    print("QQQ/IWM diff", {f: (round(a["diff_composta"], 4), round(a["diff_cost"], 4)) for f, a in altri.items()})
    print("rimescolati", mix)
    print("info", info)


if __name__ == "__main__":
    main()
