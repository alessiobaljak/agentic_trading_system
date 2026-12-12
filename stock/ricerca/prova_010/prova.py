"""Prova 10: il rimbalzo della settimana fra 12 fondi (regole: REGOLE.md; scelte: VERIFICA.md). Esame importato da prova_001/esame.py."""
import json, math, datetime, traceback
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from stock.ricerca.dati_comuni import giornalieri_yahoo, barre_alpaca, FONDI
from stock.ricerca.vault import controlla_serie, taglia
from stock.ricerca.prova_001.esame import esame, misure, prob_non_fortuna, rapporto_robusto, varianza_lunga, GIORNI

QUI = Path(__file__).parent
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
COSTO_ASTA, SEC, PRESTITO = 0.0001, 0.0000206, 0.03
VARIANTI = {"1 K=3": dict(k=3, filtro=False), "2 K=3 con filtro SPY agitato": dict(k=3, filtro=True), "3 K=2": dict(k=2, filtro=False)}
SEME = 0  # nessun elemento casuale


def prepara(px):
    O = pd.DataFrame({s: px[s]["AdjOpen"] for s in FONDI}); C = pd.DataFrame({s: px[s]["AdjClose"] for s in FONDI})
    return O, C


def serie_variante(O, C, k, filtro, inizio_taglio=None):
    """Ritorna (serie netta giornaliera, spy tenuto apertura-apertura, info)."""
    inizio = max(px_primo for px_primo in [O[s].first_valid_index() for s in FONDI])
    O, C = O[O.index >= inizio], C.loc[C.index >= inizio]
    mancanti = int(O.isna().any(axis=1).sum()) + int(C.isna().any(axis=1).sum())
    O = O.dropna(); C = C.reindex(O.index).dropna(); O = O.reindex(C.index)
    d = O.index; n = len(d)
    r5 = C / C.shift(5) - 1
    rs = C["SPY"].pct_change()
    sd20 = rs.rolling(20).std()
    ven = pd.Series(range(n), index=d).groupby([d.isocalendar().year.values, d.isocalendar().week.values]).max().sort_values().tolist()
    sig = []   # (posizione del venerdì, pesi)
    for i in ven:
        if i < 5 or i + 1 >= n or r5.iloc[i].isna().any():
            continue
        if filtro:
            if i < 272 or sd20.iloc[i - 252:i + 1].isna().any():
                continue
            attivo = sd20.iloc[i] > sd20.iloc[i - 252:i].median()
        else:
            attivo = True
        w = pd.Series(0.0, index=FONDI)
        if attivo:
            ordine = r5.iloc[i].reset_index(); ordine.columns = ["s", "r"]
            ordine = ordine.sort_values(["r", "s"])
            for s in ordine["s"].iloc[:k]: w[s] = 0.5 / k
            ordine = ordine.sort_values(["r", "s"], ascending=[False, True])
            for s in ordine["s"].iloc[:k]: w[s] = -0.5 / k
        sig.append((i + 1, w))
    ret = {}
    wold = pd.Series(0.0, index=FONDI)
    for q, (e, w) in enumerate(sig):
        fine = sig[q + 1][0] if q + 1 < len(sig) else n - 1   # ultimo giorno j con j+1 esistente: n-2
        dw = w - wold
        costo = COSTO_ASTA * dw.abs().sum() + SEC * (-dw[dw < 0]).sum()
        oe = O.iloc[e]
        eq_prec = 1.0
        for j in range(e, min(fine, n - 1)):
            eq = 1.0 + (w * (O.iloc[j + 1] / oe - 1)).sum()
            rj = eq / eq_prec - 1; eq_prec = eq
            gap = (d[j + 1] - d[j]).days
            rj -= PRESTITO / 365 * gap * (-w[w < 0]).sum()
            if j == e: rj -= costo
            ret[d[j]] = rj
        if e >= n - 1:
            break
        wold = w
    s = pd.Series(ret).sort_index()
    spy = (O["SPY"].shift(-1) / O["SPY"] - 1).reindex(s.index)
    return s, spy, {"primo_giorno": str(s.index[0].date()), "ultimo_giorno": str(s.index[-1].date()), "settimane": len(sig),
                    "settimane_attive": int(sum(1 for _, w in sig if w.abs().sum() > 0)), "righe_con_buchi_scartate": mancanti}


def regressione(x, m):
    ok = pd.concat([x, m], axis=1).dropna(); y, f = ok.iloc[:, 0].to_numpy(), ok.iloc[:, 1].to_numpy()
    X = np.column_stack([np.ones(len(f)), f]); b, *_ = np.linalg.lstsq(X, y, rcond=None); u = y - X @ b
    xtx = np.linalg.inv(X.T @ X); n = len(y)
    s2 = float(u @ u) / (n - 2); t_alfa = b[0] / math.sqrt(s2 * xtx[0, 0])
    Z = X * u[:, None]; S = Z.T @ Z
    for l in range(1, 21):
        G = Z[l:].T @ Z[:-l]; S += (1 - l / 21) * (G + G.T)
    V = xtx @ S @ xtx; t_rob = b[0] / math.sqrt(V[0, 0])
    return {"beta": float(b[1]), "alfa_annuo": float(b[0] * GIORNI), "t_alfa_semplice": float(t_alfa), "t_alfa_robusto": float(t_rob)}


def prob_10_famiglie(x, N=10):
    x = x.dropna(); m = misure(x); r = rapporto_robusto(x, 20); ne = max(3, int(round(len(x) * r)))
    V = 1.0 / (ne - 1); g = 0.5772156649
    sr0 = math.sqrt(V) * ((1 - g) * stats.norm.ppf(1 - 1 / N) + g * stats.norm.ppf(1 - 1 / (N * math.e)))  # per periodo (Sharpe per giorno)
    sr0_annuo = sr0 * math.sqrt(GIORNI) * math.sqrt(GIORNI) / math.sqrt(GIORNI)  # sr0 e' per giorno: annuo = sr0*sqrt(252)
    sr0_annuo = sr0 * math.sqrt(GIORNI)
    return prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"], soglia_annua=sr0_annuo)


def valuta(s, spy):
    r = esame(s, spy)
    reg = regressione(s, spy)
    cs = r["confronto_spy"]
    r["regressione"] = reg
    r["prob_10_famiglie_non_per_verdetto"] = prob_10_famiglie(s)
    ok_beta = -0.3 <= reg["beta"] <= 0.3
    r["esame"]["confronto"] = {"sharpe_piu_alto": cs["sharpe_piu_alto"], "prob_battere_spy": cs["probabilita_di_battere_lo_spy"],
                               "prob_ok": cs["probabilita_di_battere_lo_spy"] >= 0.80, "beta_ok": ok_beta}
    r["esame"]["passa_tutto"] = bool(not r["esame"]["motivi"] and cs["sharpe_piu_alto"] and r["esame"]["confronto"]["prob_ok"] and ok_beta)
    r["cinque_anni_peggiori"] = dict(sorted(r["per_anno_composto"].items(), key=lambda kv: kv[1])[:5])
    return r


def registra(nome, fonte, r, esito, note):
    f = QUI / "varianti.csv"
    riga = {"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 10, "variante": nome, "fonte": fonte,
            "seme": SEME, "giorni": r["misure"]["giorni"] if r else 0, "sharpe": round(r["misure"]["sharpe"], 3) if r else "",
            "annuo_composto": round(r["misure"]["annuo_composto"], 4) if r else "", "esito": esito, "note": note}
    pd.DataFrame([riga]).to_csv(f, mode="a", header=not f.exists(), index=False)


def main():
    px = giornalieri_yahoo(FONDI)
    for s in FONDI: controlla_serie(px[s], prova=10)
    chk = {}
    for s in FONDI:
        raw = px[s]; gap = raw.index.to_series().diff().dt.days
        chk[s] = {"primo": str(raw.index[0].date()), "ultimo": str(raw.index[-1].date()), "giorni": len(raw),
                  "aperture_zero_o_vuote": int((raw["Open"].isna() | (raw["Open"] <= 0)).sum()),
                  "buchi_oltre_4_giorni": [(str(i.date()), int(g)) for i, g in gap[gap > 4].items()],
                  "salti_oltre_15%": [(str(i.date()), round(float(v), 3)) for i, v in raw["AdjClose"].pct_change().abs().loc[lambda z: z > .15].items()],
                  "salti_apertura_oltre_15%": [(str(i.date()), round(float(v), 3)) for i, v in (raw["AdjOpen"] / raw["AdjClose"].shift(1) - 1).abs().loc[lambda z: z > .15].items()]}
    O, C = prepara(px)
    out = {"controlli": chk, "yahoo": {}, "alpaca": {}}
    for nome, p in VARIANTI.items():
        try:
            s, spy, info = serie_variante(O, C, **p)
            controlla_serie(s, prova=10)
            r = valuta(s, spy); r["info"] = info
            r["ultimi5_2020_2024"] = valuta(s[s.index.year >= 2020], spy[spy.index.year >= 2020])
            out["yahoo"][nome] = r
            s.rename("netto").to_csv(RIS / f"serie_yahoo_{nome[0]}.csv")
            registra(nome, "yahoo 1999-2024", r, "passa" if r["esame"]["passa_tutto"] else "; ".join(r["esame"]["motivi"]) or "confronto/beta non passati", json.dumps(info))
        except Exception as e:
            registra(nome, "yahoo 1999-2024", None, "ERRORE", repr(e)); traceback.print_exc()
    # Alpaca 2016-2024 (informativo): partenza dal 2015 solo per il riscaldamento del filtro
    try:
        pa = {}
        for s in FONDI:
            b = barre_alpaca(s, "1Day", "2015-01-01", "2024-12-31", "all")
            b = b.copy(); b.index = pd.DatetimeIndex(b.index.tz_localize(None) if b.index.tz is not None else b.index).normalize()
            b = b[~b.index.duplicated()]; pa[s] = b.rename(columns={"Open": "AdjOpen", "Close": "AdjClose"})
        Oa, Ca = prepara(pa); out["alpaca_giorni"] = {s: len(pa[s]) for s in FONDI}
        for nome, p in VARIANTI.items():
            try:
                s, spy, info = serie_variante(Oa, Ca, **p)
                s, spy = s[s.index.year >= 2016], spy[spy.index.year >= 2016]
                r = valuta(s, spy); r["info"] = info
                ys = out["yahoo"].get(nome); y16 = None
                if ys:
                    sy = pd.read_csv(RIS / f"serie_yahoo_{nome[0]}.csv", index_col=0, parse_dates=True)["netto"]
                    sy = sy[sy.index.year >= 2016]; ok = pd.concat([sy, s], axis=1).dropna()
                    r["correlazione_con_yahoo_2016_2024"] = float(ok.corr().iloc[0, 1])
                    y16 = misure(sy)
                    r["yahoo_stesso_periodo"] = y16
                out["alpaca"][nome] = r
                s.rename("netto").to_csv(RIS / f"serie_alpaca_{nome[0]}.csv")
                registra(nome, "alpaca 2016-2024 (confronto)", r, "informativo", json.dumps(info))
            except Exception as e:
                registra(nome, "alpaca 2016-2024 (confronto)", None, "ERRORE", repr(e)); traceback.print_exc()
    except Exception as e:
        out["alpaca_errore"] = repr(e); registra("tutte", "alpaca 2016-2024 (confronto)", None, "ERRORE", repr(e)[:300])
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    for nome, r in out["yahoo"].items():
        m = r["misure"]; iv = r["in_vigore"]; e = r["esame"]
        print(nome, r["info"]["primo_giorno"], m["giorni"], f"ann {m['annuo_composto']:.3f} sh {m['sharpe']:.2f} dd {m['discesa_max']:.2f} t {iv['t_robusto']:.2f} p {iv['probabilita']:.2f}",
              f"beta {r['regressione']['beta']:.2f} spySh {r['confronto_spy']['misure']['sharpe']:.2f}", "PASSA" if e["passa_tutto"] else e["motivi"])
    print("alpaca:", out.get("alpaca_errore", {k: round(v["misure"]["sharpe"], 2) for k, v in out["alpaca"].items()}))


if __name__ == "__main__":
    main()
