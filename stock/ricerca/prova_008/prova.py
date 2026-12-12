"""Prova 8: la mezz'ora finale dello SPY segue la prima mezz'ora (regole: stock/ricerca/prova_008/REGOLE.md; scelte: VERIFICA.md).
Uso: python3 -m stock.ricerca.prova_008.prova scarica | calcola   (dalla cartella del repo). Nessuna parte casuale."""
from __future__ import annotations
import datetime, json, math, subprocess, sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from stock.ricerca.dati_comuni import barre_alpaca, DATI
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_001.esame import esame, misure, sharpe, GIORNI, prob_non_fortuna

QUI = Path(__file__).parent
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
RTH = DATI / "spy_prova008_seduta.csv.gz"
GIORNALIERE = DATI / "spy_prova008_1day.csv"
COSTO = 0.0002 + 0.0001 + 0.0000206          # entrata 0,02% + uscita 0,01% + tassa SEC 0,00206% = 0,03206% per operazione
SEME = 0


def blocchi():
    for a in range(2016, 2025):
        for m in (1, 4, 7, 10):
            ini = pd.Timestamp(a, m, 1); fin = ini + pd.DateOffset(months=3)
            yield ini.strftime("%Y-%m-%d"), min(fin, pd.Timestamp(2025, 1, 1)).strftime("%Y-%m-%d")


def scarica():
    pezzi = []
    for ini, fin in blocchi():
        d = barre_alpaca("SPY", "1Min", ini, fin)
        if len(d):
            mi = d.index.hour * 60 + d.index.minute
            d = d[(mi >= 9 * 60 + 30) & (mi <= 15 * 60 + 59)][["Open", "Close"]]
            pezzi.append(d)
        print(ini, fin, len(d), flush=True)
    m = pd.concat(pezzi); m = m[~m.index.duplicated()].sort_index()
    controlla_serie(m, prova=8)
    m.to_csv(RTH)
    g = barre_alpaca("SPY", "1Day", "2016-01-01", "2025-01-01")
    g = g[["Open", "Close"]]; g.index = g.index.tz_localize(None).normalize()
    g = g[~g.index.duplicated()]; controlla_serie(g, prova=8)
    g.to_csv(GIORNALIERE)
    print("minuto", len(m), "giorni 1Day", len(g))


def giorni_validi():
    m = pd.read_csv(RTH, index_col=0)
    m.index = pd.to_datetime(m.index, utc=True).tz_convert("America/New_York")
    controlla_serie(m, prova=8)
    g = pd.read_csv(GIORNALIERE, index_col=0, parse_dates=True)
    m["data"] = m.index.tz_localize(None).normalize(); m["mi"] = m.index.hour * 60 + m.index.minute
    chiave = lambda h, mm: h * 60 + mm
    tutte = sorted(m["data"].unique())
    n_prima = m[(m.mi >= chiave(9, 30)) & (m.mi <= chiave(9, 59))].groupby("data").size().reindex(tutte).fillna(0)
    n_fine = m[(m.mi >= chiave(15, 0)) & (m.mi <= chiave(15, 59))].groupby("data").size().reindex(tutte).fillna(0)
    def barra(h, mm, col):
        s = m[m.mi == chiave(h, mm)].set_index("data")[col]
        return s.reindex(tutte)
    t = pd.DataFrame({"n_prima": n_prima, "n_fine": n_fine, "c0959": barra(9, 59, "Close"), "o1500": barra(15, 0, "Open"),
                      "c1529": barra(15, 29, "Close"), "o1530": barra(15, 30, "Open"), "c1559": barra(15, 59, "Close")}, index=pd.DatetimeIndex(tutte))
    t["c_ieri"] = t["c1559"].shift(1)
    t["gap"] = pd.Series(t.index, index=t.index).diff().dt.days
    ok = (t.n_prima == 30) & (t.n_fine == 60) & t[["c0959", "o1500", "c1529", "o1530", "c1559", "c_ieri"]].notna().all(axis=1) & (t.gap <= 4)
    mot = pd.Series("valido", index=t.index)
    mot[~((t.n_prima == 30) & (t.n_fine == 60))] = "barre mancanti nelle finestre (incl. mezze sedute)"
    mot[((t.n_prima == 30) & (t.n_fine == 60)) & (t.c_ieri.isna() | (t.gap > 4))] = "chiusura di ieri assente o buco oltre 4 giorni"
    t["motivo"] = mot
    t["ufficiale"] = g["Close"].reindex(t.index)
    t["ufficiale_ieri"] = g["Close"].shift(1).reindex(t.index)   # giorno di borsa precedente nelle barre 1Day
    # SPY tenuto da chiusura a chiusura: dalla barra 1Day, giorno di borsa precedente della stessa serie
    gc = g["Close"]; cc = (gc / gc.shift(1) - 1)
    t["spy_cc"] = cc.reindex(t.index)
    t["spy_mezzora"] = t["c1559"] / t["o1530"] - 1
    return t, ok


def hac_regressione(y, x, ritardi=20):
    X = np.column_stack([np.ones(len(x)), x]); b = np.linalg.lstsq(X, y, rcond=None)[0]
    u = y - X @ b; n = len(y); XtXi = np.linalg.inv(X.T @ X)
    Z = X * u[:, None]; S = Z.T @ Z
    for k in range(1, ritardi + 1):
        G = Z[k:].T @ Z[:-k]; S += (1 - k / (ritardi + 1)) * (G + G.T)
    V = XtXi @ S @ XtXi
    return {"alfa_annuo": float(b[0] * GIORNI), "t_alfa": float(b[0] / math.sqrt(V[0, 0])), "beta": float(b[1]), "t_beta": float(b[1] / math.sqrt(V[1, 1]))}


def serie_variante(t, ok, nome, uscita):
    v = t[ok].copy()
    r1 = v["c0959"] / v["c_ieri"] - 1
    r12 = v["c1529"] / v["o1500"] - 1
    S = r1 if nome in ("1", "3") else r1 + r12
    lato = np.sign(S)
    if nome == "3":
        med = r1.abs().rolling(252).median().shift(1)         # i 252 giorni validi prima (oggi escluso)
        lato = lato.where(r1.abs() > med, 0.0)
        primo = med.first_valid_index()
        v, r1, lato = v.loc[primo:], r1.loc[primo:], lato.loc[primo:]
    ex = v["c1559"] if uscita == "1559" else v["ufficiale"]
    lordo = lato * (ex / v["o1530"] - 1)
    netto = lordo - np.where(lato != 0, COSTO, 0.0)
    netto = pd.Series(netto, index=v.index).where(ex.notna())
    return netto, lordo, lato, v


def famiglie_10(sharpe_annui, n_eff, asim, curt, sh):
    sr = np.array(sharpe_annui) / math.sqrt(GIORNI); V = float(np.var(sr, ddof=1))
    g = 0.5772156649; N = 10
    sr0 = math.sqrt(V) * ((1 - g) * stats.norm.ppf(1 - 1 / N) + g * stats.norm.ppf(1 - 1 / (N * math.e)))
    return prob_non_fortuna(sh, n_eff, asim, curt, soglia_annua=sr0 * math.sqrt(GIORNI)), sr0 * math.sqrt(GIORNI)


def registra(riga):
    f = QUI / "varianti.csv"
    pd.DataFrame([riga]).to_csv(f, mode="a", header=not f.exists(), index=False)


def commit():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip() + "+file non committati"
    except Exception:
        return "?"


def calcola():
    t, ok = giorni_validi()
    controlli = {"giorni_con_barre": int(len(t)), "giorni_validi": int(ok.sum()),
                 "giorni_saltati_per_motivo": t.loc[~ok, "motivo"].value_counts().to_dict(),
                 "giorni_validi_per_anno": ok.groupby(t.index.year).sum().to_dict(),
                 "giorni_senza_barra_1Day": int(t.loc[ok, "ufficiale"].isna().sum()),
                 "salti_r1_oltre_5%": [(str(i.date()), round(float(x), 4)) for i, x in (t.loc[ok, "c0959"] / t.loc[ok, "c_ieri"] - 1).items() if abs(x) > 0.05],
                 "differenza_1559_vs_ufficiale": {k: float(v) for k, v in (t.loc[ok, "ufficiale"] / t.loc[ok, "c1559"] - 1).describe().items()},
                 "giorni_con_differenza_oltre_0.5%": int(((t.loc[ok, "ufficiale"] / t.loc[ok, "c1559"] - 1).abs() > 0.005).sum()),
                 "differenza_chiusura_ieri_1559_vs_ufficiale_oltre_0.5%": int(((t["c_ieri"] / t["ufficiale_ieri"] - 1).abs() > 0.005).sum()),
                 "primo": str(t.index[0].date()), "ultimo": str(t.index[-1].date())}
    out, righe, serie = {"controlli": controlli, "varianti": {}}, [], {}
    schede = [("1", "S = r1"), ("2", "S = r1 + r12"), ("3", "S = r1 sopra mediana dei 252 giorni")]
    esiti_uscita = {}
    for uscita in ("1559", "ufficiale"):
        sharpes = []
        parziali = {}
        for nome, desc in schede:
            netto, lordo, lato, v = serie_variante(t, ok, nome, uscita)
            netto = netto.dropna(); parziali[nome] = (netto, lordo, lato, v)
            sharpes.append(sharpe(netto))
        for nome, desc in schede:
            chiave = f"{nome} | uscita {uscita}"
            rec = {"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 8, "variante": nome,
                   "descrizione": desc, "uscita": "chiusura barra 15:59 (regole)" if uscita == "1559" else "chiusura ufficiale (1Day)",
                   "seme": SEME, "commit": commit()}
            try:
                netto, lordo, lato, v = parziali[nome]
                cc = t["spy_cc"].reindex(netto.index)
                r = esame(netto, cc)
                r["ultimi5_2020_2024"] = esame(netto[netto.index.year >= 2020], cc[cc.index.year >= 2020])
                r["cinque_anni_peggiori"] = dict(sorted(r["per_anno_composto"].items(), key=lambda kv: kv[1])[:5])
                dfr = pd.DataFrame({"y": netto, "x": cc}).dropna()
                r["regressione_spy"] = hac_regressione(dfr.y.to_numpy(), dfr.x.to_numpy())
                r["regressione_spy_ultimi5"] = hac_regressione(dfr[dfr.index.year >= 2020].y.to_numpy(), dfr[dfr.index.year >= 2020].x.to_numpy())
                d = (netto - cc).dropna(); neff = r["in_vigore"]["giorni_efficaci"]; md = misure(d)
                r["probabilita_differenza_sopra_zero"] = prob_non_fortuna(md["sharpe"], max(3, int(round(len(d) * 1))), md["asimmetria"], md["curtosi"])
                m = r["misure"]
                p10, sr0 = famiglie_10(sharpes, neff, m["asimmetria"], m["curtosi"], m["sharpe"])
                r["non_ufficiale_10_famiglie"] = {"probabilita": p10, "soglia_sharpe_annua": sr0}
                r["spy_mezzora_stessi_giorni"] = misure(v["spy_mezzora"].reindex(netto.index).dropna())
                op = int((lato.reindex(netto.index) != 0).sum())
                r["operazioni"] = op; r["lunghi"] = int((lato.reindex(netto.index) > 0).sum()); r["corti"] = int((lato.reindex(netto.index) < 0).sum())
                r["giorni_in_guadagno_fra_le_operazioni"] = float((netto[lato.reindex(netto.index) != 0] > 0).mean()) if op else None
                r["costo_medio_per_operazione"] = COSTO
                r["lordo_annuo_somma"] = float(lordo.reindex(netto.index).mean() * GIORNI)
                beta_ok = -0.3 <= r["regressione_spy"]["beta"] <= 0.3
                cs = r["confronto_spy"]
                passa = bool(not r["esame"]["motivi"] and cs["sharpe_piu_alto"] and cs["probabilita_di_battere_lo_spy"] >= 0.80 and beta_ok)
                r["passa_tutto"] = passa; r["beta_ok"] = beta_ok
                out["varianti"][chiave] = r; serie[chiave] = netto
                rec.update({"giorni": m["giorni"], "operazioni": op, "sharpe": round(m["sharpe"], 3), "annuo_composto": round(m["annuo_composto"], 4),
                            "discesa_max": round(m["discesa_max"], 4), "t_robusto": round(r["in_vigore"]["t_robusto"], 2),
                            "probabilita": round(r["in_vigore"]["probabilita"], 3), "beta": round(r["regressione_spy"]["beta"], 3),
                            "esito": "PASSA" if passa else "non passa: " + "; ".join(r["esame"]["motivi"] + ([] if cs["sharpe_piu_alto"] else ["sharpe sotto SPY"]) +
                                                                                   ([] if cs["probabilita_di_battere_lo_spy"] >= .8 else ["probabilita di battere lo SPY sotto 0,80"]) + ([] if beta_ok else ["beta fuori da -0,3..+0,3"])),
                            "note": "ok"})
                esiti_uscita.setdefault(nome, {})[uscita] = passa
            except Exception as e:
                rec.update({"esito": "ERRORE", "note": repr(e)})
                out["varianti"][chiave] = {"errore": repr(e)}
            registra(rec)
    for k, s in serie.items():
        s.rename("netto").to_csv(RIS / f"rendimenti_{k.replace(' | uscita ', '_').replace(' ', '')}.csv")
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    print(json.dumps(controlli, ensure_ascii=False, default=str)[:900])
    for k, r in out["varianti"].items():
        if "errore" in r: print(k, "ERRORE", r["errore"]); continue
        m = r["misure"]
        print(f"{k}: gg {m['giorni']} op {r['operazioni']} sh {m['sharpe']:.2f} ann {m['annuo_composto']*100:.2f}% dd {m['discesa_max']*100:.1f}% t {r['in_vigore']['t_robusto']:.2f} "
              f"p {r['in_vigore']['probabilita']:.2f} beta {r['regressione_spy']['beta']:.3f} spySh {r['confronto_spy']['misure']['sharpe']:.2f} anniNeg {r['esame']['anni_non_positivi']} passa {r['passa_tutto']}")


if __name__ == "__main__":
    {"scarica": scarica, "calcola": calcola}[sys.argv[1]]()
