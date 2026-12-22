"""Verifiche della prova 152. Lancio: python3 -W ignore -m stock.ricerca.prova_152.verifiche_prova152 [finto]"""
import sys

import numpy as np
import pandas as pd

from stock.ricerca.prova_151 import prova as p151, scarica as sc
from stock.ricerca.prova_152 import prova as pr

ESITI = []


def verifica(nome, ok):
    ESITI.append((nome, bool(ok)))


def finto():
    """Barre e mercato finti, a mano: sguardo avanti, margine, posti, costi."""
    g = pd.Timestamp("2020-06-01")

    def riga(col, ora, o, h, c):
        return {"data": g, "col": col, "ora": ora, "o": o, "h": h, "l": min(o, c), "c": c}

    b = pd.DataFrame([
        riga("A", "09:30", 50, 60, 50), riga("A", "09:34", 50, 61, 99.99), riga("A", "09:35", 100, 100.06, 100),    # eseguito
        riga("B", "09:34", 100, 100, 99.99), riga("B", "09:35", 100, 100.04, 100),                                    # tocca ma non basta
        riga("C", "09:34", 100, 100, 99.99), riga("C", "10:05", 100, 200, 100),                                       # solo dopo la finestra
        riga("D", "09:35", 100, 200, 100),                                                                            # niente prima delle 9:35
        riga("E", "09:30", 100, 100, 99.99), riga("E", "10:04", 100, 101, 100)])                                      # ultimo minuto valido
    o = pr.ordine(b, "09:35").set_index("col")
    verifica("ultimo prezzo dalla barra 9:34, massimo solo 9:35-10:04", o.loc["A", "ultimo"] == 99.99 and o.loc["A", "massimo"] == 100.06
             and pd.isna(o.loc["C", "massimo"]) and pd.isna(o.loc["D", "ultimo"]) and o.loc["E", "massimo"] == 101)
    e = pd.DataFrame({"data": g, "col": list("ABCDE"), "rango": [1, 2, 3, 4, 200], "modulo": True, "trimestrale": [True, False, True, True, False],
                      "c_r": 90.0, "spy_c": 101.0, "spy_1005": 100.0}).merge(
        o.reset_index().drop(columns="data").rename(columns={"ultimo": "ultimo_09:35", "massimo": "massimo_09:35"}), on="col", how="left")
    x = pr.ordini(e, "V1").set_index("col")
    verifica("eseguiti solo A ed E; D senza ordine", list(x.index) == list("ABCE") and x["eseguito"].tolist() == [True, False, False, True])
    atteso = (1 - 90 / 100.0) - (p151.C_USCITA[True] + p151.SEC + 0.03 / 360)
    verifica("netto del corto a mano, niente scarto in entrata", abs(x.loc["A", "netto"] - atteso) < 1e-15 and x.loc["B", "netto"] == 0)
    s = pd.DataFrame({"r": [0.02], "salto": [0.0]}, index=[g])
    ee = (1 - 90 / 100.0) - (p151.C_USCITA[False] + p151.SEC + 0.03 / 360)
    verifica("conto = SPY + 10% x operazioni", abs(pr.conto(x.reset_index(), s).iloc[0] - (0.02 + 0.1 * (atteso + ee))) < 1e-15)
    v4 = pr.ordini(e, "V4")
    spy = 0.01 - pr.SCARTO_SPY - p151.C_USCITA[True] - p151.SEC
    verifica("V4: SPY comprato solo per gli eseguiti", abs(pr.conto(v4, s).iloc[0] - (0.02 + 0.1 * (atteso + ee + 2 * spy))) < 1e-15)
    tanti = pd.concat([e.iloc[[0]].assign(col=f"Z{i}", rango=i) for i in range(1, 26)])
    tanti.loc[tanti["col"] == "Z1", "massimo_09:35"] = 0.0
    verifica("10 posti per V1 (il non eseguito tiene il posto), 20 al 5% per V5", list(pr.ordini(tanti, "V1")["rango"]) == list(range(1, 11))
             and len(pr.ordini(tanti, "V5")) == 20 and (pr.ordini(tanti, "V5")["peso"] == 0.05).all())


def veri():
    e, s = pr.carica()
    ops = pd.read_csv(pr.RIS / "operazioni.csv.gz", parse_dates=["data"], dtype={"col": str, "simbolo": str}, keep_default_na=False,
                      na_values=[""])
    r = pd.read_csv(pr.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    m = pr.barre_minuto()
    verifica("nessuna data dopo il 31/12/2024", max(r.index.max(), e["data"].max(), m["data"].max()) <= pd.Timestamp("2024-12-31"))
    verifica("al massimo 10 ordini al giorno (V5: 20)",
             all(g.groupby("data").size().max() <= (20 if v == "V5" else 10) for v, g in ops.groupby("variante")))
    falsi = pd.read_csv(p151.RIS / "eventi_falsi.csv", parse_dates=["data"])
    verifica("salti falsi e doppioni fuori", ops.merge(falsi[["data", "col"]], on=["data", "col"]).empty)
    v = {k: set(zip(g["data"], g["col"])) for k, g in ops.groupby("variante")}
    verifica("V2 e V3 con modulo, V6 senza, V4 stessi ordini di V1", ops.loc[ops["variante"] == "V6", "modulo"].eq(False).all()
             and ops.loc[ops["variante"] != "V6", "modulo"].all() and ops.loc[ops["variante"] == "V2", "trimestrale"].all()
             and not ops.loc[ops["variante"] == "V3", "trimestrale"].any() and v["V1"] == v["V4"])

    # sguardo avanti: si rovinano le barre dalle 9:35 (il limite non deve cambiare) e i massimi prima (l'esecuzione non deve cambiare)
    b = pr.serie_evento(e, m)
    base = pr.ordine(b, "09:35")
    rng = np.random.default_rng(152)
    z = b.copy()
    dopo = z["ora"] >= "09:35"
    for c in ("o", "h", "l", "c"):
        z[c] = np.where(dopo, z[c] * rng.uniform(0.5, 1.5, len(z)), z[c])
    verifica("il limite non cambia se si alterano le barre dalle 9:35", pr.ordine(z, "09:35")["ultimo"].equals(base["ultimo"]))
    z = b.copy()
    z["h"] = np.where(z["ora"] < "09:35", z["h"] * 10, z["h"])
    verifica("l'esecuzione non guarda i massimi prima delle 9:35", pr.ordine(z, "09:35")["massimo"].equals(base["massimo"]))

    # V1 riscritta in un altro modo, dalle barre
    idx = {k: g for k, g in b.groupby(["data", "col"])}
    righe = []
    for t in e[e["modulo"]].itertuples():
        g = idx.get((t.data, t.col))
        if g is None:
            continue
        p = g[g["ora"] < "09:35"].sort_values("ora")
        if len(p):
            righe.append((t.data, t.rango, p["c"].iloc[-1] + 0.01, g[(g["ora"] >= "09:35") & (g["ora"] < "10:05")]["h"].max(), t.c_r))
    q = pd.DataFrame(righe, columns=["data", "rango", "L", "h", "c"]).sort_values(["data", "rango"])
    q = q[q.groupby("data").cumcount() < 10]
    q = q[q["h"] >= q["L"] * 1.0005].copy()
    q["n"] = 1 - q["c"] / q["L"] - np.where(q["rango"] <= 100, p151.C_USCITA[True], p151.C_USCITA[False]) - 0.0000206 - 0.03 / 360
    alt = s["r"].add(0.1 * q.groupby("data")["n"].sum(), fill_value=0)
    verifica("V1 rifatta: stessa serie", np.abs(alt.reindex(r.index) - r["V1"]).max() < 1e-12)

    # barre nuove contro quelle salvate dalla 151
    vecchie = p151.minuti()
    j = vecchie.merge(m, on=["data", "simbolo", "fonte", "ora"], suffixes=("_151", ""))
    quota = float((((j["o"] / j["o_151"] - 1).abs() < 1e-9) & ((j["c"] / j["c_151"] - 1).abs() < 1e-9)).mean())
    verifica(f"barre riscaricate uguali a quelle della 151 (confrontate {len(j)}, uguali {quota:.4%})", quota > 0.999)

    # operazioni rifatte scaricando di nuovo: minuto e giornaliera (25 a caso e tutte quelle con un rendimento oltre il 25%)
    f = ops[(ops["variante"] == "V1") & ops["eseguito"]].merge(e[["data", "col", "data_prima"]], on=["data", "col"])
    estremi = f[f["corto"].abs() > 0.25]
    ok, male = 0, []
    camp = pd.concat([f.sample(25, random_state=152), estremi]).drop_duplicates(["data", "col"])
    for t in camp.itertuples():
        asof = str(t.data.date()) if t.ent >= 0 else None
        g = str(t.data.date())
        mm = sc.barre([t.simbolo], "1Min", pd.Timestamp(g + " 09:30", tz=sc.NY).isoformat(), pd.Timestamp(g + " 10:04", tz=sc.NY).isoformat(), asof)
        d = sc.barre([t.simbolo], "1Day", g, g, asof)
        ora = [pd.Timestamp(x[1]).tz_convert(sc.NY).strftime("%H:%M") for x in mm]
        lim = [x[5] for x, o in zip(mm, ora) if o < "09:35"]
        alto = [x[3] for x, o in zip(mm, ora) if o >= "09:35"]
        buono = bool(lim and alto and d) and max(alto) >= (lim[-1] + 0.01) * 1.0005 and abs((1 - d[0][5] / (lim[-1] + 0.01)) - t.corto) < 0.002
        ok += buono
        if not buono:
            male.append((g, t.simbolo))
    estremi[["data", "simbolo", "salto", "L", "c_r", "corto"]].to_csv(pr.RIS / "operazioni_estreme.csv", index=False)
    verifica(f"operazioni rifatte da Alpaca: {ok} uguali su {len(camp)} (oltre 25%: {len(estremi)}; diverse: {male})", ok >= len(camp) - 1)

    reg = pd.read_csv(pr.QUI / "varianti.csv")
    verifica("registro: le 6 varianti e gli accanto", set(pr.VARIANTI) <= set(reg["variante"]) and len(reg) >= 26)


def main():
    finto()
    if "finto" not in sys.argv:
        veri()
    for n, ok in ESITI:
        print("ok " if ok else "NO ", n)
    print(f"{sum(o for _, o in ESITI)} su {len(ESITI)}")
    if "finto" not in sys.argv:
        (pr.RIS / "verifiche.txt").write_text("\n".join(f"{'ok' if o else 'NO'}  {n}" for n, o in ESITI) + "\n")


if __name__ == "__main__":
    main()
