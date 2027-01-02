"""Prova 82, ricette congelate (ricerca nei dati sul 2016-2020). Un file solo: legge i dati soltanto con `anni_di_ricerca`, le spese con `spese`.

  PYTHONPATH=. python3 -m forex.ricerca.prova_082.ricette N      (N = 1, 2 o 3)
scrive accanto a questo file serie_ricetta_N.csv (giorno, netto del conto in frazione, un numero per ogni giorno di `calendario()`), per_coppia_ricetta_N.csv e
operazioni_ricetta_N.csv.gz (nessun prezzo). Va da solo dal 2016 a `anni_di_ricerca.FINE`; il 2013-2015 da' solo storia ai segnali. Non c'e' niente che si riallena: i numeri
fissi sono quelli scritti in cima, le misure di ampiezza usano solo le settimane gia' passate.

LE GAMBE (tutte le ore sono di New York; un segnale usa candele di un'ora gia' chiuse, l'ordine parte al sesto minuto dell'ora dopo)
  A  «il dollaro continua»: sulle 7 coppie maggiori col dollaro, ogni ora dalle 8 alle 16, solo se le ultime 48 ore sono mosse (piu' ampie di MOSSO volte le ultime 1440). Se nelle ultime 24, 36, 48, 60 o 72 ore il prezzo si e' mosso piu' di SOGLIA_A volte il
     normale (normale = ampiezza delle stesse ore del giorno negli ultimi 20 giorni) e non viene gia' da una corsa di dieci giorni nello stesso verso (meno di FRESCO volte il
     normale), si entra nel verso del movimento con una fetta; ogni fetta si tiene per un terzo 36, un terzo 48 e un terzo 60 ore.
  B  «gli incroci simili tornano indietro»: ogni lunedi' alle 8, su 10 incroci fra valute simili, posizione contro il movimento degli ultimi 60, 83 e 120 giorni di scambio circa
     (1440, 2000 e 2880 ore), tanto piu' grande quanto piu' grande e' il movimento (piena a 2 volte il normale); resta fino al lunedi' dopo.
  D  «la corona norvegese segue il dollaro australiano»: alle 4, alle 8 e alle 12, se l'indice del dollaro australiano (contro la media delle otto valute maggiori) si e' mosso piu' di
     SOGLIA_D volte il normale in 24, 48 o 72 ore, si compra (o si vende) la corona contro euro e dollaro nello stesso verso, meta' per 48 e meta' per 72 ore.
  E  «nella calma il dollaro torna indietro»: sulle 7 maggiori, ogni ora dalle 0 alle 16, solo se le ultime 48 ore sono calme (ampiezza sotto CALMA volte quella delle ultime 1440
     ore): contro il movimento delle ultime 96, 120, 144 e 168 ore quando supera SOGLIA_E volte il normale; fette tenute meta' 96 e meta' 120 ore, a tre quarti del rischio delle altre.
  G  «lo strappo nella calma continua»: sulle 7 coppie delle emergenti col dollaro (piu' euro-lira), ogni ora dalle 3 alle 11, solo se le ultime 48 ore sono calme: se nelle ultime 4, 8
     o 12 ore il prezzo si e' mosso piu' di SOGLIA_G volte il normale si entra nel verso del movimento; fette tenute per un terzo 72, un terzo 96 e un terzo 120 ore; al massimo una volta il conto per coppia.
Le quote sono a rischio uguale: RISCHIO diviso l'ampiezza di un giorno della coppia (ultime 480 ore). Al massimo MAX_COPPIA volte il conto per coppia e 5 volte in tutto.

GLI ORDINI: quello che si vuole tenere si confronta ogni ora con quello che si ha; si ordina solo se la differenza e' almeno 0,20 volte il conto (0,05 sugli incroci, 0,10 sulle emergenti) (o se si deve chiudere del tutto), in
multipli di 1.000 unita' della prima valuta. Nessun ordine nelle ore 17 e 18 (spese larghe) e nessuno se fra il sesto e il trentacinquesimo minuto manca il prezzo: si ritenta l'ora dopo.

LE SPESE: `spese.differenza` all'istante dell'ordine, pagata intera da chi compra (i prezzi sono di vendita); `spese.scarto` a ogni ordine; tutte e due per 3 (la commissione no) se
l'istante cade entro 5 minuti dalle ore forti della scheda o da una riunione di banca centrale; `spese.notte` per ogni notte tenuta, col lato giusto e la notte tripla."""
from __future__ import annotations
import sys
from pathlib import Path
import numba as nb
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar, spese

QUI = Path(__file__).parent
NY = "America/New_York"
MAGGIORI = "EURUSD GBPUSD USDJPY USDCHF AUDUSD NZDUSD USDCAD".split()
SIMILI = "AUDNZD AUDCAD NZDCAD EURGBP EURCHF GBPCHF CADCHF AUDCHF NZDCHF EURCAD".split()
CORONA = ["EURNOK", "USDNOK"]
LONTANE = "USDTRY EURTRY USDMXN USDZAR USDHUF USDPLN USDCZK".split()
RISCHIO, SOGLIA_A, FRESCO, SOGLIA_D, SOGLIA_E, SOGLIA_G, CALMA, MOSSO = 0.02, 2.0, 1.5, 1.75, 1.0, 2.0, 0.9, 1.0
MAX_COPPIA, MAX_CONTO, LOTTO, CONTO, MINUTO_MEZZO = 2.5, 5.0, 1000, 10_000.0, 59
BANDA = {**{c: 0.2 for c in MAGGIORI + CORONA}, **{c: 0.05 for c in SIMILI}, **{c: 0.1 for c in LONTANE}}        # gli incroci hanno quote piccole e si toccano una volta a settimana
# ricetta: peso di ogni gamba
RICETTE = {1: {"A": 1.0, "G": 0.8, "B": 0.4}, 2: {"A": 1.0, "G": 0.8, "B": 0.4, "D": 0.4, "E": 0.25}, 3: {"A": 1.0, "G": 0.8}}


# ---------------------------------------------------------------- dati
def griglia() -> pd.DatetimeIndex:
    """Tutte le ore di mercato, da domenica 17:00 a venerdi' 17:00 di New York, dal 2013 alla fine permessa."""
    t = pd.date_range("2013-01-01", ar.DOPO - pd.Timedelta(hours=1), freq="h"); n = t.tz_localize("UTC").tz_convert(NY); g, h = n.dayofweek, n.hour
    return t[~((g == 5) | ((g == 4) & (h >= 17)) | ((g == 6) & (h < 17)))]


def ore(coppia: str, t: pd.DatetimeIndex) -> dict:
    """c = ultimo prezzo dell'ora, h e l = estremi, n = minuti presenti, x = primo prezzo dal sesto al trentacinquesimo minuto, xm = a che minuto."""
    m = ar.minuti(coppia, ar.STORIA); m.index = pd.DatetimeIndex(m.index).as_unit("ns"); k = m.index.floor("h"); g = m.groupby(k)
    o = pd.DataFrame({"c": g["c"].last(), "h": g["h"].max(), "l": g["l"].min(), "n": g.size()}); mm = m.index.minute; e = m[(mm >= 6) & (mm <= 35)]
    ge = e.groupby(e.index.floor("h")); o["x"] = ge["o"].first(); o["xm"] = pd.Series(e.index.minute, index=e.index.floor("h")).groupby(level=0).first()
    return {a: o[a].reindex(t).to_numpy(float) for a in ("c", "h", "l", "n", "x", "xm")}


def carica(coppie: list) -> dict:
    t = griglia(); d = {c: ore(c, t) for c in coppie}; n = t.tz_localize("UTC").tz_convert(NY)
    p = {k: np.column_stack([d[c][k] for c in coppie]) for k in ("c", "h", "l", "n", "x", "xm")}
    p.update(t=t, coppie=coppie, ora=n.hour.to_numpy(), giorno=(n.tz_localize(None) + pd.Timedelta(hours=7)).normalize())
    p["gs"] = p["giorno"].dayofweek.to_numpy()
    buono = np.where(np.nan_to_num(p["n"]) >= 15, p["c"], np.nan)                  # candela valida: almeno 15 minuti; un buco fino a 3 ore tiene l'ultimo prezzo
    p["seg"] = np.log(pd.DataFrame(buono).ffill(limit=3).to_numpy()); p["ult"] = pd.DataFrame(p["c"]).ffill().to_numpy()
    return p


# ---------------------------------------------------------------- misure, sempre note all'inizio dell'ora (l'ultima candela usata e' quella appena chiusa)
def lag(a: np.ndarray, k: int) -> np.ndarray:
    o = np.full_like(a, np.nan); o[k:] = a[:-k]; return o


def passi(s: np.ndarray) -> np.ndarray:
    """Movimento di ogni ora, zero dove manca un prezzo."""
    f = pd.DataFrame(s).ffill().to_numpy(); r = np.diff(f, axis=0, prepend=f[:1]); return np.nan_to_num(r)


def normale_ore(r: np.ndarray, ora: np.ndarray) -> np.ndarray:
    """Somma cumulata dell'ampiezza al quadrato attesa di ogni ora: media della stessa ora di New York nei 20 giorni prima."""
    v = np.zeros_like(r)
    for h in range(24):
        i = np.where(ora == h)[0]
        if len(i): v[i] = np.nan_to_num(pd.DataFrame(r[i] ** 2).rolling(20, min_periods=10).mean().shift(1).to_numpy())
    return np.cumsum(v, 0)


def movimento(s: np.ndarray, cn: np.ndarray, L: int) -> np.ndarray:
    """Movimento delle ultime L ore diviso il normale di quelle ore."""
    v = np.sqrt(np.maximum(cn - lag(cn, L), 0)); return lag((s - lag(s, L)) / np.where(v > 0, v, np.nan), 1)


def ampiezza(r: np.ndarray) -> np.ndarray:
    """Ampiezza tipica di un giorno, dalle ultime 480 ore."""
    return lag(np.sqrt(pd.DataFrame(r ** 2).rolling(480, min_periods=200).mean().to_numpy() * 24), 1)


def agitazione(r: np.ndarray, vuoto: float) -> np.ndarray:
    """Ampiezza delle ultime 48 ore divisa per quella delle ultime 1440; dove non si puo' misurare vale `vuoto` (che non fa entrare)."""
    q = pd.DataFrame(r ** 2); return np.nan_to_num(lag(np.sqrt(q.rolling(48, min_periods=24).mean().to_numpy() / np.maximum(q.rolling(1440, min_periods=480).mean().to_numpy(), 1e-18)), 1), nan=vuoto)


def fette(sig: np.ndarray, durate: tuple) -> np.ndarray:
    """Somma delle fette ancora aperte: ogni fetta si divide in parti uguali fra le durate."""
    c = np.cumsum(sig, 0); q = np.zeros_like(c)
    for H in durate: x = c.copy(); x[H:] -= c[:-H]; q += x / len(durate)
    return np.where(np.abs(q) < 1e-9, 0.0, q)


# ---------------------------------------------------------------- le gambe: quanto si vuole tenere di ogni coppia, in volte il conto
def gamba_a(p: dict) -> np.ndarray:
    j = [p["coppie"].index(c) for c in MAGGIORI]; s = p["seg"][:, j]; r = passi(s); cn = normale_ore(r, p["ora"]); durata = (24, 36, 48, 60, 72); z10 = np.nan_to_num(movimento(s, cn, 240))
    sig = np.zeros_like(s); quando = ((p["ora"] >= 8) & (p["ora"] <= 16))[:, None] & (agitazione(r, 0.0) > MOSSO)
    for L in durata:
        z = np.nan_to_num(movimento(s, cn, L)); v = np.sign(z); sig += np.where(quando & (np.abs(z) > SOGLIA_A) & (v * z10 < FRESCO), v, 0)
    q = np.zeros_like(p["seg"]); q[:, j] = np.clip(fette(sig / (len(durata) * 9), (36, 48, 60)) * np.nan_to_num(RISCHIO / ampiezza(r)), -MAX_COPPIA, MAX_COPPIA); return q


def gamba_b(p: dict) -> np.ndarray:
    j = [p["coppie"].index(c) for c in SIMILI]; s = p["seg"][:, j]; r = passi(s); z = np.zeros_like(s)
    for L in (1440, 2000, 2880):
        v = np.sqrt(pd.DataFrame(r ** 2).rolling(L, min_periods=L // 2).mean().to_numpy() * L); z += np.nan_to_num(np.clip(lag((s - lag(s, L)) / np.where(v > 0, v, np.nan), 1), -2, 2)) / 6
    w = np.clip(-z * np.nan_to_num(RISCHIO / np.sqrt(len(j)) / ampiezza(r)), -1.5, 1.5); m = (p["gs"] == 0) & (p["ora"] == 8); k = np.full_like(w, np.nan); k[m] = w[m]
    q = np.zeros_like(p["seg"]); q[:, j] = pd.DataFrame(k).ffill().fillna(0).to_numpy(); return q


def gamba_d(p: dict) -> np.ndarray:
    usd = {c: p["seg"][:, p["coppie"].index(c)] * (1 if c.endswith("USD") else -1) for c in MAGGIORI}; indice = (usd["AUDUSD"] - sum(usd.values()) / 8)[:, None]
    cn = normale_ore(passi(indice), p["ora"]); sig = np.zeros_like(indice); quando = np.isin(p["ora"], (4, 8, 12))[:, None]
    for L in (24, 48, 72): z = np.nan_to_num(movimento(indice, cn, L)); sig += np.where(quando & (np.abs(z) > SOGLIA_D), np.sign(z), 0)
    tengo = fette(sig / 9, (48, 72)); q = np.zeros_like(p["seg"])
    for c in CORONA:
        i = p["coppie"].index(c); a = ampiezza(passi(p["seg"][:, [i]])); q[:, i] = np.clip(-tengo * np.nan_to_num(RISCHIO / np.sqrt(2) / a), -MAX_COPPIA, MAX_COPPIA)[:, 0]
    return q


def gamba_e(p: dict) -> np.ndarray:
    j = [p["coppie"].index(c) for c in MAGGIORI]; s = p["seg"][:, j]; r = passi(s); cn = normale_ore(r, p["ora"]); durata = (96, 120, 144, 168)
    sig = np.zeros_like(s); quando = (p["ora"] <= 16)[:, None] & (agitazione(r, 9.0) < CALMA)
    for L in durata: z = np.nan_to_num(movimento(s, cn, L)); sig -= np.where(quando & (np.abs(z) > SOGLIA_E), np.sign(z), 0)
    q = np.zeros_like(p["seg"]); q[:, j] = np.clip(fette(sig / (len(durata) * 17), (96, 120)) * np.nan_to_num(0.75 * RISCHIO / ampiezza(r)), -MAX_COPPIA, MAX_COPPIA); return q


def mezzo(p: dict, coppie: list) -> np.ndarray:
    """Logaritmo del prezzo di mezzo alla fine di ogni ora. Unico segnale che usa la tabella delle differenze (eccezione scritta nella scheda): le finestre di 8 e 12 ore cominciano di
    sera, quando sulle emergenti il prezzo di vendita scende solo perche' la differenza si allarga."""
    q = p["t"] + pd.Timedelta(minutes=MINUTO_MEZZO)
    return np.column_stack([p["seg"][:, p["coppie"].index(c)] + np.log1p((spese.differenza(c, q) - spese.RICARICO) / 2) for c in coppie])


def gamba_g(p: dict) -> np.ndarray:
    s = mezzo(p, LONTANE); j = [p["coppie"].index(c) for c in LONTANE]; r = passi(s); cn = normale_ore(r, p["ora"]); durata = (4, 8, 12); sig = np.zeros_like(s)
    quando = ((p["ora"] >= 3) & (p["ora"] <= 11))[:, None] & (agitazione(r, 9.0) < CALMA)
    for L in durata: z = np.nan_to_num(movimento(s, cn, L)); sig += np.where(quando & (np.abs(z) > SOGLIA_G), np.sign(z), 0)
    q = np.zeros_like(p["seg"]); q[:, j] = np.clip(fette(sig / (len(durata) * 9), (72, 96, 120)) * np.nan_to_num(RISCHIO / ampiezza(r)), -1.0, 1.0); return q


GAMBE = {"A": (gamba_a, MAGGIORI), "B": (gamba_b, SIMILI), "D": (gamba_d, MAGGIORI + CORONA), "E": (gamba_e, MAGGIORI), "G": (gamba_g, LONTANE)}


def voluto(p: dict, pesi: dict) -> np.ndarray:
    q = sum(w * GAMBE[g][0](p) for g, w in pesi.items()); q = np.clip(q, -MAX_COPPIA, MAX_COPPIA); return q * np.minimum(1, MAX_CONTO / np.maximum(np.abs(q).sum(1), 1e-9))[:, None]


# ---------------------------------------------------------------- spese all'istante dell'ordine
def forti(t: pd.DatetimeIndex) -> np.ndarray:
    """Entro 5 minuti dalle ore forti della scheda o da una riunione di banca centrale."""
    u = t.tz_localize("UTC"); ny, lo, fr = u.tz_convert(NY), u.tz_convert("Europe/London"), u.tz_convert("Europe/Berlin"); f = np.zeros(len(u), bool)
    vic = lambda x, m: np.abs(x.hour * 60 + x.minute - m) <= 5
    for m in (510, 600, 840): f |= vic(ny, m)
    dopo = np.asarray(u >= pd.Timestamp("2020-01-01", tz="UTC")); f |= np.where(dopo, vic(lo, 420), vic(lo, 570)) | vic(lo, 720)
    f |= np.where(np.asarray(u >= pd.Timestamp("2022-07-01", tz="UTC")), vic(fr, 855), vic(fr, 825))
    fusi = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": NY, "NORGES": "Europe/Oslo", "RBA": "Australia/Sydney", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}
    r = ar.riunioni(); v = np.sort(np.array([pd.Timestamp(f"{a} {b}", tz=fusi[c]).tz_convert("UTC").tz_localize(None).value for c, a, b in zip(r["banca"], r["data"], r["ora_locale"])], np.int64))
    x = t.as_unit("ns").asi8; i = np.searchsorted(v, x); d = np.minimum(np.abs(x - v[np.clip(i, 0, len(v) - 1)]), np.abs(x - v[np.clip(i - 1, 0, len(v) - 1)])); return f | (d <= 5 * 60 * 10 ** 9)


def spese_ore(p: dict, doppie: float = 1.0):
    d, s = np.zeros_like(p["c"]), np.zeros_like(p["c"])
    for j, c in enumerate(p["coppie"]):
        q = p["t"] + pd.to_timedelta(np.nan_to_num(p["xm"][:, j], nan=6), unit="m"); f = forti(q); d[:, j] = spese.differenza(c, q, f) * doppie; s[:, j] = spese.scarto(c) * np.where(f, 3, 1) * doppie
    return d, s


def notti(p: dict, lira_extra: float = 0.0):
    """Interesse della notte che comincia alle 17:00 del giorno di scambio, per chi e' comprato e per chi e' venduto; scritto sull'ultima ora del giorno."""
    g = p["giorno"]; ult = np.r_[g[1:] != g[:-1], True] & (g >= pd.Timestamp("2016-01-01")) & (g <= ar.FINE); k = np.where(ult)[0]; a, b = np.zeros_like(p["c"]), np.zeros_like(p["c"]); gg = pd.DatetimeIndex(g[k])
    for j, c in enumerate(p["coppie"]): a[k, j] = spese.notte(c, gg, 1); b[k, j] = spese.notte(c, gg, -1)
    if lira_extra:                                                                       # solo per il conto a parte della scheda: chi vende lire paga di piu'
        for j, c in enumerate(p["coppie"]):
            if c.endswith("TRY"): a[k, j] -= lira_extra / 360 * np.where(gg.dayofweek == (3 if c in spese.GIOVEDI else 2), 3, 1)
    return a, b


def dollari(p: dict) -> np.ndarray:
    """Quanti dollari vale un'unita' della prima valuta (v1) e della seconda (v2), ora per ora."""
    u = {"USD": np.ones(len(p["t"]))}
    for c in p["coppie"]:
        j = p["coppie"].index(c)
        if c.endswith("USD"): u[c[:3]] = p["ult"][:, j]
        elif c.startswith("USD"): u[c[3:]] = 1 / p["ult"][:, j]
    return np.column_stack([u[c[3:]] for c in p["coppie"]])


# ---------------------------------------------------------------- il conto, ora per ora
@nb.njit(cache=False)
def _conto(vol, x, ult, hi, lo, v2, d, s, su, giu, ora, fine, inizio, conto, banda, lotto, maxc):
    T, N = vol.shape; u = np.zeros(N); pz = ult[inizio - 1].copy(); E = conto; eq = np.full(T, np.nan); peggio = np.full(T, np.nan); leva = np.zeros(T); tot = np.zeros((N, 6))
    ordini = []
    for t in range(inizio, T):
        vuole = not (ora[t] == 17 or ora[t] == 18); E0 = E
        # 1) fino al momento dell'ordine con quello che avevo
        for j in range(N):
            if x[t, j] == x[t, j] and u[j] != 0:
                g = u[j] * (x[t, j] - pz[j]) * v2[t, j]; E += g; tot[j, 0] += g / E0
            if x[t, j] == x[t, j]: pz[j] = x[t, j]
        # 2) ordini
        if vuole:
            lev = 0.0
            for j in range(N): lev += abs(u[j]) * pz[j] * v2[t, j]
            for giro in range(2):                                                    # prima chi riduce, poi chi aumenta
                for j in range(N):
                    if x[t, j] != x[t, j]: continue
                    val = x[t, j] * v2[t, j]; w = vol[t, j] * E / val; w = np.round(w / lotto) * lotto; du = w - u[j]
                    if du == 0 or (abs(du) * val < banda[j] * E and w != 0): continue
                    riduce = abs(w) < abs(u[j]) and w * u[j] >= 0
                    if (giro == 0) != riduce: continue
                    if giro == 1:
                        nuova = lev - abs(u[j]) * val + abs(w) * val
                        if nuova > maxc * E:
                            spazio = maxc * E - (lev - abs(u[j]) * val); w = np.sign(w) * np.floor(max(spazio, 0.0) / val / lotto) * lotto; du = w - u[j]
                            if abs(du) * val < banda[j] * E: continue
                    c = abs(du) * val * s[t, j] + (du * val * d[t, j] if du > 0 else 0.0); lev += (abs(w) - abs(u[j])) * val
                    E -= c; tot[j, 1] -= c / E0; tot[j, 4] += abs(du) * val / E0; tot[j, 5] += 1; ordini.append((t, j, du * val / E0, c / E0, u[j], w)); u[j] = w
        # 3) fino alla fine dell'ora, e quanto si poteva perdere al massimo dentro l'ora
        pg = 0.0; lv = 0.0
        for j in range(N):
            if u[j] != 0:
                if hi[t, j] == hi[t, j]: pg += u[j] * ((lo[t, j] if u[j] > 0 else hi[t, j]) - pz[j]) * v2[t, j]
                g = u[j] * (ult[t, j] - pz[j]) * v2[t, j]; E += g; tot[j, 0] += g / E0; lv += abs(u[j]) * ult[t, j] * v2[t, j]
            pz[j] = ult[t, j]
        peggio[t] = E0 + pg if pg < 0 else E0; leva[t] = lv / E
        if fine[t]:
            for j in range(N):
                if u[j] != 0:
                    n = abs(u[j]) * ult[t, j] * v2[t, j] * (su[t, j] if u[j] > 0 else giu[t, j]); E += n; tot[j, 2 if n > 0 else 3] += n / E0
        eq[t] = E
        if E <= 0: break
    return eq, peggio, leva, tot, ordini


def calcola(n: int, doppie: float = 1.0, pesi: dict | None = None, p: dict | None = None, q: np.ndarray | None = None, conto: float = CONTO, lira_extra: float = 0.0):
    pesi = pesi or RICETTE[n]; coppie = list(dict.fromkeys(c for g in pesi for c in GAMBE[g][1])); coppie += [c for c in MAGGIORI if c not in coppie]      # le maggiori servono anche per i cambi in dollari
    p = p or carica(coppie); q = voluto(p, pesi) if q is None else q; d, s = spese_ore(p, doppie); su, giu = notti(p, lira_extra); g = p["giorno"]; fine = np.r_[g[1:] != g[:-1], True]
    inizio = int(np.where(g >= pd.Timestamp("2016-01-01"))[0][0]); v2 = dollari(p)
    eq, peggio, leva, tot, ordini = _conto(q, p["x"], p["ult"], p["h"], p["l"], v2, d, s, su, giu, p["ora"].astype(np.int64), fine, inizio, conto, np.array([BANDA[c] for c in p["coppie"]]), LOTTO, MAX_CONTO)
    e = pd.Series(eq[fine], index=pd.DatetimeIndex(g[fine])); e = e[e.index >= "2016-01-01"]; cal = ar.calendario()
    e = e[~e.index.duplicated(keep="last")].reindex(cal.union(e.index)).ffill().reindex(cal).fillna(conto); serie = e / e.shift(1).fillna(conto) - 1            # un giorno fuori calendario si somma al giorno dopo
    pg = pd.Series(peggio, index=pd.DatetimeIndex(g)).groupby(level=0).min().reindex(cal); dentro = pg / e.shift(1).fillna(conto) - 1
    pc = pd.DataFrame(tot * 100, index=p["coppie"], columns="lordo spese notti_incassate notti_pagate giro ordini".split()); pc["ordini"] /= 100; pc = pc[pc["ordini"] > 0]
    m = np.isnan(p["x"]) & (np.abs(np.diff(q, axis=0, prepend=q[:1])) > 0.05) & (p["ora"] != 17)[:, None] & (p["ora"] != 18)[:, None]; m[:inizio] = False; saltati = int(m.sum())      # ore con un cambio voluto e nessun prezzo
    op = pd.DataFrame(ordini, columns="t coppia quota spesa prima dopo".split()); op["coppia"] = [p["coppie"][j] for j in op["coppia"]]; op["ora_greenwich"] = [str(p["t"][i])[:16] for i in op.pop("t")]
    return serie.rename("netto"), {"per_coppia": pc, "operazioni": op, "leva": pd.Series(leva, index=p["t"]), "dentro_il_giorno": dentro, "saltati": saltati, "p": p, "q": q}


if __name__ == "__main__":
    n = int(sys.argv[1]); x, a = calcola(n)
    x.rename_axis("giorno").to_csv(QUI / f"serie_ricetta_{n}.csv", float_format="%.8f"); a["per_coppia"].round(3).rename_axis("coppia").to_csv(QUI / f"per_coppia_ricetta_{n}.csv")
    a["operazioni"][["ora_greenwich", "coppia", "quota", "spesa"]].round(6).to_csv(QUI / f"operazioni_ricetta_{n}.csv.gz", index=False)
    y = (1 + x).groupby(x.index.year).prod() - 1; c = (1 + x).cumprod()
    print(f"ricetta {n}: punti per anno", {int(k): round(v * 100, 1) for k, v in y.items()}, "discesa", round(float((c / np.maximum(1, c.cummax()) - 1).min()) * 100, 1), "ordini", len(a["operazioni"]), "ordini rimandati per prezzo mancante", a["saltati"],
          "leva media e massima", round(float(a["leva"][a["leva"].index >= "2016-01-01"].mean()), 2), round(float(a["leva"].max()), 2), "giorno peggiore dall'interno", round(float(a["dentro_il_giorno"].min()) * 100, 1))
