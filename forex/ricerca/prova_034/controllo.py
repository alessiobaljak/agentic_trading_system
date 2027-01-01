"""Prova 034, controlli prima del calcolo intero: nessun futuro nel segnale; operazioni rifatte a mano, minuto per minuto, senza il motore."""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_034 import motore

COPPIE = ["EURUSD", "USDJPY", "GBPCHF"]


def senza_futuro() -> None:
    rng = np.random.default_rng(34)
    for c in COPPIE:
        m = motore.carica(c); r = motore.rendimenti(m)
        for nome, (n, minimo, k) in motore.VERSIONI.items():
            medie, verso = motore.segnale(r, n, minimo)
            giorni = verso.index[(verso != 0).any(axis=1) & (verso.index >= "2016-01-01")]
            for d in rng.choice(giorni, min(5, len(giorni)), replace=False):
                d = pd.Timestamp(d)
                taglio = (d.tz_localize("Europe/London")).tz_convert("UTC").tz_localize(None)       # tutto ciò che è prima della mezzanotte di Londra di d
                r2 = motore.rendimenti(m[m.index < taglio]).loc[:d]
                m2, v2 = motore.segnale(r2, n, minimo)
                assert (v2.loc[d] == verso.loc[d]).all(), (c, nome, d)
                assert np.allclose(m2.loc[d].fillna(0), medie.loc[d].fillna(0), rtol=0, atol=1e-12), (c, nome, d)
        print("senza futuro, identico:", c)


def ora_a_mano(m: pd.DataFrame, giorno: pd.Timestamp, h: int) -> float:
    """Rendimento dell'ora H di quel giorno, dai minuti."""
    a = (giorno + pd.Timedelta(hours=h, minutes=5)).tz_localize("Europe/London")
    if a.tz_convert("America/New_York").hour in (16, 17, 18): return np.nan
    a = a.tz_convert("UTC").tz_localize(None)
    x = m[(m.index >= a) & (m.index < a + pd.Timedelta(minutes=50))]
    return x["c"].iloc[-1] / x["o"].iloc[0] - 1 if len(x) >= 15 else np.nan


def segnale_a_mano(m, giorno, h):
    prima = pd.bdate_range(end=giorno - pd.Timedelta(days=1), periods=60)
    v = np.array([ora_a_mano(m, g, h) for g in prima if g.year >= 2015]); v = v[~np.isnan(v)]
    media = v.mean(); t = media / (v.std(ddof=1) / np.sqrt(len(v)))
    return len(v), media, t


def a_mano(c: str, riga: pd.Series) -> None:
    m = motore.carica(c); d = riga["giorno_londra"]
    ore = [segnale_a_mano(m, d, h) for h in range(riga["h1"], riga["h2"] + 1)]
    somma = sum(x[1] for x in ore)
    t_in = (d + pd.Timedelta(hours=int(riga["h1"]), minutes=5)).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)
    t_out = (d + pd.Timedelta(hours=int(riga["h2"]), minutes=55)).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)
    e, u = m[m.index >= t_in].iloc[0], m[m.index >= t_out].iloc[0]
    lato, s = int(riga["lato"]), spese.scarto(c)
    n_in, n_out = motore.notizie(c, [e.name])[0], motore.notizie(c, [u.name])[0]
    compra = e.name if lato > 0 else u.name
    dif = spese.differenza(c, [compra])[0] * (n_in if lato > 0 else n_out)
    if lato > 0: netto = (u["o"] * (1 - s * n_out)) / (e["o"] * (1 + dif) * (1 + s * n_in)) - 1
    else: netto = -((u["o"] * (1 + dif) * (1 + s * n_out)) / (e["o"] * (1 - s * n_in)) - 1)
    netto *= riga["fattore_cambio"]
    lordo = lato * (u["o"] / e["o"] - 1) * riga["fattore_cambio"]
    ok = (e.name == riga["entrata"] and u.name == riga["uscita"] and abs(netto - riga["netto_prezzi"]) < 1e-12 and abs(lordo - riga["lordo"]) < 1e-12
          and all(x[0] >= 50 and abs(x[2]) >= 2.5 and np.sign(x[1]) == lato for x in ore) and abs(somma) >= motore.VERSIONI[riga["versione"]][2])
    ny = lambda t: t.tz_localize("UTC").tz_convert("America/New_York").strftime("%H:%M")
    lo = lambda t: t.tz_localize("UTC").tz_convert("Europe/London").strftime("%H:%M")
    print(f"{c} {d.date()} lato {lato:+d} ore {riga['h1']}-{riga['h2']} | entrata UTC {e.name} (Londra {lo(e.name)}, NY {ny(e.name)}) uscita UTC {u.name} | "
          f"n {[x[0] for x in ore]} t {[round(float(x[2]), 2) for x in ore]} somma medie {somma:.5%} | diff {dif:.5%} scarto {s:.3%} per {n_in:.0f}/{n_out:.0f} "
          f"cambio {riga['fattore_cambio']:.6f} notte {riga['notte']:.5%} | lordo {lordo:.5%} netto {netto:.5%} | {'COINCIDE' if ok else 'DIVERSO'}")


def tre_operazioni() -> None:
    op = pd.concat([pd.read_parquet(motore.FUORI / f"op_{c}.parquet") for c in COPPIE]); op = op[op["versione"] == "V1"].reset_index(drop=True)
    rng = np.random.default_rng(34)
    londra_ny = (op["giorno_londra"] + pd.Timedelta(hours=12))
    scarto_ore = londra_ny.dt.tz_localize("Europe/London").dt.tz_convert("America/New_York").dt.hour
    gruppi = {"acquisto a caso": op[op["lato"] > 0], "vendita a caso": op[op["lato"] < 0], "blocco di più ore": op[op["h2"] > op["h1"]],
              "ore legali sfasate": op[scarto_ore != 7], "con notte": op[op["notte"] != 0]}
    for nome, g in gruppi.items():
        if not len(g): print(nome, ": nessuna"); continue
        riga = g.iloc[int(rng.integers(len(g)))]
        print(f"[{nome}]", end=" "); a_mano(riga["coppia"], riga)
    for c, lato in (("USDJPY", 1), ("EURUSD", 1)):                       # segno della notte: dollaro davanti e dollaro dietro
        g = pd.DatetimeIndex(["2023-05-09"]); t = spese.tassi().loc["2023-05-09"]
        atteso = (lato * (t[c[:3]] - t[c[3:]]) - 0.0075) / 360
        print(f"notte {c} comprata: {spese.notte(c, g, lato)[0]:.6%} atteso {atteso:.6%}")


if __name__ == "__main__":
    senza_futuro()
    tre_operazioni()
