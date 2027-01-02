"""La Banca del Giappone non ha un'ora fissa di annuncio: la pagina ufficiale dà solo la data. Qui l'ora di ogni riunione si misura sul dollaro-yen:
fra le 11:25 e le 13:30 di Tokyo, il primo minuto con un'ampiezza di almeno metà della più grande, se questa è almeno 3 punti base e 4 volte la mediana 11:00-11:24.
Dove il movimento è troppo piccolo si mette 11:50, la mediana delle ore misurate arrotondata. Guarda solo l'ampiezza, mai il verso. Solo riunioni fino al 31/12/2024.
Riscrive le righe BOJ di banche_centrali.csv con la colonna `nota`. Uso: PYTHONPATH=. python3 -m forex.ricerca.ora_giappone"""
from pathlib import Path
import pandas as pd
from forex.ricerca import dati

FILE = Path(__file__).parent / "banche_centrali.csv"


def ore(date) -> dict:
    d = dati.minuti("USDJPY", range(2016, 2025)); t = d.index.tz_localize("UTC").tz_convert("Asia/Tokyo")
    d = pd.DataFrame({"amp": ((d.h / d.l - 1) * 1e4).to_numpy(), "g": t.strftime("%Y-%m-%d"), "m": t.hour * 60 + t.minute}); out = {}
    for g in date:
        x = d[d.g == g].set_index("m").amp; prima, x = x[(x.index >= 660) & (x.index < 685)].median(), x[(x.index >= 685) & (x.index <= 810)]
        if len(x) and x.max() >= 3 and x.max() >= 4 * prima: k = x[x >= x.max() / 2].index[0]; out[g] = (f"{k // 60}:{k % 60:02d}", "ora misurata sul dollaro-yen")
        else: out[g] = ("11:50", "ora stimata, movimento troppo piccolo")
    return out


if __name__ == "__main__":
    b = pd.read_csv(FILE, dtype=str, keep_default_na=False)
    if "nota" not in b: b["nota"] = ""
    k = b.banca == "BOJ"; r = ore(b.data[k]); b.loc[k, "ora_locale"] = b.data[k].map(lambda g: r[g][0]); b.loc[k, "nota"] = b.data[k].map(lambda g: r[g][1])
    b.to_csv(FILE, index=False); m = b[k & b.nota.str.startswith("ora mis")]; print(k.sum(), "riunioni;", len(m), "misurate; mediana", sorted(m.ora_locale)[len(m) // 2])
