"""Prova 250: barre giornaliere dei fondi dei paesi (Alpaca, rettifica «all», sola lettura) e controlli dei dati di prezzo, prima di ogni rendimento.
Uso: python3 -m stock.ricerca.prova_250.fondi -> dati/p250/fondi.parquet e prova_250/controllo_dati.json"""
import glob, json, time
from pathlib import Path
import numpy as np, pandas as pd, requests

QUI = Path(__file__).parent
DATI = QUI.parent / "dati"
D = DATI / "p250"
FONDI = "EWJ EWG EWU EWC EWA EWZ EWW MCHI INDA EWY EWT EWQ EWI EWP EWL EWH EWS EZA VGK VPL ILF EEM ACWX".split()


def scarica():
    R, tok = [], None
    while True:
        p = dict(symbols=",".join(FONDI), timeframe="1Day", start="2015-01-01", end="2024-12-31", adjustment="all", feed="sip", limit=10000)
        if tok:
            p["page_token"] = tok
        time.sleep(1.2)
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=p, timeout=90)
        if r.status_code == 429:
            time.sleep(10)
            continue
        r.raise_for_status()
        j = r.json()
        for s, L in (j.get("bars") or {}).items():
            R += [(s, x["t"][:10], x["o"], x["c"], x["v"]) for x in L]
        tok = j.get("next_page_token")
        if not tok:
            break
    d = pd.DataFrame(R, columns=["sim", "g", "o", "c", "v"])
    d["g"] = pd.to_datetime(d.g)
    return d[(d.g <= "2024-12-31") & (d.v > 0)]


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    if not (D / "fondi.parquet").exists():
        scarica().to_parquet(D / "fondi.parquet", index=False)
    f = pd.read_parquet(D / "fondi.parquet")
    y = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    cal = y.index[(y.index >= "2016-01-04") & (y.index <= "2024-12-31")]
    F = f.pivot(index="g", columns="sim", values="c").reindex(cal)
    out = {"fondi": int(F.shape[1]), "buchi_fondi": {s: int(n) for s, n in F.isna().sum().items() if n}}
    m = F.groupby(cal.to_period("M")).last().pct_change()
    out["fondi_mese_oltre_35pc"] = int((m.abs() > .35).sum().sum())
    try:                                                        # confronto con Yahoo (chiusure con dividendi)
        import yfinance as yf
        z = yf.download(FONDI, start="2015-12-01", end="2025-01-01", progress=False, auto_adjust=False)["Adj Close"]
        my = z.reindex(cal).groupby(cal.to_period("M")).last().pct_change()
        dif = (m - my[m.columns]).abs()
        out["yahoo"] = {"mesi_fondo": int(dif.count().sum()), "diff_media": float(dif.stack().mean()), "oltre_1pc": int((dif > .01).sum().sum()),
                        "peggiori": {f"{s} {i}": round(float(v), 4) for (i, s), v in dif.stack().nlargest(8).items()}}
    except Exception as e:
        out["yahoo"] = f"non eseguito: {e}"
    # il pannello delle barre giornaliere di tutte le azioni
    d = pd.read_parquet(DATI / "p176d_barre.parquet", columns=["col", "simbolo", "data", "c_a", "c_r", "o_a", "v_a", "dollari"])
    out["pannello"] = {"righe": len(d), "serie": int(d.col.nunique()), "da": str(d.data.min().date()), "a": str(d.data.max().date()),
                       "volume_zero": int((d.v_a <= 0).sum()), "doppie_serie_giorno": int(d.duplicated(["col", "data"]).sum()),
                       "prezzi_non_positivi": int((~((d.c_a > 0) & (d.c_r > 0) & (d.o_a > 0))).sum())}
    d = d[d.v_a > 0]
    out["pannello"]["giorni_mancanti_calendario"] = int(len(cal.difference(pd.DatetimeIndex(d.data.unique()))))
    # copertura: le 1000 piu' scambiate di ogni mese nelle barre mensili di casa ci sono nel pannello?
    a = pd.read_csv(DATI / "mensili_tutti.csv.gz", parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False, na_values={"PrezzoMedio": [""]})
    a["dol"] = a.Volume * a.PrezzoMedio.fillna(a.Close)
    a["m"] = a.ora.dt.to_period("M")
    top = a[(a.Close >= 5) & (a.m <= "2024-11")].sort_values("dol", ascending=False).groupby("m").head(1000)
    ho = set(zip(d.simbolo, d.data.dt.to_period("M")))
    top = top.assign(c=[(s, p) in ho for s, p in zip(top.simbolo, top.m)])
    el = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False)
    out["copertura_top1000_mensile"] = float(top.c.mean())
    out["mancanti_piu_frequenti"] = top[~top.c].simbolo.value_counts().head(25).to_dict()
    # confronto a campione con i file per simbolo scaricati a parte
    rng = np.random.default_rng(250)
    files = sorted(glob.glob(str(DATI / "alpaca_*_1Day_2015-01-01_2024-12-31_raw.csv.gz")))
    uno = d[~d.simbolo.duplicated() | True]
    G = {s: x for s, x in uno[uno.simbolo.isin({Path(p).name.split("_")[1] for p in files})].groupby("simbolo")}
    scarti, n = [], 0
    for p in rng.permutation(files):
        s = Path(p).name.split("_")[1]
        if s not in G:
            continue
        r = pd.read_csv(p, usecols=["ora", "Close", "Open"])
        r.index = pd.to_datetime(r.ora.str[:10])
        x = G[s].drop_duplicates("data").set_index("data")
        k = x.index.intersection(r.index)
        if len(k) < 100:
            continue
        scarti.append(float(((x.c_r[k] / r.Close[k] - 1).abs() > .005).mean()))
        n += 1
        if n == 200:
            break
    out["campione_chiusure_grezze"] = {"titoli": n, "quota_giorni_diversi_media": float(np.mean(scarti)), "titoli_con_oltre_5pc_giorni_diversi": int(sum(q > .05 for q in scarti))}
    (QUI / "controllo_dati.json").write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps(out, default=str))
