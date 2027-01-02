"""Prova 69: segnale, ore delle notizie forti e calcolo delle operazioni di una coppia."""
from functools import lru_cache
import numpy as np
import pandas as pd
from pathlib import Path
from forex.ricerca import dati, spese

QUI = Path(__file__).parent
OUT = QUI.parent / "dati" / "p069"
NY = "America/New_York"
NOVE = ["AUD", "CAD", "CHF", "EUR", "GBP", "JPY", "NOK", "NZD", "SEK"]
DIRETTE = {"AUD", "NZD", "EUR", "GBP"}
BANCHE = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "FED": "America/New_York", "BOJ": "Asia/Tokyo",
          "RBA": "Australia/Sydney", "SNB": "Europe/Zurich", "RIKSBANK": "Europe/Stockholm", "NORGES": "Europe/Oslo"}


def coppia_di(valuta):
    return valuta + "USD" if valuta in DIRETTE else "USD" + valuta


def graduatoria(giorni):
    """Per ogni giorno le nove valute dal tasso più alto (a parità ordine alfabetico) e i tassi."""
    t = spese.tassi().reindex(giorni, method="ffill")
    v = t[NOVE].to_numpy()
    ordine = np.argsort(-v, axis=1, kind="stable")          # NOVE è già in ordine alfabetico
    return ordine, v, t["USD"].to_numpy()


def pesi(versione, giorni):
    """DataFrame giorni x valuta: peso con segno sulla VALUTA (positivo = comprata contro il dollaro)."""
    ordine, v, usd = graduatoria(giorni)
    p = np.zeros((len(giorni), 9))
    r = np.arange(len(giorni))[:, None]
    if versione == "A":
        p[r, ordine[:, :3]] = 1.0
    elif versione == "B":
        sopra = v > usd[:, None]
        n = sopra.sum(1)
        p = sopra * np.minimum(1.0, 3.0 / np.maximum(n, 1))[:, None]
    else:
        p[r, ordine[:, :3]] = 0.8
        p[r, ordine[:, -3:]] = -0.8
    return pd.DataFrame(p, index=giorni, columns=NOVE)


def _forti_fissi():
    g = pd.date_range("2015-12-28", "2025-01-10")
    def a(ore, minuti, zona, dove):
        x = (g[dove] + pd.Timedelta(hours=ore, minutes=minuti)).tz_localize(zona)
        return x.tz_convert("UTC").tz_localize(None)
    tutti = np.ones(len(g), bool)
    l = [a(8, 30, NY, tutti), a(10, 0, NY, tutti), a(14, 0, NY, tutti),
         a(7, 0, "Europe/London", g.year >= 2020), a(9, 30, "Europe/London", g.year < 2020), a(12, 0, "Europe/London", tutti),
         a(13, 45, "Europe/Berlin", g < "2022-07-01"), a(14, 15, "Europe/Berlin", g >= "2022-07-01")]
    b = pd.read_csv(QUI.parent / "banche_centrali.csv")
    for banca, zona in BANCHE.items():
        x = b[b["banca"] == banca]
        l.append(pd.DatetimeIndex(pd.to_datetime(x["data"] + " " + x["ora_locale"])).tz_localize(zona).tz_convert("UTC").tz_localize(None))
    assert set(b["banca"]) <= set(BANCHE)
    return np.sort(np.concatenate([x.as_unit("ns").asi8 for x in l]))


FORTI = _forti_fissi()


def forti(istanti):
    t = pd.DatetimeIndex(istanti).as_unit("ns").asi8
    i = np.searchsorted(FORTI, t)
    d = np.minimum(np.abs(FORTI[np.minimum(i, len(FORTI) - 1)] - t), np.abs(t - FORTI[np.maximum(i - 1, 0)]))
    return d <= 5 * 60 * 10**9


@lru_cache(maxsize=8)
def _serie_dollaro(valuta):
    from forex.ricerca.coppie import TUTTE
    nome = valuta + "USD" if valuta + "USD" in TUTTE else "USD" + valuta
    d = dati.minuti(nome)
    p = d["o"].to_numpy().copy()
    return d.index.as_unit("ns").asi8.copy(), p if nome.startswith(valuta) else 1 / p


def dollari(valuta, istanti):
    """Dollari per un'unità della valuta, ultimo prezzo noto all'istante (dai minuti della coppia col dollaro)."""
    if valuta == "USD":
        return np.ones(len(istanti))
    t, p = _serie_dollaro(valuta)
    i = np.searchsorted(t, pd.DatetimeIndex(istanti).as_unit("ns").asi8, side="right") - 1
    return p[np.maximum(i, 0)]


def istante17(giorni):
    return (pd.DatetimeIndex(giorni) + pd.Timedelta(hours=17)).tz_localize(NY).tz_convert("UTC").tz_localize(None).as_unit("ns")


def operazioni(coppia, lato, mult=1.0):
    """lato: Series giorno -> +1 comprata la coppia, -1 venduta, 0 ferma. Ritorna le operazioni e i pezzi di guadagno per giorno.
    mult moltiplica tutta la differenza fra i prezzi (per il conto con la differenza doppia)."""
    r = pd.read_parquet(OUT / f"{coppia}.parquet").set_index("giorno")
    lato = lato.reindex(r.index).fillna(0).astype(int)
    r = r[(lato != 0) & r["pe"].notna() & r["px"].notna()].copy()
    r["lato"] = lato.reindex(r.index)
    te, tx = pd.DatetimeIndex(r["te"]), pd.DatetimeIndex(r["tx"])
    L = r["lato"].to_numpy(); pe, px = r["pe"].to_numpy(), r["px"].to_numpy()
    compra = pd.DatetimeIndex(np.where(L > 0, te.as_unit("ns").asi8, tx.as_unit("ns").asi8).astype("datetime64[ns]"))
    f_e, f_x = forti(te), forti(tx)
    f_c = np.where(L > 0, f_e, f_x)
    diff = spese.differenza(coppia, compra, f_c) * mult
    s = spese.scarto(coppia)
    s_e, s_x = s * np.where(f_e, 3, 1), s * np.where(f_x, 3, 1)
    entrata = np.where(L > 0, pe * (1 + diff + s_e), pe * (1 - s_e))
    uscita = np.where(L > 0, px * (1 - s_x), px * (1 + diff + s_x))
    seconda = coppia[3:]
    ce, cx = dollari(seconda, te), dollari(seconda, tx)
    netto_prezzo = dati.guadagno(coppia, entrata, uscita, L, ce, cx)
    lordo = dati.guadagno(coppia, pe, px, L, ce, cx)
    # notti e pezzi per giorno
    giorni_tutti = pd.bdate_range("2016-01-01", "2025-01-10")
    t17 = istante17(giorni_tutti).asi8
    i0 = np.searchsorted(t17, te.as_unit("ns").asi8, side="right")
    i1 = np.searchsorted(t17, tx.as_unit("ns").asi8, side="left")
    notti = np.zeros(len(r)); pagati = np.zeros(len(r)); incassati = np.zeros(len(r))
    pezzi_g = list(r.index[i1 <= i0]); pezzi_v = list(netto_prezzo[i1 <= i0]); pezzi_n = list(np.flatnonzero(i1 <= i0))
    p17 = pd.read_parquet(OUT / f"{coppia}.parquet").set_index("giorno")["p17"]
    for k in np.flatnonzero(i1 > i0):
        prima = 0.0
        for j in range(i0[k], i1[k]):
            g = giorni_tutti[j]
            n = float(spese.notte(coppia, [g], int(L[k]))[0])
            notti[k] += n; pagati[k] += min(n, 0); incassati[k] += max(n, 0)
            p = p17.get(g, np.nan)
            if np.isfinite(p):
                chiusa = p * (1 - s) if L[k] > 0 else p * (1 + diff[k] + s)
                cg = float(dollari(seconda, [istante17([g])[0]])[0])
                val = float(dati.guadagno(coppia, entrata[k], chiusa, L[k], ce[k], cg))
            else:
                val = prima - 0.0
            pezzi_g.append(g); pezzi_v.append(val - prima + n); pezzi_n.append(k)
            prima = val
        dopo = giorni_tutti[i1[k]] if i1[k] < len(giorni_tutti) else giorni_tutti[-1]
        pezzi_g.append(dopo); pezzi_v.append(netto_prezzo[k] - prima); pezzi_n.append(k)
    r["netto"] = netto_prezzo + notti
    r["lordo"] = lordo
    r["spesa"] = lordo - netto_prezzo
    r["notte_pagata"], r["notte_incassata"] = pagati, incassati
    r["notti"] = np.maximum(i1 - i0, 0)
    r["slittata"] = (tx.tz_localize("UTC").tz_convert(NY).tz_localize(None) - r.index) > pd.Timedelta(hours=16)
    r["forte_entrata"] = f_e
    r["coppia"] = coppia
    r["entrata_netta"], r["uscita_netta"] = entrata, uscita
    pezzi = pd.DataFrame({"giorno": pezzi_g, "v": np.asarray(pezzi_v, float), "k": np.asarray(pezzi_n, int)})
    pezzi["op"] = r.index[pezzi["k"].to_numpy()]
    return r, pezzi


def in_calendario(per_giorno, cal):
    """Somma ogni giorno di scambio nel primo giorno di calendario() uguale o successivo."""
    i = np.minimum(cal.searchsorted(per_giorno.index), len(cal) - 1)
    return per_giorno.groupby(cal[i]).sum().reindex(cal, fill_value=0.0)
