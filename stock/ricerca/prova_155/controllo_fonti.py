"""Prova 155, trappola 44: le quote del file di oggi contro due cose scritte allora. Nessun rendimento.
1) Quote in circolazione al 31 maggio dei bilanci ProShares depositati alla SEC (N-CSR 2019, 2021, 2023).
2) Stima AR(1) dell'indice nello studio di Davies (tabella OA2, ottobre 2006 - dicembre 2016: costante -0,04, coefficiente 0,28, 122 mesi).
Scarica i bilanci in una cartella temporanea (argomento). Lancio dalla radice:
PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_155.controllo_fonti <cartella>"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from lxml import html as L

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"
FONDI = ["SSO", "QLD", "DDM", "SDS", "QID", "DXD"]
BASE = "https://www.sec.gov/Archives/edgar/data/1174610/"
BILANCI = {2019: "000110465919044514/a19-12432_1ncsr.htm", 2021: "000110465921101333/tm2121285-1_ncsrseq1.htm",
           2023: "000110465923087864/tm2320745d1_ncsr.htm"}


def num(s):
    return [float(x.replace(",", "")) for x in re.findall(r"(\d[\d,]*)", s)]


def bilanci(tmp, F):
    righe = []
    for anno, rif in BILANCI.items():
        f = Path(tmp) / f"ncsr{anno}.htm"
        if not f.exists():
            r = requests.get(BASE + rif, timeout=600, headers={"User-Agent": "ricerca-dati generic@example.com"})
            r.raise_for_status()
            f.write_bytes(r.content)
        t = re.sub(r"[ \t\xa0\n\u2009\u2002]+", " ", L.parse(str(f)).getroot().text_content())
        coppie = []
        for m in re.finditer(r"End of period \$(.{0,400}?)SHARE TRANSACTIONS:.{0,900}?Shares outstanding, end of period(.{0,250}?)"
                             r"(?:\(a\)|\*|Amount|See accompanying|[A-Za-z]{4})", t):
            a, q = num(m[1]), num(m[2])
            if len(a) == len(q):
                coppie += [(v, n, i % 2) for i, (v, n) in enumerate(zip(a, q))]
        for s, d in F.items():
            for indietro in (0, 1):
                fine = pd.Timestamp(f"{anno - indietro}-05-31")
                r = d.loc[:fine].iloc[-1]
                vicini = [(abs(v / r["Assets Under Management"] - 1), v, n) for v, n, p in coppie if p == indietro]
                if vicini and min(vicini)[0] < 0.001:
                    sc, v, n = min(vicini)
                    righe.append({"fondo": s, "fine_anno": str(fine.date()), "scarto_patrimonio": sc, "quote_bilancio": n,
                                  "quote_file": r["Shares Outstanding (000)"] * 1000,
                                  "fattore": n / (r["Shares Outstanding (000)"] * 1000)})
    return pd.DataFrame(righe)


def ar1(netto):
    y, x = netto.to_numpy()[1:], netto.to_numpy()[:-1]
    g, a = np.polyfit(x, y, 1)
    return a, g, len(y)


if __name__ == "__main__":
    F = {s: pd.read_csv(DATI / f"proshares_{s}.csv", index_col=0, parse_dates=True) for s in FONDI}
    o = bilanci(sys.argv[1], F)
    # il fattore atteso e' quello dei frazionamenti successivi: un numero tondo (prodotto di 2, 3, 4, 5 e inversi)
    tondi = sorted({2.0 ** a * 3.0 ** b * 5.0 ** c for a in range(-4, 7) for b in (-1, 0, 1) for c in range(-3, 4)})
    o["fattore_tondo"] = [min(tondi, key=lambda k: abs(k / v - 1)) for v in o["fattore"]]
    o["scarto_quote"] = o["fattore"] / o["fattore_tondo"] - 1
    o.to_csv(RIS / "controllo_bilanci_sec.csv", index=False)
    cal = pd.read_csv(DATI / "yahoo_SPY.csv", index_col=0, parse_dates=True).index
    mesi = pd.Series(cal, index=cal).groupby(cal.to_period("M"))
    out = [f"bilanci SEC: {len(o)} confronti su {6 * 6} possibili; scarto massimo delle quote {o['scarto_quote'].abs().max():.5f}; "
           f"scarto massimo del patrimonio {o['scarto_patrimonio'].max():.5f}; oltre 0,1% di quote: {int((o['scarto_quote'].abs() > 0.001).sum())}"]
    for nome, k in (("fine mese (studio)", -1), ("penultimo giorno (regole)", -2)):
        giorni = pd.DatetimeIndex([g.iloc[k] for _, g in mesi])
        giorni = giorni[(giorni >= "2006-09-01") & (giorni <= "2016-12-31")]
        netto = 0
        for s, d in F.items():
            q = d["Shares Outstanding (000)"].reindex(giorni)
            netto = netto + (1 if s in ("SSO", "QLD", "DDM") else -1) * (q / q.shift(1) - 1)
        netto = netto.iloc[1:]
        assert not netto.isna().any()
        a, g, n = ar1(netto)
        out.append(f"AR(1) {nome}: costante {a:+.3f}, coefficiente {g:.3f}, mesi {n}, media netto {netto.mean():+.3f}, dev. {netto.std():.3f}")
    (RIS / "controllo_fonti.txt").write_text("\n".join(out) + "\n")
    print("\n".join(out))
