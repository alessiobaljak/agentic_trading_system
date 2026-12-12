"""Prova 3: la deriva dopo la reazione agli utili (regole: REGOLE.md; scelte: VERIFICA.md). Tre varianti. Risultati su file.
Uso: python3 -m stock.ricerca.prova_003.prova"""
import csv, datetime, json, math, subprocess, sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

from stock.ricerca import dati_comuni as dc
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_001.esame import esame, misure, per_anno, GIORNI, prob_non_fortuna

QUI = Path(__file__).parent
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
VARIANTI = [("1", 0.04, 20), ("2", 0.04, 40), ("3", 0.08, 20)]
POSTI, W = 50, 1 / 50
MOLT, MEDIANA_G, DISTANZA = 3.0, 60, 55
ASTA = 0.5
SEC, PRESTITO = 0.0000206, 0.03
TIPO = lambda top: 0.0002 if top else 0.0005
SPY_COSTO = 0.0002


def terzo_venerdi(d):
    return d.month in (3, 6, 9, 12) and d.weekday() == 4 and 15 <= d.day <= 21


def prepara():
    d = dc.giornalieri_universo(500)
    controlla_serie(d["ora"], prova=3)
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
    spy.index = spy.index.tz_localize(None).normalize(); controlla_serie(spy, prova=3)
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


def eventi(P, dv, spy, cal, u):
    """Giorni di reazione accettati (volume, distanza, esclusioni), con reazione e requisiti di universo. Solo dati fino a R."""
    mesi = pd.DatetimeIndex(sorted(u.mese.unique()))
    membri = {m: set(g.simbolo) for m, g in u.groupby("mese")}
    mese_di = lambda t: pd.Timestamp(t.year, t.month, 1)
    ultimo_g = pd.Series(cal, index=cal).groupby([cal.year, cal.month]).max().to_dict()
    primo_g = pd.Series(cal, index=cal).groupby([cal.year, cal.month]).min().to_dict()
    spyc = spy["Close"]; spyr = spyc.pct_change()
    med_dv = dv.rolling(MEDIANA_G, min_periods=30).median()
    out = []
    for s in P["Close"].columns:
        v = P["Volume"][s].dropna(); v = v[v >= 0]
        c = P["Close"][s].dropna()
        if len(v) <= MEDIANA_G:
            continue
        med = v.rolling(MEDIANA_G, min_periods=MEDIANA_G).median().shift(1)
        spike = (med > 0) & (v >= MOLT * med)
        giorni = v.index
        pos = {t: i for i, t in enumerate(giorni)}
        ultimo_acc = -10**9
        for t in giorni[spike.reindex(giorni).fillna(False).to_numpy()]:
            if terzo_venerdi(t):
                continue
            m = mese_di(t)
            dentro = lambda mm: s in membri.get(mm, ())
            if t == primo_g[(t.year, t.month)] and dentro(m) and not dentro(m - pd.offsets.MonthBegin(1)) and m != mesi[0]:
                continue
            if t == ultimo_g[(t.year, t.month)] and dentro(m) and not dentro(m + pd.offsets.MonthBegin(1)) and m != mesi[-1]:
                continue
            i = pos[t]
            if i - ultimo_acc < DISTANZA:
                continue
            ultimo_acc = i
            if i == 0 or not dentro(m):
                continue
            tp = giorni[i - 1]
            ic = cal.get_loc(t)
            if ic == 0 or cal[ic - 1] != tp:
                continue                       # manca la barra R-1: l'evento non c'e'
            if not (c.get(tp, 0) >= 5 and c.get(t, 0) >= 5):
                continue
            rea = c[t] / c[tp] - 1 - spyr[t]
            top = None
            out.append({"simbolo": s, "R": t, "ic": ic, "reazione": float(rea), "mese": m})
    e = pd.DataFrame(out)
    # costo: la classifica per valore scambiato fra i membri del mese, al giorno R (fino a R compreso)
    top = []
    for m, g in e.groupby("mese"):
        mem = sorted(membri[m]);
        for t, gg in g.groupby("R"):
            r = med_dv.loc[t, [x for x in mem if x in med_dv.columns]].dropna().rank(ascending=False)
            for i in gg.index:
                top.append((i, bool(r.get(e.at[i, "simbolo"], 10**9) <= 100)))
    e["top100"] = pd.Series(dict(top))
    return e


def simula(e, P, spy, cal, S, H):
    sig = e[e.reazione.abs() >= S].copy()
    sig["lato"] = np.where(sig.reazione > 0, 1, -1)
    sig["ordine"] = sig.reazione.abs()
    sig = sig.sort_values(["ic", "ordine", "simbolo"], ascending=[True, False, True])
    n = len(cal)
    O, C = P["Open"], P["Close"]
    so, sc = spy["Open"].to_numpy(float), spy["Close"].to_numpy(float)
    notti = np.array([(cal[i + 1] - cal[i]).days if i + 1 < n else 1 for i in range(n)], float)
    rend, cost, borrow = np.zeros(n), np.zeros(n), np.zeros(n)
    aperte = []                                   # indici di uscita delle posizioni aperte
    stat = {"segnali": int(len(sig)), "entrate": 0, "saltate_senza_posto": 0, "saltate_senza_barra_o_apertura": 0,
            "uscite_anticipate_per_fine_dati": 0, "lunghe": 0, "corte": 0}
    reg = []
    for r in sig.itertuples():
        ent = r.ic + 1
        if ent >= n:
            continue
        aperte = [x for x in aperte if x >= ent]            # chi esce alla chiusura di ent-1 libera il posto
        o = O[r.simbolo].iat[ent]
        if not (o > 0) or not (C[r.simbolo].iat[ent] > 0):
            stat["saltate_senza_barra_o_apertura"] += 1; continue
        if len(aperte) >= POSTI:
            stat["saltate_senza_posto"] += 1; continue
        cs = C[r.simbolo].to_numpy(float)
        ex = min(r.ic + H, n - 1)
        valide = np.flatnonzero(~np.isnan(cs[ent:ex + 1])) + ent
        ult = int(valide.max())
        if ult < ex:
            stat["uscite_anticipate_per_fine_dati"] += 1
        ex = ult
        aperte.append(ex)
        cf = pd.Series(cs[ent:ex + 1]).ffill().to_numpy()
        rs = np.empty(len(cf)); rs[0] = cf[0] / o - 1
        rs[1:] = cf[1:] / cf[:-1] - 1
        rp = np.empty(len(cf)); rp[0] = sc[ent] / so[ent] - 1
        rp[1:] = sc[ent + 1:ex + 1] / sc[ent:ex] - 1
        rend[ent:ex + 1] += r.lato * W * (rs - rp)
        tipo = TIPO(r.top100) * ASTA; spyt = SPY_COSTO * ASTA
        for g in (ent, ex):
            cost[g] += W * (tipo + spyt)
        # tassa sulle vendite: due vendite da 1/50 (una azione, una SPY)
        cost[ent] += W * SEC; cost[ex] += W * SEC
        borrow[ent:ex] += W * PRESTITO * notti[ent:ex] / 365.0
        stat["entrate"] += 1; stat["lunghe" if r.lato > 0 else "corte"] += 1
        reg.append((r.simbolo, str(cal[r.ic].date()), str(cal[ent].date()), str(cal[ex].date()), r.lato, round(r.reazione, 4), bool(r.top100)))
    netto = rend - cost - borrow
    primo = int(np.flatnonzero(np.abs(rend) > 0)[0]) if np.any(rend) else 0
    idx = cal[primo:]
    ser = lambda a: pd.Series(a[primo:], index=idx)
    return ser(netto), ser(rend), ser(cost + borrow), stat, reg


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
    e = eventi(P, dv, spy, cal, u)
    ctl["giorni_di_reazione_accettati_nell_universo"] = int(len(e))
    (RIS / "controlli_dati.json").write_text(json.dumps(ctl, indent=1, ensure_ascii=False), encoding="utf-8")
    e.to_csv(RIS / "eventi_reazione.csv", index=False)
    spy_r = spy["Close"].pct_change().dropna()
    tutto = {}
    nuovo = not (QUI / "varianti.csv").exists()
    f = open(QUI / "varianti.csv", "a", newline="", encoding="utf-8"); w = csv.writer(f)
    if nuovo:
        w.writerow(["ora_utc", "prova", "variante", "S", "H", "commit", "eventi_entrati", "giorni", "sharpe", "annuo", "t_robusto",
                    "probabilita", "beta", "esito"])
    for nome, S, H in VARIANTI:
        try:
            x, lordo, costi, st, reg = simula(e, P, spy, cal, S, H)
            controlla_serie(x, prova=3)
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
            passa = not mot
            es.update({"beta": beta, "alfa_annuo": alfa * GIORNI, "t_alfa": ta, "t_beta": tb, "probabilita_10_famiglie": p10,
                       "peggiori_5_anni": peggiori, "ultimi_5_anni": ult5, "ultimi_5_anni_per_anno": ult5_anni,
                       "costo_medio_giornaliero": float(costi.mean()), "costo_annuo": float(costi.mean() * GIORNI),
                       "lordo_annuo": float(lordo.mean() * GIORNI), "stat": st, "motivi": mot, "passa": passa,
                       "misurabile_300_eventi": st["entrate"] >= 300, "inizio": str(x.index[0].date())})
            x.to_csv(RIS / f"rendimenti_variante_{nome}.csv", header=["netto"])
            pd.DataFrame(reg, columns=["simbolo", "R", "entrata", "uscita", "lato", "reazione", "top100"]).to_csv(
                RIS / f"operazioni_variante_{nome}.csv", index=False)
            tutto[nome] = es
            w.writerow([datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), 3, nome, S, H, commit(), st["entrate"],
                        m["giorni"], round(m["sharpe"], 3), round(m["annuo_somma"], 4), round(iv["t_robusto"], 2),
                        round(iv["probabilita"], 3), round(beta, 3), "; ".join(mot) if mot else "passa"])
        except Exception as ex:                       # anche una variante fallita si registra
            w.writerow([datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), 3, nome, S, H, commit(), "", "", "",
                        "", "", "", "", f"ERRORE {type(ex).__name__}: {ex}"])
            tutto[nome] = {"errore": str(ex)}
        f.flush()
    f.close()
    (RIS / "esami.json").write_text(json.dumps(tutto, indent=1, default=str, ensure_ascii=False), encoding="utf-8")
    for nome, es in tutto.items():
        if "errore" in es:
            print(nome, "ERRORE", es["errore"]); continue
        m, iv = es["misure"], es["in_vigore"]
        print(f"V{nome} ev {es['stat']['entrate']} gg {m['giorni']} annuo {m['annuo_somma']:.3f} sh {m['sharpe']:.2f} dsc {m['discesa_max']:.3f} "
              f"t {iv['t_robusto']:.2f} p {iv['probabilita']:.2f} beta {es['beta']:.2f} passa {es['passa']}")


if __name__ == "__main__":
    main()
