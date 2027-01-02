"""Prova 69, controllo 3: tre operazioni e una composizione rifatte a mano (minuti letti di nuovo, conto scritto per esteso) e confrontate col programma.
Il dettaglio con i prezzi resta in forex/ricerca/dati/p069/a_mano.txt; a schermo e nel file senza prezzi solo ore, spese e guadagni in frazione."""
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_069 import comune

SEME = 69
rng = np.random.default_rng(SEME)
NY = "America/New_York"
g = pd.bdate_range("2016-01-01", "2024-12-31")
pesi = comune.pesi("A", g)
grezzi = pd.read_csv(comune.QUI.parent / "tassi.csv", index_col=0, parse_dates=True).sort_index()
noti = lambda giorno: grezzi[grezzi.index <= giorno - pd.Timedelta(days=1)].ffill().iloc[-1] / 100
dettaglio, pubblico = [], []


def scelta(coppia, giorno, lato):
    d = dati.minuti(coppia, [giorno.year] if giorno.month > 1 or giorno.day > 7 else [giorno.year - 1, giorno.year])
    loc = d.index.tz_localize("UTC").tz_convert(NY).tz_localize(None)
    e = d[(loc >= giorno + pd.Timedelta(hours=8)) & (loc <= giorno + pd.Timedelta(hours=8, minutes=5))].iloc[:1]
    x = d[loc >= giorno + pd.Timedelta(hours=15, minutes=55)].iloc[:1]
    if not len(e) or not len(x):
        return
    te, tx = e.index[0], x.index[0]; pe, px = e["o"].iloc[0], x["o"].iloc[0]
    ca = te if lato > 0 else tx
    forte_e, forte_x = bool(comune.forti([te])[0]), bool(comune.forti([tx])[0])
    diff = float(spese.differenza(coppia, [ca], [forte_e if lato > 0 else forte_x])[0])
    s = spese.scarto(coppia); se, sx = s * (3 if forte_e else 1), s * (3 if forte_x else 1)
    if lato > 0:
        entrata, uscita = pe * (1 + diff + se), px * (1 - sx)
    else:
        entrata, uscita = pe * (1 - se), px * (1 + diff + sx)
    netto = lato * (uscita / entrata - 1)
    lordo = lato * (px / pe - 1)
    if coppia[3:] != "USD":                                   # coppia col dollaro davanti: il guadagno nella seconda valuta torna in dollari
        netto *= pe / px; lordo *= pe / px
    notti = 0.0
    fine = comune.istante17([giorno])[0]
    if tx > fine:
        n = grezzo = noti(giorno)
        margine = 0.0075
        volte = (3 if giorno.dayofweek == (3 if coppia == "USDCAD" else 2) else 1)
        notti = (lato * (n[coppia[:3]] - n[coppia[3:]]) - margine) / 360 * volte
    lato_s = lambda c: pd.Series(0, index=g).where(g != giorno, lato)
    r, _ = comune.operazioni(coppia, lato_s(coppia))
    prog = float(r.loc[giorno, "netto"])
    loc_e = te.tz_localize("UTC").tz_convert(NY); loc_x = tx.tz_localize("UTC").tz_convert(NY)
    testo = (f"{coppia} {'comprata' if lato > 0 else 'venduta'}; entrata {loc_e:%Y-%m-%d %H:%M} New York, uscita {loc_x:%Y-%m-%d %H:%M}; "
             f"ora forte entrata {'si' if forte_e else 'no'}, uscita {'si' if forte_x else 'no'}; differenza {diff*1e4:.3f} punti base, scarti {se*1e4:.2f} e {sx*1e4:.2f}; "
             f"prima delle spese {lordo*1e4:+.2f}, notte {notti*1e4:+.3f}, netto a mano {(netto+notti)*1e4:+.3f}, netto del programma {prog*1e4:+.3f} punti base")
    assert abs(netto + notti - prog) < 1e-9, testo
    pubblico.append(testo)
    dettaglio.append(testo + f" | prezzi entrata {pe} uscita {px}, eseguiti {entrata} {uscita}")


def a_caso(valuta):
    giorni = g[pesi[valuta] != 0]
    return giorni[rng.integers(len(giorni))]


gio = a_caso("AUD"); scelta("AUDUSD", gio, int(pesi.loc[gio, "AUD"] > 0))          # acquisto diretto
gio = a_caso("CAD"); scelta("USDCAD", gio, -1)                                      # comprare il dollaro canadese = vendere USDCAD
slittate = []
for v in comune.NOVE:
    r = pd.read_parquet(comune.OUT / f"{comune.coppia_di(v)}.parquet").set_index("giorno")
    s = (pesi[v] != 0) & r["pe"].notna() & (r["tx"] >= pd.Series(comune.istante17(g), index=g))
    slittate += [(v, d) for d in g[s]]
v, gio = slittate[rng.integers(len(slittate))]                                       # un'uscita che passa la notte
c = comune.coppia_di(v)
scelta(c, gio, 1 if v in comune.DIRETTE else -1)
gio = g[rng.integers(len(g))]
n = noti(gio)[comune.NOVE]
attese = sorted(comune.NOVE, key=lambda k: (-n[k], k))[:3]
prog = [k for k in comune.NOVE if pesi.loc[gio, k] > 0]
assert sorted(attese) == sorted(prog)
pubblico.append(f"composizione A del {gio:%Y-%m-%d} da tassi.csv (valori del giorno prima): " + ", ".join(f"{k} {n[k]*100:.2f}%" for k in sorted(comune.NOVE, key=lambda k: (-n[k], k)))
                + f"; le tre comprate {', '.join(attese)}; il programma dice {', '.join(prog)}; dollaro americano {noti(gio)['USD']*100:.3f}%")
(comune.OUT / "a_mano.txt").write_text("\n".join(dettaglio + pubblico) + "\n")
(comune.QUI / "a_mano.txt").write_text("\n".join(pubblico) + "\n")
print("\n".join(pubblico))
print("uscite oltre le 17:00 nel gruppo A:", len(slittate))
