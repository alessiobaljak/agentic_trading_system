"""Punteggio settimanale per valuta e pesi voluti per coppia (regole della prova 070). Non legge prezzi."""
from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca.coppie import INCROCI, PRINCIPALI, TUTTE

QUI = Path("/home/user/agentic_trading_system/forex/ricerca/prova_070")
D = Path("/home/user/agentic_trading_system/forex/ricerca/dati/p070/tmp")
VALUTE = "USD EUR GBP JPY CHF AUD NZD CAD SEK NOK".split()
GRUPPO_AB = ["EURUSD", "GBPUSD", "AUDUSD", "NZDUSD", "USDJPY", "USDCHF", "USDCAD", "USDSEK", "USDNOK"]
GRUPPO_C = PRINCIPALI + INCROCI + ["USDSEK", "USDNOK", "EURSEK", "EURNOK"]
FINESTRE = {"A": (91, 365, 1, 4), "B": (28, 119, 1, 2)}      # giorni recenti, fine dei vecchi (esclusa), minimo recenti, minimo vecchi
LUNEDI = pd.date_range("2016-01-04", "2024-12-30", freq="W-MON")


def toni() -> pd.DataFrame:
    t = pd.read_csv(D / "toni.csv", parse_dates=["data", "disp"])
    return t[t["punti"] >= 3]


def punteggi(lunedi, finestre) -> pd.DataFrame:
    """S per valuta (colonne) e lunedì (righe); vuoto se la valuta non è valida. Usa solo discorsi disponibili entro il venerdì prima."""
    r, v_fine, m1, m2 = finestre; t = toni(); out = {}
    per = {v: (g["disp"].to_numpy("datetime64[D]"), g["tono"].to_numpy()) for v, g in t.groupby("valuta")}
    for lun in lunedi:
        f = np.datetime64((lun - pd.Timedelta(days=3)).date(), "D"); riga = {}
        for v in VALUTE:
            disp, tono = per[v]; eta = (f - disp).astype(int)
            a = tono[(eta >= 0) & (eta < r)]; b = tono[(eta >= r) & (eta < v_fine)]
            riga[v] = a.mean() - b.mean() if len(a) >= m1 and len(b) >= m2 else np.nan
        out[lun] = riga
    return pd.DataFrame(out).T[VALUTE]


def pesi_valute(s: pd.DataFrame) -> pd.DataFrame:
    """A e B: +1 alle prime 3, -1 alle ultime 3 (a pari S ordine alfabetico); tutto zero con meno di 6 valide."""
    w = pd.DataFrame(0, index=s.index, columns=VALUTE)
    for lun, riga in s.iterrows():
        val = riga.dropna()
        if len(val) < 6: continue
        o = sorted(val.index, key=lambda k: (-val[k], k))
        w.loc[lun, o[:3]] = 1; w.loc[lun, o[-3:]] = -1
    return w


def pesi_coppie_ab(s: pd.DataFrame) -> pd.DataFrame:
    w = pesi_valute(s); out = {}
    for c in GRUPPO_AB:
        out[c] = 0.5 * (w[c[:3]] if c[3:] == "USD" else -w[c[3:]])
    return pd.DataFrame(out, index=s.index)


def versi(s: pd.DataFrame, coppie) -> pd.DataFrame:
    """Verso di C per ogni coppia: +1, -1 o 0 (valuta non valida, S uguali, meno di 6 valide)."""
    basta = s.notna().sum(axis=1) >= 6; out = {}
    for c in coppie:
        a, b = c[:3], c[3:]
        if a in VALUTE and b in VALUTE: out[c] = np.sign((s[a] - s[b]).fillna(0.0)).where(basta, 0.0)
        else: out[c] = pd.Series(0.0, index=s.index)
    return pd.DataFrame(out, index=s.index)


def pesi(versione: str, lunedi=LUNEDI) -> pd.DataFrame:
    if versione == "A": return pesi_coppie_ab(punteggi(lunedi, FINESTRE["A"]))
    if versione == "B": return pesi_coppie_ab(punteggi(lunedi, FINESTRE["B"]))
    if versione == "C": return versi(punteggi(lunedi, FINESTRE["A"]), GRUPPO_C) * 3 / 32
    if versione == "sole": return versi(punteggi(lunedi, FINESTRE["A"]), TUTTE)
    raise ValueError(versione)


if __name__ == "__main__":
    assert len(GRUPPO_C) == 32 and len(set(GRUPPO_C)) == 32
    for nome, f in FINESTRE.items():
        s = punteggi(LUNEDI, f); n = s.notna().sum(axis=1)
        print(nome, "lunedì:", len(s), "| con almeno 6 valute valide:", int((n >= 6).sum()), f"({(n >= 6).mean() * 100:.2f}%)")
    a, b = punteggi(LUNEDI, FINESTRE["A"]), punteggi(LUNEDI, FINESTRE["B"])
    lunga = a.stack(future_stack=True).rename("S_A").to_frame().join(b.stack(future_stack=True).rename("S_B"))
    lunga.index.names = ["lunedi", "valuta"]; lunga.round(6).to_csv(QUI / "punteggio_settimanale.csv")
