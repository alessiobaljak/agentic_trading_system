"""Prova 2: il giro del mese su SPY (regole: stock/ricerca/prova_002/REGOLE.md). Tre varianti. Risultati su file."""
import json, datetime, traceback
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_001.esame import esame, misure

QUI = Path(__file__).parent
DATI = QUI.parent / "dati"
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
C_IN, C_OUT = 0.0001, 0.0001 + 20.60e-6
VARIANTI = {"1 T-1 -> 3o giorno": (1, 3), "2 T-1 -> 1o giorno": (1, 1), "3 T-4 -> 3o giorno": (4, 3)}


def giri(adj, entra_prima, esce_giorno):
    """Giri completi: (riga di entrata, riga di uscita)."""
    ym = pd.Series(adj.index.year * 100 + adj.index.month)
    mesi = pd.Series(np.arange(len(adj))).groupby(ym.values).agg(["min", "max"])
    chiavi = list(mesi.index); out = []
    for a, b in zip(chiavi[:-1], chiavi[1:]):
        ent = int(mesi.loc[a, "max"]) - entra_prima
        usc = int(mesi.loc[b, "min"]) + esce_giorno - 1
        if ent < 0 or usc > int(mesi.loc[b, "max"]):
            continue
        out.append((ent, usc))
    return out


def serie(adj, gi, costi=True):
    r = adj.pct_change().fillna(0.0).to_numpy(); x = np.zeros(len(adj)); m = np.zeros(len(adj), bool); gl = []
    for ent, usc in gi:
        x[ent + 1:usc + 1] = r[ent + 1:usc + 1]; m[ent + 1:usc + 1] = True
        c = (C_IN + C_OUT) if costi else 0.0
        if costi:
            x[ent] -= C_IN; x[usc] -= C_OUT
        gl.append((adj.index[ent], adj.index[usc], adj.iloc[usc] / adj.iloc[ent] - 1 - c))
    return pd.Series(x, index=adj.index), pd.Series(m, index=adj.index), gl


def main():
    d = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    controlla_serie(d, prova=2)
    adj = d["Adj Close"]
    gap = d.index.to_series().diff().dt.days
    ret = adj.pct_change()
    chk = {"giorni": len(d), "primo": str(d.index[0].date()), "ultimo": str(d.index[-1].date()),
           "buchi_oltre_4_giorni": [(str(i.date()), int(g)) for i, g in gap[gap > 4].items()],
           "valori_vuoti": int(d[["Close", "Adj Close"]].isna().any(axis=1).sum()),
           "salti_giornalieri_oltre_15%": [(str(i.date()), round(float(v), 4)) for i, v in ret[ret.abs() > 0.15].items()]}
    out, righe = {}, []
    f = QUI / "varianti.csv"
    for nome, (ep, eg) in VARIANTI.items():
        for costi in (True, False):
            lab = "con costi" if costi else "senza costi"
            ora = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
            try:
                gi = giri(adj, ep, eg)
                x, m, gl = serie(adj, gi, costi)
                i0 = gi[0][0]
                x, m, tn = x.iloc[i0:], m.iloc[i0:], ret.iloc[i0:]
                r = esame(x, tn)
                r["ultimi5_2020_2024"] = esame(x[x.index.year >= 2020], tn)
                g = np.array([v for _, _, v in gl])
                r["giri"] = {"numero": len(g), "guadagno_medio": float(g.mean()), "in_guadagno": float((g > 0).mean()),
                             "primo_ingresso": str(gl[0][0].date()), "ultima_uscita": str(gl[-1][1].date()),
                             "guadagno_medio_2020_2024": float(np.mean([v for a, b, v in gl if b.year >= 2020])),
                             "giri_2020_2024": int(sum(1 for a, b, v in gl if b.year >= 2020))}
                r["quota_giorni_a_mercato"] = float(m.mean())
                r["sharpe_solo_giorni_a_mercato"] = float(misure(x[m])["sharpe"])
                r["costo_per_giro"] = (C_IN + C_OUT) if costi else 0.0
                out[f"{nome} | {lab}"] = r
                esito = "ok" if not r["esame"]["motivi"] else "; ".join(r["esame"]["motivi"])
                righe.append({"ora_utc": ora, "prova": 2, "variante": nome, "costi": lab, "giorni": r["misure"]["giorni"], "giri": len(g),
                              "sharpe": round(r["misure"]["sharpe"], 3), "annuo": round(r["misure"]["annuo_composto"], 4), "esito": esito})
            except Exception as e:
                righe.append({"ora_utc": ora, "prova": 2, "variante": nome, "costi": lab, "giorni": 0, "giri": 0, "sharpe": "", "annuo": "",
                              "esito": "ERRORE " + repr(e)})
                traceback.print_exc()
    (RIS / "risultati.json").write_text(json.dumps({"controlli": chk, "varianti": out}, indent=1, ensure_ascii=False, default=str))
    pd.DataFrame(righe).to_csv(f, mode="a", header=not f.exists(), index=False)
    print(json.dumps(chk, ensure_ascii=False, default=str)[:1200])
    for k, r in out.items():
        mm = r["misure"]
        print(k, r["giri"]["numero"], f"annuo {mm['annuo_composto']:.4f} sh {mm['sharpe']:.2f} dd {mm['discesa_max']:.3f} t {r['in_vigore']['t_robusto']:.2f} p {r['in_vigore']['probabilita']:.3f}",
              r["esame"]["anni_non_positivi"], "|".join(r["esame"]["motivi"])[:50])


if __name__ == "__main__":
    main()
