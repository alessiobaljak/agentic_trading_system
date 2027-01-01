"""Prova 009: simulazione di una coppia, minuto per minuto (regole in REGOLE.md, letture in AMBIGUITA.md)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese

NY = "America/New_York"


class Coppia:
    def __init__(self, coppia: str):
        d = dati.minuti(coppia)
        self.nome, self.s = coppia, spese.scarto(coppia)
        self.o, self.h, self.l, self.c = (d[k].to_numpy(float) for k in "ohlc")
        self.t = d.index                                   # ora di Greenwich, inizio del minuto
        ny = d.index.tz_localize("UTC").tz_convert(NY)
        lon = ny.tz_convert("Europe/London"); fra = ny.tz_convert("Europe/Berlin")
        loc = ny.tz_localize(None)
        self.data = loc.normalize().to_numpy()
        self.hm = np.asarray(ny.hour * 60 + ny.minute)
        lm = np.asarray(lon.hour * 60 + lon.minute); fm = np.asarray(fra.hour * 60 + fra.minute)
        dentro = lambda v, ore: np.logical_or.reduce([(v >= x) & (v < x + 5) for x in ore])
        self.forte = dentro(lm, [420, 570]) | dentro(self.hm, [510, 600])
        self.banche = dentro(lm, [720]) | dentro(fm, [825, 855])
        self.diff = spese.differenza(coppia, d.index)
        self.quarto = np.asarray(d.index.floor("15min").asi8)
        self.giorni = self._giorni()

    def _giorni(self):
        cambi = np.flatnonzero(self.data[1:] != self.data[:-1]) + 1
        inizi = np.r_[0, cambi]; fini = np.r_[cambi, len(self.data)]
        righe = []
        for a, b in zip(inizi, fini):
            g = pd.Timestamp(self.data[a])
            if g.dayofweek > 4: continue
            hm = self.hm[a:b]
            i1, i2, i11, i12 = (a + int(np.searchsorted(hm, x)) for x in (60, 120, 660, 720))
            amp = self.h[i1:i12].max() - self.l[i1:i12].min() if i12 - i1 >= 300 else np.nan
            righe.append((g, i1, i2, i11, i12, amp))
        x = pd.DataFrame(righe, columns="g i1 i2 i11 i12 amp".split())
        buoni = x["amp"].dropna()
        media = buoni.rolling(14).mean()                   # comprende il giorno stesso: sotto si prende solo quella dei giorni prima
        x["media"] = media.shift(1).reindex(x.index).ffill()
        senza = x["amp"].isna()
        x.loc[senza, "media"] = np.nan                     # quei giorni si saltano comunque
        return x

    def segnali(self, pip: bool):
        """Per ogni giorno valido: (riga, finta, distanza, protezione, obiettivo) in unità di prezzo."""
        for r in self.giorni.itertuples():
            if r.i2 - r.i1 < 45 or r.i11 - r.i2 < 300: continue
            if pip: yield r, 0.0025, 0.0010, 0.0020, 0.0040
            elif r.media > 0: yield r, 0.35 * r.media, 0.14 * r.media, 0.28 * r.media, 0.56 * r.media

    def entrata(self, r, finta, dist, mult=1.0):
        """(indice, lato, prezzo pagato o ricevuto, prezzo di mercato al momento) oppure None."""
        alto, basso = self.h[r.i1:r.i2].max(), self.l[r.i1:r.i2].min()
        h, l, o = self.h[r.i2:r.i11], self.l[r.i2:r.i11], self.o[r.i2:r.i11]
        d = self.diff[r.i2:r.i11] * mult
        cand = []
        su = np.flatnonzero(h > alto + finta)               # finta in alto: vendita a stop sotto il basso
        if su.size:
            k, liv = su[0] + 1, basso - dist
            j = np.flatnonzero(l[k:] <= liv)
            if j.size:
                i = k + j[0]; bid = min(liv, o[i])
                cand.append((i, abs(o[i] - liv), -1, bid * (1 - self.s), bid * (1 + d[i])))
        giu = np.flatnonzero(l < basso - finta)             # finta in basso: acquisto a stop sopra l'alto
        if giu.size:
            k, liv = giu[0] + 1, alto + dist
            j = np.flatnonzero(h[k:] * (1 + d[k:]) >= liv)
            if j.size:
                i = k + j[0]; ask = max(liv, o[i] * (1 + d[i]))
                cand.append((i, abs(o[i] - liv), 1, ask * (1 + self.s), ask / (1 + d[i])))
        if not cand: return None
        i, _, lato, prezzo, mercato = min(cand)
        return r.i2 + int(i), lato, prezzo, mercato

    def uscite(self, r, e, prot, ob, meta: bool, mult=1.0):
        """Lista di (indice, quota, prezzo, tipo): tipo 'stop', 'limite' o 'mercato'. meta=True: metà all'obiettivo e resto che segue."""
        i0, lato, ent, mercato = e
        s = self.s
        stop0 = ent - lato * prot; obiettivo = ent + lato * ob
        fine = r.i12                                       # primo minuto dalle 12:00 (o il primo prezzo dopo)
        # minuto d'entrata: solo la protezione
        d = self.diff[i0] * mult
        if lato > 0 and self.l[i0] <= stop0: return [(i0, 1.0, min(stop0, mercato) * (1 - s), "stop")]
        if lato < 0 and self.h[i0] * (1 + d) >= stop0: return [(i0, 1.0, max(stop0, mercato) * (1 + s), "stop")]
        stop, quota, fatte = stop0, 1.0, []
        migliore = None
        for i in range(i0 + 1, fine):
            d = self.diff[i] * mult
            if meta and self.quarto[i] != self.quarto[i - 1] and quota < 1:
                a = slice(i0 + 1, i)                       # dall'entrata alla fine dell'ultima candela di 15 minuti
                migliore = self.h[a].max() if lato > 0 else (self.l[a] * (1 + self.diff[a] * mult)).min()
                stop = max(stop0, migliore - prot) if lato > 0 else min(stop0, migliore + prot)
            if lato > 0:
                if self.l[i] <= stop: return fatte + [(i, quota, min(stop, self.o[i]) * (1 - s), "stop")]
                preso = quota == 1 and self.h[i] >= obiettivo * (1 + d)
            else:
                if self.h[i] * (1 + d) >= stop: return fatte + [(i, quota, max(stop, self.o[i] * (1 + d)) * (1 + s), "stop")]
                preso = quota == 1 and self.l[i] * (1 + d) <= obiettivo * (1 - d)
            if preso:
                q = 0.5 if meta else 1.0
                fatte.append((i, q, obiettivo, "limite")); quota -= q
                if quota <= 0: return fatte
        if fine >= len(self.o): fine = len(self.o) - 1
        p = self.o[fine] * (1 - s) if lato > 0 else self.o[fine] * (1 + self.diff[fine] * mult) * (1 + s)
        return fatte + [(fine, quota, p, "mercato")]

    def operazioni(self, versione: str, mult=1.0, banche=False) -> pd.DataFrame:
        """Una riga per operazione; lordo, spese, interessi e netto in frazione del conto della coppia."""
        righe = []
        cal = dati.calendario()
        for r, finta, dist, prot, ob in self.segnali(versione == "C"):
            e = self.entrata(r, finta, dist, mult)
            if e is None: continue
            i0, lato, ent, _ = e
            us = self.uscite(r, e, prot, ob, versione != "B", mult)
            leva = min(0.005 * ent / prot, 4.0)
            finestra = self.forte | self.banche if banche else self.forte
            extra = lambda i: 2 * (self.diff[i] * mult + self.s) if finestra[i] else 0.0
            netto = -extra(i0); diff_ = 0.0; sc = self.s; piu = extra(i0); notti = 0.0
            if lato > 0: diff_ = self.diff[i0] * mult
            for i, q, p, tipo in us:
                netto += q * (lato * (p / ent - 1) - extra(i))
                piu += q * extra(i)
                if tipo != "limite": sc += q * self.s
                if lato < 0: diff_ += q * self.diff[i] * mult
            ultimo = max(u[0] for u in us)
            fine_g = (self.t[ultimo].tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
            if fine_g > r.g:
                g = pd.bdate_range(r.g, fine_g - pd.Timedelta(days=1))
                notti = float(spese.notte(self.nome, g, lato).sum())
                netto += notti
            j = min(int(cal.searchsorted(r.g)), len(cal) - 1)
            u = us[-1][0]; u1 = us[0][0] if len(us) > 1 else None
            lordo = netto - notti + diff_ + sc + piu
            righe.append((cal[j], self.nome, lato, self.t[i0], self.t[u1] if u1 is not None else pd.NaT, self.t[u], us[-1][3],
                          leva * lordo, leva * (diff_ + piu * self.diff[i0] / (self.diff[i0] + self.s)), leva * (sc + piu * self.s / (self.diff[i0] + self.s)),
                          leva * notti, leva * netto, netto / (prot / ent), lordo / (prot / ent), leva, fine_g > r.g))
        return pd.DataFrame(righe, columns="giorno coppia lato entrata_utc prima_uscita_utc uscita_utc ultima netto_x".split()[:0] + [
            "giorno", "coppia", "lato", "entrata_utc", "prima_uscita_utc", "uscita_utc", "ultima_uscita", "lordo", "differenza", "scarto", "interessi",
            "netto", "netto_R", "lordo_R", "leva", "notte"])
