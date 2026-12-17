"""Prova 97: scarico delle barre da 30 minuti che mancano alla prova 14 (slot 9:30 e 15:00), stesso metodo di prova_097.scarica.py, una finestra di tempo per giorno e slot.
Alpaca non permette di togliere le ore fuori seduta e dà solo circa 480 barre a pagina: scaricare tutte le barre costava ore.
Per ogni simbolo il periodo scaricato va dal mese prima della sua prima entrata nell'universo alla fine del suo ultimo mese.
Lanciare dalla radice:  python3 -m stock.ricerca.prova_097.scarica
File: stock/ricerca/dati/p97_AAAA-MM.csv.gz (simbolo, giorno, slot, Open, Close, Volume). Solo fino al 31/12/2024."""
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from stock.ricerca import dati_comuni as dc
from stock.ricerca.vault import FINE_SVILUPPO, taglia

DATI = dc.DATI
SLOT = (0, 11)              # 9:30, 15:00
GRUPPO = 900                # simboli per richiesta (il limite di Alpaca sono le richieste al minuto, non i simboli)
NY = dc.NEW_YORK


def calendario():
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
    spy.index = spy.index.tz_localize(None).normalize()
    return taglia(spy).index


def intervalli():
    u = dc.universo_mensile(500)
    g = u.groupby("simbolo")["mese"].agg(["min", "max"])
    g["ini"] = g["min"] - pd.Timedelta(days=45)
    g["fine"] = g["max"] + pd.offsets.MonthEnd(0)
    return g


def scarica_mese(args):
    mese, giorni, g = args
    f = DATI / f"p97_{mese}.csv.gz"
    if f.exists():
        return mese, 0
    righe = []
    for giorno in giorni:
        simboli = sorted(g.index[(g["ini"] <= giorno) & (g["fine"] >= giorno)])
        for s in SLOT:
            ini = pd.Timestamp(giorno.year, giorno.month, giorno.day, 9, 30, tz=NY) + pd.Timedelta(minutes=30 * s)
            fin = ini + pd.Timedelta(minutes=29, seconds=59)
            for i in range(0, len(simboli), GRUPPO):
                for r in dc._barre_molti(simboli[i:i + GRUPPO], "30Min", ini.isoformat(), fin.isoformat()):
                    righe.append((r["simbolo"], giorno, s, r["Open"], r["Close"], r["Volume"]))
    d = pd.DataFrame(righe, columns=["simbolo", "giorno", "slot", "Open", "Close", "Volume"])
    d = d[d["giorno"] <= FINE_SVILUPPO]
    tmp = f.with_name(f.name + ".tmp")
    d.to_csv(tmp, index=False, compression="gzip")
    tmp.rename(f)
    return mese, len(d)


if __name__ == "__main__":
    cal = calendario()
    g = intervalli()
    mesi = [(m, list(idx), g) for m, idx in cal.to_series().groupby(cal.to_period("M").astype(str))]
    print(len(mesi), "mesi", flush=True)
    with ThreadPoolExecutor(6) as ex:
        for m, k in ex.map(scarica_mese, mesi):
            print("mese", m, k, flush=True)
