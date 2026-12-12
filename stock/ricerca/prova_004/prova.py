"""Prova 4: rimbalzo della settimana fra azioni (regole: REGOLE.md, scelte: VERIFICA.md). Tre varianti. Risultati su file.
Uso: python3 stock/ricerca/prova_004/prova.py   (dalla radice del repo). Nessun caso: risultato ripetibile dal commit."""
from __future__ import annotations
import json, subprocess, sys, math
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd

RADICE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RADICE))
from stock.ricerca import dati_comuni as dc, vault  # noqa: E402
sys.path.insert(0, str(RADICE / "stock/ricerca/prova_001"))
import esame as es  # noqa: E402

QUI = Path(__file__).parent; RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
N_LATO, PESO = 50, 0.01
COSTO_TOP, COSTO_ALTRE = 0.0001, 0.00025      # meta' di 0,02% e 0,05% (aste)
SEC, PRESTITO = 0.0000206, 0.03


def commit():
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RADICE, capture_output=True, text=True).stdout.strip()


def carica():
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2025-01-01")
    spy.index = pd.DatetimeIndex(spy.index.tz_localize(None) if spy.index.tz is not None else spy.index).normalize()
    spy = vault.taglia(spy)
    d = dc.giornalieri_universo(500)
    d = vault.taglia(d.set_index("ora")).reset_index()
    giorni = spy.index
    pv = lambda c: d.pivot_table(index="ora", columns="simbolo", values=c, aggfunc="last").reindex(giorni)
    op, cl, vo = pv("Open"), pv("Close"), pv("Volume")
    pm = pv("PrezzoMedio").fillna(cl)
    uni = dc.universo_mensile(500)
    membri = {m: set(g["simbolo"]) for m, g in uni.groupby("mese")}
    return spy, op, cl, vo, vo * pm, membri


def controlli(op, cl):
    out = {"giorni": len(cl), "simboli": int(cl.shape[1])}
    prima = cl.notna().cummax(); dopo = cl.notna()[::-1].cummax()[::-1]
    out["buchi_giorni_titolo"] = int((cl.isna() & prima & dopo).sum().sum())
    out["aperture_zero_o_negative"] = int((op <= 0).sum().sum())
    r = cl / cl.shift(1) - 1
    out["salti_oltre_40pct"] = int((r.abs() > 0.4).sum().sum())
    out["titoli_con_meno_di_60_giorni"] = int((cl.notna().sum() < 60).sum())
    return out


def esegui(variante, spy, op, cl, vo, dv, membri):
    G = len(cl); date = cl.index; simboli = np.array(cl.columns)
    C = cl.to_numpy(float); O = op.to_numpy(float)
    Cf = cl.ffill().to_numpy(float); Cf0 = np.nan_to_num(Cf)
    Of = np.where(np.isnan(O), np.vstack([np.full((1, C.shape[1]), np.nan), Cf[:-1]]), O); Of0 = np.nan_to_num(Of)
    storia = cl.notna().cumsum().to_numpy()
    med_dv = dv.rolling(60, min_periods=60).median().to_numpy(float)
    grande = (vo >= 3 * vo.rolling(60, min_periods=60).median().shift(1)).to_numpy()
    sr = spy["Close"].pct_change(); sd20 = sr.rolling(20).std()
    med252 = sd20.shift(1).rolling(252, min_periods=252).median()
    gate = (sd20 > med252).to_numpy()
    sett = pd.Series(date.isocalendar().year.values * 100 + date.isocalendar().week.values, index=date)
    ultimo = sett.ne(sett.shift(-1)).to_numpy()
    segnali = {}    # indice del giorno di ingresso -> (segno per simbolo, classe costo)
    for i in range(5, G - 1):
        if not ultimo[i]:
            continue
        j = i + 1
        if variante == 3 and not gate[i]:
            segnali[j] = ({}, None); continue
        m = membri.get(date[i].to_period("M").to_timestamp(), set())
        ok = np.isin(simboli, list(m)) & ~np.isnan(C[i]) & ~np.isnan(C[i - 5]) & (storia[i] >= 60) & (C[i] >= 5)
        if variante == 2:
            ok &= ~grande[i - 4:i + 1].any(axis=0)
        idx = np.where(ok)[0]
        if len(idx) < 2 * N_LATO + 1:
            segnali[j] = ({}, None); continue
        ret = C[i, idx] / C[i - 5, idx] - 1
        ordine = np.argsort(ret, kind="stable")
        lunghi, corti = idx[ordine[:N_LATO]], idx[np.argsort(-ret, kind="stable")[:N_LATO]]
        socio = np.isin(simboli[idx], list(m)); mm = np.where(socio, med_dv[i, idx], np.nan)
        valido = np.where(np.isfinite(mm))[0]
        top = set(int(k) for k in idx[valido[np.argsort(-mm[valido], kind="stable")[:100]]])
        segno = {int(k): 1 for k in lunghi}; segno.update({int(k): -1 for k in corti})
        segnali[j] = (segno, top)
    E = 1.0; n = np.zeros(C.shape[1]); cl_top = set()
    rend, nota = {}, {"ingressi_saltati_senza_apertura": 0, "uscite_a_ultima_chiusura": 0, "scambi": 0, "costi_totali": 0.0, "borrow_totale": 0.0, "settimane_fuori": 0, "settimane_dentro": 0}
    partito = False
    for d in range(1, G):
        Eprev = E
        giorni_cal = (date[d] - date[d - 1]).days
        corto = float(-(n[n < 0] * Cf0[d - 1][n < 0]).sum())
        borrow = PRESTITO / 365 * giorni_cal * corto
        nota["borrow_totale"] += borrow
        if d in segnali:
            segno, top = segnali[d]
            partito = True
            E1 = E + float((n * (Of0[d] - Cf0[d - 1])).sum()) - borrow
            nuovo = np.zeros_like(n)
            if segno:
                nota["settimane_dentro"] += 1
                for k, s in segno.items():
                    if np.isnan(O[d, k]):
                        nota["ingressi_saltati_senza_apertura"] += 1; continue
                    nuovo[k] = s * PESO * E1 / O[d, k]
            else:
                nota["settimane_fuori"] += 1
            nota["uscite_a_ultima_chiusura"] += int(((n != 0) & np.isnan(O[d])).sum())
            delta = nuovo - n; val = np.abs(delta) * Of0[d]
            tasso = np.array([COSTO_TOP if k in (top or set()) else COSTO_ALTRE for k in range(len(n))])
            costo = float((val * tasso).sum()) + SEC * float((-delta[delta < 0] * Of0[d][delta < 0]).sum())
            nota["scambi"] += int((delta != 0).sum()); nota["costi_totali"] += costo
            n = nuovo; E = E1 - costo + float((n * (Cf0[d] - Of0[d])).sum())
        else:
            E = E + float((n * (Cf0[d] - Cf0[d - 1])).sum()) - borrow
        if partito:
            rend[date[d]] = E / Eprev - 1
    return pd.Series(rend, name=f"variante{variante}"), nota


def regressione(x, s):
    X = np.column_stack([np.ones(len(s)), s.to_numpy(float)]); y = x.to_numpy(float)
    b = np.linalg.lstsq(X, y, rcond=None)[0]; u = y - X @ b; n, k = X.shape
    cov = np.linalg.inv(X.T @ X) * (u @ u) / (n - k)
    S = (X * u[:, None]); L = 20; M = S.T @ S
    for l in range(1, L + 1):
        w = 1 - l / (L + 1); G = S[l:].T @ S[:-l]; M += w * (G + G.T)
    A = np.linalg.inv(X.T @ X); covnw = A @ M @ A
    return {"alfa_annuo": float(b[0] * 252), "beta": float(b[1]), "t_alfa_semplice": float(b[0] / math.sqrt(cov[0, 0])),
            "t_alfa_robusto": float(b[0] / math.sqrt(covnw[0, 0]))}


def registra_riga(riga):
    f = QUI / "varianti.csv"
    pd.DataFrame([riga]).to_csv(f, mode="a", header=not f.exists(), index=False)


def main():
    spy, op, cl, vo, dv, membri = carica()
    ctl = controlli(op, cl); print("controlli", ctl)
    sp = spy["Close"].pct_change()
    tutto, ora, cm = {}, datetime.now(timezone.utc).isoformat(timespec="seconds"), commit()
    for v in (1, 2, 3):
        riga = {"ora_utc": ora, "prova": 4, "variante": v, "commit": cm, "seme": "nessuno", "scala": "giorni di borsa (252)"}
        try:
            x, nota = esegui(v, spy, op, cl, vo, dv, membri)
            vault.controlla_serie(x, prova=4)
            x.to_frame("rendimento").to_csv(RIS / f"variante{v}_giornaliero.csv")
            s = sp.reindex(x.index)
            r = es.esame(x, s); rg = regressione(x, s)
            diff = x - s; md = es.misure(diff); rd = es.rapporto_robusto(diff, 20)
            neff = max(3, int(round(len(diff) * rd)))
            p_diff = es.prob_non_fortuna(md["sharpe"], neff, md["asimmetria"], md["curtosi"])
            p_spy = r["confronto_spy"]["probabilita_di_battere_lo_spy"]; p_min = min(p_spy, p_diff)
            anni = {a: c for a, c in r["per_anno_composto"].items()}
            ultimi = x[x.index.year >= 2020]; mu = es.misure(ultimi)
            motivi = list(r["esame"]["motivi"])
            if not r["confronto_spy"]["sharpe_piu_alto"]: motivi.append("Sharpe non sopra lo SPY")
            if p_min < 0.80: motivi.append(f"probabilita' di battere lo SPY {p_min:.2f} sotto 0,80")
            if not -0.3 <= rg["beta"] <= 0.3: motivi.append(f"beta {rg['beta']:.2f} fuori da -0,3/+0,3")
            m = r["misure"]
            out = {"misure": m, "per_anno_composto": anni, "esame": r["in_vigore"], "controllo65": r["controllo_65_ritardi"],
                   "spy": r["confronto_spy"]["misure"], "prob_battere_spy_esame": p_spy, "prob_battere_spy_differenza": p_diff,
                   "regressione": rg, "ultimi5anni": {k: ultimi.pipe(es.misure)[k] for k in ("giorni", "annuo_composto", "sharpe", "discesa_max")},
                   "peggiori5anni": dict(sorted(anni.items(), key=lambda kv: kv[1])[:5]), "nota": nota, "motivi": motivi, "passa": not motivi}
            (RIS / f"variante{v}.json").write_text(json.dumps(out, indent=1, default=float))
            tutto[v] = out
            riga.update({"giorni": m["giorni"], "annuo_composto": round(m["annuo_composto"], 4), "sharpe": round(m["sharpe"], 3),
                         "discesa_max": round(m["discesa_max"], 4), "t_robusto": round(r["in_vigore"]["t_robusto"], 2),
                         "probabilita": round(r["in_vigore"]["probabilita"], 3), "beta": round(rg["beta"], 3),
                         "costo_medio_giorno": round(nota["costi_totali"] / m["giorni"], 6),
                         "esito": "PASSA" if not motivi else "NON PASSA: " + "; ".join(motivi), "note": "seconda esecuzione, vale questa: la prima (a3ffa89, ore 05:10) aveva un errore nella classe di costo delle 100 piu scambiate (tutte pagate come altre)"})
        except Exception as e:  # variante fallita: si registra lo stesso
            riga.update({"esito": "ERRORE", "note": repr(e)[:300]}); print("ERRORE", v, e)
        registra_riga(riga)
    (RIS / "controlli.json").write_text(json.dumps(ctl, indent=1))
    print("fatto", {v: t["passa"] for v, t in tutto.items()})


if __name__ == "__main__":
    main()
