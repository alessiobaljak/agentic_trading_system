"""Prova 048: caratteristiche giornaliere, gemella, segnali ed esecuzione minuto per minuto.

Orologio comune a tutte le coppie: T = minuti dell'ora di New York spostata di 7 ore (giorno di scambio = T // 1440, comincia alle 17:00)."""
from __future__ import annotations
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI

QUI = Path("/home/user/agentic_trading_system/forex/ricerca/prova_048")
TMP = Path("/home/user/agentic_trading_system/forex/ricerca/dati/p048/tmp")
NY = "America/New_York"
GRUPPO = PRINCIPALI + INCROCI
ALTRE = [c for c in TUTTE if c not in GRUPPO]
INIZIO_M, FINE_M, TEMPO_M = 600, 1080, 1320          # 03:00, 11:00, 15:00 di New York nell'orologio spostato
EPOCA = pd.Timestamp("1970-01-01")
ANNI = range(2014, 2025)


def carica(coppia):
    d = dati.minuti(coppia, ANNI)
    loc = d.index.tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)
    T = ((loc - EPOCA) // pd.Timedelta(minutes=1)).to_numpy(np.int64)
    return d, T


def data_di(giorno):
    return EPOCA + pd.Timedelta(days=int(giorno))


def caratteristiche(coppia):
    """Per ogni giorno feriale con almeno 60 minuti: ieri, A, prima rottura dei due lati, candele di 15 e 60 minuti fra le 3 e le 11, minuti passati."""
    d, T = carica(coppia)
    o, h, l, c = (d[k].to_numpy(float) for k in "ohlc")
    giorno = T // 1440; mod = T % 1440
    uno, primo = np.unique(giorno, return_index=True); fine = np.append(primo[1:], len(T))
    G = []; P = []
    for g, a, b in zip(uno, primo, fine):
        if (g + 3) % 7 >= 5 or b - a < 60: continue
        G.append(g); P.append((a, b))
    n = len(G)
    alto = np.array([h[a:b].max() for a, b in P]); basso = np.array([l[a:b].min() for a, b in P])
    chiude = np.array([c[b - 1] for a, b in P]); valido = np.array([b - a >= 600 for a, b in P])
    ph = np.full(n, np.nan); pl = np.full(n, np.nan); A = np.full(n, np.nan)
    storia = []; ultimo = None
    for i in range(n):
        if ultimo is not None: ph[i], pl[i] = alto[ultimo], basso[ultimo]
        if len(storia) >= 20: A[i] = np.mean(storia[-20:])
        if valido[i]: ultimo = i; storia.append(alto[i] - basso[i])
    rb = np.full(n, 10 ** 6); ra = np.full(n, 10 ** 6)                      # minuto del giorno della prima rottura (basso, alto)
    K15 = np.full((n, 72), np.nan); N15 = np.zeros((n, 72), np.int16); passati = np.zeros((n, 73), np.int16)
    for i, (a, b) in enumerate(P):
        m = mod[a:b]
        if not np.isnan(pl[i]):
            x = np.flatnonzero(l[a:b] < pl[i])
            if len(x): rb[i] = m[x[0]]
            x = np.flatnonzero(h[a:b] > ph[i])
            if len(x): ra[i] = m[x[0]]
        tagli = np.searchsorted(m, np.arange(73) * 15)                      # quanti minuti prima della fine della candela k-1
        passati[i] = tagli; N15[i] = np.diff(tagli)
        pieni = N15[i] > 0
        K15[i, pieni] = c[a:b][tagli[1:][pieni] - 1]
    return dict(giorni=np.array(G), valido=valido, chiude=chiude, ph=ph, pl=pl, A=A, rb=rb, ra=ra, K=K15, N=N15, passati=passati,
                indice={int(g): i for i, g in enumerate(G)})


def variazioni(F):
    v = F["valido"]; s = pd.Series(F["chiude"][v], index=F["giorni"][v]).pct_change()
    s.iloc[0] = np.nan
    return s


def gemelle(F, mesi, coppie=TUTTE):
    """Per ogni (coppia, mese): (gemella, segno, correlazione) con il solo passato. mesi = primi giorni del mese."""
    var = pd.DataFrame({c: variazioni(F[c]) for c in coppie}).sort_index()
    serie = {c: var[c].dropna() for c in coppie}
    out = {}
    for mese in mesi:
        limite = (mese - EPOCA).days
        code = {}
        for c in coppie:
            s = serie[c]; s = s.iloc[: s.index.searchsorted(limite)].iloc[-120:]
            if len(s) >= 100: code[c] = s
        tab = pd.DataFrame(code)
        if tab.empty: continue
        pieno = tab.notna()
        comuni = pieno.T.astype(int).dot(pieno.astype(int))
        corr = tab.corr(min_periods=80)
        for x in code:
            cand = [y for y in code if len({x[:3], x[3:]} & {y[:3], y[3:]}) == 1 and comuni.at[x, y] >= 80 and np.isfinite(corr.at[x, y])]
            if not cand: continue
            cand.sort(key=lambda y: (-abs(corr.at[x, y]), y))
            y = cand[0]; r = float(corr.at[x, y])
            if abs(r) >= 0.70: out[(x, mese)] = (y, 1 if r > 0 else -1, r)
    return out


def segnali(F, gem, x, passo, conta=None):
    """Il primo segnale di ogni giorno della coppia x. passo = 1 (15 minuti) o 4 (1 ora). conta: dizionario dei saltati per (motivo, anno)."""
    X = F[x]; out = []
    minimo = 4 if passo == 1 else 15
    mesi = pd.DatetimeIndex([data_di(g) for g in X["giorni"]]).to_period("M").to_timestamp()
    for i, g in enumerate(X["giorni"]):
        tw = gem.get((x, mesi[i]))
        if tw is None: continue
        y, s, _ = tw; Y = F[y]; j = Y["indice"].get(int(g))
        cand = []
        for lato, tb, livello in ((+1, X["rb"][i], X["pl"][i]), (-1, X["ra"][i], X["ph"][i])):        # +1: rotto il minimo, si torna su
            if not (INIZIO_M <= tb < FINE_M): continue
            k = int(tb // 15) // passo * passo
            e = None
            while (k + passo) * 15 <= FINE_M:
                n = int(X["N"][i, k:k + passo].sum())
                if n >= minimo:
                    ultima = X["K"][i, k:k + passo]; ultima = ultima[np.isfinite(ultima)][-1]
                    if (lato > 0 and ultima > livello) or (lato < 0 and ultima < livello): e = (k + passo) * 15; break
                k += passo
            if e is not None: cand.append((e, int(tb), lato))
        if not cand: continue
        anno = data_di(g).year
        buoni = []
        for e, tb, lato in sorted(cand):
            if j is None or np.isnan(Y["pl"][j]):
                if conta is not None: conta[("ieri della gemella", anno)] = conta.get(("ieri della gemella", anno), 0) + 1
                continue
            if Y["passati"][j, e // 15] < 300:
                if conta is not None: conta[("gemella con pochi minuti", anno)] = conta.get(("gemella con pochi minuti", anno), 0) + 1
                continue
            lato_y = lato * s                                   # +1: si guarda il minimo di Y
            rotto = (Y["rb"][j] if lato_y > 0 else Y["ra"][j]) < e
            if rotto: continue
            if np.isnan(X["A"][i]):
                if conta is not None: conta[("A non calcolabile", anno)] = conta.get(("A non calcolabile", anno), 0) + 1
                continue
            buoni.append((e, tb, lato))
        if buoni:
            e, tb, lato = buoni[0]
            out.append(dict(x=x, y=y, s=s, giorno=int(g), fine=int(e), rottura=int(tb), lato=int(lato)))
    return out


@lru_cache(None)
def riunioni():
    zone = {"BCE": "Europe/Berlin", "FED": NY, "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "RBA": "Australia/Sydney",
            "SNB": "Europe/Zurich", "RIKSBANK": "Europe/Stockholm", "NORGES": "Europe/Oslo"}
    b = pd.read_csv("/home/user/agentic_trading_system/forex/ricerca/banche_centrali.csv")
    t = [pd.Timestamp(f"{r.data} {r.ora_locale}").tz_localize(zone[r.banca]).tz_convert("UTC") for r in b.itertuples()]
    return pd.DatetimeIndex(t).tz_localize(None)


def ore_forti(indice):
    """Vero nei minuti con la spesa allargata."""
    u = indice.tz_localize("UTC"); f = np.zeros(len(indice), bool)
    def hm(z):
        t = u.tz_convert(z); return (t.hour * 60 + t.minute).to_numpy(), t
    m, _ = hm(NY)
    for x in (510, 600, 840): f |= (m >= x) & (m < x + 5)
    m, t = hm("Europe/London"); nuovo = (t.year >= 2020)
    f |= (nuovo & (m >= 420) & (m < 425)) | (~nuovo & (m >= 570) & (m < 575)) | ((m >= 720) & (m < 725))
    m, t = hm("Europe/Berlin"); dopo = (t.tz_localize(None) >= pd.Timestamp("2022-07-01"))
    x = np.where(dopo, 855, 825); f |= (m >= x) & (m < x + 5)
    for r in riunioni():
        a, b = indice.searchsorted(r - pd.Timedelta(minutes=5)), indice.searchsorted(r + pd.Timedelta(minutes=5), side="right")
        f[a:b] = True
    return f


class Prezzi:
    def __init__(self, coppia):
        d, self.T = carica(coppia)
        self.coppia, self.indice = coppia, d.index
        self.o, self.h, self.l, self.c = (d[k].to_numpy(float) for k in "ohlc")
        self.forti = ore_forti(d.index)
        self.diff = spese.differenza(coppia, d.index, forti=self.forti)
        self.scarto = spese.scarto(coppia) * np.where(self.forti, 3.0, 1.0)
        nyl = d.index.tz_localize("UTC").tz_convert(NY)
        mm = (nyl.hour * 60 + nyl.minute).to_numpy()
        self.vietato = (mm >= 16 * 60 + 55) & (mm < 18 * 60)              # niente acquisti in attesa


def simula(Px, F, seg, lato, doppia=1.0, cambi=None):
    """Un'operazione sulla coppia di Px. lato = verso (+1 compra). F = caratteristiche della coppia scambiata.
    Restituisce None se manca il prezzo di entrata o A, con il motivo in una stringa."""
    i_g = F["indice"].get(seg["giorno"])
    if i_g is None or np.isnan(F["A"][i_g]): return "A non calcolabile"
    A = F["A"][i_g]; T = Px.T
    base = seg["giorno"] * 1440
    a0 = np.searchsorted(T, base); i = np.searchsorted(T, base + seg["fine"])
    if i >= len(T) or T[i] >= base + seg["fine"] + 5: return "manca il prezzo di entrata"
    if i <= a0: return "manca l'estremo del giorno"
    j = np.searchsorted(T, base + TEMPO_M)
    j = min(j, len(T) - 1)
    o, h, l = Px.o[i:j + 1], Px.h[i:j + 1], Px.l[i:j + 1]
    d, sc = Px.diff[i:j + 1] * doppia, Px.scarto[i:j + 1]
    n = len(o); ultimo = n - 1
    if lato > 0:
        E = o[0] * (1 + d[0]) * (1 + sc[0])
        S = min(Px.l[a0:i].min() - 0.10 * A, E - 0.15 * A); D = E - S; Tg = E + 2 * D
        salto = o <= S; stop = salto | (l <= S)
        obiettivo = h >= Tg * (1 + sc)
        obiettivo[0] = False
    else:
        E = o[0] * (1 - sc[0])
        S = max(Px.h[a0:i].max() + 0.10 * A, E + 0.15 * A); D = S - E; Tg = E - 2 * D
        ao, ah, al = o * (1 + d), h * (1 + d), l * (1 + d)
        salto = ao >= S; stop = salto | (ah >= S)
        obiettivo = (al <= Tg * (1 - sc)) & ~Px.vietato[i:j + 1]
        obiettivo[0] = False
    tempo_k = ultimo                                   # al minuto di uscita a tempo conta solo l'apertura
    ks = np.flatnonzero(stop[:tempo_k]); ko = np.flatnonzero(obiettivo[:tempo_k])
    ks = ks[0] if len(ks) else 10 ** 9; ko = ko[0] if len(ko) else 10 ** 9
    if ks <= ko and ks < 10 ** 9:
        k = int(ks); motivo = "protezione"
        if lato > 0: grezzo = o[k] if salto[k] else S; X = grezzo * (1 - sc[k])
        else:
            a = ao[k] if salto[k] else S; X = a * (1 + sc[k]); grezzo = a / (1 + d[k])
        costo_scarto = sc[0] + sc[k]
    elif ko < 10 ** 9:
        k = int(ko); motivo = "obiettivo"; X = Tg; grezzo = Tg if lato > 0 else Tg / (1 + d[k]); costo_scarto = sc[0]
    else:
        k = tempo_k; motivo = "tempo"; grezzo = o[k]
        X = o[k] * (1 - sc[k]) if lato > 0 else o[k] * (1 + d[k]) * (1 + sc[k])
        costo_scarto = sc[0] + sc[k]
    dist = D / E
    g0 = seg["giorno"]; g1 = int(T[i + k] // 1440)
    rapporto = 1.0
    notti = []
    if g1 > g0:
        notti = [g for g in range(g0, g1) if (g + 3) % 7 < 5]
        if cambi is not None: rapporto = cambi(Px.coppia[3:], g1) / cambi(Px.coppia[3:], g0)
    interessi = 0.0; per_notte = []
    if notti and data_di(notti[0]) >= pd.Timestamp("2015-12-28"):
        val = spese.notte(Px.coppia, [data_di(g) for g in notti], lato)
        per_notte = list(zip(notti, val)); interessi = float(val.sum())
    netto_prezzo = lato * (X / E - 1) * rapporto
    lordo = lato * (grezzo / o[0] - 1) * rapporto
    # valore minuto per minuto, al prezzo peggiore del minuto (per la perdita dentro il giorno)
    peggiore = (l[:k + 1] / E - 1) if lato > 0 else (1 - h[:k + 1] * (1 + d[:k + 1]) / E)
    peggiore = np.maximum(peggiore, min(netto_prezzo, 0.0)) if motivo == "protezione" else peggiore
    # chiusure alle 17:00 per le posizioni che passano la notte
    marche = []
    for g in notti:
        q = np.searchsorted(T, (g + 1) * 1440) - 1
        m = Px.c[q] / E - 1 if lato > 0 else 1 - Px.c[q] * (1 + Px.diff[q] * doppia) / E
        marche.append((g, m))
    return dict(coppia=Px.coppia, lato=lato, giorno=g0, T_in=int(T[i]), T_out=int(T[i + k]), motivo=motivo, dist=float(dist),
                peso=float(min(0.0005 / dist, 0.5)), lordo=float(lordo), netto=float(netto_prezzo + interessi),
                costo_scarto=float(costo_scarto), interessi=interessi, costo_differenza=float(lordo - netto_prezzo - costo_scarto),
                per_notte=per_notte, marche=marche, minuti=(T[i:i + k + 1] % 1440).astype(np.int32),
                peggiore=peggiore.astype(np.float32), netto_prezzo=float(netto_prezzo),
                _E=float(E), _S=float(S), _Tg=float(Tg), _X=float(X), _A=float(A))
