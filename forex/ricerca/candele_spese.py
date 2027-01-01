"""Quanto è grande una candela rispetto a quello che costa scambiarla: nessun rendimento, solo ampiezze (python3 -m forex.ricerca.candele_spese).
Ore: 8-17 di Londra, lun-ven, 2016-2024. Spesa di un giro = differenza (ricarico compreso) più due scarti. Scrive candele_spese.csv."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE

PASSI = {"5min": "5 minuti", "15min": "15 minuti", "1h": "1 ora", "4h": "4 ore"}


def una(c: str) -> dict:
    m = dati.minuti(c); ld = m.index.tz_localize("UTC").tz_convert("Europe/London"); m = m[(ld.hour >= 8) & (ld.hour < 17) & (ld.dayofweek < 5)]
    ore = m.index.floor("h").unique(); giro = float(spese.differenza(c, ore).mean()) + 2 * spese.scarto(c)
    r = {"coppia": c, "spesa_giro": giro}
    for p, nome in PASSI.items():
        k = m.resample(p).agg({"h": "max", "l": "min", "c": "last"}).dropna(); r[nome] = float((k["h"] / k["l"] - 1).median()) / giro
    return r


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: t = pd.DataFrame(ex.map(una, TUTTE)).sort_values("1 ora", ascending=False)
    t.to_csv(Path(__file__).with_name("candele_spese.csv"), index=False, float_format="%.5g"); print((t.set_index("coppia").mul([1e4, 1, 1, 1, 1])).round(1).to_string())
