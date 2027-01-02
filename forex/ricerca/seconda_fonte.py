"""I buchi del 2023 di HistData (quasi tutti fra metà febbraio e luglio, a ore alterne) riempiti con una seconda fonte: l'archivio pubblico di FXCM,
candledata.fxcorporate.com, candele a un minuto con prezzo di vendita e di acquisto, ora di Greenwich, gratis e senza registrazione. Solo il 2023.

  python3 -m forex.ricerca.seconda_fonte scarica     le settimane del 2023, 26 coppie (riprende da solo)
  python3 -m forex.ricerca.seconda_fonte confronta   dove ci sono tutte e due: differenza mediana, 95° percentile, ritardo di orologio
  python3 -m forex.ricerca.seconda_fonte riempi      scrive dati/riempiti/COPPIA_2023.parquet con i soli minuti mancanti (prezzo di vendita)

Un minuto mancante si riempie solo se HistData non ha prezzi per almeno 5 minuti di fila attorno: i minuti vuoti normali di mercato fermo restano vuoti.
EURCAD, GBPAUD e CHFJPY mancano a FXCM: si ricavano da due coppie (massimo e minimo sono solo gli estremi fra apertura e chiusura: una protezione toccata dentro il
minuto può non vedersi). Si corregge la distanza mediana fra le due fonti in quel mese (le due vendite non sono identiche). Restano con i buchi la lira turca (le due
fonti distano troppo) e le altre 18 coppie delle 48: scandinave, emergenti, Singapore e Hong Kong.

Confronto del 2 gennaio 2027 sui 28 gruppi principali e incroci: circa 314.000 minuti insieme per coppia, nessun ritardo di orologio, distanza mediana fra 0,1 e 1,1 punti base,
entro 0,3-2,6 nel 95% dei minuti."""
from __future__ import annotations
import io, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd

DATI = Path(__file__).with_name("dati"); QUI = DATI / "seconda"; FUORI = DATI / "riempiti"
DIRETTE = ["AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD", "CADCHF", "CADJPY", "EURAUD", "EURCHF", "EURGBP", "EURJPY", "EURNZD", "EURUSD", "GBPCAD", "GBPCHF", "GBPJPY", "GBPNZD",
           "GBPUSD", "NZDCAD", "NZDCHF", "NZDJPY", "NZDUSD", "USDCAD", "USDCHF", "USDJPY"]
RICAVATE = {"EURCAD": ("EURUSD", "USDCAD", "per"), "GBPAUD": ("GBPUSD", "AUDUSD", "diviso"), "CHFJPY": ("USDJPY", "USDCHF", "diviso")}
SETTIMANE = range(1, 53)


def _una(c: str, s: int) -> None:
    f = QUI / "tmp" / f"{c}_{s:02d}.csv.gz"
    if f.exists(): return
    f.parent.mkdir(parents=True, exist_ok=True)
    for giro in range(4):
        r = subprocess.run(["curl", "-s", "--max-time", "60", "-o", str(f) + ".tmp", "-w", "%{http_code}", f"https://candledata.fxcorporate.com/m1/{c}/2023/{s}.csv.gz"], capture_output=True, text=True).stdout
        if r == "200": Path(str(f) + ".tmp").rename(f); return
        if r == "404": break
        time.sleep(3 * 2 ** giro)
    Path(str(f) + ".tmp").unlink(missing_ok=True); print("manca", c, s, r, flush=True)


def scarica() -> None:
    with ThreadPoolExecutor(6) as p: list(p.map(lambda x: _una(*x), [(c, s) for c in DIRETTE for s in SETTIMANE]))


def fxcm(c: str) -> pd.DataFrame:
    """Le candele del prezzo di vendita, o,h,l,c, ora di Greenwich; `a` è la chiusura del prezzo di acquisto."""
    if c in RICAVATE:
        x, y, come = RICAVATE[c]; x, y = fxcm(x), fxcm(y); k = x.index.intersection(y.index); x, y = x.loc[k], y.loc[k]; op = (lambda a, b: a * b) if come == "per" else (lambda a, b: a / b)
        # prezzo di vendita della ricavata: vendita × vendita, o vendita diviso acquisto
        o = op(x.o, y.o if come == "per" else y.ao); z = op(x.c, y.c if come == "per" else y.a); a = op(x.a, y.a if come == "per" else y.c)
        return pd.DataFrame({"o": o, "h": np.maximum(o, z), "l": np.minimum(o, z), "c": z, "a": a, "ao": op(x.ao, y.ao if come == "per" else y.o)})
    L = [pd.read_csv(f) for f in sorted((QUI / "tmp").glob(f"{c}_??.csv.gz"))]; d = pd.concat(L)
    d.index = pd.to_datetime(d.DateTime, format="%m/%d/%Y %H:%M:%S.%f"); d = d[~d.index.duplicated()].sort_index()
    return d[["BidOpen", "BidHigh", "BidLow", "BidClose", "AskClose", "AskOpen"]].set_axis(["o", "h", "l", "c", "a", "ao"], axis=1).rename_axis("utc").astype(float)["2023-01-01":"2023-12-31 23:59"]


def histdata(c: str) -> pd.DataFrame: return pd.read_parquet(DATI / "minuti" / f"{c}_2023.parquet")


def confronta() -> pd.DataFrame:
    r = []
    for c in [*DIRETTE, *RICAVATE]:
        h, x = histdata(c), fxcm(c); k = h.index.intersection(x.index); e = (h.c.loc[k].astype(float) / x.c.loc[k] - 1) * 1e4
        mh = np.log(h.c.astype(float)).diff(); mx = np.log(x.c).diff()
        leg = {s: round(float(mh.corr(mx.shift(s))), 2) for s in (-60, -1, 0, 1, 60)}
        r.append({"coppia": c, "minuti_insieme": len(k), "mediana_pb": e.median(), "assoluta_mediana_pb": e.abs().median(), "p95_pb": e.abs().quantile(0.95), "legame": leg, "ritardo_giusto": max(leg, key=leg.get) == 0})
        print(c, len(k), f"{e.median():.2f} {e.abs().median():.2f} {e.abs().quantile(0.95):.2f}", leg, flush=True)
    return pd.DataFrame(r)


def riempi() -> None:
    FUORI.mkdir(exist_ok=True); r = []
    for c in [*DIRETTE, *RICAVATE]:
        h, x = histdata(c), fxcm(c); t = h.index.to_numpy(); q = x.index.to_numpy(); i = np.searchsorted(t, q)
        prima = np.where(i > 0, q - t[np.clip(i - 1, 0, len(t) - 1)], np.timedelta64(9999, "m")); dopo = np.where(i < len(t), t[np.clip(i, 0, len(t) - 1)] - q, np.timedelta64(9999, "m"))
        nuovo = x[(prima + dopo >= np.timedelta64(6, "m")) & ~x.index.isin(h.index)]
        k = h.index.intersection(x.index); dist = (h.c.loc[k].astype(float) / x.c.loc[k]).groupby(k.month).median().reindex(range(1, 13)).ffill().bfill()
        f = dist.loc[nuovo.index.month].to_numpy(); out = nuovo[["o", "h", "l", "c"]].mul(f, axis=0).astype(np.float32); out.to_parquet(FUORI / f"{c}_2023.parquet", compression="zstd")
        r.append((c, len(h), len(out))); print(*r[-1], flush=True)


if __name__ == "__main__":
    {"scarica": scarica, "confronta": confronta, "riempi": riempi}[sys.argv[1]]()
