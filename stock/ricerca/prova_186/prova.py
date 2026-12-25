"""Prova 186: indicizzati contro normali secondo la rivalutazione nota. Regole: REGOLE.md; letture: AMBIGUITA.md.
Uso: python3 -W ignore -m stock.ricerca.prova_186.prova controlli | prova"""
import csv, datetime, hashlib, json, sys
from pathlib import Path
import numpy as np
import pandas as pd
from stock.ricerca import vault
from stock.ricerca.prova_001.esame import esame, sharpe, GIORNI

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"
SEC, DEBITO, COSTO, PRESTITO, SEME = 0.0000206, 0.0675, 0.0001, 0.005, 186
FONDI = ["VTIP", "VGSH", "STIP", "SHY", "TIP", "IEF", "SPY"]


def legge(nome, col):
    return pd.read_csv(DATI / nome, parse_dates=["g"]).set_index("g")[col]


def prezzo(s):
    raw, tot = legge(f"barre_{s}_raw.csv", "c"), legge(f"barre_{s}_all.csv", "c")
    a = legge(f"aste_{s}.csv", "asta").reindex(raw.index)
    lontane = (a / raw - 1).abs() > 0.05
    conta = {"giorni": len(raw), "senza_asta": int(a.isna().sum()), "lontane_oltre_5": int(lontane.sum())}
    if s == "STIP":                      # cambio del 25/12 in REGOLE.md: senza asta vale la chiusura della barra non aggiustata
        conta["usata_la_barra"] = int(a.isna().sum())
        conta["decisioni_con_la_barra"] = int(a.reindex(giorni_decisione(raw.index)).isna().sum())
    a = a.where(~(lontane | a.isna()), np.fmin(a, raw))
    return a * tot / raw, conta


def giorni_decisione(cal):
    d = cal.to_series().groupby(cal.to_period("M")).first()
    return pd.DatetimeIndex([x for x in d if x >= pd.Timestamp("2016-02-01")])


def segnali(decisioni, versioni: pd.DataFrame, t5: pd.Series) -> pd.DataFrame:
    """s(m) = 12 x 100 x (CPI(m-2)/CPI(m-3) - 1) - T5YIE: versione ALFRED del giorno prima, T5YIE di data precedente."""
    righe = []
    for g in decisioni:
        v = versioni[versioni.decisione == str(g.date())]
        assert (v.versione < v.decisione).all()
        serie = dict(zip(v.mese, pd.to_numeric(v.cpi, errors="coerce")))
        m = g.to_period("M")
        a, b = (serie[f"{(m - k).start_time:%Y-%m-%d}"] for k in (2, 3))
        assert a == a and b == b, g
        att = 1200 * (a / b - 1)
        t = t5[t5.index < g].dropna()
        righe.append((g, att, float(t.iloc[-1]), t.index[-1], att - float(t.iloc[-1])))
    return pd.DataFrame(righe, columns=["g", "a", "t5", "t5_data", "s"]).set_index("g")


def stati(s: pd.Series, soglia=1.0, solo_ricchi=False) -> pd.Series:
    x = pd.Series(np.where(s > soglia, 1, np.where(s < -soglia, -1, 0)), index=s.index)
    return x.clip(lower=0) if solo_ricchi else x


def conto(R: pd.DataFrame, segno: pd.Series, gamba=1.0, spy=0.0, costo=COSTO, prestito=PRESTITO, lunga="VTIP", corta="VGSH") -> pd.DataFrame:
    """R = rendimenti giornalieri per fondo (indice di borsa); segno[g] = posizione ordinata all'asta di chiusura del giorno di decisione g.
    Il primo giorno della serie e' quello dopo la prima decisione; le spese dell'ordine pesano sul giorno dopo. L'ultimo giorno si chiude."""
    cal = R.index
    ordini = dict(zip(segno.index, segno.to_numpy()))
    i0 = cal.get_loc(segno.index[0])
    nomi = [lunga, corta, "SPY"]
    pos = np.zeros(3); cassa = 1.0; prec = 1.0
    M = R[nomi].to_numpy(float) if spy else np.column_stack([R[[lunga, corta]].to_numpy(float), np.zeros(len(R))])
    c = np.array([costo, costo, COSTO])

    def scambia(obiettivo_pesi):
        nonlocal pos, cassa
        e0 = pos.sum() + cassa
        e = e0
        for _ in range(40):
            nuovo = obiettivo_pesi * e
            spese = float((np.abs(nuovo - pos) * c).sum() + np.maximum(pos - nuovo, 0).sum() * SEC)
            e = e0 - spese
        pos = obiettivo_pesi * e
        cassa = e - pos.sum()
        return spese

    righe = []
    for i in range(i0 + 1, len(cal)):
        spese = 0.0
        if cal[i - 1] in ordini:
            w = ordini[cal[i - 1]]
            spese = scambia(np.array([w * gamba, -w * gamba, spy]))
        nd = (cal[i] - cal[i - 1]).days
        corti = float(-pos[pos < 0].sum()); lunghi = float(pos[pos > 0].sum()); eq = pos.sum() + cassa
        costo_prestito = corti * prestito / 360 * nd
        debito = max(lunghi - eq, 0.0) * DEBITO / 360 * nd
        pos = pos * (1 + M[i])
        cassa -= costo_prestito + debito
        if i == len(cal) - 1:
            spese += scambia(np.zeros(3))
        e = pos.sum() + cassa
        righe.append((cal[i], e / prec - 1, spese / prec, costo_prestito / prec, debito / prec))
        prec = e
    return pd.DataFrame(righe, columns=["g", "x", "spese", "prestito", "debito"]).set_index("g")


def comp(x):
    return float((1 + x).prod() ** (GIORNI / len(x)) - 1)


def discesa(x):
    eq = np.concatenate([[1.0], np.cumprod(1 + x.to_numpy(float))])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def per_anno(x):
    return {int(a): float((1 + g).prod() - 1) for a, g in x.groupby(x.index.year)}


def controlli():
    RIS.mkdir(exist_ok=True)
    cal = legge("barre_SPY_raw.csv", "c").index
    dec = giorni_decisione(cal)
    out, ferma = {}, []
    for s in FONDI:
        p, conta = prezzo(s)
        a = legge(f"aste_{s}.csv", "asta")
        conta["decisioni_senza_asta"] = int((~dec.isin(a.index)).sum())
        conta["barre_mancanti"] = int((~cal.isin(p.index)).sum())
        y = pd.read_csv(DATI / f"yahoo_{s}.csv", parse_dates=["g"]).set_index("g")["Adj Close"]
        tot = legge(f"barre_{s}_all.csv", "c")
        def anno(z):
            f = z.groupby(z.index.year).last()
            return f / f.shift(1).fillna(z.iloc[0]) - 1
        diff = (anno(tot) - anno(y.reindex(tot.index))) * 100
        conta["alpaca_meno_yahoo_punti"] = {int(k): round(float(v), 2) for k, v in diff.items()}
        conta["y_mancanti"] = int(y.reindex(tot.index).isna().sum())
        out[s] = conta
        if conta["barre_mancanti"] or (s != "STIP" and (conta["decisioni_senza_asta"] or conta["senza_asta"] / conta["giorni"] > 0.01)):
            ferma.append(f"{s}: aste o barre mancanti")
        if s in ("VTIP", "VGSH") and diff.abs().max() > 0.5:
            ferma.append(f"{s}: Alpaca e Yahoo oltre 0,5 punti in un anno")
    out["ferma"] = ferma
    (RIS / "controlli.json").write_text(json.dumps(out, indent=1))
    for s in FONDI:
        c = out[s]
        print(s, c["giorni"], "senza asta", c["senza_asta"], "lontane", c["lontane_oltre_5"], "dec senza", c["decisioni_senza_asta"],
              "max diff Yahoo", max(c["alpaca_meno_yahoo_punti"].values(), key=abs))
    print("FERMA:", ferma)


def main():
    assert not json.loads((RIS / "controlli.json").read_text())["ferma"]
    P = pd.DataFrame({s: prezzo(s)[0] for s in FONDI})
    R = P.pct_change(fill_method=None)
    cal = P.index
    dec = giorni_decisione(cal)
    versioni = pd.read_csv(DATI / "cpi_versioni.csv", dtype={"decisione": str, "versione": str, "mese": str})
    seg = segnali(dec, versioni, legge("T5YIE.csv", "v").apply(pd.to_numeric, errors="coerce"))
    seg.to_csv(RIS / "segnali.csv", index_label="decisione")

    def tutte(s, costo=COSTO, prestito=PRESTITO):
        k = dict(costo=costo, prestito=prestito)
        return {"V0": conto(R, stati(s), **k), "V1": conto(R, stati(s, solo_ricchi=True), **k), "V2": conto(R, stati(s, 0.0), **k),
                "V3": conto(R, stati(s), gamba=0.5, spy=1.0, **k)}

    T = tutte(seg.s)
    sempre = conto(R, pd.Series(1, index=dec)).x

    def lettura(T):
        x = {n: T[n].x for n in T}
        sh = [sharpe(x[n]) for n in ("V0", "V1", "V2")]
        sd = [sharpe(x[n] - sempre) for n in ("V0", "V1", "V2")]
        out = {}
        for n in ("V0", "V1", "V2"):
            e = esame(x[n], confronto=sempre, sharpe_versioni=sh, n_versioni=3)
            ed = esame(x[n] - sempre, sharpe_versioni=sd, n_versioni=3)
            a = per_anno(x[n])
            senza = x[n][~x[n].index.year.isin([2021, 2022])]
            v = {"annuo": comp(x[n]), "media_annua": float(x[n].mean() * GIORNI), "sharpe": sharpe(x[n]), "discesa": discesa(x[n]),
                 "t_robusto": e["in_vigore"]["t_robusto"], "p_sconto_zero": e["esame"]["sconto"]["probabilita"], "anni": a,
                 "anni_positivi": sum(q > 0 for q in a.values()), "senza_2021_2022": comp(senza),
                 "p_diff_sconto": ed["esame"]["sconto"]["probabilita"], "p_batte_sempre": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
                 "diff_sempre": comp(x[n]) - comp(sempre), "spese_annue": float(T[n].spese.mean() * GIORNI),
                 "prestito_annuo": float(T[n].prestito.mean() * GIORNI)}
            v["c1"] = bool(v["annuo"] >= 0.01 and v["t_robusto"] >= 2)
            v["c2"] = bool(v["anni_positivi"] >= 7 and v["senza_2021_2022"] > 0)
            v["c3"] = bool(v["p_diff_sconto"] >= 0.80 and v["p_batte_sempre"] >= 0.80)
            out[n] = v
        return out

    out = lettura(T)
    spy = R.SPY.reindex(T["V3"].index)
    x3 = T["V3"].x
    out["V3"] = {"annuo": comp(x3), "annuo_spy": comp(spy), "discesa": discesa(x3), "discesa_spy": discesa(spy), "anni": per_anno(x3),
                 "diff_anni": {a: per_anno(x3)[a] - per_anno(spy)[a] for a in per_anno(spy)}, "debito_annuo": float(T["V3"].debito.mean() * GIORNI)}
    # condizione 4: mesi ricchi meno mesi poveri, asta-asta, senza spese
    st = stati(seg.s)
    estremi = list(dec) + [cal[-1]]
    q = P.loc[estremi]
    mensile = q.shift(-1) / q - 1
    mensile = mensile.iloc[:-1]
    c4 = {}
    for a, b in (("VTIP", "VGSH"), ("STIP", "SHY"), ("TIP", "IEF")):
        d = mensile[a] - mensile[b]
        c4[f"{a}-{b}"] = {"ricchi": float(d[st == 1].mean()), "poveri": float(d[st == -1].mean()), "medi": float(d[st == 0].mean()),
                          "diff": float(d[st == 1].mean() - d[st == -1].mean())}
    out["V0"]["c4"] = bool(all(v["diff"] > 0 for v in c4.values()))
    out["V0"]["passa"] = bool(all(out["V0"][k] for k in ("c1", "c2", "c3", "c4")))
    costi = {}
    for nome, kw in (("spese_002", dict(costo=0.0002)), ("spese_005", dict(costo=0.0005)), ("prestito_3", dict(prestito=0.03))):
        U = tutte(seg.s, **kw)
        costi[nome] = {n: comp(U[n].x) for n in U}
    # rimescolati: s permutati dentro l'anno
    rng = np.random.default_rng(SEME)
    misti = []
    for _ in range(20):
        s2 = seg.s.copy()
        for a, g in seg.s.groupby(seg.index.year):
            s2.loc[g.index] = rng.permutation(g.to_numpy())
        m = lettura(tutte(s2))["V0"]
        misti.append(m)
    an = np.array([m["annuo"] for m in misti])
    mix = {"passano_1_3": int(sum(m["c1"] and m["c2"] and m["c3"] for m in misti)), "vero": out["V0"]["annuo"],
           "mediana": float(np.median(an)), "p95": float(np.percentile(an, 95)), "min": float(an.min()), "max": float(an.max()),
           "sopra_il_vero": int((an >= out["V0"]["annuo"]).sum())}
    mix["vale"] = bool(mix["passano_1_3"] <= 1 and mix["vero"] > mix["p95"])
    mesi = {int(a): [int((g == 1).sum()), int((g == -1).sum()), int((g == 0).sum())] for a, g in st.groupby(st.index.year)}
    info = {"mesi_ricchi_poveri_medi": [int((st == 1).sum()), int((st == -1).sum()), int((st == 0).sum())], "per_anno": mesi,
            "sempre_annuo": comp(sempre), "sempre_anni": per_anno(sempre), "giorni": len(T["V0"])}
    serie = pd.DataFrame({**{n: T[n].x for n in T}, "sempre_lunga": sempre, "spy": spy})
    vault.controlla_serie(serie)
    serie.to_csv(RIS / "serie.csv.gz", index_label="data", float_format="%.8g")
    (RIS / "esito.json").write_text(json.dumps({"versioni": out, "c4": c4, "spese": costi, "rimescolati": mix, "info": info}, indent=1))
    f = RIS / "varianti.csv"
    nuovo = not f.exists()
    impronta = hashlib.sha256((QUI / "prova.py").read_bytes()).hexdigest()[:12]
    ora = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    with f.open("a", newline="") as o:
        w = csv.writer(o)
        if nuovo:
            w.writerow(["ora_utc", "prova", "variante", "tipo", "costo_per_lato", "prestito", "impronta_codice", "seme", "giorni", "annuo",
                        "t_robusto", "anni_positivi", "p_diff_sconto", "p_batte_sempre", "c1", "c2", "c3", "c4", "note"])
        riga = lambda n, tipo, co, pr, v, note="": w.writerow([ora, 186, n, tipo, co, pr, impronta, SEME, len(T["V0"]), round(v["annuo"], 6),
                                                               *(v.get(k, "") for k in ("t_robusto", "anni_positivi", "p_diff_sconto", "p_batte_sempre", "c1", "c2", "c3", "c4")), note])
        for n in ("V0", "V1", "V2", "V3"):
            riga(n, "versione", COSTO, PRESTITO, out[n], "solo informazione, con SPY" if n == "V3" else "")
        for nome, kw in (("spese_002", (0.0002, PRESTITO)), ("spese_005", (0.0005, PRESTITO)), ("prestito_3", (COSTO, 0.03))):
            for n, a in costi[nome].items():
                riga(n, nome, *kw, {"annuo": a})
        for i, m in enumerate(misti):
            riga("V0", f"rimescolato_{i + 1}", COSTO, PRESTITO, m)
    for n in ("V0", "V1", "V2"):
        v = out[n]
        print(n, f"annuo {v['annuo']:.2%} t {v['t_robusto']:.2f} anni+ {v['anni_positivi']} senza21-22 {v['senza_2021_2022']:.2%} P {v['p_diff_sconto']:.2f}/{v['p_batte_sempre']:.2f} "
              f"dd {v['discesa']:.1%} c {int(v['c1'])}{int(v['c2'])}{int(v['c3'])}")
    print("V3", {k: out["V3"][k] for k in ("annuo", "annuo_spy", "discesa", "discesa_spy", "debito_annuo")})
    print("c4", {k: round(v["diff"] * 100, 3) for k, v in c4.items()})
    print("rimescolati", mix)
    print("info", info["mesi_ricchi_poveri_medi"], "sempre", round(info["sempre_annuo"], 4))


if __name__ == "__main__":
    {"controlli": controlli, "prova": main}[sys.argv[1]]()
