"""Prova 278: controllo dei dati prima di ogni rendimento della strategia (qui non si calcola nessun rendimento).
1) una versione per ogni fine mese, con abbastanza valori e senza dati pubblicati dopo la data;
2) 10 date ricontrollate con una fonte indipendente (Philadelphia Fed, versioni trimestrali lette a metà febbraio, maggio, agosto, novembre);
3) SPY: giorni contro Alpaca 2016-2024, dividendi per anno; IEF di Yahoo contro Alpaca."""
import io
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests

sys.path.insert(0, "/home/user/agentic_trading_system")
QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import conto as C  # noqa: E402

SCELTE = ["2009-02-27", "2009-11-30", "2010-11-30", "2012-02-29", "2013-11-29", "2016-02-29", "2019-11-29", "2020-05-29",
          "2021-02-26", "2023-11-30"]


def philly():
    """Si salva solo la parte fino al 2024 (versioni fino al quarto trimestre 2024)."""
    f = C.CASA / "philly_ruc_fino_2024.csv"
    if not f.exists():
        r = requests.get("https://www.philadelphiafed.org/-/media/frbp/assets/surveys-and-data/real-time-data/data-files/xlsx/rucqvmd.xlsx",
                         timeout=60, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        t = pd.read_excel(io.BytesIO(r.content))
        col = [t.columns[0]]
        for c in t.columns[1:]:
            anno = int(str(c)[3:5]); anno += 1900 if anno >= 50 else 2000
            if anno <= 2024:
                col.append(c)
        t = t[col]
        t = t[t.iloc[:, 0].astype(str).str[:4].astype(int) <= 2024]
        t.to_csv(f, index=False)
    t = pd.read_csv(f)
    return t.set_index(t.columns[0])


def main():
    out = {}
    fine = C.fine_mesi()
    versioni = {g: C.versione(g) for g in C.giorni_versioni()}
    pochi = [g for g, s in versioni.items() if len(s) < 12]
    dopo = [g for g, s in versioni.items() if s.index[-1] >= pd.Timestamp(g[:7] + "-01")]
    ritardo = {g: (pd.Timestamp(g).year - s.index[-1].year) * 12 + pd.Timestamp(g).month - s.index[-1].month for g, s in versioni.items()}
    out["versioni"] = {"attese": len(C.giorni_versioni()), "con_meno_di_12": pochi, "con_dati_del_mese_stesso_o_dopo": dopo,
                       "ritardo_diverso_da_1_mese": {g: r for g, r in ritardo.items() if r != 1},
                       "buchi_negli_ultimi_12": [g for g, s in versioni.items()
                                                 if (s.index[-1].to_period("M") - s.index[-12].to_period("M")).n != 11]}
    p = philly()
    ultima = versioni[C.giorni_versioni()[-1]]
    righe = []
    for g in SCELTE:
        d = pd.Timestamp(g)
        q = {2: 1, 5: 2, 8: 3, 11: 4}[d.month]
        col = f"RUC{str(d.year)[2:]}Q{q}"
        s = versioni[g].iloc[-12:]
        chiavi = [f"{i.year}:{i.month:02d}" for i in s.index]
        ind = pd.to_numeric(p.reindex(chiavi)[col], errors="coerce").to_numpy()
        # valore rivisto: la versione più lunga disponibile entro il 2024 (scaricata a parte)
        riv = C.versione_rivista().reindex(s.index).to_numpy()
        righe.append({"data": g, "mese_ultimo": str(s.index[-1].date())[:7], "alfred_ultimo": float(s.iloc[-1]), "philly_ultimo": float(ind[-1]),
                      "rivisto_al_2024_12_31": float(riv[-1]), "12_valori_uguali_a_philly": int(np.sum(np.abs(ind - s.to_numpy()) < 1e-9)),
                      "12_valori_diversi_dal_rivisto": int(np.sum(np.abs(riv - s.to_numpy()) > 1e-9))})
    pd.DataFrame(righe).to_csv(QUI / "controllo_10_date.csv", index=False)
    out["dieci_date"] = {"valori_uguali_a_philly_su_120": sum(r["12_valori_uguali_a_philly"] for r in righe),
                         "date_con_ultimo_valore_poi_rivisto": sum(abs(r["alfred_ultimo"] - r["rivisto_al_2024_12_31"]) > 1e-9 for r in righe),
                         "valori_diversi_dal_rivisto_su_120": sum(r["12_valori_diversi_dal_rivisto"] for r in righe)}
    spy, ief = C.prezzi()
    a = pd.read_csv(C.DATI / "alpaca_SPY_1Day_2016-01-01_2024-12-31_raw.csv.gz")
    tempo = [c for c in a.columns if c.lower() in ("ora",)][0]
    a.index = pd.to_datetime(a[tempo].astype(str).str[:10])
    chiusa = [c for c in a.columns if c.lower() in ("c", "close")][0]
    s = spy.loc["2016-01-01":"2024-12-31"]
    diff = (s["Close"] / a[chiusa].reindex(s.index) - 1).abs()
    divi = C.dividendi(spy)
    conta = divi[divi > 0.01].groupby(divi[divi > 0.01].index.year).size()
    out["SPY"] = {"giorni_solo_yahoo": len(s.index.difference(a.index)), "giorni_solo_alpaca": len(a.index.difference(s.index)),
                  "chiusure_oltre_0,5%_da_alpaca": int((diff > 0.005).sum()), "doppi": int(spy.index.duplicated().sum()),
                  "vuoti": int(spy[["Open", "Close", "Adj"]].isna().sum().sum()), "anni_senza_4_dividendi": {int(k): int(v) for k, v in conta.items() if v != 4}}
    b = pd.read_csv(C.DATI / "alpaca_IEF_1Day_2016-01-01_2024-12-31_raw.csv.gz")
    b.index = pd.to_datetime(b[tempo].astype(str).str[:10])
    i = ief.loc["2016-01-01":"2024-12-31"]
    d2 = (i["Close"] / b[chiusa].reindex(i.index) - 1).abs()
    out["IEF"] = {"primo": str(ief.index[0].date()), "ultimo": str(ief.index[-1].date()), "giorni_diversi_da_SPY_2016_2024": len(s.index.symmetric_difference(i.index)),
                  "chiusure_oltre_0,5%_da_alpaca": int((d2 > 0.005).sum()), "vuoti": int(i[["Open", "Close", "Adj"]].isna().sum().sum())}
    (QUI / "controllo_dati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
