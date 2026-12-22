"""Verifiche della prova 151. Lancio: python3 -W ignore -m stock.ricerca.prova_151.verifiche_prova151"""
import gzip
import json

import numpy as np
import pandas as pd

from stock.ricerca.prova_151 import prova as pr, scarica as sc

ESITI = []


def verifica(nome, ok):
    ESITI.append((nome, bool(ok)))


def finto():
    """Motore su un mercato finto a mano: 12 eventi nello stesso giorno, uno senza prezzo, un corto sotto 10 $."""
    g = pd.Timestamp("2020-06-01")
    e = pd.DataFrame({"data": g, "col": [f"A{i}" for i in range(13)], "simbolo": [f"A{i}" for i in range(13)], "rango": range(1, 14),
                      "salto": [-0.05] * 12 + [0.05], "cik_trovato": True, "modulo": False, "o_r": [50.0] * 12 + [8.0], "c_r": 101.0,
                      "p_9:35": [100.0] * 13})
    e.loc[2, "p_9:35"] = np.nan
    sc_ = {(f, 2020): 0.0005 for f in ("rango 1-25", "rango 26-100", "rango 101-250", "rango 251-500")}
    x = pr.operazioni(e, "V1", sc_)
    verifica("10 posti per classifica, il posto senza prezzo resta vuoto", list(x["rango"]) == [1, 2, 4, 5, 6, 7, 8, 9, 10])
    atteso = 0.01 - (2 * 0.0005 + pr.C_USCITA[True] + pr.SEC)
    verifica("netto del comprato a mano", np.allclose(x["netto"], atteso))
    s = pd.DataFrame({"r": [0.02], "salto": [0.0]}, index=[g])
    verifica("conto = SPY + 10% x operazioni", abs(pr.conto(x, s).iloc[0] - (0.02 + 9 * 0.10 * atteso)) < 1e-15)
    verifica("niente corti sotto 10 $", 12 not in pr.operazioni(e, "V4", sc_).index)
    e.loc[:, ["salto", "o_r", "modulo"]] = [-0.05, 50.0, True]
    c = pr.operazioni(e, "V3", sc_)
    verifica("netto del venduto a mano", np.allclose(c["netto"], -0.01 - (2 * 0.0005 + pr.C_USCITA[True] + pr.SEC + 0.03 / 360)))


def veri():
    e, s, sc_ = pr.carica()
    ops = pd.read_csv(pr.RIS / "operazioni.csv.gz", parse_dates=["data"], dtype={"col": str, "simbolo": str}, keep_default_na=False)
    r = pd.read_csv(pr.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    verifica("nessuna data dopo il 31/12/2024", r.index.max() <= pd.Timestamp("2024-12-31") and e["data"].max() <= pd.Timestamp("2024-12-31")
             and pd.concat([pd.read_csv(f, usecols=["data"]) for f in (sc.DATI / "minuti").glob("*.csv.gz")])["data"].max() <= "2024-12-31")
    verifica("al massimo 10 operazioni al giorno per variante", ops.groupby(["variante", "data"]).size().max() <= 10)
    falsi = pd.read_csv(pr.RIS / "eventi_falsi.csv", parse_dates=["data"])
    verifica("i salti falsi e i doppioni non sono fra le operazioni", ops.merge(falsi[["data", "col"]], on=["data", "col"]).empty)
    verifica("nessuna operazione con un salto sotto -90%", not ((ops["salto"] < -0.9).any()))
    verifica("segno del salto coerente col lato", ((ops["variante"] == "V4") | (ops["salto"] <= -0.04)).all()
             and (ops.loc[ops["variante"] == "V4", "lato"] == -np.sign(ops.loc[ops["variante"] == "V4", "salto"])).all())
    verifica("V1, V4, V5 senza modulo; V3 con modulo", (~ops.loc[ops["variante"].isin(["V1", "V4", "V5"]), "modulo"]).all()
             and ops.loc[ops["variante"] == "V3", "modulo"].all())

    # V1 riscritta in un altro modo
    x = e[(e["salto"] <= -0.04) & e["cik_trovato"] & ~e["modulo"]].copy()
    x = x[x.groupby("data")["rango"].rank(method="first") <= 10].dropna(subset=["p_9:35"])
    mezzi = np.array([sc_[(pr.fascia(a), d.year)] for a, d in zip(x["rango"], x["data"])])
    x["n"] = x["c_r"] / x["p_9:35"] - 1 - 2 * mezzi - np.where(x["rango"] <= 100, pr.C_USCITA[True], pr.C_USCITA[False]) - 0.0000206
    alt = s["r"].add(0.1 * x.groupby("data")["n"].sum(), fill_value=0)
    verifica("V1 rifatta: stessa serie", np.abs(alt.reindex(r.index) - r["V1"]).max() < 1e-12)

    # il modulo, ricontrollato dai file della SEC con un altro codice
    legami = pd.read_csv(sc.DATI / "evento_cik.csv.gz", parse_dates=["data"])
    camp = e[e["cik_trovato"]].sample(400, random_state=7)
    uguali = 0
    for t in camp.itertuples():
        trovato = False
        for c in legami.loc[(legami["data"] == t.data) & (legami["col"] == t.col), "cik"]:
            j = json.loads(gzip.open(sc.DATI / "moduli" / f"{c:010d}.json.gz", "rt").read())
            for m in j["moduli"]:
                if m[0] in ("8-K", "6-K"):
                    ora = pd.Timestamp(m[1]).tz_convert(sc.NY).tz_localize(None)
                    trovato |= t.data_prima + pd.Timedelta("16h") <= ora <= t.data + pd.Timedelta("9h30m")
        uguali += trovato == t.modulo
    verifica("modulo ricontrollato su 400 eventi", uguali == len(camp))

    # 25 operazioni rifatte scaricando di nuovo barre al minuto e giornaliere
    camp = ops[ops["variante"] == "V1"].merge(e[["data", "col", "ent", "data_prima", "salto_spiegato"]], on=["data", "col"])
    camp = camp.sample(25, random_state=151)
    ok = 0
    for t in camp.itertuples():
        asof = str(t.data.date()) if t.ent >= 0 else None
        m = sc.barre([t.simbolo], "1Min", f"{t.data.date()}T09:35:00-{'04' if t.data.tz_localize(sc.NY).utcoffset() == pd.Timedelta('-4h') else '05'}:00",
                     f"{t.data.date()}T09:40:00-{'04' if t.data.tz_localize(sc.NY).utcoffset() == pd.Timedelta('-4h') else '05'}:00", asof)
        d = sc.barre([t.simbolo], "1Day", str(t.data.date()), str(t.data.date()), asof)
        ok += bool(m and d) and abs((d[0][5] / m[0][2] - 1) - t.lordo) < 0.002
    verifica(f"25 operazioni rifatte da Alpaca ({ok} uguali)", ok >= 24)

    v = pd.read_csv(pr.QUI / "varianti.csv")
    verifica("registro: 6 varianti prima e 6 dopo la correzione", len(v) == 12 and v["note"].fillna("").str.startswith("CORREZIONE").sum() == 6)


def main():
    finto()
    veri()
    for n, ok in ESITI:
        print("ok " if ok else "NO ", n)
    print(f"{sum(o for _, o in ESITI)} su {len(ESITI)}")
    (pr.RIS / "verifiche.txt").write_text("\n".join(f"{'ok' if o else 'NO'}  {n}" for n, o in ESITI) + "\n")


if __name__ == "__main__":
    main()
