"""Prova 004: differenza dei tassi fra quindici valute con freno. python3 -m forex.ricerca.prova_004.motore (regole: REGOLE.md, letture: AMBIGUITA.md).
Nessuna casualità. Ogni posizione è una quantità della valuta non dollaro, valutata in dollari."""
from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese

QUI = Path(__file__).parent
NY = "America/New_York"
C15 = "USD EUR GBP JPY CHF AUD NZD CAD NOK SEK MXN ZAR PLN HUF CZK".split()
NOUSD = C15[1:]
C10 = "USD EUR GBP JPY CHF AUD NZD CAD NOK SEK".split()
DIRETTE = {"EUR", "GBP", "AUD", "NZD"}
PAIR = {c: c + "USD" if c in DIRETTE else "USD" + c for c in NOUSD}
VERS = {"A": (C15, 4, 0.375, True), "B": (C10, 3, 0.5, True), "C": (C15, 4, 0.375, False)}


class Mercato:
    def __init__(self):
        self.cal = dati.calendario(); self.allw = pd.bdate_range("2016-01-01", "2024-12-31")
        self.m, self.close = {}, {}
        for c, p in PAIR.items():
            d = dati.minuti(p); self.m[c] = (d.index.values, d["o"].to_numpy(float))
            g = dati.giorni(p)["c"].reindex(self.cal); self.close[c] = g if c in DIRETTE else 1 / g
        self.close = pd.DataFrame(self.close)

    @staticmethod
    def utc(d, minuto=0) -> np.datetime64:
        return (pd.Timestamp(d.year, d.month, d.day, 10, minuto).tz_localize(NY).tz_convert("UTC").tz_localize(None)).to_datetime64()

    def val(self, c, o):
        return o if c in DIRETTE else 1 / o

    def alle_10(self, c, d):
        t, o = self.m[c]; i = np.searchsorted(t, self.utc(d))
        return (pd.Timestamp(t[i]), self.val(c, o[i])) if i < len(t) and t[i] <= self.utc(d, 5) else None

    def dopo(self, c, d):
        t, o = self.m[c]; i = np.searchsorted(t, self.utc(d))
        return (pd.Timestamp(t[i]), self.val(c, o[i])) if i < len(t) else None

    def freno(self) -> pd.DataFrame:
        agit = self.close.pct_change(fill_method=None).abs().mean(axis=1)
        ma = agit.rolling(20, min_periods=20).mean(); out = []
        for i in primi_settimana(self.cal):
            v, storia = (ma.iloc[i - 1], ma.iloc[:i - 1].dropna().tail(250)) if i > 0 else (np.nan, ma.iloc[:0])
            soglia = storia.quantile(0.75) if len(storia) >= 60 else np.nan
            out.append((self.cal[i], v, soglia, len(storia), bool(v > soglia)))
        return pd.DataFrame(out, columns=["giorno", "agitazione", "soglia", "storia", "chiuso"]).set_index("giorno")


def primi_settimana(cal):
    s = cal.isocalendar(); k = list(zip(s.year, s.week)); return [i for i in range(len(cal)) if i == 0 or k[i] != k[i - 1]]


def composizione(d, gruppo, n):
    t = spese.tassi().reindex([d], method="ffill").iloc[0]
    su = sorted(gruppo, key=lambda v: (-t[v], v))[:n]; giu = sorted(gruppo, key=lambda v: (t[v], v))[:n]
    return {**{v: 1 for v in su if v != "USD"}, **{v: -1 for v in giu if v != "USD"}}, su, giu


def simula(M: Mercato, versione="A", k_diff=1.0, capitale=10000.0):
    gruppo, n, quota, con_freno = VERS[versione]; cal = M.cal; br = M.freno()
    notti = {(c, l): pd.Series(spese.notte(PAIR[c], M.allw, l if c in DIRETTE else -l), index=M.allw) for c in NOUSD for l in (1, -1)}
    q = {c: 0.0 for c in NOUSD}; mark = {c: 0.0 for c in NOUSD}; E = capitale; lista = {}; chiuso = False
    attesa = []; aperte = {}; episodi = []; ordini = []; righe = []; percur = []; compos = []; salti = dict(uscite_rinviate=0, entrate_rinviate=0, entrate_perse=0); leva = 0.0
    voci = ("prezzo", "int_incassati", "int_pagati", "differenza", "scarto"); G = {}

    def somma(c, voce, x):
        G[(c, voce)] = G.get((c, voce), 0.0) + x
        if c in aperte: aperte[c][voce] += x

    def segna(c, v):
        nonlocal E
        if q[c]: x = q[c] * (v - mark[c]); E += x; somma(c, "prezzo", x)
        mark[c] = v

    def esegui(c, t, v, nq, mult, motivo):
        nonlocal E
        segna(c, v)
        if abs(nq - q[c]) < 1e-12: return
        if q[c] and np.sign(nq) != np.sign(q[c]) and nq:       # cambio di lato: uscita più entrata
            esegui(c, t, v, 0.0, mult, motivo)
        delta = abs(nq - q[c]) * v; p = PAIR[c]
        d_ = delta * float(spese.differenza(p, [t])[0]) * k_diff / 2 * mult; s_ = delta * spese.scarto(p) * mult
        if not q[c]: aperte[c] = dict(entrata=t, lato=int(np.sign(nq)) * (1 if c in DIRETTE else -1), conto=E, **{x: 0.0 for x in voci})
        E -= d_ + s_; somma(c, "differenza", -d_); somma(c, "scarto", -s_)
        ordini.append((t, p, motivo, mult, delta / E, c, nq - q[c], v, d_, s_)); q[c] = nq
        if not nq:
            a = aperte.pop(c); episodi.append(dict(entrata=a["entrata"], uscita=t, coppia=p, lato=a["lato"], **{x: a[x] / a["conto"] for x in voci}))

    def in_attesa(limite_t=None, fino_al=None):
        nonlocal attesa
        resto = []
        for e in sorted(attesa, key=lambda e: e[0]):
            t, c, tipo, val, v, mult = e
            g = (t.tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
            if g <= fino_al and (limite_t is None or t < limite_t):
                esegui(c, t, v, val / v if tipo == "entra" else val, mult * 1.0, "rinviato")
            else: resto.append(e)
        attesa = resto

    primi = set(cal[primi_settimana(cal)]); prima = cal[0] - pd.Timedelta(days=1); E_prec = capitale; mese = None

    def notte_di(w):
        nonlocal E
        for c in NOUSD:
            if q[c]:
                x = abs(q[c]) * mark[c] * notti[(c, int(np.sign(q[c])))][w]; E += x; somma(c, "int_incassati" if x > 0 else "int_pagati", x)

    for i, d in enumerate(cal):
        G.clear()
        for w in M.allw[(M.allw > prima) & (M.allw < d)]: notte_di(w)
        comp = (d.year, d.month) != mese; mese = (d.year, d.month); cambia = False
        if comp:
            lista, su, giu = composizione(d, gruppo, n); compos.append((d, " ".join(su), " ".join(giu)))
        if d in primi and con_freno:
            nuovo = bool(br.loc[d, "chiuso"]); cambia = nuovo != chiuso; chiuso = nuovo
        ordine = cambia or (comp and not chiuso)
        if ordine:
            ora = pd.Timestamp(M.utc(d)); in_attesa(limite_t=ora, fino_al=d); attesa = []
            mult = 3 if comp else 1; px = {c: M.alle_10(c, d) for c in NOUSD if q[c] or (c in lista and not chiuso)}
            for c, x in px.items():
                if x: segna(c, x[1])
            conto = E
            for c, x in px.items():
                lato = 0 if chiuso else lista.get(c, 0); soldi = lato * quota * conto
                if x: esegui(c, x[0], x[1], soldi / x[1], mult, "composizione" if comp else "freno"); continue
                ora_v = q[c] * mark[c]; esce = q[c] != 0 and (soldi == 0 or np.sign(soldi) != np.sign(ora_v) or abs(soldi) < abs(ora_v))
                entra = soldi != 0 and (q[c] == 0 or np.sign(soldi) != np.sign(ora_v) or abs(soldi) > abs(ora_v))
                if esce:
                    y = M.dopo(c, d); salti["uscite_rinviate"] += 1
                    parziale = soldi != 0 and np.sign(soldi) == np.sign(ora_v)
                    if y: attesa.append((y[0], c, "entra" if parziale else "esci", soldi if parziale else 0.0, y[1], mult))
                if entra:
                    y = M.alle_10(c, cal[i + 1]) if i + 1 < len(cal) else None
                    if y:
                        salti["entrate_rinviate"] += 1
                        attesa.append((y[0], c, "entra", soldi, y[1], 3 if (c == "CAD" and y[0].dayofweek == 2) else mult))
                    else: salti["entrate_perse"] += 1
        in_attesa(fino_al=d)
        for c in NOUSD:
            v = M.close.at[d, c]
            if not np.isnan(v): segna(c, float(v))
        lordo = sum(abs(q[c]) * mark[c] for c in NOUSD) / E; leva = max(leva, lordo)
        notte_di(d)
        if i == len(cal) - 1:                                   # chiusura finale
            for c in NOUSD:
                if q[c]: esegui(c, pd.Timestamp(M.utc(d)), mark[c], 0.0, 1, "fine")
        righe.append(dict(giorno=d, netto=E / E_prec - 1, lordo=lordo, chiuso=chiuso, **{x: sum(v for (c, k), v in G.items() if k == x) / E_prec for x in voci}))
        for (c, k), v in G.items(): percur.append((d.year, c, k, v / E_prec, v))
        E_prec = E; prima = d
    s = pd.DataFrame(righe).set_index("giorno")
    return dict(serie=s, episodi=pd.DataFrame(episodi), ordini=pd.DataFrame(ordini, columns=["t", "coppia", "motivo", "mult", "quota_del_conto", "valuta", "dq", "v", "costo_diff", "costo_scarto"]), finale=E,
                percur=pd.DataFrame(percur, columns=["anno", "valuta", "voce", "frazione", "dollari"]), composizioni=pd.DataFrame(compos, columns=["giorno", "comprate", "vendute"]),
                salti=salti, leva=leva, freno=br)
