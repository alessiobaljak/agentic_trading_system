"""Prova 011: motore (regole in REGOLE.md, letture in AMBIGUITA.md)."""
from __future__ import annotations
import heapq
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese

CAL = dati.calendario()
TOCCO, META = 0.15, 0.25
MAX_POS, MAX_VALUTA = 16, 6


def carica(coppia: str) -> dict:
    d = dati.minuti(coppia)
    utc = d.index.tz_localize("UTC")
    lon = utc.tz_convert("Europe/London").tz_localize(None); ny = utc.tz_convert("America/New_York").tz_localize(None)
    data = lon.normalize(); mod = np.asarray(lon.hour * 60 + lon.minute); nmod = np.asarray(ny.hour * 60 + ny.minute)
    gg = np.asarray((data - pd.Timestamp("2016-01-01")).days, dtype=np.int64)
    w = np.isin(mod // 1, [m + k for m in (420, 570, 720) for k in range(5)]) | np.isin(nmod, [m + k for m in (510, 600) for k in range(5)])
    diff = spese.differenza(coppia, d.index)
    o, h, l, c = (d[x].to_numpy(float) for x in "ohlc")
    # ampiezza
    fin = (mod >= 420) & (mod < 1260)
    g = pd.DataFrame({"d": data[fin], "o": o[fin], "h": h[fin], "l": l[fin]}).groupby("d").agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), n=("o", "size"))
    val = g[(g.index.dayofweek < 5) & (g["n"] >= 60)]
    amp = ((val["h"] - val["l"]) / val["o"]).reindex(CAL)
    chiave = gg * 1440 + mod
    tdata = np.asarray((ny + pd.Timedelta(hours=7)).normalize().values)
    t = d.index.values.astype("datetime64[m]")
    righe = (mod >= 420) & (mod < 960)
    idx = np.flatnonzero(righe)
    giorni, conta = {}, {"senza_prezzo": 0, "senza_ampiezza": 0, "uscita_dopo": 0}
    uniti, inizio, quanti = np.unique(gg[idx], return_index=True, return_counts=True)
    primo = {int(u): (int(a), int(n)) for u, a, n in zip(uniti, inizio, quanti)}
    for giorno in pd.bdate_range("2016-01-01", "2024-12-31"):
        u = (giorno - pd.Timestamp("2016-01-01")).days
        a, n = primo.get(u, (0, 0))
        if not n or mod[idx[a]] > 435:
            conta["senza_prezzo"] += 1; continue
        k = CAL.searchsorted(giorno); prima = amp.iloc[max(0, k - 14):k].dropna()
        if len(prima) < 10:
            conta["senza_ampiezza"] += 1; continue
        j = int(np.searchsorted(chiave, u * 1440 + 960))
        if j >= len(chiave): j = len(chiave) - 1
        tardi = int(chiave[j] - (u * 1440 + 960))
        if tardi > 15: conta["uscita_dopo"] += 1
        giorni[giorno] = dict(a=a, b=a + n, amp=float(prima.mean()),
                              eo=o[j], ed=diff[j], ew=bool(w[j]), em=960 + tardi, et=t[j], egiorno=data[j], etd=tdata[j])
    return dict(coppia=coppia, m=mod[idx].astype(np.int32), o=o[idx], h=h[idx], l=l[idx], c=c[idx], d=diff[idx], w=w[idx], t=t[idx], td=tdata[idx],
                giorni=giorni, conta=conta, sc=spese.scarto(coppia))


def passo_di(p: float, meta: bool) -> float:
    s = 1.0 if p >= 50 else (0.10 if p >= 5 else 0.01)
    return s / 2 if meta else s


class Giornata:
    def __init__(self, C: dict, giorno, versione: str, fattore: float):
        g = C["giorni"][giorno]; s = slice(g["a"], g["b"])
        self.C, self.g, self.giorno, self.v = C, g, giorno, versione
        self.m, self.o, self.h, self.l, self.c, self.w, self.t, self.td = (C[x][s] for x in ("m", "o", "h", "l", "c", "w", "t", "td"))
        self.d = C["d"][s] * fattore; self.ed = g["ed"] * fattore; self.sc = C["sc"]
        p = float(self.o[0]); amp = g["amp"]; passo = passo_di(p, versione == "B")
        self.P, self.amp, self.passo = p, amp, passo
        self.H = round((np.floor(p * (1 + TOCCO * amp) / passo + 1e-7) + 1) * passo, 6)
        self.L = round((np.ceil(p * (1 - TOCCO * amp) / passo - 1e-7) - 1) * passo, 6)
        self.vivo = {-1: True, 1: self.L > 0}   # chiave = lato: -1 livello alto (si vende), +1 livello basso (si compra)
        self.i0 = 0
        if versione == "C":
            self.segnali = self._candele()
        else:
            ore = self.m < 900
            self.tr = {-1: np.flatnonzero(ore & (self.h >= self.H * (1 + self.d))),
                       1: np.flatnonzero(ore & (self.l * (1 + self.d) <= self.L * (1 - self.d)))}

    def _candele(self):
        k = (self.m - 420) // 15; n = int(np.searchsorted(self.m, 900)); out = {-1: [], 1: []}
        if n == 0: return out
        uni, da = np.unique(k[:n], return_index=True)
        a = np.append(da, n)
        for q, x, y in zip(uni, a[:-1], a[1:]):
            hi, lo, ap, ch = self.h[x:y].max(), self.l[x:y].min(), self.o[x], self.c[y - 1]
            fine = 420 + 15 * (int(q) + 1)
            e = int(np.searchsorted(self.m, fine))
            if e >= len(self.m) or self.m[e] >= fine + 5: continue
            if hi >= self.H and ch < self.H: out[-1].append((e, hi, ap))
            if self.L > 0 and lo <= self.L and ch > self.L: out[1].append((e, lo, ap))
        return out

    def prossimo(self):
        best = None
        for lato in (-1, 1):
            if not self.vivo[lato]: continue
            liv = self.H if lato == -1 else self.L
            if self.v == "C":
                s = next((x for x in self.segnali[lato] if x[0] >= self.i0), None)
                if s is None: continue
                cand = (s[0], abs(s[2] - liv), lato, s[1])
            else:
                tr = self.tr[lato]; k = int(np.searchsorted(tr, self.i0))
                if k >= len(tr): continue
                i = int(tr[k]); cand = (i, abs(self.o[i] - liv), lato, None)
            if best is None or cand[:2] < best[:2]: best = cand
        return best

    def salta(self, cand):
        self.vivo[cand[2]] = False; self.i0 = cand[0]

    def esegui(self, cand):
        """Restituisce l'operazione (o None se la versione C non può entrare) e la chiave di uscita in minuti di Londra."""
        i, _, lato, estremo = cand; o, h, l, d, sc, amp = self.o, self.h, self.l, self.d, self.sc, self.amp
        liv = self.H if lato == -1 else self.L
        self.vivo[lato] = False
        if self.v == "C":
            grezzo = o[i] if lato == -1 else o[i] * (1 + d[i])
            S = estremo * (1 + 0.05 * amp) if lato == -1 else estremo * (1 - 0.05 * amp)
            dist = (S - grezzo) * (-lato)
            if dist <= 0:
                self.i0 = i; return None, None
            T = grezzo + lato * dist
            E = grezzo * (1 - sc) if lato == -1 else grezzo * (1 + sc)
            sc_entrata = sc
        else:
            S = liv * (1 - lato * META * amp); T = liv * (1 + lato * META * amp)
            E = liv; sc_entrata = 0.0
        if lato == -1:
            stop = h[i:] * (1 + d[i:]) >= S; ob = l[i:] * (1 + d[i:]) <= T * (1 - d[i:])
        else:
            stop = l[i:] <= S; ob = h[i:] >= T * (1 + d[i:])
        ob[0] = False
        tocchi = stop | ob
        g = self.g
        if tocchi.any():
            rel = int(np.argmax(tocchi)); j = i + rel; fine_j = j
            wu, du = bool(self.w[j]), d[j]
            if stop[rel]:
                motivo = "protezione"; ap = o[j] * (1 + d[j]) if lato == -1 else o[j]
                base = max(S, ap) if lato == -1 else min(S, ap)
                x = base * (1 - lato * sc); sc_uscita = sc
                oltre = ap > S if lato == -1 else ap < S
            else:
                motivo = "obiettivo"; x = T; sc_uscita = 0.0; oltre = False
            chiave, tu, giorno_u, tdu = int(self.m[j]), self.t[j], self.giorno, self.td[j]
        else:
            fine_j = len(o) - 1; motivo = "fine"; oltre = False
            du, wu = self.ed, g["ew"]
            x = g["eo"] * (1 + du) * (1 + sc) if lato == -1 else g["eo"] * (1 - sc)
            sc_uscita = sc; tu, tdu = g["et"], g["etd"]
            giorno_u = pd.Timestamp(g["egiorno"])
            chiave = g["em"] if giorno_u == self.giorno else 10 ** 9
        extra_e = 2 * (d[i] + sc) if self.w[i] else 0.0
        extra_u = 2 * (du + sc) if wu else 0.0
        interessi, notti = 0.0, 0
        if tdu > self.td[i]:
            gg = pd.bdate_range(self.td[i], tdu)[:-1]; notti = len(gg)
            if notti: interessi = float(spese.notte(self.C["coppia"], gg, lato).sum())
        netto = lato * (x / E - 1) - extra_e - extra_u + interessi
        spesa = (d[i] if lato == 1 else du) + sc_entrata + sc_uscita + extra_e + extra_u
        altro = -lato
        if self.vivo[altro]:
            if self.v == "C":
                toccato = (h[i:fine_j + 1] >= self.H).any() if altro == -1 else (l[i:fine_j + 1] <= self.L).any()
            else:
                tr = self.tr[altro]; k = int(np.searchsorted(tr, i)); toccato = k < len(tr) and tr[k] <= fine_j
            if toccato: self.vivo[altro] = False
        self.i0 = fine_j + 1 if motivo != "fine" else len(o) + 1
        return dict(coppia=self.C["coppia"], giorno=giorno_u, entrata=self.t[i], uscita=tu, lato=lato, motivo=motivo,
                    netto=float(netto), lordo=float(netto + spesa - interessi), spesa=float(spesa), interessi=interessi, notti=notti,
                    per3=int(bool(self.w[i])) + int(wu), saltata_oltre=int(oltre), gonfia=int(liv > 0)), chiave


def simula(dati_coppie: dict, coppie: list, versione: str, tetti: bool = True, fattore: float = 1.0):
    """Restituisce le operazioni e i contatori del gruppo."""
    ops, conta = [], {"saltate_tetto": 0, "C_senza_distanza": 0, "max_posizioni": 0}
    giorni = sorted(set().union(*[dati_coppie[c]["giorni"].keys() for c in coppie]))
    for giorno in giorni:
        coda, st = [], {}
        for c in coppie:
            if giorno not in dati_coppie[c]["giorni"]: continue
            st[c] = Giornata(dati_coppie[c], giorno, versione, fattore)
            x = st[c].prossimo()
            if x: heapq.heappush(coda, (int(st[c].m[x[0]]), c, x))
        aperte = []   # (chiave di uscita, [(valuta, verso)])
        while coda:
            ora, c, cand = heapq.heappop(coda); g = st[c]
            aperte = [p for p in aperte if p[0] >= ora]
            gambe = [(c[:3], cand[2]), (c[3:], -cand[2])]
            pieno = tetti and (len(aperte) >= MAX_POS or any(sum(q in p[1] for p in aperte) >= MAX_VALUTA for q in gambe))
            if pieno:
                g.salta(cand); conta["saltate_tetto"] += 1
            else:
                op, chiave = g.esegui(cand)
                if op is None:
                    conta["C_senza_distanza"] += 1
                else:
                    ops.append(op); aperte.append((chiave, gambe))
                    conta["max_posizioni"] = max(conta["max_posizioni"], len(aperte))
            x = g.prossimo()
            if x: heapq.heappush(coda, (int(g.m[x[0]]), c, x))
    return pd.DataFrame(ops), conta


def serie(ops: pd.DataFrame, quota: float) -> pd.Series:
    s = pd.Series(0.0, index=CAL)
    if len(ops):
        k = np.minimum(CAL.searchsorted(pd.DatetimeIndex(ops["giorno"])), len(CAL) - 1)
        np.add.at(s.values, k, quota * ops["netto"].to_numpy())
    return s
