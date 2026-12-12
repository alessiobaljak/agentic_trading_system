"""Prova 11: la tendenza fra settori (regole: prova_011/REGOLE.md, scelte: prova_011/VERIFICA.md). Tre varianti. Risultati su file."""
import json, math, datetime, traceback
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from stock.ricerca.dati_comuni import FONDI, giornalieri_yahoo, barre_alpaca
from stock.ricerca.vault import controlla_serie, taglia
from stock.ricerca.prova_001.esame import esame, misure, GIORNI, RITARDI, SOGLIA_T, SOGLIA_PROBABILITA, prob_non_fortuna

QUI = Path(__file__).parent
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
ASTA, SEC, PRESTITO = 0.0001, 0.0000206, 0.03 / 365
VARIANTI = {1: (0, 21), 2: (21, 126), 3: (21, 252)}   # (giorni saltati, giorni indietro)
NOMI = {1: "1 ultimo mese", 2: "2 da 126 a 21 giorni", 3: "3 da 252 a 21 giorni"}


def pannello(px, spy_idx):
    ap = pd.DataFrame({s: px[s]["AdjOpen"] for s in FONDI}).reindex(spy_idx)
    ch = pd.DataFrame({s: px[s]["AdjClose"] for s in FONDI}).reindex(spy_idx)
    return ap, ch


def strategia(ap, ch, var):
    salta, indietro = VARIANTI[var]
    d = ch.index; n = len(d)
    mesi = pd.Series(range(n), index=d).groupby([d.year, d.month]).max().tolist()   # indice dell'ultimo giorno di borsa di ogni mese
    ritorni, blocchi = {}, []
    for i in mesi:
        if i + 1 >= n or i - max(indietro, 21) < 0:
            continue
        sig = ch.iloc[i - salta] / ch.iloc[i - indietro] - 1 if salta else ch.iloc[i] / ch.iloc[i - 21] - 1
        sig = sig.dropna()
        if len(sig) < 6:
            continue
        ordine = sorted(sig.items(), key=lambda kv: (-kv[1], kv[0]))
        lunghi = [k for k, _ in ordine[:3]]
        ordine2 = sorted(sig.items(), key=lambda kv: (kv[1], kv[0]))
        corti = [k for k, _ in ordine2[:3]]
        w = {k: 1 / 6 for k in lunghi}; w.update({k: -1 / 6 for k in corti})
        blocchi.append((i + 1, w))
    serie, a_prec = {}, {}   # a_prec: esposizione (quota di capitale) dopo la deriva, all'apertura di uscita
    costi_tot = 0.0; n_scambi = 0
    for b, (e, w) in enumerate(blocchi):
        x = blocchi[b + 1][0] if b + 1 < len(blocchi) and blocchi[b + 1][0] > e else None
        fine = x if x is not None else n - 1
        # eventuale blocco finale: x e' None (nessun segnale dopo): si tiene fino all'ultima chiusura
        op0 = ap.iloc[e]
        C_prec = 0.0
        for t in range(e, fine + 1):
            if t == x:
                P = ap.iloc[t]
            else:
                P = ch.iloc[t]
            C = sum(wi * (P[k] / op0[k] - 1) for k, wi in w.items())
            r = (1 + C) / (1 + C_prec) - 1
            if t > e:
                cal = (d[t] - d[t - 1]).days
                corto = sum(abs(wi) * (ch.iloc[t - 1][k] / op0[k]) for k, wi in w.items() if wi < 0) / (1 + C_prec)
                r -= PRESTITO * cal * corto
            serie[d[t]] = (1 + serie[d[t]]) * (1 + r) - 1 if d[t] in serie else r
            C_prec = C
        if x is not None:
            Cx = C_prec
            a = {k: wi * (ap.iloc[x][k] / op0[k]) / (1 + Cx) for k, wi in w.items()}
            nxt = blocchi[b + 1][1]
            b_new = {k: nxt.get(k, 0.0) for k in set(a) | set(nxt)}
            tutti = set(a) | set(b_new)
            scambio = sum(abs(b_new.get(k, 0.0) - a.get(k, 0.0)) for k in tutti)
            venduto = sum(max(a.get(k, 0.0) - b_new.get(k, 0.0), 0.0) for k in tutti)
            c = ASTA * scambio + SEC * venduto
            costi_tot += c; n_scambi += 1
            ritorni[d[x]] = c
        if b == 0:
            c0 = ASTA * 1.0 + SEC * 0.5            # entrata iniziale: scambio 100% del capitale; venduto = parte corta (0,5)
            ritorni[d[e]] = ritorni.get(d[e], 0.0) + c0
            costi_tot += c0
    s = pd.Series(serie).sort_index()
    c = pd.Series(ritorni).reindex(s.index).fillna(0.0)
    return s - c, s, costi_tot, len(blocchi), n_scambi


def regressione(y, x, ritardi=RITARDI):
    X = np.column_stack([np.ones(len(x)), x.to_numpy(float)]); Y = y.to_numpy(float)
    beta = np.linalg.solve(X.T @ X, X.T @ Y); u = Y - X @ beta; n = len(Y)
    inv = np.linalg.inv(X.T @ X)
    Xu = X * u[:, None]
    S = Xu.T @ Xu
    for k in range(1, ritardi + 1):
        G = Xu[k:].T @ Xu[:-k]
        S += (1 - k / (ritardi + 1)) * (G + G.T)
    Vh = inv @ S @ inv
    V0 = inv * (u @ u) / (n - 2)
    return {"alfa_annua": float(beta[0] * GIORNI), "t_alfa_robusto": float(beta[0] / math.sqrt(Vh[0, 0])),
            "t_alfa_semplice": float(beta[0] / math.sqrt(V0[0, 0])), "beta": float(beta[1]),
            "t_beta_robusto": float(beta[1] / math.sqrt(Vh[1, 1]))}


def sr0_famiglie(n_eff, N=10):
    g = 0.5772156649
    return math.sqrt(1 / (n_eff - 1)) * ((1 - g) * stats.norm.ppf(1 - 1 / N) + g * stats.norm.ppf(1 - 1 / (N * math.e))) * math.sqrt(GIORNI)


def valuta(x, spy_tutto):
    x = x.dropna()
    spy = spy_tutto.reindex(x.index)
    r = esame(x, spy)
    r["regressione_spy"] = reg = regressione(x, spy)
    r["cinque_anni_peggiori"] = dict(sorted(r["per_anno_composto"].items(), key=lambda kv: kv[1])[:5])
    r["ultimi5_2020_2024"] = esame(x[x.index.year >= 2020], spy_tutto)["misure"]
    iv = r["in_vigore"]
    r["famiglie_10_non_ufficiale"] = prob_non_fortuna(r["misure"]["sharpe"], iv["giorni_efficaci"], r["misure"]["asimmetria"],
                                                      r["misure"]["curtosi"], soglia_annua=sr0_famiglie(iv["giorni_efficaci"]))
    motivi = list(r["esame"]["motivi"])
    cs = r["confronto_spy"]
    if not cs["sharpe_piu_alto"]: motivi.append("Sharpe non sopra lo SPY")
    if cs["probabilita_di_battere_lo_spy"] < SOGLIA_PROBABILITA: motivi.append(f"probabilita' di battere lo SPY {cs['probabilita_di_battere_lo_spy']:.2f} sotto 0,80")
    if not -0.3 <= reg["beta"] <= 0.3: motivi.append(f"beta {reg['beta']:.2f} fuori da -0,3/+0,3")
    r["esame"]["motivi_completi"] = motivi
    r["esame"]["passa"] = not motivi
    return r


def riga(var, fonte, periodo, r, costi, note=""):
    return {"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 11, "variante": NOMI[var],
            "fonte": fonte, "periodo": periodo, "giorni": r["misure"]["giorni"] if r else 0, "sharpe": round(r["misure"]["sharpe"], 3) if r else "",
            "annuo_composto": round(r["misure"]["annuo_composto"], 4) if r else "", "t_robusto": round(r["in_vigore"]["t_robusto"], 2) if r else "",
            "beta": round(r["regressione_spy"]["beta"], 3) if r else "",
            "esito": ("PASSA" if r["esame"]["passa"] else "; ".join(r["esame"]["motivi_completi"])) if r else "ERRORE", "note": note}


def main():
    righe, out, chk = [], {}, {}
    px = giornalieri_yahoo(FONDI)
    for s, d in px.items():
        controlla_serie(d, prova=11)
        raw = d.index.to_series().diff().dt.days
        chk[s] = {"giorni": len(d), "primo": str(d.index[0].date()), "ultimo": str(d.index[-1].date()),
                  "aperture_zero_o_vuote": int((d["Open"].isna() | (d["Open"] <= 0)).sum()),
                  "buchi_oltre_4_giorni": [(str(i.date()), int(g)) for i, g in raw[raw > 4].items()],
                  "salti_oltre_15%": [(str(i.date()), round(float(v), 3)) for i, v in (d["AdjClose"].pct_change().abs()[lambda z: z > 0.15]).items()]}
    spy_idx = px["SPY"].index
    chk["date_diverse_dai_12_fondi_vs_SPY"] = {s: [len(px[s].index.difference(spy_idx)), len(spy_idx[spy_idx >= px[s].index[0]].difference(px[s].index))] for s in FONDI}
    ap, ch = pannello(px, spy_idx)
    spy_tutto = px["SPY"]["AdjClose"].pct_change()
    alp = None
    try:
        alp = {}
        for s in FONDI:
            b = barre_alpaca(s, "1Day", "2015-01-01", "2024-12-31", "all")
            if len(b) == 0:
                raise RuntimeError(f"nessuna barra Alpaca per {s}")
            b = b.copy(); b.index = pd.DatetimeIndex(b.index.tz_localize(None)).normalize()
            b = b[~b.index.duplicated()]
            alp[s] = pd.DataFrame({"AdjOpen": b["Open"], "AdjClose": b["Close"]})
        chk["alpaca"] = {s: [len(alp[s]), str(alp[s].index[0].date()), str(alp[s].index[-1].date())] for s in FONDI}
    except Exception as e:
        chk["alpaca"] = f"non disponibile: {type(e).__name__}: {str(e)[:200]}"; alp = None
    for var in (1, 2, 3):
        for fonte, periodo in (("yahoo", "1999-2024"), ("yahoo", "2016-2024"), ("alpaca", "2016-2024")):
            chiave = f"{NOMI[var]} | {fonte} {periodo}"
            try:
                if fonte == "yahoo":
                    net, lordo, costi, nb, ns = strategia(ap, ch, var); spy = spy_tutto
                else:
                    if alp is None:
                        righe.append(riga(var, fonte, periodo, None, 0, chk["alpaca"])); continue
                    idx = alp["SPY"].index
                    a_ap = pd.DataFrame({s: alp[s]["AdjOpen"] for s in FONDI}).reindex(idx)
                    a_ch = pd.DataFrame({s: alp[s]["AdjClose"] for s in FONDI}).reindex(idx)
                    net, lordo, costi, nb, ns = strategia(a_ap, a_ch, var); spy = alp["SPY"]["AdjClose"].pct_change()
                if periodo == "2016-2024":
                    net, lordo = net[net.index.year >= 2016], lordo[lordo.index.year >= 2016]
                controlla_serie(net, prova=11)
                r = valuta(net, spy)
                r["lordo"] = misure(lordo)
                r["numero_blocchi_mensili"] = nb; r["costo_totale_in_quota_di_capitale_somma"] = costi
                r["costo_medio_per_mese"] = costi / max(nb, 1)
                out[chiave] = r
                if fonte == "yahoo" and periodo == "1999-2024":
                    net.rename("rendimento_netto").to_csv(RIS / f"serie_variante_{var}.csv")
                righe.append(riga(var, fonte, periodo, r, costi))
            except Exception as e:
                traceback.print_exc()
                righe.append(riga(var, fonte, periodo, None, 0, f"{type(e).__name__}: {str(e)[:150]}"))
    (RIS / "risultati.json").write_text(json.dumps({"controlli": chk, "varianti": out}, indent=1, ensure_ascii=False, default=str))
    f = QUI / "varianti.csv"
    pd.DataFrame(righe).to_csv(f, mode="a", header=not f.exists(), index=False)
    for k, r in out.items():
        m = r["misure"]
        print(f"{k:42s} g={m['giorni']} annuo={m['annuo_composto']:.3f} sh={m['sharpe']:.2f} dd={m['discesa_max']:.2f} t={r['in_vigore']['t_robusto']:.2f} "
              f"beta={r['regressione_spy']['beta']:.2f} {'PASSA' if r['esame']['passa'] else 'no'}")
    print("alpaca:", chk["alpaca"] if isinstance(chk["alpaca"], str) else "ok")


if __name__ == "__main__":
    main()
