"""Prova 073: calcolo per coppia, una alla volta. Uso: python3 -m forex.ricerca.prova_073.lancia [secondi]   (riprende da dove era arrivato)
Passaggi in forex/ricerca/dati/p073/: un file per coppia e le somme al minuto delle 24 coppie."""
from __future__ import annotations
import pickle
import sys
import time
import numpy as np
import pandas as pd
from forex.ricerca import dati
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_073.calcolo import PASSAGGIO, U, gira, prepara

GRUPPO = ("AUDCAD AUDJPY AUDNZD AUDUSD CADJPY CHFJPY EURAUD EURCAD EURCHF EURGBP EURJPY EURNZD EURUSD GBPAUD GBPCAD GBPCHF GBPJPY GBPUSD "
          "NZDCAD NZDJPY NZDUSD USDCAD USDCHF USDJPY").split()
ORDINE = GRUPPO + [c for c in TUTTE if c not in GRUPPO]
GRIGLIA = pd.date_range("2016-01-01", "2025-01-01", freq="min", inclusive="left").as_unit("us").asi8
VOCI = ["lordo", "comm", "mercato", "tasso", "margine", "lira", "incassati"]


def riassumi(rec: np.ndarray, x: dict) -> pd.DataFrame:
    r = pd.DataFrame(rec)
    r["incassati"] = r["tasso"].clip(lower=0)
    t1 = np.where(r["t1"] >= 0, r["t1"], len(x["o"]) - 1)
    g = x["cal"][np.minimum(x["g"][t1], len(x["cal"]) - 1)]
    r["anno"], r["mese"] = g.year, g.month
    r["n"] = 1
    r["s"] = r["s"] / 40                                   # in unita'
    r[VOCI] = r[VOCI] * U
    return r.groupby(["stato", "soglia", "lato", "anno", "mese"])[["n", "s"] + VOCI].sum().reset_index()


def controllo_dati(x: dict) -> dict:
    inizio = x["inizio"]; t = x["t"][inizio:]
    g = x["cal"][x["g"][inizio:]]
    tutti = pd.date_range("2023-01-01 22:00", "2023-12-29 22:00", freq="min", inclusive="left").tz_localize("UTC").tz_convert("America/New_York")
    aperto = ~((tutti.dayofweek == 5) | ((tutti.dayofweek == 4) & (tutti.hour >= 17)) | ((tutti.dayofweek == 6) & (tutti.hour < 17)))
    return dict(minuti=len(t), giorni_senza=len(x["cal"]) - g.nunique(), mancanti_2023=int(aperto.sum() - (t.year == 2023).sum()))


def serie(conto: np.ndarray) -> np.ndarray:
    return np.diff(conto * U, prepend=0.0)


def una(coppia: str, somme: dict) -> dict:
    x = prepara(coppia); out = dict(dati=controllo_dati(x))
    su_griglia = None
    if coppia in GRUPPO:
        t = x["t"].asi8; su_griglia = np.searchsorted(t, GRIGLIA, "right") - 1
    for v in (1, 2, 3):
        y = gira(x, v, minuti=coppia in GRUPPO)
        netto = y["rec"]; tot = sum(netto[k].sum() * (1 if k in ("lordo", "tasso", "margine") else -1) for k in ("lordo", "comm", "mercato", "tasso", "margine"))
        assert abs(tot - y["conto"][-1]) < 1e-6 * max(1.0, abs(netto["lordo"]).sum()), (coppia, v, tot, y["conto"][-1])
        out[v] = dict(serie=serie(y["conto"]), netto=y["netto"] / 1, lordo=y["lordo"], riass=riassumi(y["rec"], x), conti=y["conti"])
        if coppia in GRUPPO:
            e = np.where(su_griglia >= 0, y["emin"][np.maximum(su_griglia, 0)], 0.0); n = np.where(su_griglia >= 0, y["umin"][np.maximum(su_griglia, 0)], 0)
            e[GRIGLIA > x["t"].asi8[-1]] = y["emin"][-1]
            somme[f"E{v}"] += (e * U).astype(np.float64); somme[f"N{v}"] += n
        del y
    y = gira(x, 1, doppia=True)
    out["doppia"] = serie(y["conto"])
    if "TRY" in coppia:
        z = dict(x, rt=x["rt"] + x["rl"])
        out["lira"] = {v: serie(gira(z, v)["conto"]) for v in (1, 2, 3)}
    return out


def main():
    limite = float(sys.argv[1]) if len(sys.argv) > 1 else 55
    inizio = time.time(); f = PASSAGGIO / "somme.npz"
    if f.exists():
        z = np.load(f); somme = {k: z[k] for k in z.files if k != "fatte"}; fatte = list(z["fatte"])
    else:
        somme = {f"{a}{v}": np.zeros(len(GRIGLIA)) for a in "EN" for v in (1, 2, 3)}; fatte = []
    nuove = []
    for c in ORDINE:
        if (PASSAGGIO / f"coppia_{c}.pkl").exists() and (c not in GRUPPO or c in fatte): continue
        t0 = time.time(); out = una(c, somme)
        (PASSAGGIO / f"coppia_{c}.pkl").write_bytes(pickle.dumps(out))
        if c in GRUPPO: fatte.append(c)
        nuove.append(f"{c} {time.time() - t0:.0f}s")
        if time.time() - inizio > limite: break
    if any(n.split()[0] in GRUPPO for n in nuove):
        np.savez(f, fatte=np.array(fatte), **somme)
    print(len([c for c in ORDINE if (PASSAGGIO / f"coppia_{c}.pkl").exists()]), "/ 48;", ", ".join(nuove))


if __name__ == "__main__":
    main()
