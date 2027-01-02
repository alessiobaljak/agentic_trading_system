"""Le tre versioni, le coppie da sole, i conti accanto e i file della prova 86. Scrive tabelle di numeri; nessun risultato è scritto qui.
  python3 -m forex.ricerca.prova_086.calcola versioni|coppie"""
import csv, json, sys, time
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame, spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_086 import motore as m
from forex.ricerca.prova_086.prezzi import D, griglia

QUI = Path("/home/user/agentic_trading_system/forex/ricerca/prova_086")
G = griglia()


def registra(versione, descrizione, e, nota=""):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    with open(f, "a", newline="") as h:
        w = csv.writer(h)
        if nuovo: w.writerow(["quando_utc", "versione", "descrizione", "esito", "sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "anni_in_perdita", "nota"])
        w.writerow([time.strftime("%Y-%m-%d %H:%M", time.gmtime()), versione, descrizione, e["scritta"], f"{e['sharpe']:.3f}", f"{e['t_robusto']:.2f}", f"{e['probabilita']:.3f}",
                    f"{e['rendimento_annuo']:.4f}", f"{e['discesa_max']:.4f}", " ".join(map(str, e["anni_in_perdita"])), nota])


def dentro_il_giorno(st, r):
    """Per ogni giorno il punto più basso del conto, minuto per minuto, contro le 17:00 del giorno prima."""
    cal = st["giorni"]; p = pd.read_parquet(D + "minuti7.parquet")[m.USD7].ffill()
    i = p.index
    gd = (i.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    k = cal.searchsorted(gd); tieni = (gd >= cal[0]) & (k < len(cal)); p, i, k = p[tieni], i[tieni], k[tieni]
    ora = (cal + pd.Timedelta(hours=8, minutes=5)).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)
    dopo = i >= ora[k]
    am, pm, _, _, _ = m.prezzi_conto(r, G, m.USD7); idx = G.get_indexer(cal)
    P = p.to_numpy(); M = am[idx][k]; V0 = pm[idx - 1][k]
    usd_dietro = m.SEGNO7 > 0
    fx = lambda x: np.where(usd_dietro, 1.0, 1 / x)
    u0, u1 = st["u_prima"][k], st["u"][k]
    prima = np.nansum(u0 * (P - V0) * fx(P), axis=1)
    poi = np.nansum(u0 * (M - V0) * fx(M), axis=1) + np.nansum(u1 * (P - M) * fx(P), axis=1) - st["costo"][k]
    val = np.where(dopo, poi, prima) / st["E_prima"][k]
    return pd.Series(val).groupby(k).min().set_axis(cal)


def misura(nome, out, st, r, sharpe):
    x = out["netto"].sum(axis=1); anni = x.index.year
    e = esame.esame(x, sharpe)
    d = {"esame": e, "ordini": len(st["ordini"]), "ordini_anno": len(st["ordini"]) / (len(x) / 260), "mancati": st["mancati"],
         "leva_media": float(st["leva"].mean()), "leva_max": float(st["leva"].max()), "leva_ordine_max": float(st["leva_ordine"]),
         "per_anno": {}, "per_coppia": {}}
    for a in range(2016, 2025):
        v = anni == a
        d["per_anno"][a] = {"netto": float(np.prod(1 + x[v]) - 1), **{k: float(out[k][v].sum().sum()) for k in ("prezzo", "differenza", "scarto", "pagati", "incassati")},
                            "leva": float(st["leva"][v].mean()), "ordini": sum(1 for o in st["ordini"] if st["giorni"][o[0]].year == a)}
    d["media_anno"] = {k: float(out[k].sum().sum() / len(x) * 260) for k in ("prezzo", "differenza", "scarto", "pagati", "incassati", "netto")}
    peso = st["peso"] * m.SEGNO7
    d["esposizione"] = {c: [float(peso[:, j].mean()), float(np.abs(peso[:, j]).mean())] for j, c in enumerate(m.CCY)}
    dollaro = -peso.sum(axis=1)
    d["esposizione"]["USD"] = [float(dollaro.mean()), float(np.abs(dollaro).mean())]
    for c in m.USD7: d["per_coppia"][c] = {k: float(out[k][c].sum()) for k in out}
    basso = dentro_il_giorno(st, r)
    d["dentro_peggiore"] = [float(basso.min()), str(basso.idxmin().date())]
    d["giorni_nominati"] = {g: [float(x[g]), float(basso[g])] for g in ("2016-10-07", "2019-01-03", "2024-08-05")}
    x.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{nome}.csv", float_format="%.8f")
    ora = (st["giorni"] + pd.Timedelta(hours=8, minutes=5)).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)
    rit = r["ritardo"].reindex(st["giorni"])
    righe = []
    for k, i, dw, cur, nuovo, cd, cs in st["ordini"]:
        c = m.USD7[i]; t = ora[k] + pd.Timedelta(minutes=float(rit[c].iloc[k]))
        righe.append((t.strftime("%Y-%m-%d %H:%M"), c, "compra" if dw > 0 else "vendi", round(float(abs(dw)), 5), round(float(cur), 5), round(float(nuovo), 5),
                      float(f"{cd + cs:.3e}"), float(f"{out['netto'][c].iloc[k]:.3e}")))
    pd.DataFrame(righe, columns=["ora_utc", "coppia", "lato", "scambiato", "posizione_prima", "posizione_dopo", "spesa", "guadagno_della_coppia_quel_giorno"]).to_csv(
        QUI / f"operazioni_{nome}.csv.gz", index=False)
    return d


def versioni():
    r = m.carica(); s = m.prepara(r); conti = {}
    nomi = {"A": "18 temi scelti ogni mese (fissata)", "B": "tutti i 72 temi sempre accesi", "C": "un quarto dei singoli canali scelti ogni mese"}
    for v in "ABC":
        try:
            conti[v] = m.versione(s, r, v)
        except Exception as ex:
            with open(QUI / "varianti.csv", "a") as h: h.write(f"{time.strftime('%Y-%m-%d %H:%M', time.gmtime())},{v},{nomi[v]},errore: {type(ex).__name__}\n")
            raise
    sharpe = [esame.sharpe(conti[v][0]["netto"].sum(axis=1)) for v in "ABC"]
    tutto = {}
    for v in "ABC":
        out, st = conti[v]
        tutto[v] = misura(v, out, st, r, sharpe)
        registra(v, nomi[v], tutto[v]["esame"])
        o2, _ = m.versione(s, r, v, moltiplica=2.0); x2 = o2["netto"].sum(axis=1); e2 = esame.esame(x2, sharpe)
        tutto[v]["doppia"] = {"rendimento_annuo": e2["rendimento_annuo"], "sharpe": e2["sharpe"], "t": e2["t_robusto"], "anni_in_perdita": e2["anni_in_perdita"], "per_anno": e2["per_anno"]}
    # per coppia
    pd.concat({v: pd.DataFrame(tutto[v]["per_coppia"]).T for v in "ABC"}, names=["versione", "coppia"]).to_csv(QUI / "per_coppia.csv", float_format="%.6f")
    # temi accesi e motori
    A, Gi = s["A"], G
    cal = dati.calendario(); primi = sorted(m.primi_del_mese(Gi))
    nomi_temi = [f"{a}|{b}|{c}" for a, b, c in m.TEMI]
    pd.DataFrame([(g.strftime("%Y-%m"), int(A[Gi.get_loc(g)].sum()), ";".join(nomi_temi[t] for t in np.flatnonzero(A[Gi.get_loc(g)]))) for g in primi], columns=["mese", "quanti", "temi"]).to_csv(QUI / "temi_accesi.csv", index=False)
    mot = {}
    for a in range(2016, 2025):
        mesi = [Gi.get_loc(g) for g in primi if g.year == a]
        acc = A[mesi].reshape(len(mesi), 12, 6).sum(axis=(0, 2))
        guad = conti["A"][1]["motori"][cal.year == a].sum(axis=0)
        mot[a] = {n: [int(acc[j]), float(guad[j])] for j, n in enumerate(m.MOTORI)}
    tutto["motori"] = mot
    tutto["temi_accesi_medi"] = float(A[Gi >= "2016-01-01"].sum(axis=1).mean())
    d15 = Gi.get_loc(pd.Timestamp("2015-01-15")); g15 = s["g"][d15]
    tutto["carta_15gen2015"] = {"media_temi": float(g15.mean()), "peggiore": float(g15.min()), "migliore": float(g15.max())}
    # conto di carta: quanto guadagnano i temi, prima e dopo le spese, sul periodo
    gi = s["g"][Gi >= "2016-01-01"]
    sh = gi.mean(axis=0) / gi.std(axis=0) * np.sqrt(260)
    tutto["carta_temi"] = {"in_guadagno": int((sh > 0).sum()), "sharpe_mediano": float(np.median(sh)), "sharpe_max": float(sh.max())}
    (QUI / "numeri.json").write_text(json.dumps(tutto, indent=1, default=float))


def coppie():
    r = m.carica(); s = m.prepara(r)
    A, Z, esiste = s["A"], s["Z"], s["esiste"]; cal = dati.calendario(); idx = G.get_indexer(cal)
    motore = np.arange(72) // 6; conti = {}
    for j, c in enumerate(TUTTE):
        c_e = esiste[j][motore]; acc = A & c_e[None, :]; n = acc.sum(axis=1)
        T = np.clip(np.where(acc, Z[:, j, :], 0).sum(axis=1) / np.maximum(n, 1) * 3, -1, 1)
        out, st = m.conto_vero(T[idx][:, None], r, G, [c])
        x = out["netto"][c]
        extra = None
        if c in ("USDTRY", "EURTRY"):
            notti = np.where(cal.dayofweek == (3 if c == "USDTRY" else 2), 3, 1)
            extra = x - np.maximum(st["peso"][:, 0], 0) * 0.20 / 360 * notti
        conti[c] = (x, out, st, extra)
    sharpe = [esame.sharpe(v[0]) for v in conti.values()]
    righe = []
    for c, (x, out, st, extra) in conti.items():
        e = esame.esame(x, sharpe)
        righe.append({"coppia": c, "esame": e["scritta"], "sharpe": e["sharpe"], "t_robusto": e["t_robusto"], "probabilita": e["probabilita"], "rendimento_annuo": e["rendimento_annuo"],
                      "discesa_max": e["discesa_max"], "totale_netto": float(x.sum()), "totale_prezzo": float(out["prezzo"][c].sum()), "differenza": float(out["differenza"][c].sum()),
                      "scarto": float(out["scarto"][c].sum()), "interessi_pagati": float(out["pagati"][c].sum()), "interessi_incassati": float(out["incassati"][c].sum()),
                      "ordini": len(st["ordini"]), "ordini_mancati": st["mancati"], "anni_in_perdita": " ".join(map(str, e["anni_in_perdita"])),
                      "con_lira_piu_20": float((1 + extra).prod() ** (260 / len(extra)) - 1) if extra is not None else np.nan})
    t = pd.DataFrame(righe); t.to_csv(QUI / "coppie_da_sole.csv", index=False, float_format="%.5f")
    registra("48 coppie da sole", "accanto, senza decidere: temi della A, una coppia per volta", esame.esame(conti[t.sort_values("sharpe", ascending=False).coppia.iloc[0]][0], sharpe),
             f"riga della coppia con lo Sharpe più alto fra 48; in guadagno {int((t.totale_netto > 0).sum())} su 48")
    print(f"coppie in guadagno {int((t.totale_netto > 0).sum())}/48; passano {int(t.esame.str.endswith('passa').sum())}; sharpe mediano {t.sharpe.median():.2f}")
    print(t.sort_values("sharpe", ascending=False).head(3)[["coppia", "sharpe", "t_robusto", "probabilita", "rendimento_annuo", "anni_in_perdita"]].to_string(index=False))
    print(t[t.coppia.isin(["USDTRY", "EURTRY"])][["coppia", "rendimento_annuo", "con_lira_piu_20"]].to_string(index=False))


if __name__ == "__main__":
    for passo in sys.argv[1:]: globals()[passo]()
