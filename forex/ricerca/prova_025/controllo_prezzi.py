"""Prova 025: i cambi incrociati di riferimento contro i prezzi a un minuto 2013-2015."""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati
from forex.ricerca.prova_025 import motore

QUI = Path(__file__).parent


def main():
    p = motore.prezzi(motore.cambi())
    righe = []
    for c in motore.GRUPPO:
        m = dati.minuti(c, [2013, 2014, 2015])["c"]
        fr = m.index.tz_localize("UTC").tz_convert("Europe/Berlin")
        k = (fr.hour == 14) & (fr.minute >= 10) & (fr.minute <= 15)
        x = m[k].groupby(fr[k].tz_localize(None).normalize()).mean()
        r = (p[c].reindex(x.index) / x - 1).dropna() * 100
        righe.append({"coppia": c, "giorni": len(r), "media": r.mean(), "mediana_assoluta": r.abs().median(), "p99": r.abs().quantile(.99), "massimo": r.abs().max()})
    t = pd.DataFrame(righe)
    t.to_csv(QUI / "controllo_prezzi.csv", index=False, float_format="%.4f")
    ok = (t.giorni >= 600) & (t.mediana_assoluta < .10) & (t.p99 < .60)
    print("coppie", len(t), "passano", int(ok.sum()), "| giorni", t.giorni.min(), t.giorni.max(), "| mediana max %.4f" % t.mediana_assoluta.max(),
          "| p99 max %.4f" % t.p99.max(), "| massimo %.3f" % t.massimo.max(), "| media assoluta max %.4f" % t.media.abs().max())
    print(t[~ok].to_string(index=False))


if __name__ == "__main__":
    main()
