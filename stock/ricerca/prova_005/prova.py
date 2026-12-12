"""Prova 5: la settimana degli utili (regole: REGOLE.md; scelte: VERIFICA.md). Tre varianti. Risultati su file.
Uso: python3 -m stock.ricerca.prova_005.prova"""
import csv, datetime, json, math, subprocess, sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

from stock.ricerca import dati_comuni as dc
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_001.esame import esame, misure, GIORNI, prob_non_fortuna

QUI = Path(__file__).parent
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
VARIANTI = [("1", "settimana intera"), ("2", "finestra stretta -1/+1"), ("3", "settimana, solo date ripetute")]
MINIMO = 10
MOLT, MEDIANA_G, DISTANZA = 3.0, 60, 55
ASTA = 0.5
SEC, PRESTITO = 0.0000206, 0.03
TIPO = lambda top: 0.0002 if top else 0.0005
SPY_COSTO = 0.0002


def terzo_venerdi(d):
    return d.month in (3, 6, 9, 12) and d.weekday() == 4 and 15 <= d.day <= 21


def prepara():
    d = dc.giornalieri_universo(500)
    controlla_serie(d["ora"], prova=5)
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
    spy.index = spy.index.tz_localize(None).normalize(); controlla_serie(spy, prova=5)
    cal = spy.index
    ctl = {"righe": int(len(d)), "simboli": int(d.simbolo.nunique()), "primo": str(d.ora.min().date()), "ultimo": str(d.ora.max().date()),
           "aperture_zero_o_negative": int((d.Open <= 0).sum()), "chiusure_zero_o_negative": int((d.Close <= 0).sum()),
           "righe_con_vuoti": int(d[["Open", "Close", "Volume"]].isna().any(axis=1).sum()),
           "date_non_in_SPY": int((~d.ora.isin(cal)).sum()), "righe_duplicate": int(d.duplicated(["simbolo", "ora"]).sum()),
           "spy_barre": int(len(cal)), "spy_buchi_oltre_4_giorni": [(str(i.date()), int(g)) for i, g in
                                                                    cal.to_series().diff().dt.days.pipe(lambda s: s[s > 4]).items()]}
    d = d[d.ora.isin(cal)]
    P = {k: d.pivot(index="ora", columns="simbolo", values=k).reindex(cal) for k in ("Open", "Close", "Volume", "PrezzoMedio")}
    dv = P["Volume"] * P["PrezzoMedio"].fillna(P["Close"])
    ret = P["Close"].pct_change(fill_method=None)
    cons = (P["Close"].notna() & P["Close"].shift(1).notna())
    ctl["salti_oltre_40%_in_un_giorno"] = int((ret[cons].abs() > 0.40).sum().sum())
    ctl["titoli_con_meno_di_60_barre"] = int((P["Close"].notna().sum() < 60).sum())
    u = dc.universo_mensile(500)
    return P, dv, spy, cal, u, ctl


def giorni_reazione(P, cal, u):
    """Tutti i giorni di reazione accettati (regola prova 3 senza soglia di prezzo ne' barra R-1): (simbolo, indice di giorno)."""
    mesi = pd.DatetimeIndex(sorted(u.mese.unique()))
    membri = {m: set(g.simbolo) for m, g in u.groupby("mese")}
    mese_di = lambda t: pd.Timestamp(t.year, t.month, 1)
    ultimo_g = pd.Series(cal, index=cal).groupby([cal.year, cal.month]).max().to_dict()
    primo_g = pd.Series(cal, index=cal).groupby([cal.year, cal.month]).min().to_dict()
    out = []
    for s in P["Close"].columns:
        v = P["Volume"][s].dropna(); v = v[v >= 0]
        if len(v) <= MEDIANA_G:
            continue
        med = v.rolling(MEDIANA_G, min_periods=MEDIANA_G).median().shift(1)
        spike = (med > 0) & (v >= MOLT * med)
        giorni = v.index
        ultimo_acc = -10**9
        for i in np.flatnonzero(spike.reindex(giorni).fillna(False).to_numpy()):
            t = giorni[i]
            if terzo_venerdi(t):
                continue
            m = mese_di(t)
            dentro = lambda mm: s in membri.get(mm, ())
            if t == primo_g[(t.year, t.month)] and dentro(m) and not dentro(m - pd.offsets.MonthBegin(1)) and m != mesi[0]:
                continue
            if t == ultimo_g[(t.year, t.month)] and dentro(m) and not dentro(m + pd.offsets.MonthBegin(1)) and m != mesi[-1]:
                continue
            if i - ultimo_acc < DISTANZA:
                continue
            ultimo_acc = i
            out.append((s, t))
    d = pd.DataFrame(out, columns=["simbolo", "R"]); d["R"] = pd.to_datetime(d["R"])
    return d


def costruisci(variante, R, P, dv, cal, u):
    """Matrice dei pesi W (giorni x titoli) e dell'aliquota per titolo; restituisce anche il conto delle settimane."""
    cols = list(P["Close"].columns); ci = {s: j for j, s in enumerate(cols)}
    n = len(cal)
    O, C = P["Open"].to_numpy(float), P["Close"].to_numpy(float)
    nb = np.cumsum(~np.isnan(C), axis=0)                    # barre di storia fino al giorno t compreso
    membri = {m: set(g.simbolo) for m, g in u.groupby("mese")}
    med_dv = dv.rolling(MEDIANA_G, min_periods=30).median()
    cache = {}
    def top100(e, s):
        m = pd.Timestamp(cal[e].year, cal[e].month, 1)
        if e not in cache:
            mem = [x for x in sorted(membri.get(m, ())) if x in med_dv.columns]
            cache[e] = med_dv.iloc[e - 1][mem].dropna().rank(ascending=False)
        return bool(cache[e].get(s, 10**9) <= 100)
    def ammesso(e, s):
        j = ci[s]
        m = pd.Timestamp(cal[e].year, cal[e].month, 1)
        return (e >= 1 and s in membri.get(m, ()) and C[e - 1, j] >= 5 and nb[e - 1, j] >= 60 and O[e, j] > 0 and C[e, j] > 0)
    def ultima(j, a, b):
        v = np.flatnonzero(~np.isnan(C[a:b + 1, j]))
        return a + int(v.max()) if len(v) else None
    R = R.copy(); R["D"] = R["R"] + pd.Timedelta(days=364)
    if variante == "3":
        per_s = {s: g["R"].sort_values().to_numpy() for s, g in R.groupby("simbolo")}
        def ripetuto(r):
            a = per_s[r.simbolo]
            dif = (np.datetime64(r.R) - a.astype("datetime64[ns]")) / np.timedelta64(1, "D")
            return bool(((dif >= 361) & (dif <= 367)).any())
        R = R[[ripetuto(r) for r in R.itertuples()]]
    W = np.zeros((n, len(cols))); RATE = np.zeros((n, len(cols)))
    st = {"settimane_con_candidati": 0, "settimane_tenute": 0, "settimane_saltate_meno_di_10": 0, "titoli_per_settimana": []}
    if variante in ("1", "3"):
        R["lun"] = R["D"] - pd.to_timedelta(R["D"].dt.weekday, unit="D")
        for lun, g in R.groupby("lun"):
            giorni = np.flatnonzero((cal >= lun) & (cal <= lun + pd.Timedelta(days=4)))
            if len(giorni) == 0 or giorni[0] < 1:
                continue
            st["settimane_con_candidati"] += 1
            e0, e1 = giorni[0], giorni[-1]
            ok = [s for s in sorted(set(g.simbolo)) if ammesso(e0, s)]
            if len(ok) < MINIMO:
                st["settimane_saltate_meno_di_10"] += 1; continue
            st["settimane_tenute"] += 1; st["titoli_per_settimana"].append(len(ok))
            for s in ok:
                j = ci[s]; L = ultima(j, e0, e1)
                W[e0:L + 1, j] = 1 / len(ok); RATE[e0:L + 1, j] = TIPO(top100(e0, s))
    else:
        A = np.zeros((n, len(cols)), bool)
        for r in R.itertuples():
            iD = int(np.searchsorted(cal.values, np.datetime64(r.D), side="left"))
            e0, e1 = iD - 1, min(iD + 1, n - 1)
            if e0 < 1 or iD >= n or not ammesso(e0, r.simbolo):
                continue
            j = ci[r.simbolo]; L = ultima(j, e0, e1)
            if L is None:
                continue
            A[e0:L + 1, j] = True; RATE[e0:L + 1, j] = TIPO(top100(e0, r.simbolo))
        m = A.sum(1)
        for t in range(n):
            if m[t] >= MINIMO:
                W[t] = A[t] / m[t]
        st["giorni_con_titoli"] = int((m > 0).sum()); st["giorni_tenuti"] = int((m >= MINIMO).sum())
        st["giorni_saltati_meno_di_10"] = int(((m > 0) & (m < MINIMO)).sum())
        RATE = np.where(W > 0, RATE, 0.0)
    if st["titoli_per_settimana"]:
        st["titoli_per_settimana_mediana"] = float(np.median(st["titoli_per_settimana"]))
    st.pop("titoli_per_settimana")
    return W, RATE, st


def simula(W, RATE, P, spy, cal):
    n = len(cal)
    O, C = P["Open"].to_numpy(float), P["Close"].to_numpy(float)
    Cf = pd.DataFrame(C).ffill().to_numpy()
    prevC = np.vstack([np.full((1, C.shape[1]), np.nan), Cf[:-1]])
    with np.errstate(all="ignore"):
        r_cc = np.where(~np.isnan(C) & ~np.isnan(prevC), C / prevC - 1, 0.0)
        r_oc = np.where((O > 0) & ~np.isnan(C), C / O - 1, 0.0)
    Wp = np.vstack([np.zeros((1, W.shape[1])), W[:-1]]); Wn = np.vstack([W[1:], np.zeros((1, W.shape[1]))])
    entra = (Wp == 0) & (W > 0)
    r_az = (W * np.where(entra, r_oc, r_cc)).sum(1)
    S = W.sum(1); Sp = np.concatenate([[0.0], S[:-1]]); Sn = np.concatenate([S[1:], [0.0]])
    so, sc = spy["Open"].to_numpy(float), spy["Close"].to_numpy(float)
    spy_cc = np.concatenate([[0.0], sc[1:] / sc[:-1] - 1]); spy_oc = sc / so - 1
    r_spy = np.where(Sp == 0, spy_oc, spy_cc)
    rend = r_az - S * r_spy
    # costi azioni: apertura (entrate) e chiusura (uscite e cambi di peso)
    c_ap = (W * RATE * ASTA * entra).sum(1)
    venduto = np.where(W > 0, np.maximum(W - Wn, 0), 0.0)
    cambio = np.where(W > 0, np.abs(Wn - W), 0.0)
    c_ch = (cambio * RATE * ASTA).sum(1)
    tassa = venduto.sum(1) * SEC
    # SPY
    entra_s = (Sp == 0) & (S > 0)
    c_spy = entra_s * S * SPY_COSTO * ASTA + np.where(S > 0, np.abs(Sn - S), 0.0) * SPY_COSTO * ASTA
    tassa += entra_s * S * SEC + np.where((S > 0) & (Sn > 0), np.maximum(Sn - S, 0), 0.0) * SEC
    notti = np.array([(cal[i + 1] - cal[i]).days if i + 1 < n else 1 for i in range(n)], float)
    borrow = np.where(S > 0, Sn, 0.0) * PRESTITO * notti / 365.0
    cost = c_ap + c_ch + c_spy + tassa
    netto = rend - cost - borrow
    primo = int(np.flatnonzero(np.abs(rend) > 0)[0]) if np.any(rend) else 0
    ser = lambda a: pd.Series(a[primo:], index=cal[primo:])
    stat = {"posizioni_entrate": int(entra.sum()), "giorni_con_posizione": int((S > 0).sum()),
            "valore_azioni_medio_nei_giorni_tenuti": float(S[S > 0].mean()) if (S > 0).any() else 0.0}
    return ser(netto), ser(rend), ser(cost + borrow), stat


def newey_west_alfa(y, x, rit=20):
    X = np.column_stack([np.ones(len(x)), x]); b = np.linalg.lstsq(X, y, rcond=None)[0]
    u = y - X @ b; n = len(y)
    S = (X * u[:, None]).T @ (X * u[:, None]) / n
    for k in range(1, rit + 1):
        G = (X[k:] * u[k:, None]).T @ (X[:-k] * u[:-k, None]) / n
        S += (1 - k / (rit + 1)) * (G + G.T)
    A = np.linalg.inv(X.T @ X / n); V = A @ S @ A / n
    return float(b[0]), float(b[1]), float(b[0] / math.sqrt(V[0, 0])), float(b[1] / math.sqrt(V[1, 1]))


def n10(sh, n_eff, asim, curt, N=10):
    g = 0.5772156649
    sr0 = math.sqrt(1 / (n_eff - 1)) * ((1 - g) * stats.norm.ppf(1 - 1 / N) + g * stats.norm.ppf(1 - 1 / (N * math.e)))
    return prob_non_fortuna(sh, n_eff, asim, curt, soglia_annua=sr0 * math.sqrt(GIORNI))


def commit():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    except Exception:
        return "?"


def main():
    P, dv, spy, cal, u, ctl = prepara()
    R = giorni_reazione(P, cal, u)
    ctl["giorni_di_reazione_accettati_totali"] = int(len(R))
    (RIS / "controlli_dati.json").write_text(json.dumps(ctl, indent=1, ensure_ascii=False), encoding="utf-8")
    spy_r = spy["Close"].pct_change().dropna()
    tutto = json.loads((RIS / "esami.json").read_text(encoding="utf-8")) if (RIS / "esami.json").exists() and sys.argv[1:] else {}
    nuovo = not (QUI / "varianti.csv").exists()
    f = open(QUI / "varianti.csv", "a", newline="", encoding="utf-8"); w = csv.writer(f)
    if nuovo:
        w.writerow(["ora_utc", "prova", "variante", "descrizione", "commit", "posizioni_entrate", "giorni", "sharpe", "annuo", "t_robusto",
                    "probabilita", "beta", "esito"])
    solo = sys.argv[1:]                      # per rieseguire solo alcune varianti (le altre restano come sono)
    for nome, desc in VARIANTI:
        if solo and nome not in solo:
            continue
        try:
            W, RATE, stw = costruisci(nome, R, P, dv, cal, u)
            x, lordo, costi, st = simula(W, RATE, P, spy, cal)
            st.update(stw)
            controlla_serie(x, prova=5)
            conf = spy_r.reindex(x.index).fillna(0.0)
            es = esame(x, conf)
            alfa, beta, ta, tb = newey_west_alfa(x.to_numpy(float), conf.to_numpy(float))
            iv = es["in_vigore"]; m = es["misure"]
            p10 = n10(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"])
            an = es["per_anno"]
            peggiori = sorted(an.items(), key=lambda kv: kv[1])[:5]
            ult5 = misure(x[x.index.year >= 2020]); ult5_anni = {a: v for a, v in an.items() if a >= 2020}
            mot = list(es["esame"]["motivi"])
            if not -0.3 <= beta <= 0.3: mot.append(f"beta {beta:.2f} fuori da -0,3..+0,3")
            if not es["confronto_spy"]["sharpe_piu_alto"]: mot.append("Sharpe non sopra lo SPY")
            if es["confronto_spy"]["probabilita_di_battere_lo_spy"] < 0.80: mot.append("probabilita' di battere lo SPY sotto 0,80")
            es.update({"beta": beta, "alfa_annuo": alfa * GIORNI, "t_alfa": ta, "t_beta": tb, "probabilita_10_famiglie": p10,
                       "peggiori_5_anni": peggiori, "ultimi_5_anni": ult5, "ultimi_5_anni_per_anno": ult5_anni,
                       "costo_medio_giornaliero": float(costi.mean()), "costo_annuo": float(costi.mean() * GIORNI),
                       "lordo_annuo": float(lordo.mean() * GIORNI), "stat": st, "motivi": mot, "passa": not mot,
                       "misurabile_300_posizioni": st["posizioni_entrate"] >= 300, "inizio": str(x.index[0].date())})
            x.to_csv(RIS / f"rendimenti_variante_{nome}.csv", header=["netto"])
            tutto[nome] = es
            w.writerow([datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), 5, nome, desc, commit(),
                        st["posizioni_entrate"], m["giorni"], round(m["sharpe"], 3), round(m["annuo_somma"], 4), round(iv["t_robusto"], 2),
                        round(iv["probabilita"], 3), round(beta, 3), "; ".join(mot) if mot else "passa"])
        except Exception as ex:
            w.writerow([datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), 5, nome, desc, commit(), "", "", "",
                        "", "", "", "", f"ERRORE {type(ex).__name__}: {ex}"])
            tutto[nome] = {"errore": str(ex)}
        f.flush()
    f.close()
    (RIS / "esami.json").write_text(json.dumps(tutto, indent=1, default=str, ensure_ascii=False), encoding="utf-8")
    for nome, es in tutto.items():
        if "errore" in es:
            print(nome, "ERRORE", es["errore"]); continue
        m, iv = es["misure"], es["in_vigore"]
        print(f"V{nome} pos {es['stat']['posizioni_entrate']} gg {m['giorni']} annuo {m['annuo_somma']:.3f} sh {m['sharpe']:.2f} "
              f"dsc {m['discesa_max']:.3f} t {iv['t_robusto']:.2f} p {iv['probabilita']:.2f} beta {es['beta']:.2f} passa {es['passa']}")


if __name__ == "__main__":
    main()
