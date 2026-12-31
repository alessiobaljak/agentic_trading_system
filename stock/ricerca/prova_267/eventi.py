"""Prova 267, passo 2 ter: la tabella delle casse (data dell'8-K di conclusione, simbolo, mercato), con le correzioni fatte leggendo i testi.
Uso: python3 -m stock.ricerca.prova_267.eventi  ->  eventi.csv"""
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_267.elenco import D

QUI = Path(__file__).parent
# primo 8-K che annuncia la conclusione, dove il primo candidato automatico non lo era (annunci di chiusura della sola offerta o della data attesa)
DATA = {1682593: "2017-01-10", 1700175: "2017-07-12", 1699018: "2017-07-20", 1751783: "2019-02-07", 1751700: "2019-04-30", 1769725: "2019-07-10",
        1778784: "2019-10-22", 1787414: "2020-01-15", 1847360: "2021-07-14", 1846017: "2021-07-15", 1849670: "2021-07-14", 1881592: "2022-01-19",
        1943802: "2023-01-19", 1302387: "2023-07-31", 1951276: "2023-09-20", 1979332: "2023-10-23", 1978811: "2023-11-01", 2013792: "2024-09-20"}
SENZA = {1367859: "non è una trasformazione: offerta legata a una fusione (Wells Financial)",
         1716188: "nessun 8-K di conclusione trovato; titolo su OTC",
         2033615: "conclusione attesa a gennaio 2025: oltre il periodo"}
OTC = {1667840: "BTHT", 1682593: "CCSB", 1700175: "HRGG", 1708715: "SNNF", 1751700: "TEBB", 1769725: "ERKH", 1835385: "(OTC Pink)", 1913838: "VWFB",
       1967306: "MSBB", 1967656: "PFSB", 1978811: "GOVB", 2013792: "EWSB", 2024899: "MFBI"}
SIMBOLO = {1849670: "PBBK", 1846017: "BLFY", 1881592: "NSTS", 1778784: "PVBC", 1787384: "FFBW", 1823365: "GBNY", 1699018: "EFBI"}
SECONDA = {1668340, 1675192, 1667944, 1734875, 1742089, 1769617, 1778784, 1787005, 1787384, 1823365, 1828376, 1847360, 1337068, 1847398, 1874071, 1943802,
           1302387, 1978811, 1767837}


def main():
    s = pd.read_csv(D / "societa.csv")
    s = s[s.sic.astype(str).isin(["6035", "6036", "6022"])]
    c = pd.read_csv(D / "candidati.csv").set_index("cik")
    R = []
    for x in s.itertuples():
        k = x.cik
        r = dict(cik=k, nome=x.nome, sic=x.sic, prima_424B3=x.prima, conclusione="", simbolo="", quotata=False, fase="", nota="")
        if k in SENZA:
            r["nota"] = SENZA[k]
        else:
            r["conclusione"] = DATA.get(k, c.at[k, "data"])
            r["fase"] = "seconda" if k in SECONDA else "prima"
            r["simbolo"] = OTC.get(k) or SIMBOLO.get(k) or str(c.at[k, "simboli"]).split()[0]
            r["quotata"] = k not in OTC
            r["nota"] = "OTC, non quotata su una borsa" if k in OTC else ""
        R.append(r)
    e = pd.DataFrame(R).sort_values(["conclusione", "cik"])
    e.to_csv(QUI / "eventi.csv", index=False)
    q = e[e.quotata]
    print("universo", len(e), "con conclusione", (e.conclusione != "").sum(), "quotate", len(q), "simboli", q.simbolo.nunique())
    print(" ".join(f"{a}:{b}" for a, b in zip(q.simbolo, q.conclusione)))


if __name__ == "__main__":
    main()
