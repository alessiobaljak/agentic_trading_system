"""Prova 025: controllo a mano (posto, acquisto, vendita, settimana di interessi), senza usare il motore per rifare i conti;
controllo che il segnale non cambi togliendo i rapporti successivi; settimane di rapporti per valuta e anno."""
import json
import random
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.prova_025 import motore

QUI = Path(__file__).parent


def grezzi():
    d = json.loads((motore.DATI / "posizioni.json").read_text())
    out = {}
    for r in d:
        v, g = motore.CODICI[r["cftc_contract_market_code"]], r["report_date_as_yyyy_mm_dd"][:10]
        if v == "EUR" and g < "1999":
            continue
        out.setdefault(v, {})[g] = (float(r["noncomm_positions_long_all"]) - float(r["noncomm_positions_short_all"])) / float(r["open_interest_all"])
    usd = {}
    for g in sorted({g for x in out.values() for g in x}):
        x = [out[v][g] for v in motore.SETTE if g in out.get(v, {})]
        if len(x) >= 5:
            usd[g] = -sum(x) / len(x)
    out["USD"] = usd
    return out


def posto_a_mano(g, v, grez):
    date = sorted(grez[v])
    i = date.index(g)
    if i < 155:
        return None
    return sum(grez[v][x] < grez[v][g] for x in date[i - 155:i]) / 155


def main():
    righe = []
    n = motore.nette()
    p = motore.posti(n)
    m = motore.Mercato()
    sig = motore.segnali(n, p, m.mart)
    for fino in ("2003-06-30", "2008-09-30", "2012-12-31"):
        corto = motore.nette(pd.Timestamp(fino))
        mart = {g: d for g, d in m.mart.items() if g <= pd.Timestamp(fino)}
        s = motore.segnali(corto, motore.posti(corto), mart)
        righe.append(f"rapporti tolti dopo il {fino}: {len(s)} settimane confrontate, segnali diversi {int((s != sig.loc[s.index]).to_numpy().sum())}")
    quanti = n.groupby(n.index.year).count()
    quanti.to_csv(QUI / "settimane_rapporti.csv")
    primo = {v: str(p[v].first_valid_index().date()) for v in motore.VALUTE}
    righe.append(f"primo posto calcolabile per valuta: {primo}")
    minimo = min(int(n[v].loc[:p[v].first_valid_index()].notna().sum()) - 1 for v in motore.VALUTE)
    righe.append(f"rapporti precedenti al primo posto, minimo fra le valute: {minimo}")
    grez, r = grezzi(), random.Random(25)
    registro = []
    motore.conto(m, sig, registro=registro, tutto=False)
    k = m.k
    rate = lambda c, g: k.at[g, c[3:]] / k.at[g, c[:3]]
    mart_di = {d: g for g, d in m.mart.items()}
    tutti = [x for x in registro if x["giorno"] in mart_di and x["giorno"] in sig.index]
    # il posto di una valuta in una settimana
    v, g = r.choice([(v, g) for g in sig.index for v in motore.VALUTE if sig.at[g, v] != 0])
    rap = max(x for x in grez[v] if pd.Timestamp(x) <= mart_di[g] - pd.Timedelta(days=6))
    q = posto_a_mano(rap, v, grez)
    righe.append(f"posto: {v}, scambio {g.date()}, rapporto {rap}, a mano {q:.4f}, motore {p.at[pd.Timestamp(rap), v]:.4f}, segnale {sig.at[g, v]:+d}")
    # un acquisto che apre e una vendita che apre
    diff_mano = {}
    for nome, lato in (("acquisto", 1), ("vendita", -1)):
        aperture = []
        for x in tutti:
            c, gg = x["coppia"], x["giorno"]
            i = sig.index.get_loc(gg)
            prima = 0 if i == 0 else sig.iloc[i - 1][c[:3]] - sig.iloc[i - 1][c[3:]]
            if prima == 0 and np.sign(x["quantita"]) == lato:
                aperture.append(x)
        x = r.choice(aperture)
        c, gg = x["coppia"], x["giorno"]
        punti = {c2: sig.at[gg, c2[:3]] - sig.at[gg, c2[3:]] for c2 in motore.GRUPPO}
        peso = min(1.0, 3 * abs(punti[c]) / sum(abs(y) for y in punti.values()))
        ieri = k.index[k.index < gg][-1]
        fx = k.at[ieri, "USD"] / k.at[ieri, c[3:]]
        nominale = abs(x["quantita"]) * rate(c, gg) * fx
        ore = pd.bdate_range("2016-01-01", "2024-12-31") + pd.Timedelta(hours=8)
        d = float(np.mean(spese.differenza(c, ore.tz_localize("America/New_York"))))
        righe.append(f"{nome}: {c} {gg.date()} ({gg.day_name()}), peso a mano {peso:.4f}, prezzo uguale {bool(np.isclose(rate(c, gg), x['prezzo']))}, "
                     f"cambio del giorno prima uguale {bool(np.isclose(fx, x['cambio']))}, differenza per ordine {d:.6f} (motore {x['differenza'] / nominale:.6f}), "
                     f"scarto per ordine {2 * spese.scarto(c):.6f} (motore {x['scarto'] / nominale:.6f})")
        diff_mano[nome] = x
    # una settimana di interessi, sulla posizione aperta con l'acquisto
    res = motore.conto(m, sig)
    x = diff_mano["acquisto"]
    c, gg = x["coppia"], x["giorno"]
    giorni = m.giorni[(m.giorni >= gg)][:6]
    grez_t = pd.read_csv(motore.DATI / "tassi_grezzi.csv", index_col=0, parse_dates=True)
    dep = pd.read_csv(motore.DATI / "depositi.csv", index_col=0, parse_dates=True)["OBS_VALUE"]

    def tasso(v, g):
        if v == "JPY" and (pd.Timestamp("2001-03-19") <= g <= pd.Timestamp("2006-03-08") or g >= pd.Timestamp("2013-04-04")):
            return 0.0
        if v == "EUR" and g >= pd.Timestamp("2008-11-01"):
            return dep[:g].iloc[-1]
        return grez_t[v][:g].dropna().iloc[-1]

    mano = motore_tot = 0.0
    conto_prima = motore.CONTO * float((1 + res["netto"]).cumprod()[:gg - pd.Timedelta(days=1)].iloc[-1])
    unita = x["quantita"]
    E = conto_prima
    for a, b in zip(giorni[:-1], giorni[1:]):
        E = motore.CONTO * float((1 + res["netto"][:a]).prod())
        cambio_a = k.index[k.index < a][-1]
        fx = k.at[cambio_a, "USD"] / k.at[cambio_a, c[3:]]
        for notte in pd.date_range(a, b - pd.Timedelta(days=1)):
            ieri = notte - pd.Timedelta(days=1)
            mano += unita * rate(c, a) * fx * ((tasso(c[:3], ieri) - tasso(c[3:], ieri)) / 100 - 0.0075) / 360
        y = res["per_coppia"].loc[b, c]
        motore_tot += (y["interessi_pagati"] + y["interessi_incassati"]) * E
    righe.append(f"settimana di interessi: {c} dal {giorni[0].date()} al {giorni[-1].date()}, {(giorni[-1] - giorni[0]).days} notti, in dollari a mano {mano:.4f}, motore {motore_tot:.4f}, "
                 f"tassi al primo giorno {c[:3]} {tasso(c[:3], gg - pd.Timedelta(days=1)):.2f} {c[3:]} {tasso(c[3:], gg - pd.Timedelta(days=1)):.2f}")
    for c in ("USDCHF", "AUDUSD"):                      # dollaro davanti e dietro: interessi di ogni settimana in cui la coppia è tenuta, la prima
        y = res["per_coppia"][c]
        b = y.index[(y["interessi_pagati"] + y["interessi_incassati"]) != 0][0]
        a = m.giorni[m.giorni < b][-1]
        E = motore.CONTO * float((1 + res["netto"][:a]).prod())
        lato = 1 if next(z for z in registro if z["coppia"] == c)["quantita"] > 0 else -1
        u = next(z for z in registro if z["coppia"] == c)["quantita"]
        cambio_a = k.index[k.index < a][-1]
        fx = k.at[cambio_a, "USD"] / k.at[cambio_a, c[3:]]
        h = sum(u * rate(c, a) * fx * ((tasso(c[:3], t - pd.Timedelta(days=1)) - tasso(c[3:], t - pd.Timedelta(days=1))) / 100 - lato * 0.0075) / 360
                for t in pd.date_range(a, b - pd.Timedelta(days=1)))
        righe.append(f"interessi {c} lato {lato:+d}, primo giorno {b.date()}: a mano {h:.4f}, motore {(y.at[b, 'interessi_pagati'] + y.at[b, 'interessi_incassati']) * E:.4f}")
    (QUI / "controllo.txt").write_text("\n".join(righe) + "\n")
    print("\n".join(righe))
    print(quanti.T.to_string())


if __name__ == "__main__":
    main()
