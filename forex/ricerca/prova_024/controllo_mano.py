"""Controllo a mano: rifà alcune operazioni passo per passo, senza usare il motore, e le confronta. Stampa solo a schermo."""
from zoneinfo import ZoneInfo
from datetime import datetime, timedelta
from forex.ricerca import dati, spese
from forex.ricerca.prova_024 import motore as m

CASI = [("USDCHF", "europeo", "2018-06-12", "Europe/London", (7, 10), (11, 50), 1),
        ("GBPJPY", "europeo", "2017-11-15", "Europe/London", (7, 10), (11, 50), -1),
        ("EURCAD", "altro", "2021-03-16", "America/New_York", (11, 10), (16, 40), 1),
        ("NZDCHF", "altro", "2022-07-12", "Asia/Tokyo", (9, 10), (15, 0), -1)]
for c, t, g, zona, a, b, verso in CASI:
    d = dati.minuti(c, [int(g[:4])])
    ora = lambda hm: datetime.fromisoformat(g).replace(hour=hm[0], minute=hm[1], tzinfo=ZoneInfo(zona)).astimezone(ZoneInfo("UTC")).replace(tzinfo=None)
    e, u = d[d.index >= ora(a)].iloc[0], d[d.index >= ora(b)].iloc[0]
    te, tu = e.name, u.name
    compra = te if verso == 1 else tu
    lon = compra.tz_localize("UTC").tz_convert("Europe/London")
    tre = 3 if (lon.hour == 7 and lon.minute < 5 and lon.year >= 2020) else 1
    lou = tu.tz_localize("UTC").tz_convert("Europe/London")
    treu = 3 if (lou.hour == 7 and lou.minute < 5 and lou.year >= 2020) else 1
    diff = float(spese.differenza(c, [compra])[0]) * tre
    s = spese.scarto(c)
    if verso == 1:
        paga, riceve = e.o * (1 + diff) * (1 + s), u.o * (1 - s * treu)
        netto = riceve / paga - 1
    else:
        riceve, paga = e.o * (1 - s), u.o * (1 + diff) * (1 + s * treu)
        netto = -(paga / riceve - 1)
    op, _, _ = m.operazioni(c, t, d)
    r = op[op.giorno == g].iloc[0]
    ny = te.tz_localize("UTC").tz_convert("America/New_York").strftime("%H:%M")
    print(c, g, "compra" if verso == 1 else "vende", "| entrata UTC", te.strftime("%d %H:%M"), "NY", ny, "| uscita UTC", tu.strftime("%H:%M"),
          "Londra", lou.strftime("%H:%M"), f"| diff {diff*100:.4f}% x{tre} scarto {s*100:.3f}% x{treu} | coincide: {abs(netto-r.netto)<1e-12 and r.lato==verso and r.entrata==te and r.uscita==tu}")
print("interessi di una notte (segno): USDCHF comprata", float(spese.notte("USDCHF", ["2023-06-06"], 1)[0]) > 0, "| EURUSD comprata", float(spese.notte("EURUSD", ["2023-06-06"], 1)[0]) > 0)
