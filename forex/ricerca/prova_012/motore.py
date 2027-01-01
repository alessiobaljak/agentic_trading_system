"""Prova 012: segnali e operazioni di ogni coppia. Uso: python3 -m forex.ricerca.prova_012.motore segnali|tutto"""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE

OUT = Path(__file__).parents[1] / "dati" / "p012"
NY = "America/New_York"
FINESTRE = {"sydney": ("Australia/Sydney", 11, 30), "londra0930": ("Europe/London", 9, 30), "londra0700": ("Europe/London", 7, 0), "newyork": ("America/New_York", 8, 30)}
ORARI_TRE = [(NY, 8, 30), (NY, 10, 0), (NY, 14, 0), ("Europe/London", 7, 0), ("Europe/London", 9, 30), ("Europe/Berlin", 13, 45), ("Europe/Berlin", 14, 15)]
CAMBIO_LONDRA = pd.Timestamp("2020-04-01")


def utc(giorni, fuso, h, m):
    return (pd.DatetimeIndex(giorni) + pd.Timedelta(hours=h, minutes=m)).tz_localize(fuso).tz_convert("UTC").tz_localize(None)


def segnali(coppia, m):
    """Una riga per (giorno di scambio, finestra) con candela forte almeno 3 volte la mediana."""
    locali = pd.date_range("2016-01-01", "2025-01-01")
    idx = m.index.values; o = m["o"].values; c = m["c"].values; out = []
    for nome, (fuso, h, mi) in FINESTRE.items():
        inizio = utc(locali, fuso, h, mi)
        a = idx.searchsorted(inizio.values); b = idx.searchsorted((inizio + pd.Timedelta(minutes=15)).values)
        ok = (b - a) >= 10
        d = pd.DataFrame({"locale": locali[ok], "inizio": inizio[ok], "o": o[a[ok]], "c": c[b[ok] - 1]})
        d["corpo"] = (d.c - d.o).abs()
        d["mediana"] = d.corpo.rolling(60, min_periods=40).median().shift(1)
        d["giorno"] = (d.inizio.dt.tz_localize("UTC").dt.tz_convert(NY).dt.tz_localize(None) + pd.Timedelta(hours=7)).dt.normalize()
        if nome == "londra0930": d = d[d.locale < CAMBIO_LONDRA]
        if nome == "londra0700": d = d[d.locale >= CAMBIO_LONDRA]
        d = d[d.giorno <= pd.Timestamp("2024-12-31")]
        d = d[(d.corpo >= 3 * d.mediana) & (d.corpo / d.o >= 4 * spese.differenza(coppia, d.inizio))].copy()
        d["finestra"] = nome; d["lato"] = np.sign(d.c - d.o).astype(int); d["forza"] = d.corpo / d.mediana
        out.append(d)
    return pd.concat(out).sort_values("inizio").reset_index(drop=True)


def per_tre(t):
    for fuso, h, m in ORARI_TRE:
        loc = t.tz_localize("UTC").tz_convert(fuso)
        if abs((loc.hour - h) * 60 + loc.minute - m) <= 5: return True
    return False


def prezzo_ordine(base, compra, d, sc, t, differenza_nel_prezzo=True):
    """Prezzo eseguito: chi compra paga la differenza; entro 5 minuti da un dato si aggiungono due differenze e due scarti."""
    tre = per_tre(t); sct = sc * (3 if tre else 1); extra = 2 * d if tre else 0.0
    if compra: return base * (1 + (d if differenza_nel_prezzo else 0.0)) * (1 + extra) * (1 + sct)
    return base * (1 - extra) * (1 - sct)


class Coppia:
    def __init__(self, coppia):
        self.nome = coppia; m = dati.minuti(coppia); self.m = m
        self.idx = m.index.values; self.o, self.h, self.l, self.c = (m[x].values for x in "ohlc")
        self.diff = spese.differenza(coppia, m.index); self.sc = spese.scarto(coppia)

    def operazione(self, s, protetta, molt=1):
        """s = riga di segnali(). None se manca il prezzo di entrata."""
        fine = s.inizio + pd.Timedelta(minutes=15)
        i = self.idx.searchsorted(fine.to_datetime64())
        if i >= len(self.idx) or self.idx[i] > (fine + pd.Timedelta(minutes=5)).to_datetime64(): return None
        alle16 = utc([s.giorno], NY, 16, 0)[0]; alle17 = utc([s.giorno], NY, 17, 0)[0]
        j = self.idx.searchsorted(alle16.to_datetime64()); mancante = j >= len(self.idx)
        if mancante: j = len(self.idx) - 1
        lato = int(s.lato); sc = self.sc; livello = s.o; te = pd.Timestamp(self.idx[i])
        entrata = prezzo_ordine(self.o[i], lato > 0, self.diff[i] * molt, sc, te)
        fermata = False
        if protetta:
            if lato > 0: tocco = np.flatnonzero(self.l[i:j] <= livello)
            else: tocco = np.flatnonzero(self.h[i:j] * (1 + self.diff[i:j] * molt) >= livello)
            if len(tocco):
                k = i + tocco[0]; fermata = True; tu = pd.Timestamp(self.idx[k]); d = self.diff[k] * molt
                if lato > 0:
                    base = min(self.o[k], livello); lordo_u = base
                    uscita = prezzo_ordine(base, False, d, sc, tu)
                elif self.o[k] * (1 + d) >= livello:
                    lordo_u = self.o[k]; uscita = prezzo_ordine(self.o[k], True, d, sc, tu)
                else:
                    lordo_u = livello / (1 + d); uscita = prezzo_ordine(livello, True, d, sc, tu, differenza_nel_prezzo=False)
        if not fermata:
            tu = pd.Timestamp(self.idx[j]); lordo_u = self.c[j] if mancante else self.o[j]
            uscita = prezzo_ordine(lordo_u, lato < 0, self.diff[j] * molt, sc, tu)
        netto = lato * (uscita / entrata - 1); lordo = lato * (lordo_u / self.o[i] - 1)
        notte = lira = valore = 0.0; giorno_u = s.giorno
        if tu > alle17:
            giorno_u = (tu.tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
            notti = pd.date_range(s.giorno, giorno_u - pd.Timedelta(days=1))
            if len(notti):
                notte = float(spese.notte(self.nome, notti, lato).sum())
                if self.nome in ("USDTRY", "EURTRY") and lato > 0:
                    lira = -0.20 / 360 * float((np.where(notti.dayofweek == (3 if self.nome == "USDTRY" else 2), 3, 1) * (notti.dayofweek < 5)).sum())
            z = self.idx.searchsorted(alle17.to_datetime64()) - 1
            segno = self.c[z] if lato > 0 else self.c[z] * (1 + self.diff[z] * molt)
            valore = lato * (segno / entrata - 1)
        return {"coppia": self.nome, "giorno": s.giorno, "giorno_uscita": giorno_u, "finestra": s.finestra, "lato": lato, "entrata": te, "uscita": tu,
                "fermata": fermata, "lordo": lordo, "prezzo": netto, "notte": notte, "lira": lira, "valore17": valore, "senza_uscita": mancante and not fermata}


def lavora(coppia):
    p = Coppia(coppia); s = segnali(coppia, p.m); righe = []
    for ver, k, prot in (("A", 3, True), ("B", 5, True), ("C", 3, False)):
        primi = s[s.forza >= k].drop_duplicates("giorno")
        for r in primi.itertuples():
            for molt in (1, 2):
                op = p.operazione(r, prot, molt)
                if op is None:
                    if molt == 1: righe.append({"coppia": coppia, "versione": ver, "molt": 0, "giorno": r.giorno, "finestra": r.finestra})
                    continue
                op.update(versione=ver, molt=molt); righe.append(op)
    pd.DataFrame(righe).to_parquet(OUT / f"op_{coppia}.parquet")
    return coppia


def conta(coppia):
    s = segnali(coppia, dati.minuti(coppia)); s["coppia"] = coppia
    s[["coppia", "giorno", "inizio", "finestra", "lato", "forza", "o"]].to_parquet(OUT / f"segnali_{coppia}.parquet")
    return coppia


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with Pool(2) as pool: list(pool.imap_unordered(conta if sys.argv[1] == "segnali" else lavora, TUTTE))
    print("fatto", len(TUTTE))
