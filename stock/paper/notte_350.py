"""Paper a tavolino della prova 350: la notte con il modello (176) con più somma quando il VIX è alto. Solo calcoli, nessun ordine.

Regola (stock/ricerca/prova_350/REGOLE.md, versione V0): gli stessi titoli, lo stesso modello e gli stessi orari della 176; cambia la somma. Ogni sera m = VIX della seduta
prima diviso la mediana di tutte le chiusure dal 2000 a quel giorno, mai sotto 1 né sopra 1,9; su ogni titolo m x 200 $ (conto da 10.000 $), quote intere, titoli fino a
198 $ (prezzo delle 15:45 x 1,01 al massimo 200 $). Spese: 0,0043 $ per azione per lato alle aste, tassa SEC, FINRA, prestito dei corti 3%. Come la 176, senza gli interessi sui contanti.
I titoli arrivano da notte_t5.decidi (`tavola`), una volta per notte, e si salvano in notte_350_titoli.csv; il conto si fa da quel file, così una notte senza il VIX si recupera il giorno dopo.
File: notte_350_titoli.csv, notte_350.csv (una riga per notte), paper_350.csv (la pagina, nella forma di paper_60_61.csv)."""
from __future__ import annotations

import io
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from stock.paper import ordine

QUI = Path(__file__).parent
F_TITOLI, F_NOTTI, F_PAGINA = QUI / "notte_350_titoli.csv", QUI / "notte_350.csv", QUI / "paper_350.csv"
LINEA = "350-notte-paura"
INIZIO = pd.Timestamp("2027-01-04")                       # prima chiusura: niente rendimenti prima (stock/VAULT.md)
URL_VIX = "https://cdn-api.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv"      # la stessa fonte di aggiorna.py
CONTO, N, FETTA, AZIONE, FINRA, FINRA_MAX, DEBITO, TETTO, M_MAX = 1e4, 25, 200.0, .0043, .000166, 8.30, .0675, 2.0, 1.9      # come prova_350/conto.py
VIX_VECCHIO = 5                                           # giorni di calendario: un VIX più vecchio non vale
COLONNE = ["g", "dopo", "sim", "lato", "P1", "ch", "y", "giorni"]


def leggi_vix() -> pd.Series:
    r = requests.get(URL_VIX, timeout=60)
    r.raise_for_status()
    d = pd.read_csv(io.StringIO(r.text))
    d["DATE"] = pd.to_datetime(d["DATE"], format="%m/%d/%Y")
    return pd.to_numeric(d.set_index("DATE").sort_index()["CLOSE"], errors="coerce").dropna()


def somma(vix: pd.Series, g: pd.Timestamp) -> tuple[float, pd.Timestamp]:
    """m della notte che parte la sera di g, con le sole chiusure del VIX prima di g."""
    v = vix[(vix.index >= "2000-01-01") & (vix.index < g)].dropna()
    if len(v) < 252 or (g - v.index[-1]).days > VIX_VECCHIO:
        raise ValueError(f"VIX non aggiornato per la notte del {g.date()}: ultimo {v.index[-1].date() if len(v) else 'nessuno'}")
    return float(np.clip(v.iloc[-1] / v.median(), 1, M_MAX)), v.index[-1]


def conto_notte(x: pd.DataFrame, m: float, sec: float, prestito: float) -> dict:
    """Una notte, titolo per titolo, come prova_350/conto.py (senza gli interessi sui contanti)."""
    P1, ch, y, lato, giorni = (x[c].to_numpy(float) for c in ("P1", "ch", "y", "lato", "giorni"))
    y = np.nan_to_num(y)
    q = np.floor(m * FETTA / (P1 * 1.01))
    lordo = float((q * ch).sum() / CONTO)
    if lordo > TETTO:
        q = np.floor(q * TETTO / lordo)
    v = q * ch
    r = lato * y - sec - np.where(lato < 0, prestito / 360 * giorni, 0)
    com = 2 * AZIONE * q + np.minimum(FINRA * q, FINRA_MAX)
    lunghi = float(v[lato > 0].sum())
    interessi = DEBITO / 360 * float(giorni[0]) * max(lunghi - CONTO, 0)
    return {"netto": float(((v * r - com).sum() - interessi) / CONTO), "spese": float((com.sum() + interessi) / CONTO), "investito": float(v.sum() / CONTO), "comprati": int((q[lato > 0] > 0).sum()),
            "venduti": int((q[lato < 0] > 0).sum())}


def titoli(W: pd.DataFrame, dopo: dict, posizioni) -> pd.DataFrame:
    """I 25 e 25 di ogni notte dalla tavola intera della sera, con il limite di prezzo della prova."""
    z = W[(W.P1 * 1.01 <= FETTA) & (W.g >= INIZIO)]
    if z.empty:
        return pd.DataFrame(columns=COLONNE)
    f = posizioni(z, z.V2, N)
    return f.assign(dopo=f.g.map(dopo))[COLONNE].sort_values(["g", "lato", "sim"])


def pagina(n: pd.DataFrame) -> pd.DataFrame:
    v = 100.0
    R = [dict(data=f"{INIZIO:%Y-%m-%d}", linea=LINEA, tipo="partenza", quota="lunghi=25|corti=25", lordo="", costi="", rendimento_netto="", valore="100.000000")]
    for r in n.sort_values("chiusura").itertuples():
        v *= 1 + r.netto
        R.append(dict(data=str(r.apertura)[:10], linea=LINEA, tipo="giorno", quota=f"somma={r.m:.3f}", lordo=f"{r.netto + r.spese:.8f}", costi=f"{r.spese:.8f}", rendimento_netto=f"{r.netto:.8f}", valore=f"{v:.6f}"))
    return pd.DataFrame(R)


def main(W: pd.DataFrame | None = None, dopo: dict | None = None, vix: pd.Series | None = None) -> None:
    """W e dopo: la tavola della sera e la seduta dopo di ogni notte, da notte_t5.main (None: nessuna notte nuova, si recuperano quelle rimaste)."""
    from stock.ricerca.prova_172 import prova as Q
    ordine.controlla({LINEA})
    vecchi = pd.read_csv(F_TITOLI, parse_dates=["g", "dopo"]) if F_TITOLI.exists() else pd.DataFrame(columns=COLONNE)
    if W is not None:
        t = titoli(W, dopo or {}, Q.posizioni)
        t = t[~t.g.isin(set(vecchi.g))]
        if len(t):
            t.to_csv(F_TITOLI, mode="a", header=not F_TITOLI.exists(), index=False, float_format="%.6f")
            vecchi = pd.read_csv(F_TITOLI, parse_dates=["g", "dopo"])
    fatte = pd.read_csv(F_NOTTI, parse_dates=["chiusura", "apertura"]) if F_NOTTI.exists() else pd.DataFrame(columns=["chiusura"])
    manca = [g for g in sorted(set(vecchi.g)) if g not in set(fatte.chiusura)]
    if manca:
        vix = leggi_vix() if vix is None else vix
        R = []
        for g in manca:
            x = vecchi[vecchi.g == g]
            m, giorno = somma(vix, g)
            R.append(dict(chiusura=g.date(), apertura=x.dopo.iloc[0].date(), m=m, vix_del=giorno.date(), **conto_notte(x, m, Q.SEC, Q.PRESTITO)))
        pd.DataFrame(R).to_csv(F_NOTTI, mode="a", header=not F_NOTTI.exists(), index=False, float_format="%.8f")
        print(pd.DataFrame(R).to_string())
    if manca or not F_PAGINA.exists():
        pagina(pd.read_csv(F_NOTTI) if F_NOTTI.exists() else pd.DataFrame(columns=["chiusura", "netto"])).to_csv(F_PAGINA, index=False)


if __name__ == "__main__":
    main()
