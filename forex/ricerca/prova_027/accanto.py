"""Quello che si guarda accanto all'esame: controllo 2005-2015 con i cambi europei, perdita peggiore dentro il giorno, prova senza il futuro.
  python3 -m forex.ricerca.prova_027.accanto"""
import json
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame, spese
from forex.ricerca.prova_027 import motore, segnale as sg
from forex.ricerca.prova_027.esegui import VERSIONI, carica, conto, dettagli, pesi_versione, punteggi_mensili, registra, serie
from forex.ricerca.prova_027.prezzi import coppia_di, giorni_ordine


def secondo():
    """Versione A, 2005-2015, cambio europeo del giorno, spese doppie."""
    c, p, t = sg.cambi(), sg.prezzi(), sg.tassi()
    seg = sg.giorni_segnale(c, "2004-12-01", "2015-11-30")
    assert len(seg) == 132
    punt = [sg.punteggi(g, sg.G10, c, p, t) for g in seg]
    valute, coppie, wc, wv = pesi_versione(punt, sg.STILI)
    cal = pd.bdate_range("2005-01-01", "2015-12-31")
    cal = cal[~(((cal.month == 12) & (cal.day == 25)) | ((cal.month == 1) & (cal.day == 1)))]
    s = c.reindex(cal).ffill()
    ch = np.column_stack([s[v] if coppia_di(v)[1] > 0 else 1 / s[v] for v in valute])
    uq = np.column_stack([np.ones(len(cal)) if coppia_di(v)[1] > 0 else s[v] for v in valute])
    ordine = giorni_ordine(cal[cal.isin(c.index)])
    londra = pd.DatetimeIndex([g + pd.Timedelta(hours=10) for g in giorni_ordine(dati.calendario())]).tz_localize("Europe/London")
    dif = {k: 2 * float(spese.differenza(k, londra).mean()) for k in coppie}
    ev = {}
    for j, k in enumerate(coppie):
        for m, g in enumerate(ordine + [cal[-1]]):
            d = cal.get_loc(g)
            ev[(d, j)] = (float(wc[m, j]) if m < len(ordine) else 0.0, float(ch[d, j]), dif[k], 2 * spese.scarto(k))
    dn, mn = motore.notti(coppie, cal, t, 2.0)
    r = motore.simula(coppie, cal, ch, uq, ev, dn, mn)
    x = serie(r, cal)
    conto_c = np.cumprod(1 + x)
    anni = dettagli(r, cal)
    comp = (1 + x).groupby(x.index.year).prod() - 1
    return dict(rendimento_annuo=float(conto_c.iloc[-1] ** (260 / len(x)) - 1), sharpe=esame.sharpe(x), discesa=float((conto_c / np.maximum(1, conto_c.cummax()) - 1).min()),
                mesi_in_guadagno=esame.mesi_in_guadagno(x), per_anno=comp.to_dict(), anni=anni.to_dict("index"), gennaio_2015=float(x.loc["2015-01-15"]),
                leva_massima=float(np.abs(r["esposizione"]).sum(axis=1).max()))


def dentro_il_giorno(e, cal, val, punt):
    """Perdita peggiore contro la chiusura prima, minuto per minuto, per ogni versione."""
    tutte = sorted({coppia_di(v)[0] for v in sg.SEDICI[1:]})
    m = {}
    for c in tutte:
        s = dati.minuti(c)["c"].astype("float64")
        g = (s.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
        pos = cal.searchsorted(g)                                   # i giorni fuori calendario vanno nel giorno dopo
        m[c] = (s, pos)
    out = {}
    for nome, (valute, stili) in VERSIONI.items():
        vv, coppie, wc, _ = pesi_versione(punt["G10" if len(valute) == 10 else "16"], stili)
        r, ev = conto(coppie, wc, e, cal, val)
        ch = np.column_stack([e[c]["chiusure"]["c"].to_numpy() for c in coppie])
        uq = np.column_stack([val[c[3:]].to_numpy() for c in coppie])
        istanti = {}
        for j, c in enumerate(coppie):
            for o in e[c]["ordini"].itertuples():
                istanti[(cal.get_loc(o.quando), j)] = o.istante
        t = pd.concat({c: m[c][0] for c in coppie}, axis=1).sort_index().ffill()
        g = (t.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
        pos = cal.searchsorted(g)
        a = t.to_numpy()
        inizi = np.searchsorted(pos, np.arange(len(cal) + 1))
        peggio, quando = 0.0, None
        for d in range(1, len(cal)):
            p = a[inizi[d]:inizi[d + 1]]
            if not len(p):
                continue
            pp, up = ch[d - 1], np.nan_to_num(uq[d - 1])
            qa, qb = r["qprima"][d], r["qdopo"][d]
            g_min = np.nan_to_num(qa * (p - np.nan_to_num(pp)) * up)
            g_min[:, qa == 0] = 0.0
            for j in range(len(coppie)):
                if (d, j) in ev:
                    dopo = t.index[inizi[d]:inizi[d + 1]] >= istanti[(d, j)]
                    prima = qa[j] * (ev[(d, j)][1] - np.nan_to_num(pp[j])) * up[j] if qa[j] else 0.0
                    g_min[dopo, j] = prima + qb[j] * (p[dopo, j] - ev[(d, j)][1]) * up[j] - r["costo"][d, j]
            v = g_min.sum(axis=1).min() / r["conto"][d]
            if v < peggio:
                peggio, quando = float(v), str(cal[d].date())
        out[nome] = (peggio, quando)
    return out


def senza_futuro(e, cal, val, dat):
    """Toglie dati e giorni dopo una data: la serie fino a lì deve restare uguale."""
    taglio = pd.Timestamp("2020-06-30")
    c, p, t = dat
    segn = [g for g in sg.giorni_segnale(c, "2015-12-01", "2024-11-30") if g < taglio]
    punt = [sg.punteggi(g, sg.G10, c.loc[:taglio], p.loc[:taglio.to_period("M") - 4], t.loc[:taglio]) for g in segn]
    valute, coppie, wc, _ = pesi_versione(punt, sg.STILI)
    corto = cal[cal <= taglio]
    ch = np.column_stack([e[k]["chiusure"]["c"].loc[:taglio].to_numpy() for k in coppie])
    uq = np.column_stack([val[k[3:]].loc[:taglio].to_numpy() for k in coppie])
    ev = {}
    for j, k in enumerate(coppie):
        for m, o in enumerate(e[k]["ordini"].iloc[:len(segn)].itertuples()):
            ev[(cal.get_loc(o.quando), j)] = (float(wc[m, j]), o.prezzo, o.diff, o.scarto)
    dn, mn = motore.notti(coppie, corto, None)
    r = motore.simula(coppie, corto, ch, uq, ev, dn, mn)
    tutta = pd.read_csv(sg.DATI.parents[1] / "prova_027" / "serie_A.csv", index_col=0, parse_dates=True)["netto"].loc[:taglio]
    return float(np.abs(serie(r, corto) - tutta).max()), len(tutta)


def main():
    e, cal, val, dat = carica()
    punt = {"G10": punteggi_mensili(sg.G10, dat, cal), "16": punteggi_mensili(sg.SEDICI, dat, cal)}
    s = secondo()
    registra(dict(versione="A 2005-2015 (secondo controllo)", tipo="informativo", stato="ok", rendimento_annuo=s["rendimento_annuo"], sharpe=s["sharpe"],
                  discesa=s["discesa"], anni_in_perdita=" ".join(str(a) for a, v in s["per_anno"].items() if v <= 0), nota="informa, non decide"))
    d = dentro_il_giorno(e, cal, val, punt)
    f = senza_futuro(e, cal, val, dat)
    (sg.DATI / "accanto.json").write_text(json.dumps(dict(secondo=s, dentro=d, senza_futuro=f), indent=1, default=float))
    print("dentro il giorno", d)
    print("senza futuro: differenza massima", f[0], "su giorni", f[1])


if __name__ == "__main__":
    main()
