"""Prova 065: tre operazioni scelte a caso (seme 65) rifatte per un'altra strada, partendo dai minuti e dalle tabelle.
Stampa i prezzi solo a schermo."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese

DATI = Path(__file__).parent.parent / "dati" / "p065"
NY = "America/New_York"


def scegli(c):
    a = c[c["versione"] == "A"]
    rng = np.random.default_rng(65)
    gruppi = [a[(a["lato"] == 1) & (a["motivo"] == "protezione")], a[(a["lato"] == -1) & (a["motivo"] == "protezione")],
              a[(a["motivo"] == "posizioni")]]
    return [g.iloc[int(rng.integers(len(g)))] for g in gruppi]


def controlla(r):
    coppia, g, lato = r["coppia"], r["giorno"], int(r["lato"])
    m = dati.minuti(coppia, range(2015, 2025))
    m.index = m.index.tz_localize("UTC").tz_convert(NY)
    dalle = lambda giorno, h, mi=0: pd.Timestamp(giorno + pd.Timedelta(hours=h, minutes=mi)).tz_localize(NY)
    giorno_q = m[(m.index >= dalle(g, -7)) & (m.index < dalle(g, 16))]
    prima = m[m.index < dalle(g, -7)]["c"].iloc[-1]
    e = m[m.index >= dalle(g, 16)].iloc[0]
    d_e = float(spese.differenza(coppia, [e.name.tz_convert("UTC").tz_localize(None)])[0])
    s = spese.scarto(coppia)
    entrata = e["o"] * (1 + d_e) * (1 + s) if lato == 1 else e["o"] * (1 - s)
    livello = giorno_q["l"].min() if lato == 1 else giorno_q["h"].max() * (1 + d_e)
    print("\n==", coppia, g.date(), "lato", lato, "motivo", r["motivo"], "| entrata", e.name.strftime("%H:%M"), round(entrata, 5), "programma", round(r["entrata"], 5))
    print("  ieri", round(prima, 5), "15:59", round(giorno_q["c"].iloc[-1], 5), "F x resa", round(-lato * (giorno_q["c"].iloc[-1] / prima - 1) * 100, 3), "%")
    gm = (m.index.tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    n_min = pd.Series(1, index=gm).groupby(level=0).size()
    giorni = n_min[(n_min.index.dayofweek < 5) & (n_min >= 60)].index
    finestre = [(g, 8, 30), (g, 10, 0)]
    banche = pd.read_csv(DATI.parent.parent / "banche_centrali.csv")
    zone = {"USD": ("FED", NY), "EUR": ("BCE", "Europe/Berlin"), "GBP": ("BOE", "Europe/London"), "JPY": ("BOJ", "Asia/Tokyo"), "AUD": ("RBA", "Australia/Sydney"), "CHF": ("SNB", "Europe/Zurich")}
    for v in (coppia[:3], coppia[3:]):
        if v in zone:
            for _, b in banche[banche["banca"] == zone[v][0]].iterrows():
                t = pd.Timestamp(b["data"] + " " + b["ora_locale"]).tz_localize(zone[v][1]).tz_convert(NY).tz_localize(None)
                if (t + pd.Timedelta(hours=7)).normalize() == g and not 15 * 60 < t.hour * 60 + t.minute < 17 * 60:
                    finestre.append((g, t.hour, t.minute))
    tempi = m.index.tz_localize(None)
    chiusi = m["c"].to_numpy()

    def prima_di(t):
        i = tempi.searchsorted(t) - 1
        return chiusi[i] if t - tempi[i] <= pd.Timedelta(minutes=5) else np.nan

    def movimento(k, h, mi):
        t0 = k + pd.Timedelta(hours=h, minutes=mi) - pd.Timedelta(days=int(h >= 17))
        return prima_di(t0 + pd.Timedelta(minutes=30)) / prima_di(t0) - 1

    for _, h, mi in finestre:
        storia = [abs(movimento(k, h, mi)) for k in giorni[giorni < g][-250:]]
        storia = [x for x in storia if not np.isnan(x)]
        print(f"  finestra {h}:{mi:02d} F x movimento {-lato * movimento(g, h, mi) * 100:.3f}% soglia {np.quantile(storia, .8) * 100:.3f}% su {len(storia)} giorni")
    cot = pd.read_csv(DATI / "cot.csv", parse_dates=["data"])
    for nome, quando in (("entrata", g), ("uscita", r["giorno_uscita"])):
        testo = []
        for v in (coppia[:3], coppia[3:]):
            if v == "USD":
                continue
            x = cot[(cot["valuta"] == v) & (cot["data"] + pd.Timedelta(days=6) <= quando)].sort_values("data").tail(156)
            n = (x["noncomm_positions_long_all"] - x["noncomm_positions_short_all"]) / x["open_interest_all"]
            testo.append(f"{v} indice {100 * (n.iloc[-1] - n.min()) / (n.max() - n.min()):.1f} (rapporto del {x['data'].iloc[-1].date()})")
        print("  posizioni all'" + nome, "; ".join(testo))
    print("  protezione", round(livello, 5), "programma", round(r["livello"], 5), "distanza %", round(abs(entrata - livello) / entrata * 100, 3), "differenza %", round(d_e * 100, 4))
    t_x = r["t_uscita"].tz_localize("UTC").tz_convert(NY)
    for t, x in m[m.index >= e.name].iterrows():
        ask = lambda p: p * (1 + float(spese.differenza(coppia, [t.tz_convert("UTC").tz_localize(None)])[0]))
        if (lato == 1 and x["l"] <= livello) or (lato == -1 and x["h"] * 1.0006 >= livello and ask(x["h"]) >= livello):
            print("  primo tocco", t.strftime("%Y-%m-%d %H:%M"), "apertura", round(x["o"], 5), "minimo", round(x["l"], 5), "massimo", round(x["h"], 5))
            break
        if t >= t_x:
            break
    print("  uscita del programma", t_x.strftime("%Y-%m-%d %H:%M"), round(r["uscita"], 5), "netto %", round(r["netto_prezzi"] * 100, 4))
    uscita_g = r["giorno_uscita"]
    notti = [k for k in dati.calendario() if g <= k < uscita_g]
    tassi = spese.tassi()
    a, b = coppia[:3], coppia[3:]
    margine = 0.02 if "MXN" in coppia else 0.0075
    mio = 0.0
    for k in notti:
        t = tassi.reindex([k], method="ffill").iloc[0]
        volte = 3 if k.dayofweek == (3 if coppia == "USDCAD" else 2) else 1
        mio += (lato * (t[a] - t[b]) - margine) / 360 * volte
    prog = float(spese.notte(coppia, notti, lato).sum()) if notti else 0.0
    t = tassi.reindex([g], method="ffill").iloc[0]
    print(f"  notti {len(notti)} (da {g.date()} a prima di {uscita_g.date()}), tassi {a} {t[a] * 100:.3f}% {b} {t[b] * 100:.3f}%, interessi % a mano {mio * 100:.4f}, spese.notte {prog * 100:.4f}")


def main():
    c = pd.read_parquet(DATI / f"candidati{sys.argv[1] if len(sys.argv) > 1 else ''}.parquet")
    for r in scegli(c):
        controlla(r)


if __name__ == "__main__":
    main()
