"""Prova 6: la notte fra azioni (regole: stock/ricerca/prova_006/REGOLE.md, scelte: VERIFICA.md). Tre varianti W=21, 63, 252.
Lanciare dalla radice del repo:  python3 -m stock.ricerca.prova_006.prova"""
import datetime
import json
import math
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from stock.ricerca import dati_comuni as dc
from stock.ricerca.vault import controlla_serie, taglia
from stock.ricerca.prova_001.esame import esame, misure, per_anno, sharpe, prob_non_fortuna, varianza_lunga, GIORNI

QUI = Path(__file__).parent
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
N_LATO, PESO = 50, 0.5 / 50
TASSI = {"meta": (0.0001, 0.00025), "pieni": (0.0002, 0.0005)}   # prime 100 per scambi, altre
SEC, PRESTITO = 0.00206 / 100, 0.03 / 365
VARIANTI = {"1 W=21": 21, "2 W=63": 63, "3 W=252": 252}


def registra(variante, costi, giorni, sh, annuo, esito):
    f = QUI / "varianti.csv"
    r = pd.DataFrame([{"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 6,
                       "variante": variante, "costi": costi, "giorni": giorni, "sharpe": sh, "annuo": annuo, "esito": esito}])
    r.to_csv(f, mode="a", header=not f.exists(), index=False)


def carica():
    d = dc.giornalieri_universo(500)
    controlla_serie(d.set_index("ora"), prova=6)
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
    spy.index = spy.index.tz_localize(None).normalize()
    spy = taglia(spy)
    cal = spy.index
    P = {c: d.pivot(index="ora", columns="simbolo", values=c).reindex(cal).sort_index(axis=1) for c in ("Open", "Close", "Volume")}
    u = dc.universo_mensile(500)
    return P, spy, u


def prepara(P, u):
    cal = P["Close"].index
    O, C, V = P["Open"], P["Close"], P["Volume"]
    O = O.where(O > 0)
    notte = O / C.shift(1) - 1
    storia = C.notna().cumsum()
    mese = pd.Series(cal.to_period("M").to_timestamp(), index=cal)
    ins = pd.DataFrame(False, index=cal, columns=C.columns)
    gm = {m: set(g["simbolo"]) for m, g in u.groupby("mese")}
    for m, idx in mese.groupby(mese):
        cols = [c for c in gm.get(m, set()) if c in ins.columns]
        ins.loc[idx.index, cols] = True
    elig = ins & (C >= 5) & (storia >= 60) & C.notna()
    scambi = (C * V).rolling(60, min_periods=30).median()
    return notte, elig, scambi


def serie_variante(W, notte, elig, scambi, calendario):
    cal = notte.index
    segnale = notte.rolling(W, min_periods=math.ceil(0.9 * W)).mean()
    nt = notte.to_numpy(); sg = segnale.to_numpy(); el = elig.to_numpy(); sc = scambi.to_numpy()
    nomi = np.array(notte.columns)
    out = {k: np.full(len(cal), np.nan) for k in ("lordo", "meta", "pieni")}
    info = {"saltati": 0, "uscite_senza_apertura": 0, "giorni": 0}
    for i in range(len(cal) - 1):               # segnale alla chiusura di cal[i]; notte del giorno cal[i+1]
        ok = el[i] & ~np.isnan(sg[i])
        if ok.sum() < 100:
            info["saltati"] += 1
            continue
        idx = np.flatnonzero(ok)                # colonne in ordine alfabetico: argsort stabile = parita' alfabetica
        s = sg[i][idx]
        lunghi = idx[np.argsort(-s, kind="stable")[:N_LATO]]
        corti = idx[np.argsort(s, kind="stable")[:N_LATO]]
        n_l, n_c = nt[i + 1][lunghi], nt[i + 1][corti]
        info["uscite_senza_apertura"] += int(np.isnan(n_l).sum() + np.isnan(n_c).sum())
        n_l, n_c = np.nan_to_num(n_l), np.nan_to_num(n_c)
        lordo = PESO * (n_l.sum() - n_c.sum())
        # le prime 100 per valore scambiato (mediana a 60 giorni) fra tutti i membri eleggibili del giorno
        el_idx = np.flatnonzero(el[i])
        v = sc[i][el_idx]
        top = set(el_idx[np.argsort(-np.nan_to_num(v, nan=-1), kind="stable")[:100]])
        giorni_cal = (cal[i + 1] - cal[i]).days
        fisso = SEC * 1.0 + PRESTITO * giorni_cal * 0.5
        out["lordo"][i + 1] = lordo
        for nome in ("meta", "pieni"):
            alto, basso = TASSI[nome]
            tassi = [alto if j in top else basso for j in np.concatenate([lunghi, corti])]
            out[nome][i + 1] = lordo - (PESO * 2 * sum(tassi) + fisso)
        info["giorni"] += 1
    return {k: pd.Series(v, index=cal).dropna() for k, v in out.items()}, info


def regressione(y, x, ritardi=20):
    df = pd.concat([y, x], axis=1).dropna(); y_, x_ = df.iloc[:, 0].to_numpy(), df.iloc[:, 1].to_numpy()
    X = np.column_stack([np.ones(len(x_)), x_]); b = np.linalg.solve(X.T @ X, X.T @ y_); e = y_ - X @ b
    n = len(y_); S = (X * e[:, None]).T @ (X * e[:, None])
    for k in range(1, ritardi + 1):
        G = (X[k:] * e[k:, None]).T @ (X[:-k] * e[:-k, None]); S += (1 - k / (ritardi + 1)) * (G + G.T)
    iv = np.linalg.inv(X.T @ X); cov = iv @ S @ iv
    return {"alfa_annuo": float(b[0] * GIORNI), "t_alfa": float(b[0] / math.sqrt(cov[0, 0])), "beta": float(b[1]),
            "t_beta": float(b[1] / math.sqrt(cov[1, 1]))}


def main():
    P, spy, u = carica()
    cal = P["Close"].index
    spy_cc = (spy["Close"] / spy["Close"].shift(1) - 1).dropna()
    spy_notte = (spy["Open"] / spy["Close"].shift(1) - 1).dropna()
    notte, elig, scambi = prepara(P, u)
    # controlli dei dati (si scrivono, non si tolgono)
    nn = notte.to_numpy()
    controlli = {"giorni_borsa": len(cal), "primo": str(cal[0].date()), "ultimo": str(cal[-1].date()), "titoli": int(P["Close"].shape[1]),
                 "aperture_zero_o_negative": int((P["Open"] <= 0).sum().sum()),
                 "notti_oltre_40pct": int((np.abs(nn) > 0.4).sum()), "notti_valide": int(np.isfinite(nn).sum()),
                 "salti_chiusura_oltre_40pct": int((np.abs(P["Close"].pct_change(fill_method=None)) > 0.4).sum().sum()),
                 "buchi_calendario_oltre_4_giorni": [(str(i.date()), int(g)) for i, g in cal.to_series().diff().dt.days.items() if g > 4],
                 "titoli_con_meno_di_60_giorni": int((P["Close"].notna().sum() < 60).sum()),
                 "elegibili_mediana_per_giorno": float(elig.sum(axis=1).median())}
    controlli["notti_oltre_40pct_per_anno"] = {int(a): int(v) for a, v in
                                               pd.Series((np.abs(nn) > 0.4).sum(axis=1), index=cal).groupby(cal.year).sum().items()}
    risultati, serie_tutte = {}, {}
    for nome, W in VARIANTI.items():
        try:
            s, info = serie_variante(W, notte, elig, scambi, cal)
            for k in ("lordo", "meta", "pieni"):
                controlla_serie(s[k], prova=6)
            serie_tutte[nome] = s
            pd.DataFrame(s).to_csv(RIS / f"serie_W{W}.csv", index_label="giorno")
            r = {"info": info}
            for k, lab in (("meta", "metà costi (verdetto)"), ("pieni", "costi pieni"), ("lordo", "senza costi")):
                x = s[k]; conf = spy_cc.reindex(x.index)
                e = esame(x, conf)
                e["beta_spy_giorno"] = regressione(x, spy_cc)
                e["beta_spy_notte"] = regressione(x, spy_notte)
                e["beta_ok"] = bool(all(abs(e[b]["beta"]) <= 0.3 for b in ("beta_spy_giorno", "beta_spy_notte")))
                an = per_anno(x)[0]
                e["peggiori_5_anni"] = sorted(an.items(), key=lambda t: t[1])[:5]
                e["ultimi_5_anni"] = misure(x[x.index.year >= 2020])
                e["passa_tutto"] = bool(e["esame"]["passa_esame_e_confronto"] and e["beta_ok"])
                r[lab] = e
            risultati[nome] = r
            for lab in ("metà costi (verdetto)", "costi pieni", "senza costi"):
                e = r[lab]
                registra(nome, lab, e["misure"]["giorni"], round(e["misure"]["sharpe"], 3), round(e["misure"]["annuo_composto"], 4),
                         ("PASSA" if e["passa_tutto"] else "NON PASSA: " + "; ".join(e["esame"]["motivi"]
                          + ([] if e["beta_ok"] else ["beta fuori da ±0,3"])
                          + ([] if e["confronto_spy"]["sharpe_piu_alto"] else ["Sharpe non più alto dello SPY"]))))
        except Exception as ex:   # variante fallita: registrata lo stesso
            traceback.print_exc()
            registra(nome, "-", 0, "", "", "FALLITA: " + repr(ex))
    # N=10 non ufficiale: V = varianza degli Sharpe giornalieri delle varianti
    sr = [r["metà costi (verdetto)"]["misure"]["sharpe"] / math.sqrt(GIORNI) for r in risultati.values()]
    if len(sr) > 1:
        Vs = float(np.var(sr, ddof=1)); g = 0.5772156649; N = 10
        sr0 = math.sqrt(Vs) * ((1 - g) * stats.norm.ppf(1 - 1 / N) + g * stats.norm.ppf(1 - 1 / (N * math.e)))
        for r in risultati.values():
            e = r["metà costi (verdetto)"]
            r["prob_10_famiglie_non_ufficiale"] = prob_non_fortuna(e["misure"]["sharpe"], e["in_vigore"]["giorni_efficaci"],
                                                                  e["misure"]["asimmetria"], e["misure"]["curtosi"], sr0 * math.sqrt(GIORNI))
    json.dump({"controlli": controlli, "varianti": risultati}, open(RIS / "risultati.json", "w"), indent=1, default=str)
    print("controlli", {k: v for k, v in controlli.items() if k != "buchi_calendario_oltre_4_giorni"})
    for n, r in risultati.items():
        for lab in ("metà costi (verdetto)", "costi pieni", "senza costi"):
            e = r[lab]; m = e["misure"]
            print(f"{n} | {lab} | g {m['giorni']} | ann {m['annuo_composto']*100:.1f}% | Sh {m['sharpe']:.2f} | disc {m['discesa_max']*100:.1f}% | "
                  f"t {e['in_vigore']['t_robusto']:.2f} | p {e['in_vigore']['probabilita']:.2f} | beta {e['beta_spy_giorno']['beta']:.2f}/"
                  f"{e['beta_spy_notte']['beta']:.2f} | {'PASSA' if e['passa_tutto'] else 'NO'} {e['esame']['anni_non_positivi']}")
        print("  info", r["info"])


if __name__ == "__main__":
    main()
