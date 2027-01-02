"""Prova 074: le tre versioni. Passo A: una coppia alla volta, ore e prezzi delle operazioni (in dati/p074, fuori dal repository).
Passo B: cambio in dollari, una coppia col dollaro alla volta. Passo C: serie, tabelle, registro delle varianti."""
from comune import (DAT, QUI, GRUPPO, VERSIONI, QUOTA, TUTTE, carica, segnale, in_minuti, da_minuti, dati, spese)
import gc
import numpy as np
import pandas as pd

BC = pd.read_csv(QUI.parent / "banche_centrali.csv")
FUSI = {"BCE": "Europe/Berlin", "FED": "America/New_York", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "RBA": "Australia/Sydney",
        "SNB": "Europe/Zurich", "RIKSBANK": "Europe/Stockholm", "NORGES": "Europe/Oslo"}


def ore_banche() -> np.ndarray:
    nomi = {n: next((z for k, z in FUSI.items() if n.startswith(k)), None) for n in BC["banca"].unique()}
    manca = [n for n, z in nomi.items() if z is None]
    if manca:
        raise SystemExit(f"banche senza fuso: {manca}")
    t = [pd.Timestamp(f"{r.data} {r.ora_locale}", tz=nomi[r.banca]).tz_convert("UTC").tz_localize(None) for r in BC.itertuples()]
    return np.sort(in_minuti(t))


BANCHE = ore_banche()


def forti(m: np.ndarray):
    """(dato a ora fissa, riunione di banca centrale) entro 5 minuti."""
    t = da_minuti(m).tz_localize("UTC")
    ny, lo, fr = (t.tz_convert(z) for z in ("America/New_York", "Europe/London", "Europe/Berlin"))
    vicino = lambda x, h, mi: np.abs(x.hour * 60 + x.minute - h * 60 - mi) <= 5
    f = vicino(ny, 8, 30) | vicino(ny, 10, 0) | vicino(ny, 14, 0) | vicino(lo, 12, 0)
    f |= np.where(lo.year >= 2020, vicino(lo, 7, 0), vicino(lo, 9, 30))
    giugno22 = (fr.year < 2022) | ((fr.year == 2022) & (fr.month <= 6))
    f |= np.where(giugno22, vicino(fr, 13, 45), vicino(fr, 14, 15))
    k = np.searchsorted(BANCHE, m - 5)
    b = (k < len(BANCHE)) & (BANCHE[np.minimum(k, len(BANCHE) - 1)] <= m + 5)
    return np.asarray(f, bool), b


def passo_a():
    ops, percorsi = [], {}
    for c in TUTTE:
        m = pd.read_parquet(DAT / "mattine" / f"{c}.parquet")
        buoni = m[segnale(m, 1.5) & m["entra"]]
        if not len(buoni):
            continue
        d, t = carica(c)
        o, low = d["o"].to_numpy(), d["l"].to_numpy()
        for v, (soglia, ora) in VERSIONI.items():
            x = buoni[segnale(buoni, soglia)]
            u0, te = x["u0"].to_numpy(), x["t_entrata"].to_numpy()
            bersaglio = u0 + (ora - 8) * 60
            ie, iu = np.searchsorted(t, te), np.searchsorted(t, bersaglio)
            resta = iu < len(t)
            x, u0, te, bersaglio, ie, iu = x[resta], u0[resta], te[resta], bersaglio[resta], ie[resta], iu[resta]
            tu, s = t[iu], spese.scarto(c)
            fe, be = forti(te)
            fu, bu = forti(tu)
            de = spese.differenza(c, da_minuti(te), fe | be)
            de3 = spese.differenza(c, da_minuti(te), np.ones(len(te), bool))
            du = spese.differenza(c, da_minuti(tu))
            se, su = s * np.where(fe | be, 3, 1), s * np.where(fu | bu, 3, 1)
            ny = da_minuti(tu).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
            giorno_u = (ny + pd.Timedelta(hours=7)).normalize()
            notti, lira = np.zeros(len(x)), np.zeros(len(x))
            for k, (T, gu) in enumerate(zip(x["T"], giorno_u)):
                if gu > T:
                    g = pd.bdate_range(T, gu - pd.Timedelta(days=1))
                    notti[k] = spese.notte(c, g, 1).sum()
                    if c.endswith("TRY"):
                        lira[k] = -0.20 / 360 * sum(3 if y.dayofweek == (3 if c in spese.GIOVEDI else 2) else 1 for y in g)
            r = pd.DataFrame({"versione": v, "coppia": c, "T": x["T"].to_numpy(), "te": te, "tu": tu, "giorno": giorno_u,
                              "pe": o[ie], "pu": o[iu], "de": de, "de3": de3, "du": du, "se": se, "su": su, "s": s, "notti": notti, "lira": lira,
                              "slittata": tu > bersaglio + 5, "forte": fe | fu, "banca": be | bu,
                              "presenti": x["presenti_ora_prima"].to_numpy(), "d_segnale": x["d_ora"].to_numpy()})
            ops.append(r)
            if c in GRUPPO:
                for k in range(len(r)):
                    pagato = o[ie[k]] * (1 + de[k]) * (1 + se[k])
                    percorsi[(v, c, r["T"].iloc[k])] = (t[ie[k]:iu[k]] - u0[k], low[ie[k]:iu[k]] * (1 - su[k]) / pagato - 1)
        del d, t, o, low
        gc.collect()
    return pd.concat(ops, ignore_index=True), percorsi


def passo_b(ops: pd.DataFrame) -> pd.DataFrame:
    ops["fx_e"], ops["fx_u"] = 1.0, 1.0
    val = ops["coppia"].str[3:]
    for q in sorted(val.unique()):
        if q == "USD":
            continue
        cp, diritto = (q + "USD", True) if q + "USD" in TUTTE else ("USD" + q, False)
        d, t = carica(cp)
        o, c = d["o"].to_numpy(), d["c"].to_numpy()
        sel = val == q
        for col, dst in (("te", "fx_e"), ("tu", "fx_u")):
            m = ops.loc[sel, col].to_numpy()
            k = np.searchsorted(t, m)
            esatto = (k < len(t)) & (t[np.minimum(k, len(t) - 1)] == m)
            p = np.where(esatto, o[np.minimum(k, len(t) - 1)], c[np.maximum(k - 1, 0)])
            ops.loc[sel, dst] = p if diritto else 1 / p
        del d, t, o, c
        gc.collect()
    conv = ops["fx_u"] / ops["fx_e"]
    pagato = ops["pe"] * (1 + ops["de"]) * (1 + ops["se"])
    preso = ops["pu"] * (1 - ops["su"])
    ops["netto"] = (preso / pagato - 1) * conv + ops["notti"]
    ops["netto_lira"] = ops["netto"] + ops["lira"]
    ops["lordo"] = (ops["pu"] / ops["pe"] - 1) * conv
    ops["lordo_mezzo"] = (ops["pu"] * (1 + ops["du"] / 2) / (ops["pe"] * (1 + ops["de"] / 2)) - 1) * conv
    ops["netto_doppia"] = (preso / (ops["pe"] * (1 + 2 * ops["de"]) * (1 + ops["se"])) - 1) * conv + ops["notti"]
    ops["netto_tre"] = (preso / (ops["pe"] * (1 + ops["de3"]) * (1 + 3 * ops["s"])) - 1) * conv + ops["notti"]
    return ops


if __name__ == "__main__":
    ops, percorsi = passo_a()
    ops = passo_b(ops)
    ops.to_parquet(DAT / "operazioni_intere.parquet")
    pd.to_pickle(percorsi, DAT / "percorsi.pkl")
    print("operazioni", len(ops), ops.groupby("versione").size().to_dict())
