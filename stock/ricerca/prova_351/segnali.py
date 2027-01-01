"""Prova 351: dai minuti ai segnali (nessun rendimento). Uso: python3 -m stock.ricerca.prova_351.segnali"""
import numpy as np
import pandas as pd
from stock.ricerca.prova_351.comune import DATI, D, salva
from stock.ricerca.prova_351 import depositi

M16 = np.timedelta64(16, "m")


def carica_universo():
    u = pd.read_parquet(D / "universo.parquet")
    return u[~u.estera].copy()


def segnali():
    u = carica_universo()
    g = pd.read_parquet(D / "giorni.parquet")
    g = g[g.torna]
    facili = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo")
    facili = set(facili[facili.facile_prestito.astype(str) == "True"].simbolo)
    # minimo e chiusura di ogni titolo nella seduta, per la regola SEC 201
    gg = pd.read_parquet(D / "giorni.parquet", columns=["col", "data", "c_r", "l", "torna"])
    gg = gg[gg.torna].drop_duplicates(["col", "data"])
    b = pd.read_parquet(DATI / "barre_tutte.parquet", columns=["col", "data", "c_r", "dollari"])
    b = b[(b.data <= "2024-12-31") & (b.dollari > 0) & b["col"].isin(set(u["col"]))].sort_values(["col", "data"])
    b["prec"] = b.groupby("col").c_r.shift(1)
    gg = gg.merge(b[["col", "data", "prec"]], on=["col", "data"], how="left")
    gg["giu10"] = gg.l <= gg.prec * 0.9
    gg = gg.sort_values(["col", "data"])
    gg["blocco"] = gg.giu10 | gg.groupby("col").giu10.shift(1, fill_value=False).astype(bool)
    bloccati = set(zip(gg[gg.blocco]["col"], gg[gg.blocco].data))
    dep = depositi.leggi(set(u.cik.astype(int)))
    info = {(r.mese, r.simbolo): (r.col, int(r.cik), r.adv, r.pos, r.a) for r in u.itertuples()}
    righe = []
    for f in sorted((D / "minuti").glob("*.parquet")):
        mese = f.stem
        p = pd.read_parquet(f).sort_values(["giorno", "simbolo", "t"])
        chius = g[g.mese == mese][["simbolo", "data", "c_r", "c"]].rename(columns={"data": "giorno"})
        spy = pd.read_parquet(D / "giornaliere.parquet")
        spy = spy[spy.simbolo == "SPY"].set_index("data").c
        sp = {k: (x.t.to_numpy(), x.c.to_numpy()) for k, x in p[p.simbolo == "SPY"].groupby("giorno")}
        q = p.merge(chius[["simbolo", "giorno", "c_r"]], on=["simbolo", "giorno"], how="inner")
        q = q[q.simbolo != "SPY"]
        for (giorno, s), x in q.groupby(["giorno", "simbolo"], sort=False):
            col, cik, adv, pos, in_a = info[(mese, s)]
            t = x.t.to_numpy()
            c = x.c.to_numpy()
            cum = np.cumsum(x.v.to_numpy() * x.vw.to_numpy())
            chiusura = float(x.c_r.iloc[0])
            ts, cs = sp[giorno]
            k = np.searchsorted(ts, t, side="right") - 1
            mspy = np.where(k >= 0, cs[np.maximum(k, 0)] / spy.loc[giorno] - 1, 0.0)
            mossa = c / chiusura - 1
            scambi = (cum >= 100_000) & (cum <= 0.05 * adv)
            lati = [1] + ([-1] if in_a and s in facili else [])
            for lato in lati:                                           # 1 = compra chi scende, -1 = vende chi sale
                ok = (lato * mossa <= -0.03 + 1e-12) & (lato * (mossa - mspy) <= -0.03 + 1e-12) & scambi
                if not ok.any():
                    continue
                i = int(np.argmax(ok))
                ora = pd.Timestamp(t[i])
                ordine = t[i] + M16
                giorno0 = np.datetime64(giorno)
                stato = "ordine"
                if ordine > giorno0 + np.timedelta64(19 * 60 + 58, "m"):
                    stato = "troppo tardi"
                else:
                    ny, forme, voci = dep.get(cik, (np.array([], "datetime64[ns]"), [], []))
                    da = giorno0 + np.timedelta64(570, "m")
                    i0 = np.searchsorted(ny, da, side="right")
                    i1 = np.searchsorted(ny, da + np.timedelta64(1440, "m"), side="right")
                    if any(forme[j] == "8-K" and "2.02" in voci[j] for j in range(i0, i1)):
                        stato = "sera dei conti"
                    elif np.searchsorted(ny, ordine, side="right") > i0:
                        stato = "comunicato"
                    elif lato == -1 and (col, giorno) in bloccati:
                        stato = "regola 201"
                limite = float(c[i])
                dopo = t >= ordine
                oltre = (x.l.to_numpy() <= limite - 0.01 + 1e-9) if lato == 1 else (x.h.to_numpy() >= limite + 0.01 - 1e-9)
                m = dopo & oltre
                sotto = float(np.sum(x.v.to_numpy()[m] * x.vw.to_numpy()[m]))
                righe.append((giorno, mese, s, col, cik, lato, ora, limite, sotto, float(mossa[i]), float(mossa[i] - mspy[i]),
                              float(cum[i] / adv), chiusura, adv, int(pos), bool(in_a), stato))
    r = pd.DataFrame(righe, columns=["giorno", "mese", "simbolo", "col", "cik", "lato", "t", "limite", "sotto", "mossa", "relativa",
                                     "quota_adv", "chiusura", "adv", "pos", "a", "stato"])
    salva(r, D / "segnali.parquet")
    print("segnali", len(r))
    print(r.groupby(["a", "lato", "stato"]).size().to_string())


if __name__ == "__main__":
    segnali()
