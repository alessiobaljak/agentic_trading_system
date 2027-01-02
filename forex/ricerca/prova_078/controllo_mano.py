"""Prova 078: tre operazioni di A scelte a caso (seme 78), rifatte a parte dai file dei minuti e dalle tabelle, confrontate con il motore.
Scrive in dati/p078 (fuori dal repository), con i prezzi."""
import numpy as np
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.prova_078 import motore as M

NY = "America/New_York"
ops = M.elenco_operazioni("A")
rng = np.random.default_rng(78)
scelte = [rng.choice(ops.index[ops.lato > 0]), rng.choice(ops.index[ops.lato < 0]), rng.choice(ops.index[~ops.coppia.str.endswith("USD")])]
cx, ist = M.cambi(), M.notizie()


def grezzi(coppia: str) -> pd.DataFrame:
    f = [x for a in range(2016, 2025) for x in sorted((M.RADICE / "dati" / "minuti").glob(f"{coppia}_{a}*.parquet"))]
    if (r := M.RADICE / "dati" / "riempiti" / f"{coppia}_2023.parquet").exists(): f.append(r)
    d = pd.concat([pd.read_parquet(x) for x in f])
    d = d[~d.index.duplicated()].sort_index()
    d.index = d.index.tz_localize("UTC")
    return d


def cambio(valuta: str, t) -> float:
    if valuta == "USD": return 1.0
    dritta = valuta + "USD" in M.COPPIE
    d = grezzi(valuta + "USD" if dritta else "USD" + valuta)
    v = float(d.loc[:t - pd.Timedelta(minutes=1)].c.iloc[-1])
    return v if dritta else 1 / v


with open(M.DATI / "controllo_mano.txt", "w") as out:
    for i in scelte:
        r = ops.loc[i]
        o, c, esistenti = M.griglia(r.coppia)
        motore, _ = M.una(r, o, c, esistenti, cx, np.union1d(ist[r.coppia[:3]], ist[r.coppia[3:]]))
        d = grezzi(r.coppia)
        te = pd.Timestamp(f"{r.g_entrata.date()} 11:00", tz=NY).tz_convert("UTC")
        tx = pd.Timestamp(f"{r.g_uscita.date()} 11:00", tz=NY).tz_convert("UTC")
        a, b = d.loc[te:].iloc[0], d.loc[tx:].iloc[0]
        te, tx = d.loc[te:].index[0], d.loc[tx:].index[0]
        compra = te if r.lato > 0 else tx
        fe = M.vicino(np.union1d(ist[r.coppia[:3]], ist[r.coppia[3:]]), int(M.idx(te.tz_localize(None))))
        fx = M.vicino(np.union1d(ist[r.coppia[:3]], ist[r.coppia[3:]]), int(M.idx(tx.tz_localize(None))))
        diff = float(spese.differenza(r.coppia, [compra], forti=[fe or fx])[0])
        s = spese.scarto(r.coppia)
        tassi = pd.read_csv(M.RADICE / "tassi.csv", index_col=0, parse_dates=True)
        tassi = tassi.reindex(pd.date_range(tassi.index[0], "2024-12-31")).ffill().shift(1) / 100
        notti = list(pd.bdate_range(te.tz_convert(NY).date(), tx.tz_convert(NY).date())[:-1])
        interesse = sum((r.lato * (tassi.at[g, r.coppia[:3]] - tassi.at[g, r.coppia[3:]]) - 0.0075) / 360 * (3 if g.dayofweek == (3 if r.coppia == "USDCAD" else 2) else 1) for g in notti)
        if r.lato > 0: e, x = a.o * (1 + diff + s * (3 if fe else 1)), b.o * (1 - s * (3 if fx else 1))
        else: e, x = a.o * (1 - s * (3 if fe else 1)), b.o * (1 + diff + s * (3 if fx else 1))
        prezzo = r.lato * (x / e - 1) * cambio(r.coppia[3:], tx) / cambio(r.coppia[3:], te)
        print(f"{r.coppia} lato {r.lato:+d} banca {r.banca} entrata {te.tz_convert(NY):%Y-%m-%d %H:%M} uscita {tx.tz_convert(NY):%Y-%m-%d %H:%M} (New York)", file=out)
        print(f"  prezzi {a.o} {b.o}; differenza {diff:.6%} scarto {s:.4%} forti {int(fe)}{int(fx)}; notti {[str(g.date()) for g in notti]}", file=out)
        print(f"  a mano: prezzo netto {prezzo:.6%} interessi {interesse:.6%} totale {prezzo + interesse:.6%}", file=out)
        print(f"  motore: prezzo netto {motore['prezzo']:.6%} interessi {motore['netto'] - motore['prezzo']:.6%} totale {motore['netto']:.6%}", file=out)
print(open(M.DATI / "controllo_mano.txt").read())
