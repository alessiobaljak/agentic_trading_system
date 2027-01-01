"""Prova 033: tre operazioni a caso (seme 33) rifatte da capo dai prezzi a un minuto, con un calcolo separato dal motore."""
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_033 import motore as m

NY = "America/New_York"


def utc(giorno, ore, minuti):
    return (giorno + pd.Timedelta(hours=ore, minutes=minuti)).tz_localize(NY).tz_convert("UTC").tz_localize(None)


def segnale_a_mano(minuti, giorno, i):
    """s della valuta i nel giorno, usando solo prezzi fino alle 12:00 di quel giorno; componenti con la scomposizione in valori singolari."""
    righe = []
    for g in m.GIORNI[m.GIORNI <= giorno][::-1]:
        fine, inizio = utc(g, 12, 0), utc(g, 11, 30)
        v = []
        for d, inv in minuti:
            a, b = d.index.searchsorted(inizio), d.index.searchsorted(fine)
            if b > a: x = d["c"].iat[b - 1]; v.append(1 / x if inv else x)
        if len(v) == len(minuti): righe.append(v)
        if len(righe) == 61: break
    R = np.diff(np.log(np.array(righe[::-1])), axis=0)
    dev = R.std(axis=0, ddof=1); Z = R / dev; Z = Z - Z.mean(axis=0)
    _, _, vt = np.linalg.svd(Z, full_matrices=False)
    F = (R / dev) @ vt[:2].T
    A = np.column_stack([np.ones(60), F])
    y = R[:, i]; res = y - A @ np.linalg.solve(A.T @ A, A.T @ y)
    X = np.cumsum(res)
    b, a = np.polyfit(X[:-1], X[1:], 1); z = X[1:] - a - b * X[:-1]
    s = (X[-1] - a / (1 - b)) / np.sqrt(z.var(ddof=1) / (1 - b * b))
    coperta = np.linalg.solve(A.T @ A, A.T @ y)[1:] @ (vt[:2] / dev)
    return float(s), coperta


if __name__ == "__main__":
    res = m.gruppo(m.NOVE)
    chiuse = [p for p in res["posizioni"] if p["t1"] is not None]
    rng = np.random.default_rng(33)
    while True:
        scelte = rng.choice(len(chiuse), 3, replace=False)
        if {chiuse[k]["verso"] for k in scelte} == {1.0, -1.0}: break
    minuti = [(dati.minuti(c, range(2015, 2025)), inv) for c, inv in zip(res["nomi"], res["inv"])]
    tassi = spese.tassi()
    for k in scelte:
        p = chiuse[k]; i = p["i"]; g0, g1 = m.GIORNI[p["t0"]], m.GIORNI[p["t1"]]
        s0, h = segnale_a_mano(minuti, g0, i); s1, _ = segnale_a_mano(minuti, g1, i)
        pe, px, ore = [], [], []
        for (d, inv) in minuti:
            for g, dove in ((g0, pe), (g1, px)):
                j = d.index.searchsorted(utc(g, 12, 5)); x = d["o"].iat[j]; dove.append(1 / x if inv else x); ore.append(d.index[j])
        pe, px = np.array(pe), np.array(px)
        u = -p["verso"] * p["Q"] * h / pe; u[i] += p["verso"] * p["Q"] / pe[i]
        lordo = float((u * (px - pe)).sum())
        # notte: differenziale dei tassi sulla sola posizione; il margine va sul netto di tutte, qui si rifà il margine pieno come limite
        diff = marg = 0.0; notti = 0; triple = 0
        for t in range(p["t0"], p["t1"]):
            g = m.GIORNI[t]; tre = 3 if g.dayofweek == 2 else 1
            for j, (c, inv) in enumerate(zip(res["nomi"], res["inv"])):
                n = 3 if g.dayofweek == (3 if c == "USDCAD" else 2) else 1
                ch = res["CH"][t, j]; lato = np.sign(u[j]) * (-1 if inv else 1)
                r = tassi.loc[g]
                diff += lato * (r[c[:3]] - r[c[3:]]) * n / 360 * abs(u[j]) * ch
                marg += 0.0075 * n / 360 * abs(u[j]) * ch
            notti += 1; triple += g.dayofweek == 2
        print(f"{m.NOVE[i]} verso {int(p['verso'])} {g0.date()}->{g1.date()} s entrata {s0:.3f} uscita {s1:.3f} notti {notti} triple {triple}")
        print(f"  ore UTC gamba principale {ore[2*i]} / {ore[2*i+1]}; prezzi {res['nomi'][i]} {minuti[i][0]['o'].loc[ore[2*i]]} / {minuti[i][0]['o'].loc[ore[2*i+1]]}")
        print(f"  scarto max quantita mano-motore {np.abs(u - p['u']).max() / np.abs(p['u']).max():.2e}; lordo mano {lordo / p['Q']:.6f} motore {float((p['u']*(p['uscita']-p['entrata'])).sum()) / p['Q']:.6f}")
        print(f"  interessi motore {(p['pagati'] + p['incassati']) / p['Q']:.6f}; a mano differenziale {diff / p['Q']:.6f}, meno margine tra 0 e {marg / p['Q']:.6f}")
        # spesa: ordine netto del giorno di entrata sulla coppia principale
        ts = int(p["t_entrata"]); giorno = p["t0"] - m.N0
        o = [x for x in res["ordini"][giorno][1] if x[1] == i][-1]
        _, _, du, v, costo = o
        compra = du * (-1 if res["inv"][i] else 1) > 0
        d = float(spese.differenza(res["nomi"][i], [pd.Timestamp(o[0])])[0]); sc = spese.scarto(res["nomi"][i])
        atteso = abs(du) * v * ((d if compra else 0) + sc)
        print(f"  ordine netto {res['nomi'][i]}: compra coppia {compra}, differenza {d:.6f} scarto {sc:.6f}, spesa mano {atteso / p['Q']:.6f} motore {costo / p['Q']:.6f} notizia {m.vicino_a_notizia(o[0])}")
    ops = res["ops"]
    print("identita conto: somma operazioni - (conto finale - 10000) =", round(float(ops["netto_dollari"].sum() - (res["fine"] - 10000)), 6))
