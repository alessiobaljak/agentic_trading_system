"""Controllo a mano di operazioni scelte a caso (seme 56), ricalcolate senza le funzioni di conto del motore. I prezzi restano solo a schermo."""
from __future__ import annotations
import math
import random
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_056 import motore as M

UTC, LON, NY = ZoneInfo("UTC"), ZoneInfo("Europe/London"), ZoneInfo("America/New_York")
casi = random.Random(56)


def z_a_mano(valuta, giorno):
    """z di una valuta usando solo prezzi fino a quel giorno."""
    giorni = [g for g in pd.bdate_range("2015-01-01", giorno) if (g.month, g.day) not in ((12, 25), (1, 1))][-62:]
    prezzi = {}
    for c in M.G10[1:] + ([valuta] if valuta not in M.G10 else []):
        coppia = c + "USD" if c + "USD" in M.TUTTE else "USD" + c
        s = dati.minuti(coppia, sorted({g.year for g in giorni}))["c"]
        for g in giorni:
            fine = pd.Timestamp(g.year, g.month, g.day, 16, tzinfo=NY).astimezone(UTC).replace(tzinfo=None)
            f = s[(s.index >= fine - pd.Timedelta(minutes=30)) & (s.index < fine)]
            if len(f):
                prezzi[c, g] = math.log(f.iloc[-1]) * (1 if coppia.startswith(c) else -1)
    r = []
    for prima, oggi in zip(giorni[:-1], giorni[1:]):
        dv = {c: prezzi[c, oggi] - prezzi[c, prima] for c in M.G10[1:] if (c, oggi) in prezzi and (c, prima) in prezzi}
        media = sum(dv.values()) / (len(dv) + 1) if dv else float("nan")
        mio = 0.0 if valuta == "USD" else ((prezzi[valuta, oggi] - prezzi[valuta, prima]) if (valuta, oggi) in prezzi and (valuta, prima) in prezzi else float("nan"))
        r.append(mio - media)
    storia = [x for x in r[:-1][-60:] if not math.isnan(x)]
    return r[-1] / np.std(storia, ddof=1), len(storia)


def prezzo_9(s, giorno):
    t = pd.Timestamp(giorno.year, giorno.month, giorno.day, 9, tzinfo=LON).astimezone(UTC).replace(tzinfo=None)
    f = s[s.index >= t]
    return f.index[0], float(f["o"].iloc[0]), (f.index[0] - t) <= pd.Timedelta(minutes=4)


def notti_a_mano(coppia, giorni, lato):
    tassi = pd.read_csv(M.QUI.parent / "tassi.csv", index_col=0, parse_dates=True).sort_index()
    margine = max(spese.MARGINE.get(coppia[:3], 0.0075), spese.MARGINE.get(coppia[3:], 0.0075))
    tot, righe = 0.0, []
    for g in giorni:
        t = tassi[tassi.index <= g - pd.Timedelta(days=1)].ffill().iloc[-1] / 100
        n = 3 if g.dayofweek == (3 if coppia in ("USDCAD", "USDTRY") else 2) else 1
        x = (lato * (t[coppia[:3]] - t[coppia[3:]]) - margine) / 360 * n
        tot += x
        righe.append((g.date(), g.day_name(), n, round(x * 1e4, 3)))
    return tot, righe


def main():
    z, S, _ = M.segnali()
    ev = M.eventi()

    def pulite(lato, coppie):
        """Segnali isolati: nessun altro segnale della coppia nei 6 giorni prima e dopo."""
        out = []
        for c in coppie:
            s = S[c].to_numpy()
            for i in range(10, M.N - 12):
                if s[i] == lato and not s[i - 6:i].any() and not s[i + 1:i + 7].any():
                    out.append((c, i, lato))
        return out

    dietro = [c for c in M.TUTTE if c.endswith("USD")]
    davanti = [c for c in M.TUTTE if c.startswith("USD")]
    scelte = [casi.choice(pulite(1, dietro)), casi.choice(pulite(-1, davanti)), casi.choice(pulite(casi.choice([1, -1]), M.TUTTE))]
    for c, i, lato in scelte:
        s = dati.minuti(c, range(2016, 2025))
        a, b = M.CAL[i + 1], M.CAL[i + 6]
        t0, p0, v0 = prezzo_9(s, a)
        t1, p1, _ = prezzo_9(s, b)
        f0, f1 = M.forti(np.array([t0.as_unit("ns").value]), ev)[0], M.forti(np.array([t1.as_unit("ns").value]), ev)[0]
        t_compro = t0 if lato > 0 else t1
        dif = spese.differenza(c, [t_compro], [f0 if lato > 0 else f1])[0]
        sc0, sc1 = spese.scarto(c) * (3 if f0 else 1), spese.scarto(c) * (3 if f1 else 1)
        q = c[3:]
        if q == "USD":
            xr = 1.0
        else:
            k = q + "USD" if q + "USD" in M.TUTTE else "USD" + q
            g = dati.giorni(k)["c"]
            x0, x1 = g[g.index < a].iloc[-1], g[g.index < b].iloc[-1]
            xr = x1 / x0 if k.startswith(q) else x0 / x1
        if lato > 0:
            e, u = p0 * (1 + dif) * (1 + sc0), p1 * (1 - sc1)
        else:
            e, u = p0 * (1 - sc0), p1 * (1 + dif) * (1 + sc1)
        netto_prezzo = lato * (u / e - 1) * xr
        interessi, righe = notti_a_mano(c, M.CAL[i + 1:i + 6], lato)
        p = M.prepara([c])[c]
        r = M.conti(p, lato, i + 1, i + 6, int(p["x"][i + 6]))
        mio = (netto_prezzo, interessi)
        motore = (r["prezzo"], float(p["notte"][lato][i + 1:i + 6].sum()))
        za, zb = z_a_mano(c[:3], M.CAL[i]), z_a_mano(c[3:], M.CAL[i])
        print(f"{c} lato {lato} segnale {M.CAL[i].date()} z a mano {za[0]:.3f}/{zb[0]:.3f} ({za[1]},{zb[1]} giorni) motore {z.loc[M.CAL[i], c[:3]]:.3f}/{z.loc[M.CAL[i], c[3:]]:.3f}")
        print(f"  entrata {t0} UTC valida {v0} uscita {t1} UTC; forti {f0}/{f1}; differenza {dif*1e4:.3f} pb; scarto {sc0*1e4:.2f}/{sc1*1e4:.2f} pb; cambio {xr:.5f}")
        print(f"  prezzi (solo schermo) {p0} -> {p1}")
        print(f"  guadagno prezzo a mano {mio[0]*1e4:.4f} motore {motore[0]*1e4:.4f} pb; interessi a mano {mio[1]*1e4:.4f} motore {motore[1]*1e4:.4f} pb")
        print("  notti", righe)


def spostamento():
    """Un caso di scadenza spostata: due segnali nello stesso verso a distanza di due giorni, seguiti nel conto di una coppia sola."""
    _, S, _ = M.segnali()
    elenco = []
    for c in M.PRINCIPALI:
        s = S[c].to_numpy()
        for i in range(10, M.N - 12):
            if s[i] and s[i + 2] == s[i] and not s[i - 8:i].any() and not s[i + 1] and not s[i + 3:i + 10].any():
                elenco.append((c, i, int(s[i])))
    c, i, lato = casi.choice(elenco)
    prep = M.prepara([c])
    _, fatte, _, _, _ = M.simula([c], S, prep, 5, 1.0, math.inf)
    t = pd.Timestamp(prep[c]["t"][i + 1])
    o = fatte[fatte["entrata"] == t].iloc[0]
    print(f"spostamento {c} lato {lato}: segnali {M.CAL[i].date()} e {M.CAL[i+2].date()}; entrata {o['entrata']}; uscita {o['uscita']}; attesa il {M.CAL[i+8].date()} (senza spostamento sarebbe il {M.CAL[i+6].date()})")


if __name__ == "__main__":
    main()
    spostamento()
