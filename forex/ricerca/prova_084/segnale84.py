"""Il segnale: quanto si è mossa ogni valuta nei passi di 5 minuti in cui le offerte dell'euro-dollaro erano poche, sottili e distanti."""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca.prova_084.motore84 import PASSI_ORA, a_ora, mercato, offerta, tempo

GAMBE = {"EUR": ("EURUSD", 1), "GBP": ("GBPUSD", 1), "AUD": ("AUDUSD", 1), "NZD": ("NZDUSD", 1), "JPY": ("USDJPY", -1), "CHF": ("USDCHF", -1), "CAD": ("USDCAD", -1)}
SETTE = list(GAMBE)


def voto(nome: str = "EURUSD", lisc: int = 6, giorni: int = 20) -> np.ndarray:
    """Voto di liquidità da 0 a 1: media dei posti (negli ultimi 20 giorni) di numero di cambi, quantità offerta e differenza stretta, lisciati su mezz'ora. NaN se mancano le offerte."""
    o = offerta(nome); n = o["n"].clip(lower=1); v = (np.log(n), np.log((o["qan"] + o["qvn"]).clip(lower=1e-6) / n), -np.log((o["dmn"] / n).clip(lower=1e-7)))
    return sum(x.rolling(lisc, min_periods=1).mean().rolling(288 * giorni, min_periods=288 * 5).rank(pct=True) for x in v).to_numpy() / 3


def peso(v: np.ndarray, centro: float = .2, largo: float = .03) -> np.ndarray: return np.nan_to_num(1 / (1 + np.exp((v - centro) / largo)))


def passi() -> np.ndarray:
    """Movimento di ogni valuta contro il dollaro in ogni passo di 5 minuti; il salto del fine settimana (e dei buchi oltre un'ora) non entra."""
    return np.stack([np.clip(np.nan_to_num(np.diff(mercato(c)[1], prepend=np.nan)), -.03, .03) * s for c, s in GAMBE.values()], 1)


def mossa(w: np.ndarray, ora: float, ore: float) -> np.ndarray:
    """Somma dei passi pesati nelle ultime `ore` di mercato, meno la media delle otto valute (dollaro compreso)."""
    i = a_ora(ora); k = np.maximum(i, int(ore * PASSI_ORA)); cs = np.cumsum(passi() * w[:, None], 0); m = cs[k] - cs[k - int(ore * PASSI_ORA)]; m[i < 0] = 0; return m - m.sum(1, keepdims=True) / 8


def scala(m: np.ndarray, taglio: float = 3, giorni: int = 60) -> np.ndarray: return np.clip(np.nan_to_num(m / np.sqrt(pd.DataFrame(m ** 2).rolling(giorni, min_periods=20).mean().shift(1).to_numpy())), -taglio, taglio)


def volatilita(ora: float, giorni: int = 60) -> np.ndarray:
    """Movimento tipico da un giorno all'altro alla stessa ora, ultimi 60 giorni già finiti."""
    i = a_ora(ora); x = np.stack([np.where(i >= 0, mercato(c)[1][np.maximum(i, 0)], np.nan) for c, _ in GAMBE.values()], 1); r = pd.DataFrame(x).ffill().diff(); return np.sqrt((r ** 2).rolling(giorni, min_periods=20).mean().shift(1)).to_numpy()


def ci_sono(nome: str, ora: float) -> np.ndarray:
    """Vero se nelle ultime 24 ore di mercato almeno metà dei passi ha offerte: altrimenti la ricetta chiude tutto e aspetta."""
    i = a_ora(ora); c = np.cumsum(offerta(nome)["n"].notna().to_numpy()); k = np.maximum(i, 288); return (i >= 0) & (c[k] - c[k - 288] >= 144)


def quote(valute: list, rischio: float, ora: float = 19, ore: float = 72, w: np.ndarray | None = None) -> np.ndarray:
    """Quota del conto per valuta contro il dollaro: contro il movimento poco liquido, a rischio uguale."""
    w = peso(voto()) if w is None else w; z = -scala(mossa(w, ora, ore)); vol = volatilita(ora); J = [SETTE.index(v) for v in valute]; x = np.nan_to_num(z * rischio / vol / np.sqrt(len(valute)))[:, J]; x[~ci_sono("EURUSD", ora)] = 0; return x


def voto_medio(v: np.ndarray, giorni: int = 20) -> np.ndarray:
    """Il voto medio degli ultimi 20 giorni (fino a ieri) per lo stesso passo del giorno di New York."""
    g, _ = tempo(); ny = g.tz_localize("UTC").tz_convert("America/New_York"); gg = (ny.tz_localize(None) + pd.Timedelta(hours=7)).normalize(); s = np.asarray((ny.hour * 60 + ny.minute - 1020) % 1440) // 5
    t = pd.DataFrame({"v": v, "s": s, "g": gg}).pivot_table(index="g", columns="s", values="v"); m = t.rolling(giorni, min_periods=5).mean().shift(1)
    r, c = m.index.get_indexer(gg), m.columns.get_indexer(s); return np.where((r >= 0) & (c >= 0), m.to_numpy()[r, c], np.nan)      # un giorno senza voti non prende niente (mai l'ultima riga)


def tre_voti() -> np.ndarray:
    """Media di tre pesi: voto di oggi dell'euro (soglia 0,20), voto di oggi della sterlina (0,25), voto medio dell'euro a quell'ora negli ultimi 20 giorni (0,25)."""
    e = voto("EURUSD"); return (peso(e, .2) + peso(voto("GBPUSD"), .25) + peso(voto_medio(e), .25)) / 3


def punti(w: np.ndarray, ora: float = 19, memorie=(48, 72)) -> np.ndarray: return -sum(scala(mossa(w, ora, o)) for o in memorie) / len(memorie)


def in_quote(z: np.ndarray, valute: list, rischio: float, ora: float = 19, servono=("EURUSD", "GBPUSD")) -> np.ndarray:
    """Dai punti (giorno, sette valute) alle quote del conto a rischio uguale; zero se le offerte mancano."""
    J = [SETTE.index(v) for v in valute]; x = np.nan_to_num(z * rischio / volatilita(ora) / np.sqrt(len(valute)))[:, J]; 
    for n in servono: x[~ci_sono(n, ora)] = 0
    return x


CASA = {"EUR": (2, 12), "GBP": (3, 12), "AUD": (17, 2), "NZD": (16, 0), "JPY": (19, 3), "CHF": (2, 12), "CAD": (7, 17)}      # ore di New York in cui il mercato di casa è aperto


def fuori_casa() -> np.ndarray:
    """1 nei passi in cui il mercato di casa della valuta è chiuso (giorno, sette valute)."""
    ny = tempo()[0].tz_localize("UTC").tz_convert("America/New_York"); h = np.asarray(ny.hour + ny.minute / 60)
    return np.stack([~(((h >= a) & (h < c)) if a < c else ((h >= a) | (h < c))) for a, c in CASA.values()], 1).astype(float)


def mossa_per_valuta(W: np.ndarray, ora: float, ore: float) -> np.ndarray:
    """Come `mossa`, ma ogni valuta ha i suoi pesi: prima si toglie in ogni passo la media delle otto, poi si sommano i passi pesati."""
    i = a_ora(ora); k = np.maximum(i, int(ore * PASSI_ORA)); d = passi(); cs = np.cumsum((d - d.sum(1, keepdims=True) / 8) * W, 0); m = cs[k] - cs[k - int(ore * PASSI_ORA)]; m[i < 0] = 0; return m


def punti_per_valuta(W: np.ndarray, ora: float = 19, memorie=(48, 72)) -> np.ndarray: return -sum(scala(mossa_per_valuta(W, ora, o)) for o in memorie) / len(memorie)
