"""Ricerca: utilita' comuni ai tentativi (banco salvato, volatilita', pesi a rischio fisso, gruppi)."""
import pickle, numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_083.base import TMP
from forex.ricerca.prova_083.lab import Lab, stat, tab
SC = "EURSEK EURNOK USDSEK USDNOK".split(); CE = "EURPLN EURHUF EURCZK USDPLN USDHUF USDCZK".split(); EM = "USDMXN USDZAR USDTRY EURTRY ZARJPY".split(); AS = "USDSGD SGDJPY".split()
AREA = SC + CE + EM + AS; CASA = "EURSEK EURNOK EURPLN EURHUF EURCZK USDMXN USDZAR USDTRY USDSGD".split()


def lab(ora=11) -> Lab:
    f = TMP / f"lab_{ora}_{ar.FINE.year}.pkl"
    if f.exists(): return pickle.loads(f.read_bytes())
    L = Lab(ora); f.write_bytes(pickle.dumps(L)); return L


def ritorni(L) -> pd.DataFrame:
    """Rendimenti giornalieri da chiusura a chiusura (17:00), logaritmici; puliti sopra il 15%."""
    return np.log(L.C).diff().clip(-.15, .15)


def volat(L, n=60) -> pd.DataFrame:
    """Volatilita' al giorno nota la sera prima."""
    r = ritorni(L); return np.sqrt((r ** 2).ewm(span=n, min_periods=20).mean()).shift(1).clip(lower=.0008)


def rischio(L, S: pd.DataFrame, meta=.10, n=90, tetto=5.0, tetto_coppia=None, ogni=1) -> pd.DataFrame:
    """S = segnali in unita' di rischio (gia' noti alla chiusura di ieri). Pesi = S/volatilita', poi tutto il conto portato alla volatilita' 'meta' con la covarianza passata, somma dei pesi al massimo 'tetto'."""
    v = volat(L).reindex(columns=S.columns); w = (S / v / 16.12 * .10).fillna(0.0); r = ritorni(L).reindex(columns=S.columns).fillna(0).to_numpy(); W = w.to_numpy().copy(); k = S.shape[1]; cov = np.eye(k) * 1e-5; a = 2 / (n + 1); out = np.zeros_like(W)
    for i in range(1, len(W)):
        cov = (1 - a) * cov + a * np.outer(r[i - 1], r[i - 1]); x = W[i]
        if i < 40 or not x.any(): continue
        if ogni > 1 and i % ogni and out[i - 1].any(): out[i] = out[i - 1]; continue
        s = np.sqrt(x @ cov @ x) * 16.12; x = x * (meta / max(s, 1e-4))
        if tetto_coppia: x = np.clip(x, -tetto_coppia, tetto_coppia)
        g = np.abs(x).sum(); out[i] = x * min(1, tetto / g) if g > 0 else 0
    return pd.DataFrame(out, S.index, S.columns)


def esito(L, W, costo=1.0) -> dict:
    """Riga di tabella: prima delle spese (solo prezzo), interessi e differenza in punti l'anno, poi il netto."""
    r, lo, nt, sp = L.conto(W, costo, pezzi=True); n = len(r) / 260; g = lo.sum(axis=1)
    return {"lordoSh": round(g.mean() / (g.std() + 1e-12) * 16.12, 2), "lordo": round(g.sum() / n * 100, 1), "inter": round(nt.sum().sum() / n * 100, 1), "spesa": round(sp.sum().sum() / n * 100, 1), "leva": round(W.loc["2016":].abs().sum(axis=1).mean(), 1), **stat(r)}


def tabella(L, d: dict, costo=1.0) -> str: return pd.DataFrame({k: esito(L, w, costo) for k, w in d.items()}).T.to_string()
