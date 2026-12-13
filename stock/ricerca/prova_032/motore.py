"""Prova 32: pannello dei prezzi, selezione degli eventi per variante e simulazione. Regole: REGOLE.md; letture: VERIFICA.md.
Tutto passa da `vault`: nessun giorno dopo il 31 dicembre 2024."""
from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import dati_comuni as dc, vault

SEME = 32
PESO, MAX_APERTI = 0.05, 20            # 5% a titolo; oltre 20 titoli aperti i pesi si riducono in proporzione
COSTO_TOP100, COSTO_500, COSTO_FUORI = 0.0002, 0.0005, 0.0010   # per lato (REGOLE.md; il fuori-500 e' una stima)
COSTO_SPY, TASSA_SEC = 0.0001, 0.0000206
PRESTITO_TITOLO, PRESTITO_SPY = 0.03, 0.003   # l'anno, sul valore venduto allo scoperto (giorni di calendario / 365)
PREZZO_MIN, DOLLARI_MIN = 5.0, 2_000_000.0
INIZIO_DATI, INIZIO_SERIE = "2015-01-01", pd.Timestamp("2016-01-04")
FINESTRA_COSTI = "15:59:50"
COSTI_FASCIA = Path(__file__).resolve().parents[1] / "prova_030" / "risultati" / "costi_per_fascia.csv"
SENZA_BARRE = dc.DATI / "p32_simboli_senza_barre.txt"


# ---------------------------------------------------------------------------------------------------- dati
def barre_di(simbolo: str, adj: str) -> pd.DataFrame:
    """Barre giornaliere di Alpaca per un simbolo (cache dei caricatori comuni); pausa fra le chiamate vere."""
    t0 = time.time()
    d = dc.barre_alpaca(simbolo, "1Day", INIZIO_DATI, "2024-12-31", adj)
    if time.time() - t0 > 0.1:
        time.sleep(0.12)
    return d


def senza_barre() -> set:
    return set(SENZA_BARRE.read_text().split()) if SENZA_BARRE.exists() else set()


def scarica_simboli(simboli: list[str]) -> dict:
    """Scarica (se manca) le barre aggiustate e non aggiustate di ogni simbolo. Restituisce i simboli senza dati."""
    nessuna = senza_barre()
    nuovi = []
    for s in simboli:
        if s in nessuna:
            continue
        try:
            a = barre_di(s, "all")
            if a is None or len(a) == 0:
                nuovi.append(s)
                continue
            barre_di(s, "raw")
        except Exception as ex:   # simbolo rifiutato da Alpaca: si conta, non si ripete
            nuovi.append(s)
    if nuovi:
        with SENZA_BARRE.open("a") as f:
            f.write("\n".join(nuovi) + "\n")
    return {s: True for s in senza_barre() if s in set(simboli)}


@dataclass
class Pannello:
    date: pd.DatetimeIndex
    simboli: np.ndarray
    AJ: np.ndarray            # chiusura aggiustata (NaN prima della quotazione)
    RAW: np.ndarray           # chiusura non aggiustata
    DOLL: np.ndarray          # media a 20 sedute dei dollari scambiati (valore noto alla chiusura del giorno)
    R: np.ndarray             # rendimento giornaliero aggiustato (0 dove manca il prezzo: tiene l'ultima chiusura)
    RANGO: np.ndarray         # rango mensile nelle 500 (NaN = fuori)
    spy: np.ndarray
    R_spy: np.ndarray
    cal: np.ndarray           # giorni di calendario dal giorno prima
    i0: int                   # indice del 4 gennaio 2016

    @property
    def costo_stima(self) -> np.ndarray:
        return np.where(np.isnan(self.RANGO), COSTO_FUORI, np.where(self.RANGO <= 100, COSTO_TOP100, COSTO_500))

    def costo_misurato(self) -> np.ndarray:
        """Seconda lettura: costo per lato misurato dalla prova 30 per fascia di rango e anno (finestra 15:59:50); fuori 500 = 0,10%."""
        c = pd.read_csv(COSTI_FASCIA)
        c = c[c["finestra"] == FINESTRA_COSTI]
        tab = {(f, int(a)): v for f, a, v in zip(c["fascia"], c["anno"], c["costo_per_lato"])}
        anni = self.date.year.to_numpy()
        out = np.full(self.RANGO.shape, COSTO_FUORI)
        for (fascia, anno), v in tab.items():
            lo, hi = [int(x) for x in fascia.replace("rango ", "").split("-")]
            out = np.where((anni[:, None] == anno) & (self.RANGO >= lo) & (self.RANGO <= hi), v, out)
        for anno in set(anni) - {a for _, a in tab}:       # 2015 (solo storico): stima
            m = anni[:, None] == anno
            out = np.where(m & ~np.isnan(self.RANGO), self.costo_stima, out)
        return out


def pannello(simboli: list[str]) -> Pannello:
    spy = dc.barre_alpaca("SPY", "1Day", INIZIO_DATI, "2024-12-31", "all")
    spy.index = spy.index.tz_localize(None).normalize()
    date = spy.index
    vault.controlla_serie(pd.Series(0, index=date))
    nessuna = senza_barre()
    usabili = [s for s in simboli if s not in nessuna]
    aj, raw, doll = {}, {}, {}
    for s in usabili:
        a, r = barre_di(s, "all"), barre_di(s, "raw")
        if len(a) == 0 or len(r) == 0:
            continue
        for d in (a, r):
            d.index = d.index.tz_localize(None).normalize()
        a, r = a[~a.index.duplicated()], r[~r.index.duplicated()]
        aj[s] = a["Close"].reindex(date)
        raw[s] = r["Close"].reindex(date)
        v = (r["Close"] * r["Volume"]).reindex(date)
        primo = v.first_valid_index()
        v = v.fillna(0.0) if primo is not None else v
        if primo is not None:
            v[v.index < primo] = np.nan
        doll[s] = v.rolling(20, min_periods=20).mean()
    cols = sorted(aj)
    AJ = pd.DataFrame(aj)[cols]
    AJf = AJ.ffill()
    R = (AJf / AJf.shift(1) - 1).fillna(0.0)
    RAW = pd.DataFrame(raw)[cols]
    DOLL = pd.DataFrame(doll)[cols]
    # rango mensile nelle 500
    u = dc.universo_mensile(500).reset_index(drop=True)
    u = u.assign(rango=u.groupby("mese").cumcount() + 1)
    rk = u.pivot(index="mese", columns="simbolo", values="rango").reindex(columns=cols)
    mese = date.to_period("M").to_timestamp()
    RANGO = rk.reindex(mese).to_numpy(float)
    spy_c = spy["Close"].astype(float)
    cal = np.r_[1, np.diff(date.values).astype("timedelta64[D]").astype(int)]
    return Pannello(date=date, simboli=np.array(cols), AJ=AJ.to_numpy(float), RAW=RAW.to_numpy(float), DOLL=DOLL.to_numpy(float),
                    R=R.to_numpy(float), RANGO=RANGO, spy=spy_c.to_numpy(float), R_spy=(spy_c / spy_c.shift(1) - 1).fillna(0.0).to_numpy(float),
                    cal=cal, i0=int(date.searchsorted(INIZIO_SERIE)))


# ---------------------------------------------------------------------------------------------------- eventi con indici
def prepara_eventi(ev: pd.DataFrame, P: Pannello, ritardo: int = 1, stretto: bool = True) -> tuple[pd.DataFrame, dict]:
    """Aggiunge a ogni evento: f (primo giorno di borsa DOPO il deposito; con stretto=False dal giorno stesso), e = f + ritardo (ordine),
    colonna del simbolo e le condizioni del segnale. Restituisce anche il conto degli esclusi per motivo."""
    date = P.date
    col = {s: j for j, s in enumerate(P.simboli)}
    e = ev.copy()
    e["f"] = date.searchsorted(e["depositato"].values, side="right" if stretto else "left")
    e["e"] = e["f"] + ritardo
    e["j"] = e["ticker"].map(col).fillna(-1).astype(int)
    T = len(date)
    esclusi = {"fuori_periodo_prima_2016": 0, "oltre_la_fine": 0, "simbolo_senza_prezzi": 0, "prezzo_sotto_5": 0, "dollari_sotto_2_milioni": 0,
               "senza_prezzo_all_ingresso": 0}
    # Alpaca ha barre giornaliere solo dal 4/1/2016 (il file del 2015 e' uguale a quello del 2016): gli eventi depositati prima del 2/1/2016
    # non hanno prezzi (servono solo come storico dei membri, senza rendimento): niente f = 0 per sbaglio
    e["valido_dato"] = (e["j"] >= 0) & (e["f"] < T) & (e["e"] < T - 1) & (e["depositato"] >= pd.Timestamp("2016-01-02"))
    j = e["j"].clip(lower=0).to_numpy()
    fi = e["f"].clip(upper=T - 1).to_numpy()
    ei = e["e"].clip(upper=T - 1).to_numpy()
    aj_f, raw_f, doll_f, aj_e = P.AJ[fi, j], P.RAW[fi, j], P.DOLL[fi, j], P.AJ[ei, j]
    e["prezzi_ok"] = e["valido_dato"] & np.isfinite(aj_f) & np.isfinite(raw_f) & np.isfinite(aj_e)
    e["filtro_ok"] = e["prezzi_ok"] & (raw_f >= PREZZO_MIN) & (doll_f >= DOLLARI_MIN)
    e["in_periodo"] = e["depositato"] >= pd.Timestamp("2016-01-02")
    # conti di esclusione (solo eventi del periodo)
    p = e["in_periodo"]
    esclusi["fuori_periodo_prima_2016"] = int((~p).sum())
    esclusi["oltre_la_fine"] = int((p & (e["j"] >= 0) & ~((e["f"] < T) & (e["e"] < T - 1))).sum())
    esclusi["simbolo_senza_prezzi"] = int((p & (e["j"] < 0)).sum() + (p & e["valido_dato"] & ~np.isfinite(aj_f)).sum())
    esclusi["senza_prezzo_all_ingresso"] = int((p & e["valido_dato"] & np.isfinite(aj_f) & np.isfinite(raw_f) & ~np.isfinite(aj_e)).sum())
    esclusi["prezzo_sotto_5"] = int((p & e["prezzi_ok"] & (raw_f < PREZZO_MIN)).sum())
    esclusi["dollari_sotto_2_milioni"] = int((p & e["prezzi_ok"] & (raw_f >= PREZZO_MIN) & ~(doll_f >= DOLLARI_MIN)).sum())
    return e, esclusi


def eccesso_63(e: pd.DataFrame, P: Pannello) -> np.ndarray:
    """Rendimento aggiustato del titolo meno quello dello SPY da e a e+63 (NaN se il dato non c'e'). Noto alla chiusura e+63."""
    T = len(P.date)
    j = e["j"].clip(lower=0).to_numpy()
    a = e["e"].to_numpy()
    b = a + 63
    ok = (e["j"].to_numpy() >= 0) & (b < T)
    aa, bb = np.where(ok, a, 0), np.where(ok, b, 0)
    AJf = pd.DataFrame(P.AJ).ffill().to_numpy()
    r_t = AJf[bb, j] / AJf[aa, j] - 1
    r_s = P.spy[bb] / P.spy[aa] - 1
    return np.where(ok, r_t - r_s, np.nan)


# ---------------------------------------------------------------------------------------------------- selezione per variante
def seleziona(v: dict, e: pd.DataFrame, P: Pannello) -> pd.DataFrame:
    """Eventi che aprono posizioni per la variante v (griglia.py). Tutti con filtro_ok e depositati dal 2/1/2016."""
    fam, filtro = v["famiglia"][0], v["filtro"]
    base = e[e["in_periodo"] & e["filtro_ok"]]
    acq, ven = base[base["tipo"] == "P"], base[base["tipo"] == "S"]
    if fam == "A":
        if filtro == "tutti":
            return acq
        if filtro == "importo_da_15001":
            return acq[acq["importo"] >= 15001]
        if filtro == "importo_da_50001":
            return acq[acq["importo"] >= 50001]
        if filtro == "solo_membro":
            return acq[acq["solo_membro"]]
    if fam == "C":
        return ven if filtro == "tutte" else ven[ven["importo"] >= 50001]
    if fam == "B":
        return gruppo(base, e)
    if fam == "E":
        return buon_passato(base, e, P)
    raise ValueError(f"famiglia senza dato o sconosciuta: {v['nome']}")


def gruppo(base: pd.DataFrame, e: pd.DataFrame, finestra: int = 30) -> pd.DataFrame:
    """B: l'acquisto entra se un ALTRO membro ha comprato lo stesso titolo con f nelle 30 sedute prima (o lo stesso giorno, ma prima in ordine).
    Gli acquisti dell'altro membro contano se hanno dati (prezzi_ok), anche se non passano i filtri di prezzo e volume."""
    tutti = e[(e["tipo"] == "P") & e["prezzi_ok"]].sort_values(["f", "depositato", "doc_id"])
    tutti = tutti.assign(ordine=np.arange(len(tutti)))
    per_titolo = {t: g for t, g in tutti.groupby("ticker")}
    scelti = []
    for i, r in base[base["tipo"] == "P"].iterrows():
        g = per_titolo.get(r["ticker"])
        if g is None:
            continue
        o = tutti.loc[i, "ordine"] if i in tutti.index else None
        if o is None:
            continue
        prima = g[(g["membro"] != r["membro"]) & (g["f"] >= r["f"] - finestra) & ((g["f"] < r["f"]) | ((g["f"] == r["f"]) & (g["ordine"] < o)))]
        if len(prima):
            scelti.append(i)
    return base.loc[scelti]


def buon_passato(base: pd.DataFrame, e: pd.DataFrame, P: Pannello, minimi: int = 10, mesi: int = 24) -> pd.DataFrame:
    """E: acquisti di un membro con almeno 10 acquisti pubblicati negli ultimi 24 mesi il cui rendimento in eccesso a 63 sedute e' GIA' noto alla
    chiusura del segnale (e_j + 63 <= f) e con media > 0."""
    acq = e[(e["tipo"] == "P") & e["prezzi_ok"]].copy()
    acq["ecc"] = eccesso_63(acq, P)
    date = P.date
    scelti = []
    for membro, g in acq.groupby("membro"):
        fj, ej, ecc = g["f"].to_numpy(), g["e"].to_numpy(), g["ecc"].to_numpy()
        sel = base.loc[base.index.intersection(g.index)]
        sel = sel[sel["tipo"] == "P"]
        for i, r in sel.iterrows():
            lo = date.searchsorted(date[r["f"]] - pd.DateOffset(months=mesi))
            m = (fj >= lo) & (ej + 63 <= r["f"]) & np.isfinite(ecc)
            if m.sum() >= minimi and ecc[m].mean() > 0:
                scelti.append(i)
    return base.loc[scelti]


# ---------------------------------------------------------------------------------------------------- simulazione
def attive(sel: pd.DataFrame, H: int, forma: tuple) -> np.ndarray:
    """Matrice T x N: True nei giorni in cui il titolo e' in tenuta (dopo la chiusura del giorno). Ingresso alla chiusura di e, uscita alla
    chiusura di e+H: tenuto dopo le chiusure e .. e+H-1. Nuovo evento in tenuta: l'orologio riparte (unione degli intervalli)."""
    A = np.zeros(forma, bool)
    for e_, j in zip(sel["e"].to_numpy(), sel["j"].to_numpy()):
        A[e_:e_ + H, j] = True
    return A


def simula(sel: pd.DataFrame, H: int, lato: int, P: Pannello, costo: np.ndarray | None = None) -> dict:
    """lato +1: compra il titolo e vende lo SPY; -1: vende il titolo e compra lo SPY. Capitale 1. Serie dal 4/1/2016."""
    costo = P.costo_stima if costo is None else costo
    A = attive(sel, H, P.R.shape)
    A[-1, :] = False                   # posizioni aperte al 31/12/2024: chiuse a quella chiusura
    n_aperti = A.sum(1)
    w = np.where(n_aperti > 0, PESO * np.minimum(1.0, MAX_APERTI / np.maximum(n_aperti, 1)), 0.0)
    W = A * w[:, None]
    X = lato * W                       # pesi con segno sul titolo, dopo la chiusura di u
    Y = -lato * W.sum(1)               # peso con segno sullo SPY
    Xp, Yp = np.vstack([np.zeros((1, X.shape[1])), X[:-1]]), np.r_[0.0, Y[:-1]]
    lordo = (Xp * P.R).sum(1) + Yp * P.R_spy
    dX, dY = X - Xp, Y - Yp
    c_tit = (np.abs(dX) * costo).sum(1)
    c_spy = np.abs(dY) * COSTO_SPY
    sec = TASSA_SEC * (np.clip(-dX, 0, None).sum(1) + np.clip(-dY, 0, None))
    prestito = (PRESTITO_TITOLO * np.clip(-Xp, 0, None).sum(1) + PRESTITO_SPY * np.clip(-Yp, 0, None)) * P.cal / 365.0
    i0 = P.i0
    s = lambda x: pd.Series(x[i0:], index=P.date[i0:])
    return {"netta": s(lordo - c_tit - c_spy - sec - prestito), "senza_costi": s(lordo - sec), "costi": s(c_tit + c_spy + sec + prestito),
            "lordo": s(lordo), "esposizione": s(np.abs(X).sum(1) + np.abs(Y)), "n_aperti": s(n_aperti.astype(float))}
