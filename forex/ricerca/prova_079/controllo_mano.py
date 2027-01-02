"""Prova 079: tre operazioni rifatte a mano (dai file grezzi, senza il simulatore) e confrontate con quelle del simulatore. Stampa solo a schermo;
non salva niente e non fa totali."""
from __future__ import annotations
import json, math
from zoneinfo import ZoneInfo
import datetime as dt
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_079 import dati_merci as dm, prova

SEME = 79


def a_mano_segnale(paese: str, m: pd.Timestamp) -> float:
    """z del paese per il mese m, con cicli semplici dai file scaricati."""
    q = json.loads((dm.D / f"quote_{paese}.json").read_text()); v = {r["cmd"]: r["valore"] for r in q}
    val = {n: sum(v.get(c, 0) for c in cod) for n, (cod, _) in dm.MERCI.items()}; tot = sum(val.values())
    mensile = {}
    for n in val:
        s = dm.serie_di(paese, n)
        if s == "XAUUSD":
            o = pd.concat([pd.read_csv(dm.D / f"oro_{a}.csv") for a in range(2010, 2025)]); o["m"] = o["giorno"].str[:7]
            mensile[n] = o.groupby("m")["c"].mean().to_dict()
        else:
            o = pd.read_csv(dm.D / f"{s}.csv"); mensile[n] = {str(a)[:7]: float(b) for a, b in zip(o.iloc[:, 0], o.iloc[:, 1])}
    var = []
    for k in range(59, -1, -1):
        a = (m - pd.DateOffset(months=k)).strftime("%Y-%m"); b = (m - pd.DateOffset(months=k + 1)).strftime("%Y-%m")
        var.append(sum(val[n] / tot * math.log(mensile[n][a] / mensile[n][b]) for n in val if val[n] > 0))
    media = sum(var) / 60
    return var[-1] / math.sqrt(sum((x - media) ** 2 for x in var) / 59)


def alle_11(g: dt.date) -> pd.Timestamp:
    return pd.Timestamp(dt.datetime(g.year, g.month, g.day, 11, tzinfo=ZoneInfo("America/New_York")).astimezone(dt.timezone.utc).replace(tzinfo=None))


def quinto_a_mano(m: pd.Timestamp) -> dt.date:
    g, n = m.date(), 0
    while True:
        if g.weekday() < 5:
            n += 1
            if n == 5: return g
        g += dt.timedelta(days=1)


def main() -> None:
    z, _, _ = dm.segnali(); voluti = prova.obiettivi("A", list(prova.GRUPPO), z, dm.paura())
    mercato = prova.Mercato(list(prova.GRUPPO)); ops = prova.simula(mercato, voluti, 1 / 3)["ops"]
    ops = sorted(ops, key=lambda q: (q["te"], q["c"])); rng = np.random.default_rng(SEME)
    lunghe = [q for q in ops if (q["tu"] - q["te"]).days > 50]
    scelte = [rng.choice([q for q in ops if q["lato"] > 0]), rng.choice([q for q in ops if q["lato"] < 0]), rng.choice(lunghe)]
    davanti = [q for q in ops if not q["c"].endswith("USD")]             # il dollaro davanti: verso girato e cambio da riportare in dollari
    scelte += [rng.choice([q for q in davanti if q["lato"] > 0 and q["c"] == "USDCAD"]), rng.choice([q for q in davanti if q["lato"] < 0 and q["c"] == "USDZAR"])]
    tassi = pd.read_csv(prova.QUI.parent / "tassi.csv", index_col=0, parse_dates=True)
    for q in scelte:
        c, L, paese = q["c"], q["lato"], prova.GRUPPO[q["c"]]
        mese = prova.MESI[q["mese"]]; za = a_mano_segnale(paese, mese - pd.DateOffset(months=1))
        lato_mano = int(np.sign(za)) * (1 if c.endswith("USD") else -1)
        d = dati.minuti(c)
        te = alle_11(quinto_a_mano(mese)); e = d[d.index >= te].iloc[0]; te2, pe = e.name, float(e["o"])
        k = q["mese"] + 1
        while k < len(prova.MESI) and voluti[c].iloc[k] == L: k += 1
        tu = alle_11(quinto_a_mano(prova.MESI[k]) if k < len(prova.MESI) else dt.date(2024, 12, 31))
        u = d[d.index >= tu].iloc[0]; tu2, pu = u.name, float(u["o"])
        diff = float(spese.differenza(c, [te2 if L > 0 else tu2])[0]); sc = 0.00002 if c in ("AUDUSD", "NZDUSD", "USDCAD", "USDNOK") else 0.0001
        entra = pe * (1 + diff) * (1 + sc) if L > 0 else pe * (1 - sc)
        esce = pu * (1 - sc) if L > 0 else pu * (1 + diff) * (1 + sc)
        netto_prezzo = L * (esce / entra - 1) * ((1.0, 1.0)[0] if c.endswith("USD") else entra / entra)
        if not c.endswith("USD"): netto_prezzo = L * (esce / entra - 1) * (pe / pu)          # dollari per unità della seconda valuta = 1/prezzo
        mg = 0.02 if c[3:] in ("ZAR", "MXN") else 0.0075
        g, interessi, notti, triple = te2.date(), 0.0, 0, 0
        while g < tu2.date():
            if g.weekday() < 5 and (g.month, g.day) not in ((12, 25), (1, 1)):
                ieri = tassi[tassi.index <= pd.Timestamp(g) - pd.Timedelta(days=1)]
                base = float(ieri[c[:3]].dropna().iloc[-1]) / 100; quot = float(ieri[c[3:]].dropna().iloc[-1]) / 100
                n = (4 if False else 3) if g.weekday() == (3 if c == "USDCAD" else 2) else 1
                sera = prova.utc(g, "17:00", "America/New_York"); p_sera = float(d[d.index < sera]["c"].iloc[-1])
                valore = p_sera / pe if c.endswith("USD") else 1.0
                interessi += (L * (base - quot) - mg) / 360 * n * valore; notti += n; triple += n == 3
            g += dt.timedelta(days=1)
        mio = netto_prezzo + interessi; suo = q["tot"]
        print(f"{c} lato {L:+d} (a mano {lato_mano:+d}, z {za:+.3f} / {z.loc[mese - pd.DateOffset(months=1), paese]:+.3f}) mese {mese:%Y-%m}")
        print(f"  apre {te2:%Y-%m-%d %H:%M} UTC (simulatore {q['te']:%H:%M}) prezzo {pe:.5f}/{q['pe']:.5f}; chiude {tu2:%Y-%m-%d %H:%M} (sim. {q['tu']:%Y-%m-%d %H:%M}) {pu:.5f}/{q['pu']:.5f}")
        print(f"  differenza {diff * 1e4:.3f} punti base, scarto {sc * 1e4:.1f}; notti {notti} (triple {triple}); forte {q['forte_e']} {q['forte_u']}")
        print(f"  prezzo netto a mano {netto_prezzo:+.6f} / {q['lordo'] + q['spesa_diff'] + q['spesa_scarto']:+.6f}; interessi {interessi:+.6f} / {q['incassati'] + q['pagati'] + q['margine']:+.6f}; totale {mio:+.6f} / {suo:+.6f}; scarto {abs(mio - suo):.2e}")


if __name__ == "__main__":
    main()
