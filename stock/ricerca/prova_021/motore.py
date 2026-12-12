"""Prova 21: motore sulle azioni piccole (copia adattata di prova_018/fabbrica.py; i file della prova 18 non si toccano).
Differenze scritte nelle regole: universo 501-2000, minimo 300 ammessi, quota 5% o 10%, costi per fascia di rango, prestito per titolo,
quota non prestabile (seme 21), copertura con SPY. Tutto con dati fino alla chiusura di t; il guadagno parte da t+1."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from stock.ricerca import dati_comuni as dc, vault
from stock.ricerca.prova_018 import fabbrica as fb, segnali as sg
from stock.ricerca.prova_021.universo import rango_tutti

SEME = 21
MIN_AMMESSI = 300
MIN_STORIA = 63
LATI = np.array([0.0010, 0.0015, 0.0020])      # per fascia 0 (ranghi 501-1000, e i primi 500), 1 (1001-1500), 2 (1501-2000 e fuori)
COSTO_SPY = 0.0001
TASSA_SEC = fb.TASSA_SEC
PREST_FACILE, PREST_ALTRI = 0.03, 0.10
NON_PRESTABILE = 0.30
SALTO = fb.SALTO_ASSURDO
FILE_NUOVE = dc.DATI / "p21_giornalieri_nuove.csv.gz"


@dataclass
class Pann21:
    base: fb.Pannello                 # per i segnali (top100 tutto falso)
    fascia: np.ndarray                # int8 T x N: 0,1,2
    u: np.ndarray                     # T x N: numero uniforme (simbolo, mese), seme 21
    prestito: np.ndarray              # (N,) tasso annuo
    spy: np.ndarray                   # (T,) chiusura SPY riempita in avanti
    extra: dict = field(default_factory=dict)

    def ctx(self) -> dict:
        if not self.extra:
            Cf = self.base.Cf
            Cfp = np.vstack([np.full((1, Cf.shape[1]), np.nan), Cf[:-1]])
            dC = np.nan_to_num(Cf - Cfp)
            rend = np.nan_to_num(Cf / Cfp - 1)
            self.extra.update(Cn=np.nan_to_num(Cf), Cp=np.nan_to_num(Cfp), dC=dC, nosalti=np.where(np.abs(rend) > SALTO, 0.0, dC),
                              F=[self.fascia == i for i in range(3)])
        return self.extra


def uniforme(simbolo: str, mese: str) -> float:
    h = hashlib.md5(f"{SEME}|{simbolo}|{mese}".encode()).digest()
    return int.from_bytes(h[:8], "big") / 2.0 ** 64


def costruisci() -> Pann21:
    u = rango_tutti()
    piccole = u[u["rango"] >= 500]
    simboli = sorted(piccole["simbolo"].unique())
    cols = ["simbolo", "ora", "Open", "High", "Low", "Close", "Volume", "PrezzoMedio"]
    kw = dict(parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False, na_values={"PrezzoMedio": [""]})
    d500 = pd.read_csv(dc.DATI / "giornalieri_universo_500.csv.gz", usecols=cols, **kw)
    d500 = d500[d500["simbolo"].isin(set(simboli))]
    dn = pd.read_csv(FILE_NUOVE, usecols=cols, **kw)
    d = pd.concat([d500, dn]).drop_duplicates(["simbolo", "ora"])
    d["V"] = d["Volume"] * d["PrezzoMedio"].fillna(d["Close"])
    C = d.pivot(index="ora", columns="simbolo", values="Close").reindex(columns=simboli)
    O = d.pivot(index="ora", columns="simbolo", values="Open").reindex(index=C.index, columns=C.columns)
    V = d.pivot(index="ora", columns="simbolo", values="V").reindex(index=C.index, columns=C.columns)
    vault.controlla_serie(C)
    date = C.index
    mese = date.to_period("M").to_timestamp()
    amm_m = pd.crosstab(piccole["mese"], piccole["simbolo"]).reindex(columns=C.columns, fill_value=0).astype(bool)
    amm = amm_m.reindex(mese).fillna(False).to_numpy(bool)
    storia = C.notna().cumsum().shift(1).fillna(0).to_numpy() >= MIN_STORIA
    rango = u.pivot(index="mese", columns="simbolo", values="rango").reindex(columns=C.columns).reindex(mese).to_numpy(float)
    fascia = np.where(rango < 1000, 0, np.where(rango < 1500, 1, 2)).astype(np.int8)       # NaN (fuori dai primi 2000) -> fascia 2
    fascia = np.where(np.isnan(rango), 2, fascia).astype(np.int8)
    mesi = sorted(set(mese))
    um = pd.DataFrame({s: [uniforme(s, m.strftime("%Y-%m")) for m in mesi] for s in C.columns}, index=pd.DatetimeIndex(mesi))
    uu = um.reindex(mese).to_numpy(float)
    el = dc.elenco_titoli().set_index("simbolo")
    facile = np.array([bool(el["facile_prestito"].get(s, False)) and el["stato"].get(s, "inactive") == "active" for s in C.columns])
    prest = np.where(facile, PREST_FACILE, PREST_ALTRI)
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
    spy.index = spy.index.tz_localize(None).normalize()
    spyc = spy["Close"].reindex(date)
    base = fb.Pannello(date=date, simboli=C.columns.to_numpy(), O=O.to_numpy(float), C=C.to_numpy(float), V=V.to_numpy(float),
                       ammessi=amm & storia, top100=np.zeros(C.shape, bool), spy=spyc.to_numpy(float))
    return Pann21(base=base, fascia=fascia, u=uu, prestito=prest, spy=spyc.ffill().to_numpy(float))


# ----------------------------------------------------------------------------------------------- segnali nuovi
def amihud(K):
    def f(p):
        v = np.where(p.V > 0, p.V, np.nan)
        return sg._roll(np.abs(p.r()) / v, K, "mean")
    return f


def piccole(K):
    return lambda p: -sg._roll(p.V, K, "mean")


FUNZ = {
    "RIMB": lambda K: sg.rimbalzo(K),
    "TEND": lambda K, S: sg.tendenza(K, S),
    "NOTTE": lambda K: sg.notte(K),
    "NOTTEGIORNO": lambda K: sg.notte_meno_giorno(K),
    "VOLBASSA": lambda K: sg.vol_bassa(K),
    "LOTTERIA": lambda K: sg.lotteria(K),
    "ASIMM": lambda K: sg.asimmetria(K),
    "VOLINS": lambda K, num: sg.volume_insolito(num),
    "SALTO": lambda verso: sg.salto(-1 if verso == "rimbalzo" else +1),
    "DISTMAX": lambda K: sg.dal_massimo(K),
    "AMIHUD": amihud,
    "PICCOLE": piccole,
    "BETABASSO": lambda K: sg.beta_basso,
    "STAGIONE": lambda tipo: sg.stagione_mese,
    "COMBI": lambda parti: sg.combinazione,
}


def segnale(p21: Pann21, spec: dict) -> np.ndarray:
    par = {k: v for k, v in spec.items() if k not in ("famiglia", "nome", "segnale", "tenuta", "quota", "copertura")}
    return FUNZ[spec["segnale"]](**par)(p21.base)


# ----------------------------------------------------------------------------------------------- classifica e posizioni
def _rango(x_ok: np.ndarray, ok: np.ndarray, perm: np.ndarray) -> np.ndarray:
    """Rango crescente (0 = il piu' basso) fra gli `ok`; i non ok vanno in fondo. Parita' spezzate con ordine casuale a seme fisso."""
    T, N = x_ok.shape
    x = np.where(ok, x_ok, np.inf)[:, perm]
    ordine = np.argsort(x, axis=1, kind="stable")
    rango = np.empty_like(ordine)
    np.put_along_axis(rango, ordine, np.arange(N)[None, :].repeat(T, 0), axis=1)
    return rango[:, np.argsort(perm)]


@dataclass
class Classifica:
    ok: np.ndarray
    n: np.ndarray
    r_alto: np.ndarray      # rango fra tutti gli ok
    r_corto: np.ndarray     # rango fra gli ok prestabili
    ok_corto: np.ndarray


def classifica(sig: np.ndarray, p21: Pann21, non_prestabile: float = NON_PRESTABILE) -> Classifica:
    b = p21.base
    ok = b.ammessi & np.isfinite(sig) & np.isfinite(b.C)
    perm = np.random.default_rng(SEME).permutation(sig.shape[1])
    ok_c = ok & (p21.u >= non_prestabile)
    return Classifica(ok, ok.sum(1), _rango(sig, ok, perm), _rango(sig, ok_c, perm), ok_c)


def posizioni(cl: Classifica, p21: Pann21, quota: float, copertura: str):
    """P (T x N) azioni per unita' di capitale della cohorte di t; Pspy (T,) azioni di SPY (negative); prima = primo giorno con cohorte."""
    n = cl.n
    k = np.where(n >= MIN_AMMESSI, np.maximum(1, np.floor(quota * n)), 0).astype(int)
    lunghi = cl.ok & (cl.r_alto >= (n - k)[:, None]) & (k > 0)[:, None]
    kk = np.where(k > 0, k, 1)[:, None]
    C = p21.base.C
    Ci = np.where(np.isfinite(C), C, 1.0)
    if copertura == "pari":
        corti = cl.ok_corto & (cl.r_corto < k[:, None]) & (k > 0)[:, None]
        W = (lunghi * 0.5 - corti * 0.5) / kk
        Pspy = np.zeros(len(k))
    else:
        W = lunghi * 0.5 / kk
        Pspy = np.where(k > 0, -0.5 / p21.spy, 0.0)
    P = np.where(W != 0, W / Ci, 0.0)
    prima = np.flatnonzero(k > 0)
    return P, Pspy, (int(prima[0]) if len(prima) else None), k


# ----------------------------------------------------------------------------------------------- simulazione
def simula(P: np.ndarray, Pspy: np.ndarray, H: int, p21: Pann21, prima: int, aggiunta: float = 0.0) -> dict:
    cx = p21.ctx()
    b = p21.base
    S = fb.tenuta(P, H)
    Sp = np.vstack([np.zeros((1, S.shape[1])), S[:-1]])
    dS = S - Sp
    lordo_a = (Sp * cx["dC"]).sum(1)
    lordo_senza_salti_a = (Sp * cx["nosalti"]).sum(1)
    valore = np.abs(dS) * cx["Cn"]
    costi_f = [(valore * m).sum(1) * (LATI[i] + aggiunta) for i, m in enumerate(cx["F"])]
    sec = TASSA_SEC * (np.clip(-dS, 0, None) * cx["Cn"]).sum(1)
    corti_ieri = np.clip(-Sp, 0, None) * cx["Cp"]
    prestito = (corti_ieri @ p21.prestito) * b.giorni_di_calendario / 365.0
    # gamba SPY
    s = fb.tenuta(Pspy[:, None], H)[:, 0]
    sp = np.concatenate([[0.0], s[:-1]])
    pr = p21.spy
    prp = np.concatenate([[np.nan], pr[:-1]])
    lordo_spy = sp * np.nan_to_num(pr - prp)
    dsp = s - sp
    costo_spy = np.abs(dsp) * np.nan_to_num(pr) * COSTO_SPY
    sec_spy = TASSA_SEC * np.clip(-dsp, 0, None) * np.nan_to_num(pr)
    lordo = lordo_a + lordo_spy
    cf = sum(costi_f)
    costo_tot = cf + costo_spy + sec + sec_spy + prestito
    da = prima + H
    idx = b.date

    def serie(x):
        return pd.Series(x, index=idx).iloc[da:]
    return {"netta": serie(lordo - costo_tot), "senza_costi": serie(lordo - sec - sec_spy),
            "netta_senza_salti": serie(lordo_senza_salti_a + lordo_spy - costo_tot), "costi": serie(costo_tot), "lordo": serie(lordo),
            "esposizione": serie(np.abs(S * cx["Cn"]).sum(1) + np.abs(s) * np.nan_to_num(pr)),
            "scambio": serie(valore.sum(1) + np.abs(dsp) * np.nan_to_num(pr)),
            "c_f0": serie(costi_f[0]), "c_f1": serie(costi_f[1]), "c_f2": serie(costi_f[2]), "c_spy": serie(costo_spy),
            "c_sec": serie(sec + sec_spy), "c_prestito": serie(prestito)}
