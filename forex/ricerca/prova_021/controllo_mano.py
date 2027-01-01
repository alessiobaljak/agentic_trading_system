"""Rifà a mano, dai file grezzi dei prezzi e dei tassi, un acquisto, una vendita e una notte tripla di banche diverse. Stampa solo a schermo.

    python3 -m forex.ricerca.prova_021.controllo_mano"""
import random
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.prova_021.prova_021 import paniere, VALUTA, FUSO, PASSAGGIO

QUI = Path(__file__).parent


def grezzi(coppia, anno):
    f = sorted((QUI.parent / "dati" / "minuti").glob(f"{coppia}_{anno}*.parquet"))
    return pd.concat([pd.read_parquet(x) for x in f]).sort_index()


def main():
    op = pd.read_pickle(PASSAGGIO / "op_A.pkl")
    op = op[op.saltata == ""]
    S = pd.read_csv(PASSAGGIO / "segnali.csv", parse_dates=["data"])
    tassi = pd.read_csv(QUI.parent / "tassi.csv", index_col=0, parse_dates=True)
    random.seed(21)
    tripla = op[[any(d.dayofweek == 2 for d, _ in x) for x in op.notti]]
    scelte = []
    for tabella in (op[op.lato > 0], op[op.lato < 0], tripla):
        t = tabella[~tabella.banca.isin([r.banca for r in scelte])]
        scelte.append(t.loc[random.choice(list(t.index))])
    for r in scelte:
        e = S.loc[r.evento]
        T = (e.data + pd.Timedelta(e.ora + ":00")).tz_localize(FUSO[r.banca]).tz_convert("UTC").tz_localize(None)
        lungo = 180 if r.banca == "BOJ" else 60
        movimenti = []
        for c, s in paniere(VALUTA[r.banca]):
            d = grezzi(c, T.year)
            a = d[(d.index >= T - pd.Timedelta(minutes=5)) & (d.index < T)]
            b = d[(d.index >= T + pd.Timedelta(minutes=lungo - 5)) & (d.index < T + pd.Timedelta(minutes=lungo))]
            if len(a) and len(b): movimenti.append(s * np.log(b.c.iloc[-1] / a.c.iloc[-1]))
        d = grezzi(r.coppia, T.year)
        dentro = d[d.index >= T + pd.Timedelta(minutes=lungo)].iloc[0:1]
        tin = dentro.index[0]
        ny = tin.tz_localize("UTC").tz_convert("America/New_York")
        print(f"--- {r.banca} annuncio {e.data.date()} {e.ora} locale = {T} Greenwich; {r.coppia} lato {int(r.lato):+d}")
        print(f"    movimento a mano {np.mean(movimenti):+.6f} nel programma {e.movimento:+.6f}; mediana {e.mediana:.6f}; rapporto {abs(e.movimento) / e.mediana:.2f}")
        print(f"    entrata {tin} Greenwich ({ny:%a %H:%M} New York); nel programma {pd.to_datetime(r.tin)}")
        uny = pd.to_datetime(r.tout).tz_localize("UTC").tz_convert("America/New_York")
        u = d[d.index >= pd.to_datetime(r.tout) - pd.Timedelta(minutes=0)].iloc[0]
        print(f"    uscita {pd.to_datetime(r.tout)} Greenwich ({uny:%a %d %H:%M} New York)")
        o_in, o_out = dentro.o.iloc[0], u.o
        diff = float(spese.differenza(r.coppia, pd.DatetimeIndex([tin if r.lato > 0 else pd.to_datetime(r.tout)]))[0]) * (r.tre_in if r.lato > 0 else r.tre_out)
        sc = spese.scarto(r.coppia)
        pin = o_in * (1 + diff) * (1 + sc * r.tre_in) if r.lato > 0 else o_in * (1 - sc * r.tre_in)
        pout = o_out * (1 - sc * r.tre_out) if r.lato > 0 else o_out * (1 + diff) * (1 + sc * r.tre_out)
        lordo, netto = r.lato * (o_out / o_in - 1), r.lato * (pout / pin - 1)
        print(f"    prezzi grezzi entrata {o_in} uscita {o_out}; pagati {pin:.6f} {pout:.6f}; differenza {diff:.5%} scarto {sc:.4%} per3 entrata {r.tre_in} uscita {r.tre_out}")
        tot = 0.0
        for g, v in r.notti:
            base = tassi[tassi.index < g].ffill().iloc[-1]
            m = max(spese.MARGINE.get(r.coppia[:3], .0075), spese.MARGINE.get(r.coppia[3:], .0075))
            quante = 3 if g.dayofweek == (3 if r.coppia in spese.GIOVEDI else 2) else 1
            mano = (r.lato * (base[r.coppia[:3]] - base[r.coppia[3:]]) / 100 - m) / 360 * quante
            tot += mano
            print(f"    notte {g:%a %d-%m-%Y}: {r.coppia[:3]} {base[r.coppia[:3]]} {r.coppia[3:]} {base[r.coppia[3:]]} margine {m:.4f} notti {quante} -> a mano {mano:+.6%}, programma {v:+.6%}")
        print(f"    lordo {lordo:+.4%}; dopo differenza e scarto {netto:+.4%}; interessi {tot:+.5%}")


if __name__ == "__main__":
    main()
