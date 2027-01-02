"""Prova 059, controlli prima del calcolo: dati, niente futuro, tre operazioni rifatte a mano. Nessun rendimento della prova.
Uso: python3 -m forex.ricerca.prova_059.controlli. Seme fisso 59."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_059 import calcolo as K

QUI = Path("/home/user/agentic_trading_system/forex/ricerca/prova_059")
ANNI = range(2015, 2025)


def dati_e_futuro(cal) -> None:
    righe, errori = [], []
    taglio = pd.Timestamp("2020-06-15")
    for nome in sorted(K.TUTTE):
        m = K.minuti(nome, ANNI); g = K.giornaliero(m, cal); p = g["p"].dropna()
        anni = p.groupby(p.index.year).size()
        prima = int((p.index < "2016-01-01").sum())
        righe.append({"coppia": nome, "prezzi_prima_del_2016": prima, **{f"giorni_{a}": int(anni.get(a, 0)) for a in ANNI}})
        if prima < 200 or anni.reindex(ANNI).fillna(0).min() < 200: errori.append(nome)
        for v in K.VERSIONI:                                  # la stessa serie tagliata deve dare gli stessi segnali
            tutto = K.segnali(g["p"], v).loc[:taglio]
            corto = K.segnali(g["p"].loc[:taglio], v)
            if not tutto.equals(corto): errori.append(f"{nome} {v}: il passato cambia")
        k = {n: m[n][m["ny"] < np.datetime64(taglio)] for n in m}
        gc = K.giornaliero(k, cal[cal < taglio])
        a, b = g.loc[gc.index, ["p", "A", "chiusura"]], gc[["p", "A", "chiusura"]]
        if not np.allclose(a.to_numpy(), b.to_numpy(), equal_nan=True): errori.append(f"{nome}: prezzo o ampiezza guardano avanti")
    pd.DataFrame(righe).to_csv(QUI / "giorni_con_prezzo.csv", index=False)
    t = pd.DataFrame(righe).filter(like="giorni_")
    print("giorni con prezzo per anno, minimo fra le 48:", t.min().to_dict())
    print("prezzi di storia nel 2015, minimo:", min(r["prezzi_prima_del_2016"] for r in righe))
    print("errori:", errori or "nessuno")


def istante(ny_minuto) -> pd.Timestamp:
    return pd.Timestamp(ny_minuto).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)


def a_mano(cal) -> None:
    """Tre operazioni di versione A rifatte partendo dai file dei minuti, senza le funzioni di calcolo.py."""
    rng = np.random.default_rng(59)
    coppie = list(rng.choice(K.GRUPPO28, 8, replace=False))
    tutte = []
    for nome in coppie: tutte += K.Coppia(nome, ANNI, cal).candidate("A")
    def scegli(filtro):
        x = [t for t in tutte if filtro(t) and t["t_entra"].year >= 2016]
        return x[int(rng.integers(len(x)))]
    scelte = [scegli(lambda t: t["lato"] > 0 and t["motivo"] == "regola" and (t["t_esce"] - t["t_entra"]).days > 20),
              scegli(lambda t: t["lato"] < 0 and t["motivo"] == "regola" and not t["coppia"].endswith("USD")),
              scegli(lambda t: t["motivo"] == "protezione")]
    chiusure = {}
    for t in scelte:
        c = K.Coppia(t["coppia"], ANNI, cal); chiusure = {t["coppia"]: c.g["chiusura"].to_numpy()}
        d = dati.minuti(t["coppia"], ANNI)
        ny = d.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
        # prezzo di ogni giorno, ricalcolato con pandas
        x = d.assign(giorno=ny.normalize(), ora=ny.hour)
        p = x[(x["ora"] >= 9) & (x["ora"] < 11)].groupby("giorno")["c"].last().reindex(cal).dropna()
        g0 = (t["t_entra"].tz_localize("UTC").tz_convert("America/New_York")).tz_localize(None).normalize()
        i = p.index.get_loc(g0); sette = p.iloc[i - 6:i + 1]; media = p.iloc[i - 199:i + 1].mean(); lato = t["lato"]
        segnale = (p.iloc[i] <= sette.min() and p.iloc[i] > media) if lato > 0 else (p.iloc[i] >= sette.max() and p.iloc[i] < media)
        gd = (ny + pd.Timedelta(hours=7)).normalize()
        r = d.groupby(gd).agg(h=("h", "max"), l=("l", "min"), n=("c", "size"))
        r = r[(r["n"] >= 600) & (r.index.dayofweek < 5) & (r.index < g0)].tail(20); A = (r["h"] - r["l"]).mean()
        o = d["o"].loc[t["t_entra"]]
        d_e = spese.differenza(t["coppia"], [t["t_entra"]], K.notizie(pd.DatetimeIndex([t["t_entra"]])))[0]
        liv = o * (1 + d_e) - 5 * A if lato > 0 else o + 5 * A
        dopo = d.loc[t["t_entra"]:t["t_esce"]]
        if t["motivo"] != "protezione": dopo = dopo.iloc[:-1]
        if lato > 0: hit = dopo.index[dopo["l"] <= liv]
        else:
            dd = spese.differenza(t["coppia"], dopo.index, K.notizie(dopo.index)); hit = dopo.index[dopo["h"].to_numpy() * (1 + dd) >= liv]
        f_e = bool(K.notizie(pd.DatetimeIndex([t["t_entra"]]))[0]); f_x = bool(K.notizie(pd.DatetimeIndex([t["t_esce"]]))[0])
        s_e, s_x = spese.scarto(t["coppia"]) * (3 if f_e else 1), spese.scarto(t["coppia"]) * (3 if f_x else 1)
        ox = d["o"].loc[t["t_esce"]]
        d_x = spese.differenza(t["coppia"], [t["t_esce"]], K.notizie(pd.DatetimeIndex([t["t_esce"]])))[0]
        if t["motivo"] == "protezione":
            grezzo = min(liv, ox) if lato > 0 else max(liv, ox * (1 + d_x)) / (1 + d_x)
        else: grezzo = ox
        if lato > 0: pe, pu = o * (1 + d_e) * (1 + s_e), grezzo * (1 - s_x)
        else: pe, pu = o * (1 - s_e), grezzo * (1 + d_x) * (1 + s_x)
        # notti: una per ogni 17:00 di New York fra entrata e uscita, dai tassi
        gx = (t["t_esce"].tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
        notti = cal[(cal >= g0) & (cal < gx)]
        tas = spese.tassi().reindex(notti, method="ffill"); base, quota = t["coppia"][:3], t["coppia"][3:]
        marg = max(spese.MARGINE.get(base, 0.0075), spese.MARGINE.get(quota, 0.0075))
        tripla = 3 if t["coppia"] in ("USDCAD", "USDTRY") else 2
        inter = sum((lato * (tas[base][g] - tas[quota][g]) - marg) / 360 * (3 if g.dayofweek == tripla else 1) for g in notti)
        conto = K.Conto(cal, chiusure)
        if quota != "USD":
            nome_q = quota + "USD" if quota + "USD" in K.TUTTE else "USD" + quota
            cq = K.Coppia(nome_q, ANNI, cal).g["chiusura"]; cq = cq if nome_q.startswith(quota) else 1 / cq
            cambio = float(cq.shift(1).loc[notti[-1] if gx not in cal else gx] / cq.shift(1).loc[g0])
            chiusure[nome_q] = K.Coppia(nome_q, ANNI, cal).g["chiusura"].to_numpy()
        else: cambio = 1.0
        prezzo = lato * (pu / pe - 1) * cambio; netto = prezzo + inter
        y = K.prepara(t, conto)
        ok = (bool(segnale), abs(o - t["o"]) < 1e-12, (len(hit) > 0) == (t["motivo"] == "protezione") and (len(hit) == 0 or hit[0] == t["t_esce"]),
              abs(netto - y["netto"]) < 1e-9)
        ny_e = t["t_entra"].tz_localize("UTC").tz_convert("America/New_York"); ny_x = t["t_esce"].tz_localize("UTC").tz_convert("America/New_York")
        print(f"{t['coppia']} lato {lato:+d} {t['motivo']}: New York {ny_e:%Y-%m-%d %H:%M} -> {ny_x:%Y-%m-%d %H:%M}; differenza {100*(d_e if lato > 0 else d_x):.4f}%, "
              f"scarto {100*s_e:.4f}+{100*s_x:.4f}%, notti {sum(3 if g.dayofweek == tripla else 1 for g in notti)}, interessi {100*inter:+.4f}%, cambio {cambio:.4f}, "
              f"netto a mano {100*netto:+.4f}% / programma {100*y['netto']:+.4f}%; segnale, apertura, protezione, netto: {ok}")


if __name__ == "__main__":
    cal = K.calendario("2015-01-01", "2024-12-31")
    import sys
    if "solo-mano" not in sys.argv: dati_e_futuro(cal)
    # il conto parte dal 2016: il 2015 è solo storia
    a_mano(cal)
