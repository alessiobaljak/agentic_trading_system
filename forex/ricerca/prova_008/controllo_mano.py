"""Tre operazioni a caso (seme 8) rifatte a mano dai file grezzi e confrontate col conto. Prezzi solo in dati/p008/."""
import numpy as np
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.prova_008 import calcola as m

rib = m.giorni_di_ribilanciamento(); rng = np.random.default_rng(m.SEME); w = m.pesi("A")
tassi = pd.read_csv(m.QUI.parent / "tassi.csv", index_col=0, parse_dates=True)
righe = []
while len(righe) < 3:
    i, v = int(rng.integers(0, len(rib) - 1)), m.VALUTE[int(rng.integers(0, 9))]
    g0, g1 = rib[i], rib[i + 1]; c = m.COPPIA[v]
    grezzo = pd.concat([pd.read_parquet(m.QUI.parent / "dati" / "minuti" / f) for f in sorted(p.name for p in (m.QUI.parent / "dati" / "minuti").glob(f"{c}_{g0.year}*.parquet"))
                        + sorted(p.name for p in (m.QUI.parent / "dati" / "minuti").glob(f"{c}_{g1.year}*.parquet")) if True])
    grezzo = grezzo[~grezzo.index.duplicated()].sort_index()
    t0, t1 = m.alle_10([g0, g1])
    a, b = grezzo.loc[t0:t0 + pd.Timedelta("14min59s")], grezzo.loc[t1:t1 + pd.Timedelta("14min59s")]
    if not len(a) or not len(b): continue
    P0, P1 = float(a["o"].iloc[0]), float(b["o"].iloc[0]); lato_v = np.sign(w.loc[g0.to_period("M"), v]); lato = lato_v * m.VERSO[v]
    valore = abs(w.loc[g0.to_period("M"), v]) * m.CONTO
    unita = valore / (P0 ** m.VERSO[v]); cambio = lato_v * unita * (P1 ** m.VERSO[v] - P0 ** m.VERSO[v])
    d0 = float(spese.differenza(c, [a.index[0]])[0]); sc = spese.scarto(c); costo = valore * (d0 / 2 + sc) * m.FORTE
    ny = grezzo.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    interessi = 0.0; notti = 0
    for g in pd.bdate_range(g0, g1 - pd.Timedelta(days=1)):
        ch = grezzo[(ny > g - pd.Timedelta(hours=7)) & (ny < g + pd.Timedelta(hours=17))]
        S = float(ch["c"].iloc[-1]) ** m.VERSO[v]
        tb = tassi[tassi.index < g].ffill().iloc[-1]                     # il tasso noto il giorno prima
        n = 3 if g.dayofweek == (3 if c == "USDCAD" else 2) else 1
        interessi += (lato * (tb[c[:3]] - tb[c[3:]]) / 100 - 0.0075) / 360 * n * unita * S; notti += n
    # lo stesso periodo nel conto, partendo da 10.000 $ senza posizioni
    r = m.simula(w, inizio=g0, fine=g1); o = r["operazioni"]; o = o[(o["coppia"] == c) & (o["apertura_utc"] == t0)].iloc[0]
    eff = {"cambio": o["cambio"] * m.CONTO, "interessi": (o["incassati"] + o["pagati"]) * m.CONTO}
    righe.append({"coppia": c, "entrata_utc": str(a.index[0]), "uscita_utc": str(b.index[0]), "lato": "comprata" if lato > 0 else "venduta",
                  "peso": round(valore / m.CONTO, 4), "prezzo_entrata": P0, "prezzo_uscita": P1, "variazione_coppia": round(P1 / P0 - 1, 6),
                  "differenza_intera": round(d0, 6), "scarto": sc, "costo_entrata_dollari_x3": round(costo, 3), "notti": notti,
                  "cambio_mano": round(cambio, 3), "costo_entrata_conto": round(-(o["differenza"] + o["scarto"]) * m.CONTO, 3),
                  "cambio_conto": round(eff["cambio"], 3), "interessi_mano": round(interessi, 3), "interessi_conto": round(eff["interessi"], 3)})
pd.DataFrame(righe).to_csv(m.D / "controllo_mano.csv", index=False)
print(pd.DataFrame(righe).T.to_string())

# il segnale di un mese rifatto senza le tabelle del programma: 2017-07, inflazione e disoccupazione del Giappone e degli Stati Uniti
cpi = pd.read_csv(m.D / "cpi.csv"); cpi = cpi[cpi["FREQ"] == "M"].set_index("REF_AREA")
u = pd.read_csv(m.D / "une.csv"); u = u[(u["ADJUSTMENT"] == "Y") & (u["FREQ"] == "M")].set_index(["REF_AREA", "TIME_PERIOD"])["OBS_VALUE"]
t = m.tabelle()
for paese, area, ocse, v in (("JPY", "JP", "JPN", "JPY"), ("USD", "US", "USA", "USD")):
    mese = pd.Period("2017-07", "M") - 3
    infl = cpi.at[area, str(mese)] / cpi.at[area, str(mese - 12)] - 1
    print(paese, "dato del", mese, "inflazione", round(float(infl), 6), round(float(t["inflazione"].at[pd.Period("2017-07", "M"), v]), 6),
          "disoccupazione", u[ocse, str(mese)], round(float(-100 * t["disoccupazione"].at[pd.Period("2017-07", "M"), v]), 3))
