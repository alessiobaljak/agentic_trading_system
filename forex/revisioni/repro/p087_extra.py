"""Revisione prova 87, ricetta 1: gruppi uno per uno, pezzi di coppie, salti sbagliati nelle quote, perdita dentro il giorno, programma congelato rilanciato senza scrivere, quanto vale aprire il 2025-2026.
   FOREX_GIUDIZIO=87 python3 -m forex.revisioni.repro.p087_extra"""
import numpy as np, pandas as pd
from forex.revisioni.repro import p087_conti as k, p087_prezzi as pz

G = {a: k.flusso_gruppo(f) for a, f in k.GRUPPI.items()}; p = k.impara(G)[0]; w = k.voluto(p); x = k.conto(w, dettaglio=True); s, Q = x["serie"], x["quote"]; g = s.index


def congelato():
    from forex.ricerca import spese
    from forex.ricerca.prova_087 import ricette
    y = ricette.calcola(1)["serie"]; f = pd.read_csv(k.RADICE / "prova_087" / "serie_ricetta_1.csv", index_col=0, parse_dates=True).netto
    print("programma congelato rilanciato: scarto massimo dal file", float(np.abs(y.to_numpy() - f.to_numpy()).max()), "| mio conto: giorni con scarto oltre 1 punto base", int(((s - f).abs() > 1e-4).sum()), "massimo", round(float((s - f).abs().max() * 1e4), 1), "punti base")
    print("interessi: scarto massimo da spese.notte", max(float(np.abs(k.notte(c, l) - spese.notte(c, g, l)).max()) for c in k.NOMI for l in (1, -1)))


def gruppi():
    for a in "EAC": print("solo il gruppo", a, k.riga(k.conto(k.voluto(k.impara({a: G[a]})[0]))))
    for n, c in (("europee contro dollaro", ["EURUSD", "GBPUSD", "USDSEK", "USDNOK"]), ("incroci dell'euro", ["EURAUD", "EURCAD", "EURJPY", "EURNZD"]), ("materie prime contro dollaro", ["AUDUSD", "NZDUSD", "USDCAD"])): print(n, k.riga(k.conto(w[c])))
    H = {a: q - q.rolling(1000, min_periods=250).mean() for a, q in G.items()}; print("flussi senza la loro media di 4 anni", k.riga(k.conto(k.voluto(k.impara(H)[0]))))


def salti():
    vera = k.quote; n = 0
    def quote(f):
        v = vera(f).copy(); r = v.pct_change(); m = (r.abs() > .3) & (((1 + r) * (1 + r.shift(-1)) - 1).abs() < .1); v[m] = np.nan; return v.ffill()
    k.quote = quote; H = {a: k.flusso_gruppo(f) for a, f in k.GRUPPI.items()}; k.quote = vera; print("quote che saltano e tornano il giorno dopo, tolte", k.riga(k.conto(k.voluto(k.impara(H)[0]))))


def dentro():
    M = {c: pz.minuti(c) for c in k.NOMI}; out = []
    for t in s.nsmallest(40).index:
        i = g.get_loc(t); a = (t - pd.Timedelta(hours=7)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None); parti = {}
        for c in k.NOMI: m = M[c].loc[a:a + pd.Timedelta(days=1), "c"]; m = m[~m.index.duplicated()]; parti[c] = pd.Series(np.where(m.index < t + pd.Timedelta(hours=8), Q[c].iloc[i - 1], Q[c].iloc[i]) * (m.to_numpy() / k.prezzi(c).chiude.reindex(g).ffill().iloc[i - 1] - 1), index=m.index)
        v = pd.DataFrame(parti).ffill().fillna(0).sum(axis=1); out.append((float(v.min()), t.date()))
    print("peggior momento dentro un giorno, 40 giorni peggiori, circa", min(out))


def apertura():
    r = np.random.default_rng(1); v = s.to_numpy(); v = (v - v.mean()) / v.std(); o = {}
    for S in (0, .3, .55, .93):
        n = 0
        for _ in range(4000): y = np.concatenate([np.take(v, range(i, i + 40), mode="wrap") for i in r.integers(0, len(v), 13)])[:519] + S / np.sqrt(260); n += (y[:259].sum() > 0) and (y[259:].sum() > 0) and (y.mean() / y.std() * np.sqrt(260) >= .467)
        o[S] = round(float(n) / 4000, 2)
    print("probabilita' di superare il criterio del 2025-2026 se lo Sharpe vero e'", o)


if __name__ == "__main__":
    for f in (congelato, gruppi, salti, dentro, apertura): f()
