"""Controllo a mano di tre operazioni di A scelte a caso (seme 70): rifà segnale, ora, prezzi, spese e interessi dai file grezzi
e confronta con il motore. I prezzi vanno solo in dati/p070/tmp (non nel repository)."""
from __future__ import annotations
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.prova_070 import motore, segnale

GREZZI = "/home/user/agentic_trading_system/forex/ricerca/dati/minuti"


def grezzo(c: str, anno: int) -> pd.DataFrame:
    return pd.read_parquet(f"{GREZZI}/{c}_{anno}.parquet").sort_index()


def ora(g, hh: int, mm: int = 0) -> pd.Timestamp:
    return pd.Timestamp(g).replace(hour=hh, minute=mm).tz_localize(ZoneInfo("America/New_York")).tz_convert("UTC").tz_localize(None)


def uno(lun: pd.Timestamp, c: str, peso: float, toni: pd.DataFrame, tassi: pd.DataFrame) -> dict:
    valuta = c[:3] if c[3:] == "USD" else c[3:]
    f = lun - pd.Timedelta(days=3); x = toni[toni.valuta == valuta]; eta = (f - x.disp).dt.days
    s = x.tono[(eta >= 0) & (eta <= 90)].mean() - x.tono[(eta >= 91) & (eta <= 364)].mean()
    # la posizione è tenuta una sola settimana: si apre il lunedì e si chiude il lunedì dopo
    dopo = lun + pd.Timedelta(days=7); prezzi, istanti = [], []
    conv = []
    for g in (lun, dopo):
        m = grezzo(c, g.year); m = m[(m.index >= ora(g, 11)) & (m.index <= ora(g, 11, 30))]
        istanti.append(m.index[0]); prezzi.append(float(m["o"].iloc[0]))
        conv.append(1.0 if c[3:] == "USD" else 1.0 / float(m["o"].iloc[0]))
    lato = 1 if peso > 0 else -1
    nozionale = abs(peso) * motore.CONTO; q = lato * nozionale / (prezzi[0] * conv[0])
    lordo = q * (prezzi[1] - prezzi[0]) * conv[1]
    costo = 0.0
    for i, (p, cv) in enumerate(zip(prezzi, conv)):
        compra = (lato > 0) == (i == 0)
        n = abs(q) * p * cv
        costo += n * spese.scarto(c) + (n * float(spese.differenza(c, [istanti[i]])[0]) if compra else 0.0)
    inte = marg = 0.0
    giorni = [g for g in pd.date_range(lun, dopo - pd.Timedelta(days=1)) if g.dayofweek < 5 and (g.month, g.day) not in ((12, 25), (1, 1))]
    for g in giorni:
        fine = ora(g, 17); inizio = fine - pd.Timedelta(days=1)
        m = grezzo(c, g.year); m = m[(m.index >= inizio) & (m.index < fine)]
        pc = float(m["c"].iloc[-1]); cv = 1.0 if c[3:] == "USD" else 1.0 / pc
        notti = 3 if g.dayofweek == (3 if c == "USDCAD" else 2) else 1
        n = abs(q) * pc * cv
        r = tassi.loc[:g - pd.Timedelta(days=1)].iloc[-1] / 100
        inte += lato * (r[c[:3]] - r[c[3:]]) / 360 * notti * n
        marg -= 0.0075 / 360 * notti * n
    return {"S": s, "istanti": istanti, "prezzi": prezzi, "notti": sum(3 if g.dayofweek == (3 if c == "USDCAD" else 2) else 1 for g in giorni),
            "lordo": lordo / motore.CONTO, "spese": -costo / motore.CONTO, "interessi": inte / motore.CONTO, "margine": marg / motore.CONTO}


if __name__ == "__main__":
    w = segnale.pesi("A"); S = segnale.punteggi(segnale.LUNEDI, segnale.FINESTRE["A"]); toni = segnale.toni()
    tassi = pd.read_csv("/home/user/agentic_trading_system/forex/ricerca/tassi.csv", index_col=0, parse_dates=True).sort_index()
    rng = np.random.default_rng(70)
    # un acquisto di una coppia con il dollaro dietro, una vendita con il dollaro davanti, una qualunque
    scelte = []
    for filtro in (lambda c, p: p > 0 and c.endswith("USD"), lambda c, p: p < 0 and c.startswith("USD"), lambda c, p: True):
        casi = [(l, c, float(w.loc[l, c])) for l in w.index[:-1] for c in w.columns if w.loc[l, c] != 0 and filtro(c, w.loc[l, c])]
        scelte.append(casi[int(rng.integers(len(casi)))])
    righe = []
    for lun, c, peso in scelte:
        mano = uno(lun, c, peso, toni, tassi)
        solo = pd.DataFrame(0.0, index=[lun, lun + pd.Timedelta(days=7)], columns=[c]); solo.iloc[0, 0] = peso
        op = motore.conto(solo, chiudi=False)["operazioni"][0]
        val = c[:3] if c[3:] == "USD" else c[3:]
        motore_v = {k: op[k] / motore.CONTO for k in ("lordo", "spese", "interessi", "margine")}
        scarto_max = max(abs(motore_v[k] - mano[k]) for k in motore_v)
        righe.append({"lunedi": lun.date(), "coppia": c, "peso": peso, "S_mano": round(mano["S"], 6), "S_segnale": round(S.loc[lun, val], 6),
                      "aperta": mano["istanti"][0], "chiusa": mano["istanti"][1], "prezzo_in": mano["prezzi"][0], "prezzo_out": mano["prezzi"][1], "notti": mano["notti"],
                      **{k + "_mano": mano[k] for k in motore_v}, **{k + "_motore": v for k, v in motore_v.items()}, "scarto_max": scarto_max})
    t = pd.DataFrame(righe); t.to_csv(motore.D / "controllo_mano.csv", index=False)
    for r in righe:
        print(r["lunedi"], r["coppia"], r["peso"], "S", r["S_mano"], r["S_segnale"], "|", str(r["aperta"])[5:16], "->", str(r["chiusa"])[5:16], "notti", r["notti"])
        print("   mano  lordo %.6f spese %.6f interessi %.6f margine %.6f" % tuple(r[k + "_mano"] for k in ("lordo", "spese", "interessi", "margine")))
        print("   motore lordo %.6f spese %.6f interessi %.6f margine %.6f | scarto massimo %.2e" % (*(r[k + "_motore"] for k in ("lordo", "spese", "interessi", "margine")), r["scarto_max"]))
