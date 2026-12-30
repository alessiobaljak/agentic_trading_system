"""Prova 237, controllo dei dati (nessun rendimento): i massimi e minimi giornalieri sospetti confrontati con le barre al minuto di Alpaca in seduta (9:30-16:00 di New York)."""
import time
import pandas as pd, requests
from pathlib import Path

QUI = Path(__file__).parent


def seduta(s, g):
    r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params={"symbols": s, "timeframe": "1Min", "start": f"{g}T09:30:00-05:00" if g[5:7] in ("01", "02", "12") else f"{g}T09:30:00-04:00",
                     "end": f"{g}T15:59:00-05:00" if g[5:7] in ("01", "02", "12") else f"{g}T15:59:00-04:00", "limit": 10000, "adjustment": "all", "feed": "sip", "asof": "2024-12-31"}, timeout=60)
    time.sleep(.7); r.raise_for_status()
    b = (r.json().get("bars") or {}).get(s, [])
    return (max(x["h"] for x in b), min(x["l"] for x in b)) if b else (None, None)


if __name__ == "__main__":
    c = pd.read_csv(QUI / "risultati" / "controlli.csv"); R = []
    for x in c[c.tipo == "ombra oltre 30%"].itertuples():
        o, h, l, cl = [float(v) for v in x.valore.strip("[]").split(",")]; hm, lm = seduta(x.titolo, x.giorno)
        R.append((x.titolo, x.giorno, h, hm, l, lm))
    d = pd.DataFrame(R, columns=["titolo", "giorno", "massimo_giorno", "massimo_minuti", "minimo_giorno", "minimo_minuti"]); d.to_csv(QUI / "risultati" / "minuti.csv", index=False)
    print(d.to_string(index=False))
