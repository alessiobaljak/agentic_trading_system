"""La fabbrica dei segnali fra azioni (prova 18, 12 dicembre 2026): motore vettoriale su matrici giorni x titoli.

Riusabile per le griglie future: basta un segnale (matrice giorni x titoli, calcolata solo con dati fino alla chiusura del giorno t)
e una tenuta H. Il motore:
  * mette in classifica i titoli ammessi di ogni giorno, compra il 10% piu' alto e vende il 10% piu' basso (pesi uguali, 0,5 per lato);
  * entra alla chiusura di t, tiene H giorni con portafogli sovrapposti (1/H del capitale entra ogni giorno), esce alla chiusura di t+H;
  * guadagna dal giorno t+1 (mai sulla barra del segnale), costi sul valore cambiato (compensando i titoli che escono ed entrano insieme);
  * titoli usciti dalla borsa: si tiene l'ultima chiusura (rendimento zero da li').

Uso:
    pann = Pannello.da_dati()
    P = posizioni(segnale, pann)            # quote per capitale: azioni da tenere per ogni cohorte (T x N)
    r = simula(P, H, pann)                  # serie giornaliere (netta, senza costi, sensibilita' senza salti > 100%)
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

QUOTA = 0.10            # il 10% piu' alto e il 10% piu' basso
MIN_AMMESSI = 50        # sotto questo numero di titoli ammessi con segnale non si opera
MIN_STORIA = 63         # giorni di prezzi prima di t per essere ammessi
SEME = 18
COSTO_TOP100, COSTO_ALTRE = 0.0002, 0.0005   # per lato, sul valore cambiato
TASSA_SEC = 0.0000206                        # sul valore venduto
PRESTITO = 0.03                              # l'anno, sul valore dei corti di ieri (giorni di calendario / 365)
SALTO_ASSURDO = 1.0                          # sensibilita': un rendimento di un titolo in un giorno sopra 100% si azzera


@dataclass
class Pannello:
    date: pd.DatetimeIndex
    simboli: np.ndarray
    O: np.ndarray            # apertura (T x N), NaN dove manca
    C: np.ndarray            # chiusura
    V: np.ndarray            # volume x prezzo medio (dollari)
    ammessi: np.ndarray      # bool: nell'universo del mese di t e almeno 63 chiusure prima di t
    top100: np.ndarray       # bool: fra i 100 piu' scambiati dell'universo del mese (costo basso)
    spy: np.ndarray          # chiusura SPY (T,), NaN dove manca
    extra: dict = field(default_factory=dict)

    @property
    def T(self) -> int:
        return len(self.date)

    @property
    def Cf(self) -> np.ndarray:
        """Chiusure riempite in avanti (l'ultima disponibile): per le uscite dalla borsa."""
        if "Cf" not in self.extra:
            self.extra["Cf"] = pd.DataFrame(self.C).ffill().to_numpy()
        return self.extra["Cf"]

    @property
    def giorni_di_calendario(self) -> np.ndarray:
        """Giorni di calendario passati dal giorno di borsa precedente (la prima riga: 1)."""
        d = self.date.to_numpy("datetime64[D]").astype(np.int64)
        return np.concatenate([[1], np.diff(d)]).astype(float)

    def r(self) -> np.ndarray:
        """Rendimento da chiusura a chiusura (NaN se manca una delle due chiusure)."""
        out = np.full_like(self.C, np.nan)
        out[1:] = self.C[1:] / self.C[:-1] - 1
        return out

    @staticmethod
    def da_dati(n: int = 500) -> "Pannello":
        from stock.ricerca import dati_comuni as dc, vault

        d = dc.giornalieri_universo(n)
        d["V"] = d["Volume"] * d["PrezzoMedio"].fillna(d["Close"])
        C = d.pivot(index="ora", columns="simbolo", values="Close")
        O = d.pivot(index="ora", columns="simbolo", values="Open").reindex(index=C.index, columns=C.columns)
        V = d.pivot(index="ora", columns="simbolo", values="V").reindex(index=C.index, columns=C.columns)
        vault.controlla_serie(C)
        date = C.index
        u = dc.universo_mensile(n)
        u = u.reset_index(drop=True)
        u = u.assign(pos=u.groupby("mese").cumcount())
        mese = date.to_period("M").to_timestamp()
        amm_m = pd.crosstab(u["mese"], u["simbolo"]).reindex(columns=C.columns, fill_value=0).astype(bool)
        top_m = pd.crosstab(u.loc[u["pos"] < 100, "mese"], u.loc[u["pos"] < 100, "simbolo"]).reindex(
            index=amm_m.index, columns=C.columns, fill_value=0).astype(bool)
        amm = amm_m.reindex(mese).fillna(False).to_numpy(bool)
        top = top_m.reindex(mese).fillna(False).to_numpy(bool)
        storia = C.notna().cumsum().shift(1).fillna(0).to_numpy() >= MIN_STORIA     # chiusure valide prima di t
        spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
        spy.index = spy.index.tz_localize(None).normalize()
        return Pannello(date=date, simboli=C.columns.to_numpy(), O=O.to_numpy(float), C=C.to_numpy(float), V=V.to_numpy(float),
                        ammessi=amm & storia, top100=top & amm, spy=spy["Close"].reindex(date).to_numpy(float))


# ---------------------------------------------------------------------------------------------------- posizioni
def classifica(segnale: np.ndarray, pann: Pannello, quota: float = QUOTA, min_ammessi: int = MIN_AMMESSI, seme: int = SEME):
    """(lunghi, corti, k, n): matrici bool T x N dei titoli comprati e venduti, il numero k per lato e quello degli ammessi con segnale.
    Parita' spezzate con un ordine casuale a seme fisso. Righe con meno di `min_ammessi` titoli: nessuna posizione."""
    ok = pann.ammessi & np.isfinite(segnale) & np.isfinite(pann.C)
    T, N = segnale.shape
    perm = np.random.default_rng(seme).permutation(N)
    x = np.where(ok, segnale, np.inf)[:, perm]
    ordine = np.argsort(x, axis=1, kind="stable")
    rango = np.empty_like(ordine)
    np.put_along_axis(rango, ordine, np.arange(N)[None, :].repeat(T, 0), axis=1)
    rango = rango[:, np.argsort(perm)]
    n = ok.sum(1)
    k = np.where(n >= min_ammessi, np.maximum(1, np.floor(quota * n)), 0).astype(int)
    lunghi = ok & (rango >= (n - k)[:, None]) & (k > 0)[:, None]
    corti = ok & (rango < k[:, None]) & (k > 0)[:, None]
    return lunghi, corti, k, n


def posizioni(segnale: np.ndarray, pann: Pannello, **kw) -> tuple[np.ndarray, int | None]:
    """P (T x N): azioni per unita' di capitale della cohorte formata alla chiusura di t (lunghe positive, corte negative; 0,5 per lato).
    Restituisce anche l'indice del primo giorno con posizioni (None se non c'e')."""
    lunghi, corti, k, _ = classifica(segnale, pann, **kw)
    kk = np.where(k > 0, k, 1)[:, None]
    W = (lunghi * 0.5 - corti * 0.5) / kk
    P = np.where(W != 0, W / np.where(np.isfinite(pann.C), pann.C, 1.0), 0.0)
    prima = np.flatnonzero(k > 0)
    return P, (int(prima[0]) if len(prima) else None)


# ---------------------------------------------------------------------------------------------------- simulazione
def tenuta(P: np.ndarray, H: int) -> np.ndarray:
    """S[u] = azioni tenute dopo la chiusura di u = media delle H cohorti formate in u-H+1 .. u (ognuna pesa 1/H)."""
    S = np.zeros_like(P)
    for h in range(H):
        S[h:] += P[:P.shape[0] - h] if h else P
    return S / H


def simula(P: np.ndarray, H: int, pann: Pannello, prima: int | None, costi_top100: np.ndarray | None = None) -> dict:
    """Serie giornaliere (T,) a capitale 1, valide dal giorno `prima + H` (portafoglio pieno). Il guadagno del giorno u e' quello delle
    azioni tenute dopo la chiusura di u-1: il segnale e la cohorte di u non guadagnano nulla il giorno u."""
    T = P.shape[0]
    Cf = pann.Cf
    S = tenuta(P, H)
    Sp = np.vstack([np.zeros((1, S.shape[1])), S[:-1]])                 # posizione tenuta ieri
    Cfp = np.vstack([np.full((1, Cf.shape[1]), np.nan), Cf[:-1]])
    dC = np.nan_to_num(Cf - Cfp)                                         # nessun guadagno dove manca la chiusura di ieri
    lordo = (Sp * dC).sum(1)
    rend = np.nan_to_num(Cf / Cfp - 1)
    lordo_senza_salti = (Sp * np.where(np.abs(rend) > SALTO_ASSURDO, 0.0, dC)).sum(1)
    dS = S - Sp
    valore = np.abs(dS) * np.nan_to_num(Cf)
    lato = np.where(pann.top100 if costi_top100 is None else costi_top100, COSTO_TOP100, COSTO_ALTRE)
    costo = (valore * lato).sum(1)
    sec = TASSA_SEC * (np.clip(-dS, 0, None) * np.nan_to_num(Cf)).sum(1)
    corti_ieri = (np.clip(-Sp, 0, None) * np.nan_to_num(Cfp)).sum(1)
    prestito = PRESTITO * pann.giorni_di_calendario / 365.0 * corti_ieri
    da = None if prima is None else prima + H
    idx = pann.date
    def serie(x):
        s = pd.Series(x, index=idx)
        return s if da is None else s.iloc[da:]
    return {"netta": serie(lordo - costo - sec - prestito), "senza_costi": serie(lordo - sec),
            "netta_senza_salti": serie(lordo_senza_salti - costo - sec - prestito),
            "costi": serie(costo + sec + prestito), "lordo": serie(lordo),
            "esposizione": serie(np.abs(S * np.nan_to_num(Cf)).sum(1)), "scambio": serie(valore.sum(1))}


# ---------------------------------------------------------------------------------------------------- finestre
def _roll(x: np.ndarray, K: int, f: str, **kw) -> np.ndarray:
    return getattr(pd.DataFrame(x).rolling(K, min_periods=K), f)(**kw).to_numpy()


def _pulisci(x: np.ndarray) -> np.ndarray:
    return np.where(np.isfinite(x), x, np.nan)


def _giorni_dopo(x: np.ndarray, S: int) -> np.ndarray:
    """x spostato indietro di S righe (riga t vede la riga t-S)."""
    if S == 0:
        return x
    out = np.full_like(x, np.nan)
    out[S:] = x[:-S]
    return out
