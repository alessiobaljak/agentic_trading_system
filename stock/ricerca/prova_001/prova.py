"""Prova 1: la notte su SPY e QQQ (regole: stock/ricerca/prova_001/REGOLE.md). Tre varianti, con e senza costi. Risultati su file."""
import json, datetime
from pathlib import Path
import pandas as pd
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_001.esame import esame, misure

QUI = Path(__file__).parent
DATI = QUI.parent / "dati"
COSTO = 0.0001 + 0.0001 + 20.60e-6          # 0,02206% a notte
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)


def carica(s):
    d = pd.read_csv(DATI / f"{s}.csv", index_col=0, parse_dates=True)
    controlla_serie(d, prova=1)
    f = d["Adj Close"] / d["Close"]
    ap, ch = d["Open"] * f, d["Adj Close"]
    notte = ap / ch.shift(1) - 1
    giorno = ch / ap - 1
    tutto = ch / ch.shift(1) - 1
    return pd.DataFrame({"notte": notte, "giorno": giorno, "tutto": tutto, "apertura": d["Open"], "adj": ch}).iloc[1:]


def controlli(s, d):
    raw = pd.read_csv(DATI / f"{s}.csv", index_col=0, parse_dates=True)
    gap = raw.index.to_series().diff().dt.days
    return {"giorni": len(raw), "primo": str(raw.index[0].date()), "ultimo": str(raw.index[-1].date()),
            "aperture_zero_o_assenti": int((raw["Open"].isna() | (raw["Open"] <= 0)).sum()),
            "buchi_oltre_4_giorni_di_calendario": [(str(i.date()), int(g)) for i, g in gap[gap > 4].items()],
            "salti_notte_oltre_15%": [(str(i.date()), round(float(v), 4)) for i, v in d["notte"][d["notte"].abs() > 0.15].items()],
            "righe_con_valori_vuoti": int(raw[["Open", "Close", "Adj Close"]].isna().any(axis=1).sum())}


def main():
    spy, qqq = carica("SPY"), carica("QQQ")
    chk = {"SPY": controlli("SPY", spy), "QQQ": controlli("QQQ", qqq)}
    comuni = spy.index.intersection(qqq.index)
    chk["date_di_SPY_dal_1999-03-11_non_in_QQQ"] = [str(i.date()) for i in spy.index[spy.index >= qqq.index[0]].difference(qqq.index)]
    chk["date_di_QQQ_non_in_SPY"] = [str(i.date()) for i in qqq.index.difference(spy.index)]
    varianti = {"1 SPY": (spy["notte"], spy["tutto"]), "2 QQQ": (qqq["notte"], spy["tutto"]),
                "3 meta SPY meta QQQ": ((spy["notte"].reindex(comuni) + qqq["notte"].reindex(comuni)) / 2, spy["tutto"])}
    out, righe = {}, []
    for nome, (lordo, spy_bh) in varianti.items():
        lordo = lordo.dropna()
        for costi, serie in (("con costi", lordo - COSTO), ("senza costi", lordo)):
            r = esame(serie, spy_bh)
            r["ultimi5_2020_2024"] = esame(serie[serie.index.year >= 2020], spy_bh)
            r["cinque_anni_peggiori"] = dict(sorted(r["per_anno_composto"].items(), key=lambda kv: kv[1])[:5])
            r["giorno_per_confronto"] = misure((spy if nome.startswith("1") else qqq if nome.startswith("2") else
                                                (spy["giorno"].reindex(comuni) + qqq["giorno"].reindex(comuni)) / 2).pipe(lambda z: z["giorno"] if isinstance(z, pd.DataFrame) else z).dropna())
            out[f"{nome} | {costi}"] = r
            righe.append({"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 1, "variante": nome,
                          "costi": costi, "giorni": r["misure"]["giorni"], "sharpe": round(r["misure"]["sharpe"], 3),
                          "annuo": round(r["misure"]["annuo_composto"], 4), "esito": "ok" if not r["esame"]["motivi"] else "; ".join(r["esame"]["motivi"])})
    (RIS / "risultati.json").write_text(json.dumps({"controlli": chk, "varianti": out}, indent=1, ensure_ascii=False, default=str))
    f = QUI / "varianti.csv"
    pd.DataFrame(righe).to_csv(f, mode="a", header=not f.exists(), index=False)
    print(json.dumps(chk, ensure_ascii=False, default=str)[:1500])


if __name__ == "__main__":
    main()
