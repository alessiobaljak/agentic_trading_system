"""Prova 043: la regola della prova 004 (versione A) con il cambio giornaliero europeo delle 14:15 di Francoforte. Regole: REGOLE.md, letture: AMBIGUITA.md.
Nessuna casualità. Ogni posizione è una quantità della valuta non dollaro, valutata in dollari."""
from __future__ import annotations
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import spese

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "dati" / "p043"
C15 = "USD EUR GBP JPY CHF AUD NZD CAD NOK SEK MXN ZAR PLN HUF CZK".split()
C10 = "USD EUR GBP JPY CHF AUD NZD CAD NOK SEK".split()
DIRETTE = {"EUR", "GBP", "AUD", "NZD"}
PAIR = {c: c + "USD" if c in DIRETTE else "USD" + c for c in C15[1:]}
VOCI = ("prezzo", "int_incassati", "int_pagati", "differenza", "scarto")


class Dati:
    def __init__(self):
        leggi = lambda n: pd.read_csv(DATI / n, index_col=0, parse_dates=True).sort_index()
        c = leggi("cambi_bce.csv"); assert c.index.max() <= pd.Timestamp("2015-12-31")
        self.bce = c.index
        self.px = pd.DataFrame({v: c["USD"] if v == "EUR" else c["USD"] / c[v] for v in C15[1:]})      # dollari per unità
        g = pd.bdate_range("2001-01-01", "2015-12-31")
        self.cal = g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]
        self.tassi = self._tassi(leggi("tassi_bri.csv"), leggi("tassi_euro.csv"))

    @staticmethod
    def _tassi(b: pd.DataFrame, e: pd.DataFrame) -> pd.DataFrame:
        """In frazione l'anno, noto il giorno prima. Nessun riempimento all'indietro."""
        g = pd.date_range("1998-01-01", "2015-12-31")
        out = {v: b[v].reindex(g).ffill() for v in C15 if v != "EUR"}
        j = b["JPY"].reindex(g); noti = j.dropna().index.to_series()
        ultimo = noti.reindex(g).ffill(); prossimo = noti.reindex(g).bfill()
        buco = j.isna() & ~((prossimo - ultimo).dt.days <= 10)      # buco lungo della fonte: 0%
        out["JPY"] = j.ffill().mask(buco, 0.0)
        mro = e["MRR_FR"].fillna(e["MRR_MBR"]).reindex(g).ffill(); dfr = e["DFR"].reindex(g).ffill()
        out["EUR"] = mro.where(g <= pd.Timestamp("2008-10-31"), dfr)
        return (pd.DataFrame(out)[C15] / 100).shift(1)


@lru_cache(None)
def mercato(p: str) -> float:
    """Differenza del mercato (senza commissione), media 2016-2024 nell'ora 8 di New York."""
    t = (pd.bdate_range("2016-01-01", "2024-12-31") + pd.Timedelta(hours=8, minutes=30)).tz_localize("America/New_York")
    return float(np.mean(spese.differenza(p, t) - spese.RICARICO))


def margine(c: str, km: float) -> float:
    return max(spese.MARGINE.get(c, spese.MARGINE_BASE), spese.MARGINE_BASE) * km


def primi(giorni: pd.DatetimeIndex, tipo: str) -> list:
    if tipo == "mese": k = list(zip(giorni.year, giorni.month))
    else: s = giorni.isocalendar(); k = list(zip(s.year, s.week))
    return [i for i in range(len(giorni)) if i == 0 or k[i] != k[i - 1]]


def freno(D: Dati, gruppo) -> pd.DataFrame:
    nous = [v for v in gruppo if v != "USD"]
    var = D.px[nous].pct_change(fill_method=None).abs()
    var = var.where(D.tassi[nous].reindex(D.bce).notna())
    ma = var.mean(axis=1).rolling(20, min_periods=20).mean(); out = []
    for i in primi(D.bce, "settimana"):
        v, storia = (ma.iloc[i - 1], ma.iloc[:i - 1].dropna().tail(250)) if i > 0 else (np.nan, ma.iloc[:0])
        soglia = storia.quantile(0.75) if len(storia) >= 60 else np.nan
        out.append((D.bce[i], v, soglia, len(storia), bool(v > soglia)))
    return pd.DataFrame(out, columns=["giorno", "agitazione", "soglia", "storia", "chiuso"]).set_index("giorno")


def composizione(D: Dati, d, gruppo, n):
    t = D.tassi.loc[d]
    ok = [v for v in gruppo if not np.isnan(t[v]) and (v == "USD" or not np.isnan(D.px.at[d, v]))]
    su = sorted(ok, key=lambda v: (-t[v], v))[:n]; giu = sorted(ok, key=lambda v: (t[v], v))[:n]
    return {v: int(v in su) - int(v in giu) for v in dict.fromkeys(su + giu) if v != "USD"}, su, giu, ok      # in tutte e due le liste: si annulla


def simula(D: Dati, gruppo=C15, n=4, quota=0.375, con_freno=True, k=2.0, km=1.0, da=None, a=None, capitale=10000.0):
    cal = D.cal if da is None else D.cal[(D.cal >= da) & (D.cal <= a)]
    nous = [v for v in gruppo if v != "USD"]; br = freno(D, gruppo)
    bce = cal.intersection(D.bce); inizio_mese = set(bce[primi(bce, "mese")]); inizio_sett = set(bce[primi(bce, "settimana")]); aperti = set(bce)
    q = {c: 0.0 for c in nous}; mark = {c: 0.0 for c in nous}; E = capitale; lista = {}; chiuso = False
    aperte = {}; episodi = []; righe = []; percur = []; compos = []; G = {}; ingressi = {}; lordo_ordine = 0.0; n_ordini = 0

    def somma(c, voce, x):
        G[(c, voce)] = G.get((c, voce), 0.0) + x
        if c in aperte: aperte[c][voce] += x

    def segna(c, v):
        nonlocal E
        if q[c]: x = q[c] * (v - mark[c]); E += x; somma(c, "prezzo", x)
        mark[c] = v

    def esegui(c, d, nq, mult):
        nonlocal E, n_ordini
        if abs(nq - q[c]) < 1e-12: return
        if q[c] and nq and np.sign(nq) != np.sign(q[c]): esegui(c, d, 0.0, mult)      # cambio di lato: uscita più entrata
        delta = abs(nq - q[c]) * mark[c]; p = PAIR[c]
        d_ = delta * (k * mercato(p) * mult + spese.RICARICO) / 2; s_ = delta * spese.scarto(p) * mult
        if not q[c]: aperte[c] = dict(entrata=d, lato=int(np.sign(nq)) * (1 if c in DIRETTE else -1), conto=E, **{x: 0.0 for x in VOCI})
        E -= d_ + s_; somma(c, "differenza", -d_); somma(c, "scarto", -s_); q[c] = nq; n_ordini += 1
        if not nq:
            ap = aperte.pop(c); episodi.append(dict(entrata=ap["entrata"], uscita=d, coppia=p, lato=ap["lato"], conto=ap["conto"], **{x: ap[x] / ap["conto"] for x in VOCI}))

    E_prec = capitale
    for i, d in enumerate(cal):
        G.clear(); ultimo = i == len(cal) - 1
        if d in aperti:
            for c in nous:
                v = D.px.at[d, c]
                if not np.isnan(v): segna(c, float(v))
                else: assert not q[c], (d, c)
            comp = d in inizio_mese; cambia = False
            if comp:
                lista, su, giu, ok = composizione(D, d, gruppo, n); compos.append((d, " ".join(su), " ".join(giu)))
                for v in ok: ingressi.setdefault(v, d)
            if con_freno and d in inizio_sett:
                nuovo = bool(br.loc[d, "chiuso"]); cambia = nuovo != chiuso; chiuso = nuovo
            if cambia or (comp and not chiuso):
                conto = E
                for c in nous:
                    lato = 0 if chiuso else lista.get(c, 0)
                    if q[c] or lato: esegui(c, d, lato * quota * conto / mark[c], 3 if d in inizio_mese else 1)
                lordo_ordine = max(lordo_ordine, sum(abs(q[c]) * mark[c] for c in nous) / E)
        lordo = sum(abs(q[c]) * mark[c] for c in nous) / E
        if ultimo:
            for c in nous:
                if q[c]: esegui(c, d, 0.0, 1)
        t = D.tassi.loc[d]
        for c in nous:
            if q[c]:
                notti = 3 if d.dayofweek == (3 if c == "CAD" else 2) else 1
                x = abs(q[c]) * mark[c] * (np.sign(q[c]) * (t[c] - t["USD"]) - margine(c, km)) / 360 * notti
                E += x; somma(c, "int_incassati" if x > 0 else "int_pagati", x)
        righe.append(dict(giorno=d, netto=E / E_prec - 1, lordo=lordo, chiuso=chiuso, **{x: sum(v for (c, kk), v in G.items() if kk == x) / E_prec for x in VOCI}))
        for (c, kk), v in G.items(): percur.append((d.year, c, kk, v / E_prec, v))
        E_prec = E
    s = pd.DataFrame(righe).set_index("giorno")
    sett = br.loc[br.index.isin(inizio_sett), "chiuso"]
    return dict(serie=s, episodi=pd.DataFrame(episodi), finale=E, percur=pd.DataFrame(percur, columns=["anno", "valuta", "voce", "frazione", "dollari"]),
                composizioni=pd.DataFrame(compos, columns=["giorno", "comprate", "vendute"]), ingressi=ingressi, lordo_ordine=lordo_ordine, ordini=n_ordini,
                settimane=(int(sett.sum()) if con_freno else 0, len(sett)), storia_primo=int(br.loc[bce[0], "storia"]) if bce[0] in br.index else None)
