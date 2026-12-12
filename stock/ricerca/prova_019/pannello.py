"""Prova 19: dal giorno-per-giorno scaricato al pannello delle righe operative (strumento-giorno), con le grandezze comuni.
Regole di lettura: VERIFICA.md (B6). Il pannello si salva in stock/ricerca/dati/p19_pannello.npz (non in git).
    from stock.ricerca.prova_019.pannello import carica
    P = carica()
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from stock.ricerca import dati_comuni as dc, vault
from stock.ricerca.prova_019 import scarica as sc

FILE = dc.DATI / "p19_pannello.npz"
MIN_BARRE = 380       # barre vere dello SPY perche' il giorno sia una seduta completa (calendario)
MIN_BARRE_STRUMENTO = 195   # barre vere dello strumento (meta' seduta): sotto, il giorno di quello strumento non opera (VERIFICA B6bis)
FINESTRA = 20
MIN_GIORNI = 15
INIZIO_GIORNI = pd.Timestamp("2016-02-01")
FONDI3 = ["SPY", "QQQ", "IWM"]


def _carica_grezzo():
    u = dc.universo_mensile(500)
    top = {m: set(x["simbolo"].iloc[:sc.N_AZIONI]) for m, x in u.groupby("mese")}
    spy = dc.barre_alpaca("SPY", "1Day", sc.INIZIO, sc.FINE)
    cal_tutti = vault.taglia(spy).index.tz_localize(None).normalize()
    blocchi, giorni, nomi_all, sym_all = [], [], [], []
    for g in cal_tutti:
        f = sc.file_giorno(g)
        if not f.exists():
            continue
        z = np.load(f)
        s = list(z["simboli"])
        blocchi.append((g, s, z["barre"], z["quante"]))
    # calendario = sedute complete dello SPY
    cal = [g for g, s, b, q in blocchi if q[s.index("SPY")] >= MIN_BARRE]
    cal_idx = {g: i for i, g in enumerate(cal)}
    simboli = sorted({x for _, s, _, _ in blocchi for x in s})
    sym_idx = {x: i for i, x in enumerate(simboli)}
    B, SY, DY, Q = [], [], [], []
    for g, s, b, q in blocchi:
        if g not in cal_idx:
            continue
        B.append(b)
        SY += [sym_idx[x] for x in s]
        DY += [cal_idx[g]] * len(s)
        Q.append(q)
    B = np.concatenate(B).astype(np.float32)
    return B, np.array(SY), np.array(DY), np.concatenate(Q), cal, simboli, top


def costruisci() -> None:
    B, SY, DY, Q, cal, simboli, top = _carica_grezzo()
    N, nd, ns = len(B), len(cal), len(simboli)
    ordine = np.lexsort((DY, SY))
    B, SY, DY, Q = B[ordine], SY[ordine], DY[ordine], Q[ordine]
    rowidx = -np.ones((ns, nd), np.int64)
    rowidx[SY, DY] = np.arange(N)
    valida = Q >= MIN_BARRE_STRUMENTO
    ar = np.arange(390)
    # ---- riempimento delle barre mancanti (VERIFICA B6)
    C = B[:, :, 3].copy()
    def ffill(M):
        idx = np.where(np.isnan(M), 0, ar)
        np.maximum.accumulate(idx, axis=1, out=idx)
        out = np.take_along_axis(M, idx, axis=1)
        return out
    Cf = ffill(C)
    for _ in range(3):      # barre iniziali mancanti: chiusura dell'ultima barra del giorno prima (stesso strumento)
        manca = np.isnan(Cf[:, 0])
        if not manca.any():
            break
        prev = np.where(DY > 0, rowidx[SY, np.maximum(DY - 1, 0)], -1)
        ok = manca & (prev >= 0)
        C2 = C.copy()
        C2[ok, 0] = np.where(np.isnan(Cf[prev[ok], 389]), np.nan, Cf[prev[ok], 389])
        C = C2
        Cf = ffill(C)
    valida &= ~np.isnan(Cf).any(axis=1)
    Cfull = Cf
    Op, Hi, Lo = B[:, :, 0].copy(), B[:, :, 1].copy(), B[:, :, 2].copy()
    mancano = np.isnan(B[:, :, 3])
    Op[mancano] = Cfull[mancano]; Hi[mancano] = Cfull[mancano]; Lo[mancano] = Cfull[mancano]
    Vo = np.nan_to_num(B[:, :, 4], nan=0.0).astype(np.float32)
    VW = B[:, :, 5].copy(); VW[mancano] = Cfull[mancano]
    VW = np.where(np.isnan(VW), Cfull, VW)
    del B
    Op = np.where(np.isnan(Op), Cfull, Op)
    # ---- medie a 20 sedute complete prima (U e volume normale)
    rng = np.where(valida, (Hi.max(1) - Lo.min(1)) / Op[:, 0], np.nan)
    somma_r = np.zeros(N); n_r = np.zeros(N)
    somma_v = np.zeros((N, 390), np.float32); n_v = np.zeros(N)
    for lag in range(1, FINESTRA + 1):
        p = np.where(DY - lag >= 0, rowidx[SY, np.maximum(DY - lag, 0)], -1)
        ok = (p >= 0)
        ok[ok] = valida[p[ok]]
        pp = np.where(ok, p, 0)
        somma_r += np.where(ok, rng[pp], 0.0); n_r += ok
        somma_v += np.where(ok[:, None], Vo[pp], 0.0); n_v += ok
    U = np.where(n_r >= MIN_GIORNI, somma_r / np.maximum(n_r, 1), np.nan)
    NV = np.where((n_v >= MIN_GIORNI)[:, None], somma_v / np.maximum(n_v, 1)[:, None], np.nan).astype(np.float32)
    # ---- ieri e l'altro ieri
    def giorno_prima(k):
        p = np.where(DY - k >= 0, rowidx[SY, np.maximum(DY - k, 0)], -1)
        ok = p >= 0
        ok[ok] = valida[p[ok]]
        return np.where(ok, p, -1)
    p1, p2 = giorno_prima(1), giorno_prima(2)
    PDH = np.where(p1 >= 0, Hi[np.maximum(p1, 0)].max(1), np.nan)
    PDL = np.where(p1 >= 0, Lo[np.maximum(p1, 0)].min(1), np.nan)
    PDC = np.where(p1 >= 0, Cfull[np.maximum(p1, 0), 389], np.nan)
    PDC2 = np.where((p1 >= 0) & (p2 >= 0), Cfull[np.maximum(p2, 0), 389], np.nan)
    g = Op[:, 0] / PDC - 1
    # ---- universo del giorno
    date = pd.DatetimeIndex(cal)
    mese = date.to_period("M").to_timestamp()
    in_uni = np.zeros(N, bool)
    nomi = np.array(simboli)
    fondo = np.isin(nomi[SY], FONDI3)
    mesi_unici = {m: top.get(m, set()) for m in set(mese)}
    nome_riga = nomi[SY]
    mese_riga = mese[DY]
    for m, ins in mesi_unici.items():
        sel = (mese_riga == m)
        in_uni[sel] = np.isin(nome_riga[sel], list(ins))
    in_uni |= fondo
    op = valida & np.isfinite(U) & np.isfinite(g) & in_uni & (date[DY] >= INIZIO_GIORNI)
    sel = np.flatnonzero(op)
    np.savez(FILE, O=Op[sel], H=Hi[sel], L=Lo[sel], C=Cfull[sel], V=Vo[sel], VW=VW[sel].astype(np.float32), NV=NV[sel],
             U=U[sel], g=g[sel], PDH=PDH[sel], PDL=PDL[sel], PDC=PDC[sel], PDC2=PDC2[sel], sym=SY[sel], day=DY[sel], simboli=nomi,
             date=np.array(date.strftime("%Y-%m-%d")).astype("U10"), quante=Q[sel], fondo=fondo[sel], b0=mancano[sel, 0],
             n_scartate_valida=np.array([int((~valida).sum()), N]))


def carica() -> "Pannello":
    if not FILE.exists():
        costruisci()
    z = np.load(FILE, allow_pickle=False)
    return Pannello(z)


class Pannello:
    def __init__(self, z):
        for k in ("O", "H", "L", "C", "V", "VW", "NV"):
            setattr(self, k, z[k])
        for k in ("U", "g", "PDH", "PDL", "PDC", "PDC2", "sym", "day", "fondo", "quante", "b0"):
            setattr(self, k, z[k])
        self.simboli = z["simboli"]
        self.date = pd.DatetimeIndex(z["date"])
        self.n = len(self.O)
        self.nome = self.simboli[self.sym]
        self.spy = self.nome == "SPY"
        self.azione = ~self.fondo
        nd = len(self.date)
        self.nd = nd
        self.Nu = np.bincount(self.day, minlength=nd).astype(float)          # strumenti operativi del giorno
        self.n_azioni = np.bincount(self.day, weights=self.azione, minlength=nd)
        self.riga_spy = -np.ones(nd, np.int64)
        self.riga_spy[self.day[self.spy]] = np.flatnonzero(self.spy)
        self.giorni_ok = np.flatnonzero(self.Nu > 0)
        self._cache = {}

    # ---- matrici derivate (calcolate una volta)
    def _c(self, k, f):
        if k not in self._cache:
            self._cache[k] = f()
        return self._cache[k]

    @property
    def cumV(self):
        return self._c("cumV", lambda: np.cumsum(self.V, axis=1, dtype=np.float64))

    @property
    def cumNV(self):
        return self._c("cumNV", lambda: np.cumsum(np.nan_to_num(self.NV, nan=0.0), axis=1, dtype=np.float64))

    @property
    def vwap(self):
        def f():
            pv = np.cumsum(self.VW.astype(np.float64) * self.V, axis=1)
            cv = self.cumV
            return np.where(cv > 0, pv / np.maximum(cv, 1e-9), self.C)
        return self._c("vwap", f)

    def rho(self, a, b):
        """Volume delle barre a..b (compresi) diviso il volume normale delle stesse barre. a, b: interi o vettori (n,). NaN dove manca il volume normale."""
        n = self.n
        a = np.broadcast_to(np.asarray(a), (n,)).astype(int); b = np.broadcast_to(np.asarray(b), (n,)).astype(int)
        r = np.arange(n)
        cv = self._c("cvp", lambda: np.concatenate([np.zeros((n, 1)), self.cumV], axis=1))
        cn = self._c("cnp", lambda: np.concatenate([np.zeros((n, 1)), self.cumNV], axis=1))
        num = cv[r, b + 1] - cv[r, a]
        den = cn[r, b + 1] - cn[r, a]
        ok = (den > 0) & np.isfinite(self.NV[r, a])
        return np.where(ok, num / np.where(den > 0, den, 1), np.nan)

    def rend_finestra(self, L):
        """(n,390): rendimento delle ultime L barre al tempo k: chiusura k-1 / apertura k-L - 1; NaN per k < L."""
        def f():
            out = np.full((self.n, 390), np.nan, np.float32)
            out[:, L:] = self.C[:, L - 1:389] / self.O[:, :390 - L] - 1
            return out
        return self._c(("rend", L), f)
