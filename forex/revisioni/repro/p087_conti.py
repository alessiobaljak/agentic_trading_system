"""Revisione prova 87, ricetta 1: il conto rifatto da zero (flussi, pesi, posizioni, spese, interessi), senza importare niente da prova_087.
Legge solo: le quote dei fondi gia' scaricate fino al 2024, i cambi ufficiali della BCE, i prezzi di p087_prezzi, tassi.csv, differenze.csv (con spese.differenza).

   python3 -m forex.revisioni.repro.p087_conti          confronto anno per anno con serie_ricetta_1.csv"""
from functools import lru_cache
from pathlib import Path
import numpy as np, pandas as pd
RADICE = Path(__file__).resolve().parents[2] / "ricerca"; D = RADICE / "dati"; REV = D / "p087" / "revisione"; TAGLIO = pd.Timestamp("2025-01-01")
EUROPA = ["EZU", "EWG", "EWQ", "EWI", "EWP", "EWN", "EWO", "EWK", "FEZ", "EUFN", "IEV", "IEUR", "IEUS", "EWU", "EWUS", "EWL", "EWD", "EFNL", "EIRL", "EDEN", "ENOR"]
AMERICA = ["uk_" + x for x in "251900 253743 253740 253713 253741 251920 251873 253744 253745 251714 251715 251716 251750 251832 251833 251803".split()]
CINA = ["FXI", "MCHI", "GXC"]; GRUPPI = {"E": EUROPA, "A": AMERICA, "C": CINA}; FIN = [5, 10, 21, 42, 63, 126]
# coppia -> (segno della coppia rispetto alla valuta lunga contro l'altra, lunga, corta, gruppi)
COPPIE = {"EURUSD": (1, "EUR", "USD", "EA"), "GBPUSD": (1, "GBP", "USD", "EA"), "USDSEK": (-1, "SEK", "USD", "EA"), "USDNOK": (-1, "NOK", "USD", "EA"), "EURAUD": (1, "EUR", "AUD", "E"), "EURCAD": (1, "EUR", "CAD", "E"),
          "EURJPY": (1, "EUR", "JPY", "E"), "EURNZD": (1, "EUR", "NZD", "E"), "AUDUSD": (1, "AUD", "USD", "C"), "NZDUSD": (1, "NZD", "USD", "C"), "USDCAD": (-1, "CAD", "USD", "C")}
NOMI = list(COPPIE)


def pasqua(a):
    b, c = a // 100, a % 100; x = a % 19; d = (19 * x + b - b // 4 - ((b - (b + 8) // 25 + 1) // 3) + 15) % 30; e = (32 + 2 * (b % 4) + 2 * (c // 4) - d - (c % 4)) % 7; f = d + e - 7 * ((x + 11 * d + 22 * e) // 451) + 114
    return pd.Timestamp(a, f // 31, f % 31 + 1)


def _lunedi(a, m, n):
    g = [x for x in pd.date_range(f"{a}-{m:02d}-01", periods=31) if x.month == m and x.dayofweek == 0]; return g[n]


@lru_cache(None)
def feste(giuste=True):
    """Feste di Londra e federali americane. giuste=True: con le feste inglesi spostate a lunedi' o martedi'; False: come nel programma congelato."""
    out = set(); J = pd.Timestamp
    for a in range(1996, 2026):
        p = pasqua(a); out |= {p - pd.Timedelta(days=2), p + pd.Timedelta(days=1), _lunedi(a, 5, 0), _lunedi(a, 5, -1), _lunedi(a, 8, -1), J(a, 1, 1), J(a, 12, 25), J(a, 12, 26)}
        if giuste:
            c = J(a, 1, 1)
            while c.dayofweek > 4: c += pd.Timedelta(days=1)
            out.add(c); c = J(a, 12, 25); q = []
            for c in (J(a, 12, 25), J(a, 12, 26)):
                while c.dayofweek > 4 or c in q: c += pd.Timedelta(days=1)
                q.append(c)
            out |= set(q)
        # americane, con lo spostamento a venerdi' o lunedi'
        gio = [x for x in pd.date_range(f"{a}-11-01", periods=30) if x.dayofweek == 3][3]
        fisse = [J(a, 1, 1), J(a, 7, 4), J(a, 11, 11), J(a, 12, 25)] + ([J(a, 6, 19)] if a >= 2021 else [])
        out |= {_lunedi(a, 1, 2), _lunedi(a, 2, 2), _lunedi(a, 5, -1), _lunedi(a, 9, 0), _lunedi(a, 10, 1), gio} | {x - pd.Timedelta(days=1) if x.dayofweek == 5 else x + pd.Timedelta(days=1) if x.dayofweek == 6 else x for x in fisse}
    out |= {J(x) for x in ("2020-05-08", "2022-06-02", "2022-06-03", "2022-09-19", "2023-05-08", "2012-06-04", "2012-06-05", "2011-04-29", "2002-06-03", "2002-06-04")}
    if giuste: out -= {_lunedi(2020, 5, 0), _lunedi(2022, 5, -1)} - {J("2022-05-30")}
    return frozenset(out)


@lru_cache(None)
def lavoro(giuste): g = pd.bdate_range("1996-01-01", "2025-03-01"); return g[~g.isin(list(feste(giuste)))]


def usabile(giorni, ritardo, giuste):
    """Giorno di Londra dalle cui 8:05 si usa il dato del giorno d."""
    w = lavoro(giuste).to_numpy(); d = pd.DatetimeIndex(giorni).to_numpy(); n = np.searchsorted(w, d, side="right")      # primo giorno lavorativo dopo d = w[n]
    return pd.DatetimeIndex(w[np.minimum(n + ritardo - 1, len(w) - 1)])


@lru_cache(None)
def quote(nome):
    t = pd.read_csv(D / "p087" / "flussi_2024" / f"{nome}.csv.gz"); t = t[t.giorno <= 20241231]; s = pd.Series(t.quote.to_numpy(float), index=pd.to_datetime(t.giorno.astype(int).astype(str))).sort_index(); return s.where(s > 0).ffill()


def flusso_gruppo(fondi, dal=None, al=None):
    """Media dei flussi tipici dei fondi del gruppo. al = ultimo giorno in cui i fondi si possono usare (per le prove sui fondi)."""
    borsa = quote("EWJ").index; col = []
    for n in fondi:
        s = quote(n); tutti = borsa.union(s.index); x = s.reindex(tutti).ffill(); x[x.index > s.index[-1]] = np.nan; x = x.reindex(borsa); f = x / x.shift(1) - 1; z = f / f.rolling(500, min_periods=120).std()
        col.append(z.clip(-4, 4).rename(n))
    m = pd.concat(col, axis=1).replace([np.inf, -np.inf], np.nan).mean(axis=1); return m / m.rolling(500, min_periods=120).std()


def sommati(z, giorni, ritardo, giuste):
    """Le sei finestre di un gruppo, come si conoscono alle 8:05 di ogni giorno."""
    k = usabile(z.index, ritardo, giuste).to_numpy(); out = []
    for h in FIN:
        s = (z.rolling(h, min_periods=max(1, h // 2)).sum() / (1.5 * np.sqrt(h))); v = s.notna().to_numpy(); kk, vv = k[v], s.to_numpy()[v]
        p = np.searchsorted(kk, giorni.to_numpy(), side="right") - 1; x = np.where(p >= 0, vv[np.maximum(p, 0)], 0.0); out.append(np.clip(x, -3, 3))
    return np.column_stack(out)


@lru_cache(None)
def bce():
    t = pd.read_csv(D / "p063" / "bce.csv.gz", index_col=0, parse_dates=True).sort_index(); t = t[t.index < TAGLIO].apply(pd.to_numeric, errors="coerce"); u = pd.DataFrame({"EUR": t.USD}); 
    for v in ("GBP", "SEK", "NOK", "AUD", "CAD", "JPY", "NZD"): u[v] = t.USD / t[v]
    u["USD"] = 1.0; return u.ffill(limit=3)


@lru_cache(None)
def prezzi(c): d = pd.read_parquet(REV / f"{c}.parquet"); return d[d.index < TAGLIO]


def calendario(): g = pd.bdate_range("2016-01-01", "2024-12-31"); return g[~((g.month == 12) & (g.day == 25) | (g.month == 1) & (g.day == 1))]


@lru_cache(None)
def oscillazione(c, n=120):
    d = prezzi(c); p = d.p805.fillna(d.dopo); r = p / p.shift(1) - 1; return r.rolling(n, min_periods=60).std().shift(1).reindex(calendario(), method="ffill")


def impara(gruppi, ritardo=2, giuste=False, freno=1e5, avanti=21, dal=2006, margine=None, ritardo_scuola=None, coppie=COPPIE):
    """Previsioni giorno per coppia. Ogni anno: regressione con freno sulle righe la cui risposta e' finita prima del 1 gennaio."""
    u = bce(); r = (u.shift(-1) / u - 1)[str(dal):].fillna(0.0); g = calendario(); rs = ritardo if ritardo_scuola is None else ritardo_scuola
    F = {k: (sommati(z, r.index, rs, giuste), sommati(z, g, ritardo, giuste)) for k, z in gruppi.items()}; A, B, V = {}, {}, {}
    for c, (_, a, b, chi) in coppie.items():
        y = r[a] - r[b]; s = y.rolling(120, min_periods=40).std().shift(2).bfill(); y = (y / s).replace([np.inf, -np.inf], 0).clip(-5, 5).fillna(0).to_numpy(); C = np.r_[0, np.cumsum(y)]; n = len(y)
        B[c] = np.array([(C[i + avanti] - C[i]) / np.sqrt(avanti) if i + avanti <= n else np.nan for i in range(n)])
        A[c] = np.hstack([F[k][0] * (k in chi) for k in F]); V[c] = np.hstack([F[k][1] * (k in chi) for k in F])
    out = pd.DataFrame(0.0, index=g, columns=list(coppie)); pesi = {}; giorni_ultimi = {}
    for anno in range(2016, 2025):
        primo = pd.Timestamp(anno, 1, 1); m = r.index < primo - pd.Timedelta(days=int(avanti * 1.6) + 5 if margine is None else margine); X = np.vstack([A[c][m] for c in coppie]); Y = np.concatenate([B[c][m] for c in coppie]); v = np.isfinite(Y); X, Y = X[v], Y[v]
        k = np.flatnonzero(m)[-1]; giorni_ultimi[anno] = r.index[min(k + avanti, len(r) - 1)]                                                      # ultimo cambio usato dalla risposta
        w = np.linalg.inv(X.T @ X + freno * np.eye(X.shape[1])).dot(X.T.dot(Y)); sc = np.std(X.dot(w)); q = np.asarray(g.year == anno); pesi[anno] = w
        for c in coppie: out.loc[q, c] = V[c][q].dot(w) / sc * coppie[c][0]
    return out, pesi, giorni_ultimi


@lru_cache(None)
def _tassi():
    t = pd.read_csv(RADICE / "tassi.csv", index_col=0, parse_dates=True); t = t[(t.index < TAGLIO) & ~t.index.duplicated()].sort_index() / 100; return t


@lru_cache(None)
def notte(c, lato):
    """Interesse di ogni giorno di scambio: tasso ufficiale del giorno prima, margine 0,75%, notte tripla mercoledi' (giovedi' dollaro canadese)."""
    t = _tassi(); g = calendario(); p = np.searchsorted(t.index.to_numpy(), (g - pd.Timedelta(days=1)).to_numpy(), side="right") - 1; p = np.maximum(p, 0); d = t[c[:3]].to_numpy()[p] - t[c[3:]].to_numpy()[p]
    k = np.where(g.dayofweek == (3 if c == "USDCAD" else 2), 3, 1); return (lato * d - .0075) / 360 * k


@lru_cache(None)
def differenza(c, ora="08:05"):
    from forex.ricerca import spese
    u = pd.DatetimeIndex([x + pd.Timedelta(ora + ":00") for x in calendario()]).tz_localize("Europe/London").tz_convert("UTC"); return spese.differenza(c, u, np.zeros(len(u), bool))


def conto(voluto, soglia=.05, leva=5.0, spese_si=True, doppia=1.0, scarto=.00002, prezzo="p805", dettaglio=False, minimo=0.0):
    """Il conto in dollari, con le posizioni in unita' della prima valuta; un numero per giorno di scambio (17:00 di New York)."""
    g = voluto.index; co = list(voluto.columns); n = len(g); W = voluto.to_numpy(float); G = {c: prezzi(c).reindex(g) for c in {*co, "USDJPY", "AUDUSD", "NZDUSD", "USDCAD", "USDSEK", "USDNOK"}}
    def in_usd(v, campo):
        if v == "USD": return np.ones(n)
        d, s = (v + "USD", 1) if v in ("AUD", "NZD", "EUR", "GBP") else ("USD" + v, -1); ch = G[d].chiude.ffill().bfill()
        x = ch if campo == "chiude" else G[d][prezzo].fillna(G[d].dopo).fillna(ch.shift(1)); return x.to_numpy() ** s
    Po = np.column_stack([G[c][prezzo] for c in co]); Pd = np.column_stack([G[c][prezzo].fillna(G[c].dopo) for c in co]); Pc = np.column_stack([G[c].chiude.ffill().bfill() for c in co])
    Uo = np.column_stack([in_usd(c[3:], "apre") for c in co]); Uc = np.column_stack([in_usd(c[3:], "chiude") for c in co]); S = np.column_stack([(differenza(c) - .00007) * doppia + .00007 for c in co]); NL = np.column_stack([notte(c, 1) for c in co]); NV = np.column_stack([notte(c, -1) for c in co])
    K = 1.0; un = np.zeros(len(co)); rif = Pc[0].copy(); ser = np.zeros(n); parti = np.zeros((n, len(co))); lordo = np.zeros((n, len(co))); q_dopo = np.zeros((n, len(co))); ordini = []; lm = 0
    for i in range(n):
        K0 = K; p = np.where(np.isfinite(Pd[i]), Pd[i], rif); g1 = un * (p - rif) * Uo[i]; eq = K + g1.sum(); parti[i] += g1; lordo[i] += g1
        v = W[i].copy(); tot = np.abs(v).sum(); v *= min(1.0, leva * .999 / tot) if tot > 0 else 1.0
        base = p * Uo[i]; ora = un * base / eq; muovi = (np.abs(v - ora) > soglia) | ((v == 0) & (un != 0)) | (v * un < 0)
        prova = np.where(muovi, v, ora)
        if np.abs(prova).sum() > leva and np.any(np.abs(prova) > np.abs(ora)): muovi[:] = True
        nu = un.copy(); costo = np.zeros(len(co))
        for j in np.flatnonzero(muovi):
            m = v[j] * eq / base[j]
            if not np.isfinite(Pd[i, j]): continue
            if not np.isfinite(Po[i, j]): m = m if (abs(m) < abs(un[j]) and m * un[j] >= 0) else (0.0 if m * un[j] < 0 else un[j])
            d = m - un[j]
            if d == 0 or abs(d * base[j] / eq) < minimo: continue
            nu[j] = m; costo[j] = abs(d) * base[j] * ((S[i, j] if d > 0 else 0.0) + scarto) * spese_si; ordini.append((g[i], co[j], d * base[j] / eq, costo[j] / eq))
        un = nu; eq -= costo.sum(); parti[i] -= costo; q_dopo[i] = un * base / eq; lm = max(lm, np.abs(q_dopo[i]).sum())
        g2 = un * (Pc[i] - p) * Uc[i]; val = np.abs(un) * Pc[i] * Uc[i]; it = np.where(un > 0, NL[i], NV[i]) * val * spese_si; parti[i] += g2 + it; lordo[i] += g2; K = eq + g2.sum() + it.sum(); rif = Pc[i].copy(); ser[i] = K / K0 - 1; parti[i] /= K0; lordo[i] /= K0
    s = pd.Series(ser, index=g)
    return dict(serie=s, parti=pd.DataFrame(parti, g, co), lordo=pd.DataFrame(lordo, g, co), quote=pd.DataFrame(q_dopo, g, co), ordini=pd.DataFrame(ordini, columns=["giorno", "coppia", "cambio", "spesa"]), leva=lm) if dettaglio else s


def voluto(prev, scala=.16, n=120): return pd.DataFrame({c: scala * prev[c].clip(-2.5, 2.5) / oscillazione(c, n) * .01 for c in prev.columns})
def anni(s): return ((1 + s).groupby(s.index.year).prod() - 1) * 100
def sharpe(s): return float(s.mean() / s.std() * np.sqrt(260))
def riga(s):
    a = anni(s); z = s["2021":]; return " ".join(f"{x:6.1f}" for x in a) + f" | {((1 + s).prod() ** (260 / len(s)) - 1) * 100:5.1f} S {sharpe(s):4.2f} | 21-24 {((1 + z).prod() ** (260 / len(z)) - 1) * 100:5.1f} S {sharpe(z):5.2f}"


if __name__ == "__main__":
    G = {k: flusso_gruppo(f) for k, f in GRUPPI.items()}; loro = pd.read_csv(RADICE / "prova_087" / "serie_ricetta_1.csv", index_col=0, parse_dates=True).netto
    print("file      ", riga(loro)); p, w, ult = impara(G, giuste=False); x = conto(voluto(p), dettaglio=True); s = x["serie"]; print("rifatto   ", riga(s)); d = s - loro
    print("differenza massima in un giorno", float(d.abs().max()), "ordini", len(x["ordini"]), "leva", round(x["leva"], 2)); print("ultimo cambio usato per imparare:", {a: str(v.date()) for a, v in ult.items()})
    p, _, _ = impara(G, giuste=True); print("feste giuste", riga(conto(voluto(p))))
