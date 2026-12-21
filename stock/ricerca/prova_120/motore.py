"""Prova 120: pannello di serie, pesi mensili e miscela a leva (contabilità della 118: `prova_118.prova.rendimento`, riscritta in forma vettoriale
con le stesse formule). Legge solo dati già dentro `serie.py`. Seme 120."""
import math

import numpy as np
import pandas as pd

from stock.ricerca.prova_118 import prova as P118

GIORNI = 252
DEBITO, COSTO_CAMBIO, LIM = P118.DEBITO, P118.COSTO_CAMBIO, 2.0
MIN_STORIA, TETTO, FINESTRA = 126, 0.25, 252


class Pannello:
    """serie = dict nome -> dict(raw=Series nel formato del file, tipo, pos=Series|None). cal = giorni della miscela; c = contanti sul calendario (anche storia)."""

    def __init__(self, serie, cal, c_storia, spy_storia, comp_fn):
        self.cal = pd.DatetimeIndex(cal)
        self.nomi = list(serie)
        self.c = c_storia.reindex(self.cal)
        T, N = len(self.cal), len(self.nomi)
        self.conto, self.cassa, self.lunga, self.lorda, self.ins = (np.zeros((T, N)) for _ in range(5))
        self.first, self.last, self.exc = {}, {}, {}
        for j, n in enumerate(self.nomi):
            d = serie[n]; s = d["raw"].dropna()
            k = comp_fn(n, s, self.cal, self.c, d["tipo"], d.get("pos"))
            self.conto[:, j], self.cassa[:, j], self.lunga[:, j], self.lorda[:, j], self.ins[:, j] = (k[x].to_numpy(float) for x in ("conto", "cassa", "lunga", "lorda", "inside"))
            self.first[n], self.last[n] = s.index.min(), s.index.max()
            cs = c_storia.reindex(s.index).fillna(0.0)
            self.exc[n] = s if d["tipo"] == "E" else s - cs
        # giorni di ribilancio: primo giorno di borsa di ogni mese
        ym = self.cal.year * 100 + self.cal.month
        self.reb = np.flatnonzero(np.r_[True, ym[1:] != ym[:-1]])
        self.fine = np.r_[self.reb[1:], T]
        R = len(self.reb)
        self.sigma, self.storia = np.full((R, N), np.nan), np.zeros((R, N), int)
        self.membro = np.zeros((R, N), bool); self.legacy = np.zeros((R, N), bool)
        for r, i in enumerate(self.reb):
            D = self.cal[i]
            for j, n in enumerate(self.nomi):
                v = self.exc[n][self.exc[n].index < D].tail(FINESTRA)
                self.storia[r, j] = len(v)
                if len(v) >= 2:
                    self.sigma[r, j] = float(v.std(ddof=1))
                ended = self.last[n] < D
                leg = self.first[n] <= self.cal[0]          # già nata quando parte la miscela (la 13 il primo giorno)
                self.legacy[r, j] = leg
                self.membro[r, j] = (not ended) and (leg or len(v) >= MIN_STORIA)
        # volatilità dello SPY a 252 giorni fino al giorno prima (storia intera)
        se = (spy_storia - c_storia.reindex(spy_storia.index).fillna(0.0)).dropna()
        self.sig_spy = se.rolling(FINESTRA).std().shift(1).reindex(self.cal).to_numpy(float)
        self.cap_scatti = 0; self.cap_mesi = 0

    # ------------------------------------------------------------------ pesi
    def pesi(self, tipo, sel=None, caso=None):
        """Matrice (ribilanci x serie) dei pesi bersaglio. sel = indici delle serie ammesse; caso = vettore Dirichlet (pesi a caso)."""
        R, N = self.membro.shape
        sel_m = np.zeros(N, bool); sel_m[list(range(N)) if sel is None else sel] = True
        W = np.zeros((R, N)); scatti = 0
        for r in range(R):
            m = self.membro[r] & sel_m
            if not m.any():
                raise ValueError("nessuna serie in miscela")
            if tipo == "uguali":
                W[r, m] = 1 / m.sum()
            elif tipo == "caso":
                w = caso * m; W[r] = w / w.sum()
            else:
                ok = m & (self.storia[r] >= MIN_STORIA) & (self.sigma[r] > 0)
                inv = np.zeros(N)
                inv[ok] = 1 / np.maximum(self.sigma[r][ok], 1e-6)
                altri = m & ~ok
                inv[altri] = inv[ok].mean() if ok.any() else 1.0   # meno di 126 giorni (già nate): peso pari alla media degli altri, prima del tetto
                w = inv / inv.sum()
                w, cap = _tetto(w, m)
                if cap:
                    scatti += 1
                    self.cap_mesi += int(cap)
                W[r] = w
        self.cap_scatti = scatti
        return W

    # ------------------------------------------------------------------ miscela
    def simula(self, W, leva, L_fissa=2.0):
        T, N = self.conto.shape
        rb, cas, lun, lor, ins = (np.zeros(T) for _ in range(5))
        peso = np.zeros((T, N))
        for r, (a, b) in enumerate(zip(self.reb, self.fine)):
            G = np.cumprod(1 + self.conto[a:b], axis=0)
            Gp = np.vstack([np.ones(N), G[:-1]])
            wt = W[r] * Gp; wt = wt / wt.sum(1)[:, None]
            peso[a:b] = wt
            rb[a:b] = (wt * self.conto[a:b]).sum(1); cas[a:b] = (wt * self.cassa[a:b]).sum(1); lun[a:b] = (wt * self.lunga[a:b]).sum(1)
            lor[a:b] = (wt * self.lorda[a:b]).sum(1); ins[a:b] = (wt * self.ins[a:b]).sum(1)
        c = self.c.to_numpy(float)
        if leva == "vol":
            sm = pd.Series(rb - c).rolling(FINESTRA, min_periods=60).std().shift(1).to_numpy(float)
            with np.errstate(divide="ignore", invalid="ignore"):
                L = self.sig_spy / sm
            L = np.where(np.isfinite(L), L, np.where(sm == 0, 2.0, 1.0)); L[:60] = 1.0
            L = np.clip(L, 0.0, LIM)
        elif leva == "fissa":
            L = np.full(T, L_fissa)
        else:
            L = np.ones(T)
        taglio = (lor * L > LIM + 1e-12)
        L = np.where(taglio, LIM / np.maximum(lor, 1e-12), L)
        Lp = np.r_[L[0], L[:-1]]
        gc = np.r_[1, np.diff(self.cal.values).astype("timedelta64[D]").astype(int)].astype(float)
        debito = DEBITO * gc * np.maximum(0.0, L * lun - 1.0)
        camb = np.abs(L - Lp) * COSTO_CAMBIO
        x = L * (rb + ins - cas) + cas - debito - camb
        return {"x": x, "L": L, "rb": rb, "lorda": lor, "lunga": lun, "debito": debito, "cambio": camb, "tagliati": int(taglio.sum()), "peso": peso}


def _tetto(w, m):
    """Tetto 25% per serie: il resto ridistribuito in proporzione alle altre. Restituisce (pesi, numero di serie che hanno toccato il tetto)."""
    w = w.copy(); toccate = np.zeros(len(w), bool)
    for _ in range(50):
        sopra = (w > TETTO + 1e-12) & m
        if not sopra.any():
            break
        toccate |= sopra
        extra = (w[sopra] - TETTO).sum(); w[sopra] = TETTO
        libere = m & ~toccate
        if not libere.any():
            break
        w[libere] += extra * w[libere] / w[libere].sum()
    return w, int(toccate.sum())


def misure_veloci(x, c):
    x = np.asarray(x, float); c = np.asarray(c, float)
    e = x - c; sd = e.std(ddof=1)
    return (float(e.mean() / sd * math.sqrt(GIORNI)) if sd > 0 else 0.0), float(np.prod(1 + x) ** (GIORNI / len(x)) - 1)
