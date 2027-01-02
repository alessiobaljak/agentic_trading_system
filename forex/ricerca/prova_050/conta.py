"""Conta i casi della prova 50 (rottura della prima mezz'ora e della prima ora di Londra e di New York), solo 2016-2024, e misura le spese. Nessun guadagno: non
guarda cosa succede dopo la rottura.
Uso: PYTHONPATH=. python3 forex/ricerca/prova_050/conta.py"""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import INCROCI, PRINCIPALI

COPPIE = PRINCIPALI + INCROCI
ANNI = range(2016, 2025)
FASCE = (("londra30", "Europe/London", 480, 510, 720), ("londra60", "Europe/London", 480, 540, 720),
         ("newyork30", "America/New_York", 480, 510, 720), ("newyork60", "America/New_York", 480, 540, 720))


def conta(d: pd.DataFrame, zona: str, da: int, a: int, fino: int) -> pd.DataFrame:
    """Fascia da `da` ad `a` (minuti dalla mezzanotte locale), rottura cercata da `a` a `fino`. Una riga per giorno valido."""
    loc = d.index.tz_localize("UTC").tz_convert(zona)
    m = np.asarray(loc.hour * 60 + loc.minute)
    g = loc.tz_localize(None).normalize()
    feriale = np.asarray(loc.dayofweek < 5)
    k = (m >= da) & (m < a) & feriale
    f = d[k].groupby(g[k]).agg({"h": "max", "l": "min", "c": "count"})
    f = f[f.c >= (a - da) // 2]
    k2 = (m >= a) & (m < fino) & feriale
    dopo = d[k2].groupby(g[k2]).agg({"h": "max", "l": "min"})
    j = f.join(dopo, rsuffix="_d", how="inner")
    return pd.DataFrame({"rotta": (j.h_d > j.h) | (j.l_d < j.l), "due": (j.h_d > j.h) & (j.l_d < j.l), "ampiezza": j.h / j.l - 1})


if __name__ == "__main__":
    righe = []
    for c in COPPIE:
        d = dati.minuti(c, ANNI)
        for nome, zona, da, a, fino in FASCE:
            t = conta(d, zona, da, a, fino)
            i = pd.date_range("2016-01-04", "2024-12-31", freq="B") + pd.Timedelta(hours=10 if zona == "Europe/London" else 14)
            spesa = float(np.median(spese.differenza(c, i))) + 2 * spese.scarto(c)
            righe.append((c, nome, len(t) / 9, t.rotta.sum() / 9, t.due.mean(), t.ampiezza.median(), spesa))
    r = pd.DataFrame(righe, columns=["coppia", "fascia", "giorni_validi_anno", "rotture_anno", "quota_rotta_dai_due_lati", "ampiezza_mediana", "spesa_giro"])
    r.to_csv(Path(__file__).with_name("conteggio.csv"), index=False, float_format="%.6f")
    print(r.groupby("fascia")[["giorni_validi_anno", "rotture_anno", "quota_rotta_dai_due_lati", "ampiezza_mediana", "spesa_giro"]].mean().to_string())
