"""Cambio fissato ogni mattina dalla Cina (dollaro-yuan, 9:15 di Pechino), 2016-2024, dall'ente dei cambi cinese (safe.gov.cn, gratuito, senza chiave). Il 2015 serve solo da storia.
La pagina dà i yuan per 100 dollari. Controlla solo la copertura dei giorni e conta i casi del segnale: nessuna coppia di valute viene letta.
Uso: PYTHONPATH=. python3 forex/ricerca/prova_052/scarica_fixing.py"""
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path
import pandas as pd

DOVE = Path(__file__).parents[1] / "dati" / "p052" / "tmp"
URL = "https://www.safe.gov.cn/AppStructured/hlw/RMBQuery.do"


def fixing() -> pd.Series:
    f = DOVE / "usdcny_fixing.csv"
    if not f.exists():
        DOVE.mkdir(parents=True, exist_ok=True)
        righe = {}
        for a in range(2015, 2025):
            dati = urllib.parse.urlencode({"startDate": f"{a}-01-01", "endDate": f"{a}-12-31", "queryYN": "true"}).encode()
            r = urllib.request.Request(URL, dati, {"User-Agent": "Mozilla/5.0 (ricerca-forex)"})
            html = urllib.request.urlopen(r, timeout=90).read().decode("utf-8", "replace")
            trovate = re.findall(r"(20\d\d-\d\d-\d\d)\s*</td>\s*<td[^>]*>\s*([\d.]+)", html)
            if len(trovate) < 230:
                raise RuntimeError(f"{a}: solo {len(trovate)} giorni")
            for g, x in trovate:
                righe[g] = float(x) / 100
            time.sleep(3.0)
        pd.Series(righe, name="fixing").sort_index().rename_axis("giorno").to_csv(f)
    s = pd.read_csv(f, index_col=0, parse_dates=True)["fixing"]
    return s[s.index <= "2024-12-31"]


if __name__ == "__main__":
    s = fixing()
    v = (s / s.shift(1) - 1).dropna()
    m = v.abs().rolling(250, min_periods=60).median().shift(1)
    righe = []
    for a, g in v.groupby(v.index.year):
        righe.append((a, int((s.index.year == a).sum()), int((g != 0).sum()), int((g.abs() > m[g.index]).sum()), int((g.abs() >= 0.001).sum()), int((g.abs() >= 0.002).sum())))
    t = pd.DataFrame(righe, columns=["anno", "giorni", "variazione_non_zero", "sopra_mediana_250", "almeno_0_10", "almeno_0_20"])
    t.to_csv(Path(__file__).with_name("conteggio_fixing.csv"), index=False)
    print(t.to_string(index=False))
    print("buchi oltre 5 giorni:", [(str(i.date()), int(d)) for i, d in s.index.to_series().diff().dt.days.items() if d > 5][:30])
