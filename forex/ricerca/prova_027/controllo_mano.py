"""Rifà a parte, dai file grezzi, i tre punteggi di una valuta in un mese, un acquisto, una vendita e una notte, e li confronta con il programma.
Il dettaglio con i prezzi va in dati/p027/tmp (mai nel repository).
  python3 -m forex.ricerca.prova_027.controllo_mano"""
import math
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_027 import motore, segnale as sg
from forex.ricerca.prova_027.esegui import carica, eventi_di, pesi_versione, punteggi_mensili

SEME = 27


def punteggi_a_mano(val, g, scrivi):
    e = pd.read_csv(sg.DATI / "bce.csv", index_col=0, parse_dates=True).sort_index()
    usd = (e["USD"] / (e[val] if val != "EUR" else 1.0))
    fine = {str(k): (v.index[-1], v.iloc[-1]) for k, v in usd[:g].groupby(usd[:g].index.to_period("M"))}
    t = sg.tassi()
    m = g.to_period("M")
    cum = 1.0
    for n in range(11, 0, -1):
        k = m - n
        d0, p0 = fine[str(k - 1)]
        d1, p1 = fine[str(k)]
        cum *= 1 + (p1 / p0 - 1) + (t.at[d0, val] - t.at[d0, "USD"]) / 12
        scrivi(f"forza {k}: da {d0.date()} {p0:.6f} a {d1.date()} {p1:.6f}")
    a, b = g - pd.DateOffset(months=66), g - pd.DateOffset(months=54)
    fin = [x for d, x in usd.items() if a < d <= b]
    media = sum(fin) / len(fin)
    c = pd.read_csv(sg.DATI / "bis_prezzi.csv.gz")
    c = c[c.UNIT_MEASURE.str.startswith("628") & c.FREQ.str.startswith("M")]
    def cpi(area, p):
        return float(c[(c.REF_AREA.str[:2] == area) & (c.TIME_PERIOD == str(p))].OBS_VALUE.iloc[0])
    area = {v: k for k, v in sg.PAESI.items()}[val]
    p = m - 4
    if val in sg.TRIMESTRALI:
        while p.month % 3:
            p -= 1
    infl = math.log(cpi(area, p) / cpi(area, p - 60))
    infl_usa = math.log(cpi("US", m - 4) / cpi("US", m - 64))
    valore = math.log(media / usd[:g].iloc[-1]) - (infl - infl_usa)
    oggi = spese.tassi()
    interessi = oggi.at[g, val] - oggi.at[g, "USD"]
    scrivi(f"valore: media di {len(fin)} giorni {a.date()}..{b.date()} = {media:.6f}; cambio del giorno {usd[:g].iloc[-1]:.6f}; prezzi fino a {p} ({area}) e {m - 4} (US)")
    return cum - 1, valore, interessi


def main():
    rng = np.random.default_rng(SEME)
    righe = []
    scrivi = righe.append
    e, cal, val, dat = carica()
    punt = punteggi_mensili(sg.G10, dat, cal)
    seg = sg.giorni_segnale(dat[0], "2015-12-01", "2024-11-30")
    m = int(rng.integers(1, 107))
    v = sg.G10[int(rng.integers(1, 10))]
    mio = punteggi_a_mano(v, seg[m], scrivi)
    suo = punt[m].loc[v]
    scarto_p = max(abs(a - b) for a, b in zip(mio, suo))
    scrivi(f"segnale del {seg[m].date()} {v}: a mano {mio}; programma {tuple(suo)}; differenza massima {scarto_p:.2e}")
    print("punteggi a mano: valuta", v, "segnale del", seg[m].date(), "differenza massima", f"{scarto_p:.1e}")

    vv, coppie, wc, wv = pesi_versione(punt, sg.STILI)
    ev = eventi_di(coppie, wc, e, cal)
    fino = cal.get_loc(e[coppie[0]]["ordini"].quando.iloc[m + 1])
    giorni = cal[:fino]
    ch = np.column_stack([e[c]["chiusure"]["c"].to_numpy() for c in coppie])[:fino]
    uq = np.column_stack([val[c[3:]].to_numpy() for c in coppie])[:fino]
    dn, mn = motore.notti(coppie, giorni, None)
    r = motore.simula(coppie, giorni, ch, uq, {k: x for k, x in ev.items() if k[0] < fino}, dn, mn)
    d = cal.get_loc(e[coppie[0]]["ordini"].quando.iloc[m])
    dq = r["qdopo"][d] - r["qprima"][d]
    compra, vende = int(np.argmax(dq)), int(np.argmin(dq))
    for nome, j in (("acquisto", compra), ("vendita", vende)):
        c = coppie[j]
        grezzi = pd.concat([pd.read_parquet(f) for f in sorted((dati.DATI / "minuti").glob(f"{c}_{cal[d].year}*.parquet"))]).sort_index()
        voluto = pd.Timestamp(f"{cal[d].date()} 10:00", tz="Europe/London").tz_convert("UTC").tz_localize(None)
        dopo = grezzi[grezzi.index >= voluto]
        istante, prezzo = dopo.index[0], float(dopo["o"].iloc[0])
        dif, sca = float(spese.differenza(c, [istante])[0]), spese.scarto(c)
        E0 = r["conto"][d]
        Et = E0 + sum(r["qprima"][d, k] * (ev[(d, k)][1] - ch[d - 1, k]) * uq[d - 1, k] for k in range(len(coppie)))
        peso = wc[m, j]
        if c.startswith("USD"):
            q1, nozionale = peso * Et, abs(peso * Et - r["qprima"][d, j])
        else:
            q1 = peso * Et / prezzo
            nozionale = abs(q1 - r["qprima"][d, j]) * prezzo
        dq_ = q1 - r["qprima"][d, j]
        costo = nozionale * sca + (nozionale * dif if dq_ > 0 else 0.0)
        pz = (r["qprima"][d, j] * (prezzo - ch[d - 1, j]) + q1 * (ch[d, j] - prezzo)) * uq[d - 1, j]
        a = (abs(q1 / r["qdopo"][d, j] - 1), abs(costo - r["costo"][d, j]), abs(pz - r["prezzo"][d, j] * E0))
        scrivi(f"{nome} {c} {istante} ora di Greenwich (Londra {istante.tz_localize('UTC').tz_convert('Europe/London').time()}) prezzo {prezzo} peso {peso:.6f} "
               f"quantita {q1:.2f} prima {r['qprima'][d, j]:.2f} conto {Et:.2f} differenza {dif:.6f} scarto {sca} costo {costo:.4f} (programma {r['costo'][d, j]:.4f}) guadagno del giorno {pz:.4f} (programma {r['prezzo'][d, j]*E0:.4f})")
        print(nome, c, "il", cal[d].date(), "ora di Londra", str(istante.tz_localize("UTC").tz_convert("Europe/London").time()),
              "lato", "compra" if dq_ > 0 else "vende", "spesa pagata", "differenza+scarto" if dq_ > 0 else "solo scarto", "scarti a mano-programma", [f"{x:.1e}" for x in a])
    # notte: un mercoledì del mese, coppia col peso più grande
    t = pd.read_csv(sg.DATI.parents[1] / "tassi.csv", index_col=0, parse_dates=True)
    mer = next(k for k in range(d, fino) if cal[k].dayofweek == 2 and cal[k].day > 2)
    mercoledi = mer
    ordine = np.argsort(-np.abs(wc[m]))
    for j in (next(int(k) for k in ordine if coppie[k].startswith("USD")), next(int(k) for k in ordine if not coppie[k].startswith("USD"))):
        c = coppie[j]
        mer = mercoledi + (1 if c == "USDCAD" else 0)
        x = t[:cal[mer] - pd.Timedelta(days=1)].iloc[-1] / 100
        q = r["qdopo"][mer, j]
        valore = abs(q) * (1.0 if c.startswith("USD") else ch[mer, j])
        n = (np.sign(q) * (x[c[:3]] - x[c[3:]]) - 0.0075) / 360 * 3 * valore
        prog = (r["tassi"][mer, j] - r["margine"][mer, j]) * r["conto"][mer]
        scrivi(f"notte tripla {cal[mer].date()} {c} lato {np.sign(q)} tassi {x[c[:3]]} {x[c[3:]]} valore {valore:.2f}: a mano {n:.6f}, programma {prog:.6f}")
        print("notte tripla", cal[mer].date(), c, "comprata" if q > 0 else "venduta", "a mano-programma", f"{abs(n - prog):.1e}", "segno", "incassa" if n > 0 else "paga")
    f = sg.DATI / "tmp"
    f.mkdir(exist_ok=True)
    (f / "controllo_mano.txt").write_text("\n".join(righe))


if __name__ == "__main__":
    main()
