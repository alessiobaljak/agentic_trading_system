"""Prova 348, periodo chiuso (TRECENTOQUARANTOTTESIMA.md, «Prima dell'apertura del 2025-2026»): la versione C, una volta sola.
Il motore è quello di `trecentoquarantottesima.py` (`candidati`, `portafoglio`, `calcola`): qui si cambiano solo date e lettura dei dati.

Uso (dalla radice del repo):
  python3 -W ignore -m research.programma7.trecentoquarantottesima_vault sintetico   # dati inventati
  python3 -W ignore -m research.programma7.trecentoquarantottesima_vault parita      # 2021-2024: 581 operazioni, poi con i buchi riempiti
  python3 -W ignore -m research.programma7.trecentoquarantottesima_vault impronte    # impronte dei dati in casa, senza leggerne i valori
  python3 -W ignore -m research.programma7.trecentoquarantottesima_vault apri        # UNA VOLTA; solo con l'apertura della 348 scritta
  python3 -W ignore -m research.programma7.trecentoquarantottesima_vault accanto     # riprende i soli controlli interrotti
"""
from __future__ import annotations

import contextlib
import functools
import hashlib
import io
import json
import re
import subprocess
import sys
import time
import types
import urllib.error
import urllib.request
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import seconda as sc, tipi_contratto as tc
from research.programma7 import trecentoquarantottesima as p
from research.src import prove, vault

PROVA, VAR, M5, CAPITALE = 348, "C", 288, 1000.0
QUI = Path(__file__).resolve().parent
OUT = QUI / f"vault_{p.ID}"
DATIV = p.RADICE / "research" / "data" / "p348v"
DATI_PROVA = p.DATI
BASE = "https://data.binance.vision/data/futures/um/"
INDICE = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
INIZIO, FINE = sc.giorno(2025, 1, 1), sc.giorno(2026, 12, 31)          # ultimo giorno voluto (incluso)
TETTO = 6 * 10**9
BYTE = [0]


def giorno_di(testo):
    return (pd.Timestamp(testo) - pd.Timestamp("1970-01-01")).days


# ---------------------------------------------------------------- scarico
class Tetto(Exception):
    pass


def prendi(url):
    """Il contenuto di un file, o None se non c'è. Nelle prove su dati inventati si sostituisce."""
    for k in range(5):
        if BYTE[0] > TETTO:
            raise Tetto("scarico oltre 6 GB")
        try:
            b = urllib.request.urlopen(url, timeout=60).read()
            BYTE[0] += len(b)
            return b
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
        except Exception:
            pass
        time.sleep(1 + 2 * k)
    raise RuntimeError(f"non risponde: {url}")


def csv_zip(b, colonne):
    z = zipfile.ZipFile(io.BytesIO(b))
    d = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=colonne, low_memory=False)
    d = d[pd.to_numeric(d[colonne[0]], errors="coerce").notna()].astype(float)
    return d


def registro_file(nome, riga):
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / nome).open("a") as f:
        f.write(json.dumps(riga) + "\n")


def scarica_5m(simbolo, mese, fine, cartella, diario):
    """Il file del mese; dove manca, quelli dei giorni fino a `fine`. Si salva solo il ridotto."""
    f = cartella / simbolo / f"{mese}.npz"
    if f.exists():
        return
    primo = pd.Period(mese, "M").start_time
    b = prendi(f"{BASE}monthly/klines/{simbolo}/5m/{simbolo}-5m-{mese}.zip")
    pezzi, fonti = [], {}
    if b is None:
        for g in pd.date_range(primo, min(pd.Period(mese, "M").end_time.normalize(), pd.to_datetime(fine * 86400, unit="s"))):
            nome = f"{simbolo}-5m-{g.date()}.zip"
            x = prendi(f"{BASE}daily/klines/{simbolo}/5m/{nome}")
            if x is not None:
                pezzi.append(x)
                fonti[nome] = hashlib.sha256(x).hexdigest()
    else:
        pezzi, fonti = [b], {f"{simbolo}-5m-{mese}.zip": hashlib.sha256(b).hexdigest()}
    if pezzi:
        d = pd.concat([csv_zip(x, [0, 1, 2, 3, 4]) for x in pezzi])
        ms = d[0].to_numpy(np.int64)
        ms = np.where(ms > 10**14, ms // 1000, ms)
        k = ms // 86_400_000 <= fine
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(".tmp.npz")
        np.savez_compressed(tmp, t=ms[k] // 300_000, ohlc=d[[1, 2, 3, 4]].to_numpy(float).T[:, k])
        tmp.replace(f)
    registro_file(diario, {"simbolo": simbolo, "mese": mese, "file": fonti})


def scarica_tutti(lavori, fine, cartella, diario):
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda x: scarica_5m(*x, fine, cartella, diario), sorted(lavori)))


# ---------------------------------------------------------------- universo
def fuori_di(pan, tipi=None):
    """Nomi fuori: quelli della prova e i contratti che non sono monete con la classificazione di oggi."""
    tipi = tc.leggi() if tipi is None else tipi
    return p.FUORI | set(pan.get("non_monete") or {}) | {s for s, t in tipi.items() if not tc.e_moneta_ricerca(t)}


def universo(pan, mesi, riempi, tipi=None):
    """(mese -> 50 colonne, mese -> monete che mancano per un buco). riempi: entra anche chi era già quotato e ha almeno 20 giorni su
    30 (media sui giorni presenti), come nel controllo del revisore."""
    V, t0, nomi = pan["quote_volume"], int(pan["t0"]), list(pan["simboli"])
    fuori = fuori_di(pan, tipi)
    ok = np.array([sc.simbolo_base(n, pan.get("rilanci"))[0] not in fuori for n in nomi])
    pres = np.isfinite(V) & (V > 0)
    u, mancanti = {}, {}
    for m in mesi:
        i = giorno_di(m + "-01") - t0
        assert i >= 30 and i <= len(V), f"il pannello non copre i 30 giorni prima di {m}"
        W, b = V[i - 30:i], pres[i - 30:i]
        n = b.sum(0)
        media = np.where(b, W, 0).sum(0) / np.maximum(n, 1)
        prima = pres[:i - 29].any(0)
        J = np.flatnonzero(ok & ((n == 30) | (riempi & prima & (n >= 20))))
        J = J[np.argsort(-media[J], kind="stable")][:50]
        u[m] = [nomi[j] for j in J]
        soglia = media[J[-1]] if len(J) == 50 else 0.0
        buco = np.flatnonzero(ok & prima & pres[i:].any(0) & (n < (20 if riempi else 30)))      # quotata prima e dopo: un buco
        mancanti[m] = {"con_un_buco": len(buco), "che_sarebbero_fra_le_50": int(((n[buco] > 0) & (media[buco] > soglia)).sum()),
                       "nell_universo": len(J)}
    return u, mancanti


def estendi(pan, ultimo, tipi=None):
    """Se il pannello finisce prima di `ultimo`, aggiunge i giorni mancanti dalle candele giornaliere dell'archivio (solo volume e
    chiusura servono all'universo), anche per i contratti nuovi."""
    t0, T = int(pan["t0"]), len(pan["close"])
    if t0 + T - 1 >= ultimo:
        return pan, []
    elenco, segno = [], ""
    while True:
        pre = "data/futures/um/daily/klines/"
        x = prendi(f"{INDICE}?delimiter=/&prefix={pre}&marker={segno}").decode()
        trovati = re.findall(rf"<Prefix>{pre}([^<]+)/</Prefix>", x)
        elenco += trovati
        if "<IsTruncated>true" not in x:
            break
        segno = re.findall(r"<NextMarker>([^<]+)<", x)[-1]
    simboli = [s for s in elenco if s.endswith("USDT")]
    nomi = list(pan["simboli"]) + sorted(set(simboli) - set(pan["simboli"]))
    n = ultimo - t0 + 1
    V, C = (np.full((n, len(nomi)), np.nan) for _ in range(2))
    V[:T, :len(pan["simboli"])], C[:T, :len(pan["simboli"])] = pan["quote_volume"], pan["close"]
    posto = {s: j for j, s in enumerate(nomi)}
    dal = pd.to_datetime((t0 + T) * 86400, unit="s")
    mesi = [str(m) for m in pd.period_range(dal, pd.to_datetime(ultimo * 86400, unit="s"), freq="M")]

    def uno(x):
        s, m = x
        b = prendi(f"{BASE}monthly/klines/{s}/1d/{s}-1d-{m}.zip")
        pezzi = [b] if b is not None else [
            prendi(f"{BASE}daily/klines/{s}/1d/{s}-1d-{g.date()}.zip")
            for g in pd.date_range(m + "-01", min(pd.Period(m, "M").end_time.normalize(), pd.to_datetime(ultimo * 86400, unit="s")))]
        for z in filter(None, pezzi):
            d = csv_zip(z, [0, 4, 7])
            for ms, chiusura, volume in d.to_numpy():
                i = int(ms if ms < 1e14 else ms // 1000) // 86_400_000 - t0
                if T <= i < n:
                    C[i, posto[s]], V[i, posto[s]] = chiusura, volume

    with ThreadPoolExecutor(4) as ex:
        list(ex.map(uno, [(s, m) for s in simboli for m in mesi]))
    return dict(pan, simboli=nomi, quote_volume=V, close=C), mesi


# ---------------------------------------------------------------- il motore della prova con altre date e altri dati
def ore_riempite(casa, cinque5, base, g0, g1):
    """La chiusura di ogni ora dai dati in casa; dove manca, dall'ultima candela a 5 minuti dell'ora."""
    idx = np.arange((g0 - 1) * 24, g1 * 24)
    H = casa.reindex(idx)[["open", "high", "low", "close"]].to_numpy(float).T.copy() if len(casa) else np.full((4, len(idx)), np.nan)
    if cinque5 is not None:
        h5 = cinque5[3][11::12]
        manca = ~np.isfinite(H[3][24:]) & np.isfinite(h5)
        H[3][24:][manca] = h5[manca]
    return H


@contextlib.contextmanager
def motore(g0, g1, cartelle, leggi_ore, regolamenti, riempi_ore):
    """Dentro il blocco il motore della prova lavora su [g0, g1) con questi dati; all'uscita tutto torna com'era."""
    vecchi = {k: getattr(p, k) for k in ("G0", "G1", "T0", "N", "cinque", "ore", "sc")}
    t0, n = g0 * M5, (g1 - g0) * M5

    def cinque(s):
        a = np.full((4, n), np.nan)
        for c in cartelle:
            for f in sorted((c / s).glob("????-??.npz")):
                z = np.load(f)
                i = z["t"] - t0
                k = (i >= 0) & (i < n)
                a[:, i[k]] = z["ohlc"][:, k]
        return a

    def ore(col):
        base, _, al = sc.simbolo_base(col)
        a = cinque(base) if riempi_ore else None
        if a is not None and al is not None:
            a[:, max(0, min(n, (al - g0) * M5)):] = np.nan
        return ore_riempite(leggi_ore(col), a, base, g0, g1)

    try:
        p.G0, p.G1, p.T0, p.N, p.cinque, p.ore = g0, g1, t0, n, cinque, ore
        p.sc = types.SimpleNamespace(simbolo_base=sc.simbolo_base, giorno=sc.giorno, data=sc.data, _regolamenti=regolamenti)
        yield
    finally:
        for k, v in vecchi.items():
            setattr(p, k, v)


def filtri():
    return json.loads((QUI / "risultati_ottantaseiesima" / "filtri_binance_2026-11-06.json").read_text())["vero"]


# ---------------------------------------------------------------- misure
def riassunto(E, ops, saltate, g0, g1):
    idx = np.arange(g0, g1 + 1)
    e = pd.Series(E, index=idx)
    gg = pd.Series(E[1:] / E[:-1] - 1, index=idx[:-1])
    date = pd.to_datetime(gg.index * 86400, unit="s")
    primo = g0 + (-(g0 + 3)) % 7                                           # il primo lunedì
    lun = np.arange(primo, g1 - 6, 7)
    w = pd.Series([e[g + 7] / e[g] - 1 for g in lun], index=lun)
    anni = (1 + gg).groupby(date.year).prod() - 1
    d = pd.DataFrame([dict(giorno_uscita=o["u"] // M5 + g0, giorno=o["t"] // M5 + g0, s=o["s"], tipo=o["tipo"], t=o["t"], u=o["u"],
                           L=o["L"], px=o["px"], q=o["q"], qb=o["qb"], b0=o["b0"], bx=o["bx"], lordo=o["lordo"], spese=o["spese"],
                           funding=o["funding"], netto=o["netto"], cap=o["cap"], valore=o["valore"], coperta=o["coperta"]) for o in ops])
    out = {"entrate": len(d), "composto": float(E[-1] / E[0] - 1), "finale": float(E[-1]),
           "per_anno": {int(a): float(v) for a, v in anni.items()},
           "sharpe_settimane": float(w.mean() / w.std() * 52**0.5) if len(w) > 1 and w.std() > 0 else 0.0,
           "sharpe_giorni": float(gg.mean() / gg.std() * 365**0.5) if gg.std() > 0 else 0.0,
           "discesa": float((e / e.cummax() - 1).min()), "saltate": saltate,
           "mesi": {str(k): float(v) for k, v in ((1 + gg).groupby(date.strftime("%Y-%m")).prod() - 1).items()},
           "dieci_giorni": [[sc.data(int(k)), float(v)] for k, v in gg.reindex(gg.abs().sort_values(ascending=False).index[:10]).items()]}
    if len(d):
        q = d.netto / d.cap
        monete = q.groupby(d.s).sum()
        out.update(dieci_monete=[[k, float(monete[k])] for k in monete.abs().sort_values(ascending=False).index[:10]],
                   senza_copertura=float((d.qb == 0).mean()), coperta_media=float(d.coperta.mean()),
                   durata_ore=float(((d.u - d.t) / 12).mean()), vinte=float((d.netto > 0).mean()),
                   vincita=float(q[q > 0].mean()), perdita=float(q[q <= 0].mean()),
                   lordo=float((d.lordo / d.cap).sum()), spese=float((d.spese / d.cap).sum()), funding=float((d.funding / d.cap).sum()),
                   uscite=d.tipo.value_counts().to_dict(),
                   peggiori=[[r.s, sc.data(int(r.giorno)), float(r.netto / r.valore), r.tipo]
                             for r in d.assign(q=q).nsmallest(10, "q").itertuples()])
    return w, gg, d, out


def criterio(m):
    a = m["per_anno"]
    punti = {"2025 positivo": a.get(2025, 0) > 0, "2026 positivo": a.get(2026, 0) > 0,
             "Sharpe dei due insieme almeno 0,5": m["sharpe_settimane"] >= 0.5}
    return {"punti": {k: bool(v) for k, v in punti.items()}, "passa": bool(all(punti.values()))}


# ---------------------------------------------------------------- ordini tolti dopo N secondi (scambi singoli)
def primo_sotto(base, giorno, tratti):
    """tratti [(chiave, inizio_ms, livello)]: per ognuno il secondo del primo scambio sotto il livello nei 300 s da inizio. Il file
    degli scambi del giorno si legge in corrente e si lascia appena finita l'ultima candela. {} se il file non c'è."""
    g = str(pd.to_datetime(giorno * 86400, unit="s").date())
    url = f"{BASE}daily/aggTrades/{base}/{base}-aggTrades-{g}.zip"
    fine, out = max(a for _, a, _ in tratti) + 300_000, {}
    for k in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as h:
                testa = h.read(30)
                h.read(int.from_bytes(testa[26:28], "little") + int.from_bytes(testa[28:30], "little"))
                z, resto, finito = zlib.decompressobj(-15), b"", False
                while not finito:
                    b = h.read(1 << 18)
                    BYTE[0] += len(b)
                    if BYTE[0] > TETTO:
                        raise Tetto("scarico oltre 6 GB")
                    t = resto + (z.decompress(b) if b else z.flush())
                    if b:
                        c = t.rfind(b"\n")
                        t, resto = t[:c + 1], t[c + 1:]
                    finito = not b
                    if t:
                        x = pd.read_csv(io.BytesIO(t), header=None, usecols=[1, 5], dtype=str)
                        x = x[x[5].str.isdigit()]
                        if len(x):
                            ms, prezzo = x[5].astype(np.int64).to_numpy(), x[1].astype(float).to_numpy()
                            for chiave, a, L in tratti:
                                w = np.flatnonzero((ms >= a) & (ms < a + 300_000) & (prezzo < L))
                                if chiave not in out and len(w):
                                    out[chiave] = (ms[w[0]] - a) / 1000
                            finito = finito or ms[-1] >= fine
            return out
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return {}
        except (urllib.error.URLError, OSError, zlib.error):
            pass
        time.sleep(1 + 2 * k)
    raise RuntimeError(f"non risponde: {url}")


def tolti_dopo(cand, funding, filtri_, n, ritardo, tempi, g0, rilanci, leggi_tempi=primo_sotto):
    """Il conto con gli ordini che si riempiono in ordine di tempo e gli altri tolti `ritardo` secondi dopo la decima posizione.
    Dove gli scambi mancano il secondo è 0 (si riempie: scelta severa). Si ripete finché ogni candela piena ha i suoi tempi."""
    senza = 0
    for _ in range(8):
        piene = set()
        E, ops, sal = p.portafoglio(cand, funding, filtri_, n, tempi=tempi, ritardo=ritardo, piene=piene, solo_copertura=True)
        nuovi = [x for x in cand if x["t"] in piene and (x["s"], x["t"]) not in tempi]
        if not nuovi:
            break
        gruppi = {}
        for x in nuovi:
            base = sc.simbolo_base(x["s"], rilanci)[0]
            gruppi.setdefault((base, x["t"] // M5 + g0), []).append(((x["s"], x["t"]), (g0 * M5 + x["t"]) * 300_000, x["L"]))
        with ThreadPoolExecutor(4) as ex:
            for (k, tr), r in zip(gruppi.items(), ex.map(lambda kv: leggi_tempi(*kv[0], kv[1]), gruppi.items())):
                for chiave, _a, _L in tr:
                    senza += chiave not in r
                    tempi[chiave] = r.get(chiave, 0.0)
    return E, ops, sal, senza


# ---------------------------------------------------------------- il momento peggiore minuto per minuto
@functools.lru_cache(maxsize=4000)
def minuti(tipo, simbolo, giorno):
    """(massimo, minimo, chiusura) al minuto di un giorno; `tipo` = klines o markPriceKlines."""
    g = str(pd.to_datetime(giorno * 86400, unit="s").date())
    a = np.full((3, 1440), np.nan)
    b = prendi(f"{BASE}daily/{tipo}/{simbolo}/1m/{simbolo}-1m-{g}.zip")
    if b:
        d = csv_zip(b, [0, 2, 3, 4])
        i = (d[0].to_numpy() // 60_000 - giorno * 1440).astype(int)
        k = (i >= 0) & (i < 1440)
        a[:, i[k]] = d.loc[k, [2, 3, 4]].to_numpy().T
    return a                                                # NaN dove manca: si riempie in `momento_peggiore`


def ultimo_noto(chiusure):
    w = np.flatnonzero(np.isfinite(chiusure))
    return float(chiusure[w[-1]]) if len(w) else np.nan


def riempi_prezzi(a, prima):
    """(massimo, minimo, chiusura): dove manca vale l'ultima chiusura nota (`prima` = quella che si ha all'inizio). Rende anche i buchi."""
    manca = ~np.isfinite(a).all(0)
    c = pd.Series(a[2]).ffill().fillna(prima).to_numpy()
    return np.vstack([np.where(manca, c, a[0]), np.where(manca, c, a[1]), np.where(manca, c, a[2])]), manca


def momento_peggiore(E, d, giorni, g0, rilanci, tipo, leggi_minuti=minuti):
    """Per ogni giorno: moneta al minimo del minuto, Bitcoin al massimo; rispetto alla mezzanotte e al massimo delle mezzanotti. Un
    prezzo che manca non toglie niente alle altre: vale l'ultimo noto (del giorno, di ieri o, se non c'è, quello d'entrata) e si conta."""
    picco = np.maximum.accumulate(E)
    righe = []
    for g in sorted(giorni):
        k = g - g0
        su = d[(d.t // M5 <= k) & (d.u // M5 >= k)]
        tot, senza, minuti_senza = np.zeros(1440), set(), 0

        def giorno_di_(simbolo, entrata):
            a = leggi_minuti(tipo, simbolo, g)
            ieri = ultimo_noto(leggi_minuti(tipo, simbolo, g - 1)[2]) if not np.isfinite(a[2, 0]) or entrata[1] else np.nan
            if not np.isfinite(ieri):
                ieri = entrata[0]
            return a, riempi_prezzi(a, ieri), ieri

        for o in su.itertuples():
            base = sc.simbolo_base(o.s, rilanci)[0]
            vecchia = o.t // M5 < k                                            # aperta prima di oggi: serve la chiusura di ieri
            grezzo, (a, manca), ieri = giorno_di_(base, (o.L, vecchia))
            _, (bt, manca_b), ieri_b = giorno_di_(p.BTC, (o.b0, vecchia))
            parte = o.q * (ieri - o.L) - o.qb * (ieri_b - o.b0) if vecchia else 0.0
            da = max((o.t - k * M5) * 5, 0)
            if not vecchia:                                                     # primo minuto della candela sotto il livello
                w = np.flatnonzero(grezzo[1, da:da + 5] < o.L)
                da += int(w[0]) if len(w) else 0
            al = min((o.u - k * M5) * 5 + 4, 1439)
            s = slice(da, al + 1)
            tot[s] += o.q * (np.fmin(a[1, s], a[2, s]) - o.L) - o.qb * (bt[0, s] - o.b0) - parte
            if al < 1439:
                tot[al + 1:] += o.netto - parte
            buchi = int((manca[s] | manca_b[s]).sum())
            if buchi:
                senza.add(o.s)
                minuti_senza += buchi
        v = E[k] + tot
        righe.append(dict(giorno=sc.data(int(g)), dalla_mezzanotte=float(v.min() / E[k] - 1), dal_massimo=float(v.min() / picco[k] - 1),
                          posizioni=len(su), senza_prezzo=len(senza), minuti_senza_prezzo=minuti_senza))
    return righe


def giorni_da_guardare(gg, d, g0, cartelle=None, rilanci=None):
    """I dieci giorni con il minimo più basso del conto a 5 minuti (moneta al minimo, Bitcoin al massimo della candela), contato dalla
    mezzanotte, più i dieci contati dal massimo delle mezzanotti. Le candele sono quelle già scaricate."""
    if not len(d):
        return []
    n, cache = len(gg) * M5, {}
    cartelle = cartelle or [DATIV]

    def cinque(simbolo):
        if simbolo not in cache:
            a = np.full((4, n), np.nan)
            for c in cartelle:
                for f in sorted((c / simbolo).glob("????-??.npz")):
                    z = np.load(f)
                    i = z["t"] - g0 * M5
                    k = (i >= 0) & (i < n)
                    a[:, i[k]] = z["ohlc"][:, k]
            cache[simbolo] = (a[1], a[2], pd.Series(a[3]).ffill().to_numpy())
        return cache[simbolo]

    E = np.r_[1.0, np.cumprod(1 + gg.to_numpy())] * CAPITALE
    picco = np.maximum.accumulate(E)
    tot = np.zeros((len(gg), M5))
    usati = np.zeros(len(gg), bool)
    hb = cinque(p.BTC)
    for o in d.itertuples():
        a = cinque(sc.simbolo_base(o.s, rilanci)[0])
        for k in range(o.t // M5, o.u // M5 + 1):
            usati[k] = True
            parte = 0.0
            if o.t // M5 < k:
                ieri = a[2][k * M5 - 1] if np.isfinite(a[2][k * M5 - 1]) else o.L
                ieri_b = hb[2][k * M5 - 1] if np.isfinite(hb[2][k * M5 - 1]) else o.b0
                parte = o.q * (ieri - o.L) - o.qb * (ieri_b - o.b0)
            da, al = max(o.t - k * M5, 0), min(o.u - k * M5, M5 - 1)
            s = slice(k * M5 + da, k * M5 + al + 1)
            chius, chius_b = np.where(np.isfinite(a[2][s]), a[2][s], o.L), np.where(np.isfinite(hb[2][s]), hb[2][s], o.b0)
            basso = np.where(np.isfinite(a[1][s]), a[1][s], chius)
            alto = np.where(np.isfinite(hb[0][s]), hb[0][s], chius_b)
            tot[k, da:al + 1] += o.q * (basso - o.L) - o.qb * (alto - o.b0) - parte
            if al < M5 - 1:
                tot[k, al + 1:] += o.netto - parte
    minimo = E[:-1] + tot.min(1)
    scelti = set()
    for rif in (E[:-1], picco[:-1]):
        x = pd.Series(np.where(usati, minimo / rif - 1, np.nan)).dropna()
        scelti |= {int(k) + g0 for k in x.nsmallest(10).index}
    return sorted(scelti)


def posizioni_massime(d):
    k = np.zeros(int(d.u.max()) + 2) if len(d) else np.zeros(1)
    for t, u in zip(d.t if len(d) else [], d.u if len(d) else []):
        k[t] += 1
        k[u + 1] -= 1
    return int(np.cumsum(k).max())


# ---------------------------------------------------------------- parità
def parita():
    pan = vault.pannello_sviluppo()
    mesi = [str(m) for m in pd.period_range("2021-01", "2024-12", freq="M")]
    g0, g1 = sc.giorno(2021, 1, 1), sc.giorno(2025, 1, 1)
    u, buchi_prima = universo(pan, mesi, False)
    assert u == json.loads((p.RIS / "universo.json").read_text()), "l'universo di allora non torna"
    reg = lambda s, api=False: sc._regolamenti(s, api=False)
    pubblicate = pd.read_csv(p.RIS / "operazioni_C.csv.gz")
    serie = pd.read_csv(p.RIS / "settimane_C.csv.gz").netto.to_numpy()
    with motore(g0, g1, [DATI_PROVA], vault.ore_sviluppo, reg, False):
        E, ops, sal = p.calcola(VAR, False, pan, u, filtri(), solo_copertura=True)
    w, gg, d, m = riassunto(E, ops, sal, g0, g1)
    netto = float(np.sum([o["netto"] for o in ops]))
    misure = json.loads((p.RIS / "misure.json").read_text())["C"]
    settimanale = float((1 + w).prod() - 1)                 # la misura pubblicata: 208 settimane dal 4 gennaio 2021
    out = {"allora": {"operazioni": len(ops), "composto": settimanale, "composto_pubblicato": misure["netto_composto"],
                      "finale": m["finale"], "finale_pubblicato": misure["finale"],
                      "scarto_massimo_settimane": float(np.abs(w.to_numpy()[:len(serie)] - serie).max()),
                      "netto_operazioni": netto, "netto_pubblicato": float(pubblicate.netto.sum()), "saltate": sal}}
    a = out["allora"]
    a["uguale"] = bool(len(ops) == 581 and abs(m["finale"] - misure["finale"]) < 1e-6 and a["scarto_massimo_settimane"] < 1e-12)
    print("allora:", len(ops), "operazioni, composto delle settimane", round(settimanale, 4), "pubblicato", round(misure["netto_composto"], 4),
          "uguale", a["uguale"], flush=True)
    u2, buchi_dopo = universo(pan, mesi, True)
    lavori, nuove = set(), {}
    for mese in mesi:
        for c in set(u2[mese]) - set(u[mese]):
            nuove.setdefault(c, []).append(mese)
            for q in (pd.Period(mese, "M"), pd.Period(mese, "M") + 1):
                if str(q) <= "2024-12":
                    lavori.add((sc.simbolo_base(c, pan.get("rilanci"))[0], str(q)))
    scarica_tutti(lavori, vault.GIORNO_FINE, DATIV, "parita_scarico.jsonl")
    with motore(g0, g1, [DATIV, DATI_PROVA], vault.ore_sviluppo, reg, True):
        E2, ops2, sal2 = p.calcola(VAR, False, pan, u2, filtri(), solo_copertura=True)
    w2, _, d2, m2 = riassunto(E2, ops2, sal2, g0, g1)
    settimanale2 = float((1 + w2).prod() - 1)
    out["buchi_riempiti"] = {"operazioni": len(ops2), "composto": settimanale2, "differenza_composto": settimanale2 - settimanale,
                             "per_anno": m2["per_anno"], "sharpe_settimane": m2["sharpe_settimane"], "discesa": m2["discesa"],
                             "mesi_cambiati": sum(u[x] != u2[x] for x in mesi), "monete_in_piu": sorted(nuove), "saltate": sal2}
    out["mancanti_per_mese"] = {"allora": buchi_prima, "riempiti": buchi_dopo}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "parita.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print("buchi riempiti:", len(ops2), "operazioni, composto", round(settimanale2, 4), "differenza",
          round(settimanale2 - settimanale, 4), "per anno", {a_: round(x, 4) for a_, x in m2["per_anno"].items()}, "mesi cambiati", out["buchi_riempiti"]["mesi_cambiati"], flush=True)
    for k, x in (("allora", buchi_prima), ("riempiti", buchi_dopo)):
        print(k, "mesi con monete fra le 50 mancanti:", {m_: v["che_sarebbero_fra_le_50"] for m_, v in x.items() if v["che_sarebbero_fra_le_50"]},
              "| mesi con meno di 50:", {m_: v["nell_universo"] for m_, v in x.items() if v["nell_universo"] < 50})


# ---------------------------------------------------------------- impronte
def impronte():
    """SHA-256 dei file in casa che l'apertura leggerà. Si leggono solo i byte, mai i valori."""
    from research.programma6 import dati as d6, funding_api as fa
    from research.programma6 import quarta as qa
    voci = [Path(sc.PANNELLO), Path(tc.FILE), QUI / "risultati_ottantaseiesima" / "filtri_binance_2026-11-06.json"]
    voci += sorted(Path(d6.DATI6).glob("*_1h.pkl"))
    voci += sorted(f for f in Path(qa.DATI).glob("*/ore/*.zip") if re.search(r"-(2025|2026)-\d\d", f.name))
    voci += sorted(f for f in Path(sc.DATI).glob("*/funding/*.zip") if re.search(r"-(2025|2026)-\d\d", f.name))
    voci += sorted(f for f in Path(sc.DATI).glob(f"*/{fa.CARTELLA}/*") if f.is_file())
    gruppi = {}
    for f in voci:
        if f.is_file():                                     # un'impronta per cartella: quella delle impronte dei suoi file in ordine
            nome = f if f.parent.name not in ("ore", "funding", fa.CARTELLA) else f.parent
            gruppi.setdefault(str(nome.relative_to(p.RADICE)), []).append(f"{f.name} {hashlib.sha256(f.read_bytes()).hexdigest()}")
    out = {k: {"file": len(x), "sha256": hashlib.sha256("\n".join(sorted(x)).encode()).hexdigest()} for k, x in sorted(gruppi.items())}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "impronte.json").write_text(json.dumps(out, indent=1) + "\n")
    print("impronte:", sum(x["file"] for x in out.values()), "file in", len(out), "voci")


# ---------------------------------------------------------------- apertura
def pronto_per_aprire():
    if str(PROVA) not in vault.aperture():
        raise vault.PeriodoChiuso("la prova 348 non è in research/vault/aperture.json")
    if (OUT / "misure.json").exists():
        raise SystemExit("FERMO: i risultati del periodo chiuso ci sono già (si calcola una volta sola)")
    file = [str(Path(__file__).resolve()), str(Path(p.__file__).resolve())]
    stato = subprocess.run(["git", "status", "--porcelain", "--"] + file, capture_output=True, text=True, cwd=QUI).stdout.strip()
    if stato:
        raise SystemExit(f"FERMO: codice non committato: {stato}")


def ultimo_giorno():
    """L'ultimo giorno intero presente per Bitcoin, dal 31 dicembre 2026 all'indietro. Si scrive prima del calcolo."""
    for g in range(FINE, INIZIO, -1):
        d = str(pd.to_datetime(g * 86400, unit="s").date())
        for url in (f"{BASE}daily/klines/BTCUSDT/5m/BTCUSDT-5m-{d}.zip", f"{BASE}monthly/klines/BTCUSDT/5m/BTCUSDT-5m-{d[:7]}.zip"):
            b = prendi(url)
            if b is not None:
                ms = csv_zip(b, [0])[0].to_numpy()
                ms = np.where(ms > 1e14, ms // 1000, ms)
                if ((ms // 86_400_000) == g).sum() == M5:
                    return g
    raise SystemExit("FERMO: nessun giorno intero di Bitcoin")


def funding_chiuso(mesi):
    cache = {}

    def leggi(base, api=False):
        if base not in cache:
            casa = sc._regolamenti(base, api=True)
            parti = [x[["ts", "tasso"]] for x in casa[:2] if len(x)]
            for m in mesi:
                if parti and any((pd.to_datetime(x.ts, unit="ms").dt.strftime("%Y-%m") == m).sum() >= 80 for x in parti):
                    continue
                b = prendi(f"{BASE}monthly/fundingRate/{base}/{base}-fundingRate-{m}.zip")
                if b is not None:
                    d = csv_zip(b, [0, 2])
                    parti.append(pd.DataFrame({"ts": d[0].astype(np.int64), "tasso": d[2]}))
            a = pd.concat(parti) if parti else pd.DataFrame({"ts": np.array([], np.int64), "tasso": np.array([])})
            cache[base] = a.loc[~(a.ts // 60_000).duplicated()].sort_values("ts")
        return (cache[base],)
    return leggi, cache


def apri():
    pronto_per_aprire()
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        _apri()
    except BaseException as e:
        prove.registra(p.ID, "C_chiuso_errore", {"variante": VAR, "periodo": "chiuso"}, "5m", 0, {}, "errore", note=repr(e)[:300], seme=p.SEME)
        raise


def _apri():
    fine = ultimo_giorno()
    (OUT / "fine.json").write_text(json.dumps({"ultimo_giorno": sc.data(fine), "scritto": pd.Timestamp.now("UTC").isoformat()}) + "\n")
    g0, g1 = INIZIO, fine + 1
    mesi = [str(m) for m in pd.period_range("2025-01", sc.data(fine)[:7], freq="M")]
    pan = vault.pannello_aperto(PROVA)
    pan = vault._taglia(pan, fine)
    primo_ultimo = giorno_di(mesi[-1] + "-01") - 1
    pan, estesi = estendi(pan, primo_ultimo)
    u, mancanti = universo(pan, mesi, True)
    (OUT / "universo.json").write_text(json.dumps(u))
    lavori = {(p.BTC, str(m)) for m in pd.period_range("2024-12", mesi[-1], freq="M")}
    for m, x in u.items():                                           # il mese dell'universo, quello prima e quello dopo
        for c in x:
            base = sc.simbolo_base(c, pan.get("rilanci"))[0]
            per = pd.Period(m, "M")
            lavori |= {(base, str(q)) for q in (per - 1, per, per + 1) if str(q) <= mesi[-1]}
    scarica_tutti(lavori, fine, DATIV, "vault_scarico.jsonl")
    print("scaricati", len(lavori), "file del mese,", round(BYTE[0] / 1e9, 2), "GB, fine", sc.data(fine), flush=True)
    reg, _ = funding_chiuso(mesi)
    F = filtri()
    with motore(g0, g1, [DATIV], lambda col: vault.ore_aperte(PROVA, col), reg, True):
        racc = {}
        E, ops, sal = p.calcola(VAR, False, pan, u, F, raccolta=racc, solo_copertura=True)
        w, gg, d, m = riassunto(E, ops, sal, g0, g1)
        esito = criterio(m)
        # il risultato che decide si salva subito; il resto si aggiunge accanto
        w.rename("netto").rename_axis("lunedi").to_csv(OUT / "vault_settimane_C.csv.gz")
        gg.rename("netto").rename_axis("giorno").to_csv(OUT / "vault_giorni_C.csv.gz")
        d.set_index("giorno_uscita").to_csv(OUT / "vault_operazioni_C.csv.gz")
        tutto = {"criterio": esito, "C": m, "fine": sc.data(fine), "mesi_estesi_dall_archivio": estesi, "monete_mancanti": mancanti}
        scrivi(tutto)
        prove.registra(p.ID, "C_chiuso", {"variante": VAR, "X": p.VERSIONI[VAR], "dal": sc.data(g0), "al": sc.data(fine)}, "5m",
                       m["entrate"], {k: m[k] for k in ("composto", "per_anno", "sharpe_settimane", "discesa")},
                       "PASSA" if esito["passa"] else "NON PASSA", note="periodo chiuso", seme=p.SEME)
        controlli(tutto, racc, pan, u, F, E, gg, d, g0, g1)
    print("criterio", esito, m["per_anno"], round(m["sharpe_settimane"], 2), flush=True)


def controlli(tutto, racc, pan, u, F, E, gg, d, g0, g1):
    """I controlli che non decidono (dentro il blocco `motore`). Quelli già in `tutto["accanto"]` non si rifanno."""
    cand, fnd, rilanci = racc["cand"], racc["funding"], pan.get("rilanci")
    extra = {k: v for k, v in tutto.get("accanto", {}).items() if not isinstance(v, str)}

    def uno_(nome, fa_):                                     # se uno si rompe si scrive e si va avanti
        if nome in extra:
            return
        try:
            extra[nome] = fa_()
        except Exception as e:
            extra[nome] = f"non calcolato: {e!r}"[:300]
        tutto.update(accanto=extra, byte_scaricati=BYTE[0])
        scrivi(tutto)
        print("accanto:", nome, "fatto" if not isinstance(extra[nome], str) else extra[nome], flush=True)

    def conto_con(**opz):
        Ex, ox, sx = p.portafoglio(cand, fnd, F, p.N, solo_copertura=True, **opz)
        x = riassunto(Ex, ox, sx, g0, g1)[3]
        if "fisso" in opz:
            giorni_ = pd.to_datetime(np.arange(g0, g1) * 86400, unit="s")
            x["per_anno_somma_su_1000"] = {int(a): float(v) for a, v in pd.Series(np.diff(Ex) / 1000, index=giorni_).groupby(giorni_.year).sum().items()}
        return x

    uno_("fisso_100", lambda: conto_con(fisso=100.0))
    uno_("copertura_senza_passo", lambda: conto_con(esatta=True))
    uno_("severa", lambda: riassunto(*p.calcola(VAR, True, pan, u, F, solo_copertura=True), g0, g1)[3])
    scelti = []

    def peggiori(tipo):
        if not scelti:
            scelti.extend(giorni_da_guardare(gg, d, g0, rilanci=rilanci))
        return momento_peggiore(E, d, scelti, g0, rilanci, tipo)

    for nome, tipo in (("scambi", "klines"), ("prezzo_di_riferimento", "markPriceKlines")):
        uno_(f"momento_peggiore_{nome}", lambda: peggiori(tipo))
    tempi = {}                                               # per ultimo: è lo scarico grosso (scambi singoli)
    for s_ in (5, 60):
        def dopo(s_=s_):
            Ex, ox, sx, senza = tolti_dopo(cand, fnd, F, p.N, s_, tempi, g0, rilanci)
            _, gx, dx, x = riassunto(Ex, ox, sx, g0, g1)
            righe = momento_peggiore(Ex, dx, giorni_da_guardare(gx, dx, g0, rilanci=rilanci), g0, rilanci, "klines")
            return dict(x, riempimenti_senza_scambi=senza, candele_guardate=len({t for _, t in tempi}), posizioni_massime=posizioni_massime(dx),
                        momento_peggiore=min(righe, key=lambda r: r["dal_massimo"]) if righe else None, liquidazione="non calcolata")
        uno_(f"tolti_dopo_{s_}_s", dopo)


def riprendi():
    """Il comando `accanto`: rifà solo i controlli mancanti. Il risultato salvato non si tocca."""
    if str(PROVA) not in vault.aperture():
        raise vault.PeriodoChiuso("la prova 348 non è in research/vault/aperture.json")
    if not (OUT / "misure.json").exists():
        raise SystemExit("FERMO: il risultato non c'è ancora: si usa `apri`")
    tutto = json.loads((OUT / "misure.json").read_text())
    for k in ("per_anno",):
        tutto["C"][k] = {int(a): v for a, v in tutto["C"][k].items()}
    fine = giorno_di(json.loads((OUT / "fine.json").read_text())["ultimo_giorno"])
    g0, g1 = INIZIO, fine + 1
    mesi = [str(m) for m in pd.period_range("2025-01", sc.data(fine)[:7], freq="M")]
    pan = vault._taglia(vault.pannello_aperto(PROVA), fine)
    u = json.loads((OUT / "universo.json").read_text())
    reg, _ = funding_chiuso(mesi)
    F = filtri()
    with motore(g0, g1, [DATIV], lambda col: vault.ore_aperte(PROVA, col), reg, True):
        racc = {}
        E, ops, sal = p.calcola(VAR, False, pan, u, F, raccolta=racc, solo_copertura=True)
        _, gg, d, m = riassunto(E, ops, sal, g0, g1)
        if abs(m["composto"] - tutto["C"]["composto"]) > 1e-9 or m["entrate"] != tutto["C"]["entrate"]:
            raise SystemExit("FERMO: il conto rifatto non è quello salvato")
        controlli(tutto, racc, pan, u, F, E, gg, d, g0, g1)
    print("controlli accanto completati", flush=True)


def scrivi(t):
    """misure.json e il rapporto, con quello che c'è."""
    tmp = OUT / "misure.tmp"
    tmp.write_text(json.dumps(t, indent=1, ensure_ascii=False, default=float) + "\n")
    tmp.replace(OUT / "misure.json")
    pc = lambda x: f"{x * 100:+.1f}%".replace(".", ",")
    m, e, A = t["C"], t["criterio"], t.get("accanto", {})
    righe = ["# Prova 348: periodo chiuso (versione C)", "",
             f"Dal 1° gennaio 2025 al {t['fine']}. Conto da 1.000 USDT, composto.", "", "## Criterio (solo questo decide)"]
    righe += [f"* {k}: {'sì' if v else 'no'}" for k, v in e["punti"].items()]
    righe += [f"", f"**Esito: {'PASSA' if e['passa'] else 'NON PASSA'}**", "",
              f"2025 {pc(m['per_anno'].get(2025, 0))}, 2026 {pc(m['per_anno'].get(2026, 0))}; composto {pc(m['composto'])}; Sharpe "
              f"(settimane) {m['sharpe_settimane']:.2f}, (giorni) {m['sharpe_giorni']:.2f}; discesa alle mezzanotti {pc(m['discesa'])}; "
              f"{m['entrate']} entrate; senza copertura {pc(m.get('senza_copertura', 0))}.", "", "## Accanto (non decide)", "",
              "| conto | 2025 | 2026 | composto | discesa | entrate |", "|---|---|---|---|---|---|"]
    righe += [f"| {k} | {v} |||||" for k, v in A.items() if isinstance(v, str)]
    for nome, x in [("C", m)] + [(k, v) for k, v in A.items() if isinstance(v, dict)]:
        righe.append(f"| {nome} | {pc(x['per_anno'].get(2025, 0))} | {pc(x['per_anno'].get(2026, 0))} | {pc(x['composto'])} | "
                     f"{pc(x['discesa'])} | {x['entrate']} |")
    for k, x in A.items():
        if k.startswith("tolti_dopo") and isinstance(x, dict) and x.get("momento_peggiore"):
            r = x["momento_peggiore"]
            righe += ["", f"{k}: momento peggiore {pc(r['dal_massimo'])} dal massimo e {pc(r['dalla_mezzanotte'])} dalla mezzanotte ({r['giorno']}); "
                      f"posizioni aperte insieme al massimo {x['posizioni_massime']}. La liquidazione non è calcolata: il conto vero potrebbe essere chiuso dalla borsa."]
    for k in ("momento_peggiore_scambi", "momento_peggiore_prezzo_di_riferimento"):
        if isinstance(A.get(k), list):
            righe += ["", f"## {k.replace('_', ' ').capitalize()}", "", "| giorno | dalla mezzanotte | dal massimo | posizioni | monete senza un prezzo (minuti) |", "|---|---|---|---|---|"]
            righe += [f"| {r['giorno']} | {pc(r['dalla_mezzanotte'])} | {pc(r['dal_massimo'])} | {r['posizioni']} | {r['senza_prezzo']} ({r['minuti_senza_prezzo']}) |"
                      for r in sorted(A[k], key=lambda r: r["dal_massimo"])]
    righe += ["", "## Mese per mese", "", "| mese | netto | mancanti fra le 50 | monete |", "|---|---|---|---|"]
    righe += [f"| {k} | {pc(v)} | {t['monete_mancanti'].get(k, {}).get('che_sarebbero_fra_le_50', 0)} | "
              f"{t['monete_mancanti'].get(k, {}).get('nell_universo', 0)} |" for k, v in m["mesi"].items()]
    righe += ["", "## Dieci giorni che pesano di più", ""] + [f"* {g}: {pc(v)}" for g, v in m["dieci_giorni"]]
    righe += ["", "## Dieci monete che pesano di più (somma sul conto)", ""] + [f"* {s}: {pc(v)}" for s, v in m.get("dieci_monete", [])]
    righe += ["", "## Dieci casi peggiori", ""] + [f"* {s} {g}: {pc(v)} sulla posizione ({tp})" for s, g, v, tp in m.get("peggiori", [])]
    (OUT / "VAULT_TRECENTOQUARANTOTTESIMA.md").write_text("\n".join(righe) + "\n")


# ---------------------------------------------------------------- prove su dati inventati
def sintetico():
    import tempfile
    global OUT, prendi
    n = 3 * M5
    uno_ = lambda v: np.tile(np.full((4, 1), float(v)), n)
    B, A = uno_(40000), uno_(100)
    A[:, 10] = [100, 100, 85, 90]
    A[:, 11] = [90, 101, 90, 100]
    Bp = np.r_[np.nan, B[3][:-1]]
    c = p.candidati("X", A, B, Bp, np.full(n, 100 / 40000), np.ones(n, bool), 0.12)
    F = {p.BTC: dict(passo=0.001, valore_minimo=50.0), "X": dict(passo=0.01, valore_minimo=5.0)}
    nessuno = lambda *a: []
    # 1) copertura sotto 50 USDT (100/40000 = 0,0025 -> 0,002 = 80: coperta; a 45000 il prezzo di entrata: 0,002 = 90; a 60000: 0,001 = 60; a 120000: 0)
    alto = [dict(c[0], b0=120000.0, bx=120000.0)]
    _, o, s = p.portafoglio(alto, nessuno, F, n)
    assert not o and s["minimi"] == 1                                   # il conto pubblicato: si salta tutto
    _, o, s = p.portafoglio(alto, lambda ch, t, u: [(11, 0.01, 100.0, 120000.0)], F, n, solo_copertura=True)
    assert len(o) == 1 and o[0]["qb"] == 0 and s["senza_copertura"] == 1 and abs(o[0]["funding"] + o[0]["q"] * 100 * 0.01) < 1e-9
    _, o, _ = p.portafoglio(alto, nessuno, F, n, esatta=True)
    assert abs(o[0]["qb"] * 120000 - 100) < 1e-9
    _, o, _ = p.portafoglio(c, nessuno, F, n, fisso=100.0)
    assert abs(o[0]["valore"] - o[0]["q"] * 88) < 1e-9
    # 2) più di 10 riempimenti insieme: 14 nella stessa candela, la decima al secondo 10
    molti = [dict(c[0], s=f"M{i}USDT") for i in range(14)]
    sec = {f"M{i}USDT": float(i + 1) for i in range(14)}
    legge = lambda base, g, tr: {k: sec[k[0]] for k, _a, _L in tr}
    for rit, attesi in ((0, 10), (2, 12), (60, 14)):
        _, o, _, senza = tolti_dopo(molti, nessuno, F, n, rit, {}, 0, None, legge)
        assert len(o) == attesi and senza == 0, (rit, len(o))
    _, o, _, senza = tolti_dopo(molti, nessuno, F, n, 5, {}, 0, None, lambda *a: {})
    assert len(o) == 14 and senza == 14                                 # senza scambi si riempiono tutti
    # 3) fine dei dati: la moneta sparisce, si chiude all'ultimo prezzo
    A2 = A.copy()
    A2[:, 11:] = np.nan
    x = p.candidati("X", A2, B, Bp, np.full(n, 100 / 40000), np.ones(n, bool), 0.12)[0]
    assert (x["tipo"], x["u"], x["px"]) == ("fine dati", 10, 90.0)
    # 4) file dei giorni al posto di quello del mese
    def zip_di(righe):
        b = io.BytesIO()
        with zipfile.ZipFile(b, "w") as z:
            z.writestr("a.csv", "open_time,open,high,low,close,v,ct,qv\n" + "".join(",".join(map(str, r)) + "\n" for r in righe))
        return b.getvalue()
    g = giorno_di("2026-12-01")
    finti = {f"X-5m-2026-12-{k:02d}.zip": zip_di([[(g + k - 1) * 86_400_000 + i * 300_000, 1, 2, 0.5, k, 1, 1, 1] for i in range(M5)])
             for k in (1, 2, 3)}
    vero_out, vero_prendi = OUT, prendi
    with tempfile.TemporaryDirectory() as tmp:
        OUT, prendi = Path(tmp), lambda url: finti.get(url.rsplit("/", 1)[1])
        try:
            scarica_5m("X", "2026-12", g + 1, Path(tmp), "d.jsonl")         # la fine è il 2 dicembre: il 3 non entra
            z = np.load(Path(tmp) / "X" / "2026-12.npz")
            assert len(z["t"]) == 2 * M5 and z["ohlc"][3, -1] == 2
            assert ultimo_giorno_di_prova(g, finti)
        finally:
            OUT, prendi = vero_out, vero_prendi
    # 5) contratti che non sono monete, e i buchi
    V = np.full((90, 4), 10.0)
    V[:, 1] = 20
    V[40:45, 2] = np.nan                                                # 25 giorni su 30: entra solo riempiendo
    pan = {"t0": giorno_di("2021-01-01"), "simboli": ["BTCUSDT", "AUSDT", "BUCOUSDT", "TSLAUSDT"], "quote_volume": V, "non_monete": {}}
    tipi = {"TSLAUSDT": {"contractType": "TRADIFI_PERPETUAL", "underlyingType": "EQUITY"},
            "AUSDT": {"contractType": "PERPETUAL", "underlyingType": "COIN"}}
    u, manca = universo(pan, ["2021-03"], False, tipi)
    assert u["2021-03"] == ["AUSDT"] and manca["2021-03"]["con_un_buco"] == 1
    u, manca = universo(pan, ["2021-03"], True, tipi)
    assert u["2021-03"] == ["AUSDT", "BUCOUSDT"] and manca["2021-03"]["con_un_buco"] == 0
    # 6) il motore torna com'era, le ore mancanti vengono dai 5 minuti
    prima = (p.G0, p.N, p.cinque, p.sc)
    with motore(100, 103, [], lambda c: pd.DataFrame(), nessuno, False):
        assert (p.G0, p.N) == (100, 3 * M5) and p.ore("XUSDT").shape == (4, 96)
    assert prima == (p.G0, p.N, p.cinque, p.sc)
    H = ore_riempite(pd.DataFrame(), np.tile(np.arange(M5, dtype=float), (4, 1)), "X", 100, 101)
    assert H[3, 24] == 11 and np.isnan(H[3, 23])
    # 7) momento peggiore, riassunto e criterio
    E, o, s = p.portafoglio(c, nessuno, F, n, solo_copertura=True)
    w, gg, d, m = riassunto(E, o, s, 20089, 20092)
    piatto = lambda tipo, s_, g_: np.tile(np.array([[40000.0], [40000.0], [40000.0]]) if s_ == p.BTC else np.array([[100.0], [80.0], [90.0]]), 1440)
    r = momento_peggiore(E, d, [20089], 20089, None, "klines", piatto)[0]
    assert abs(r["dalla_mezzanotte"] - o[0]["q"] * (80 - 88) / 1000) < 1e-9 and r["senza_prezzo"] == 0
    due = pd.concat([d, d.assign(s="YUSDT")])                           # una senza prezzo non cancella la perdita dell'altra
    buco = lambda tipo, s_, g_: np.full((3, 1440), np.nan) if s_ == "YUSDT" else piatto(tipo, s_, g_)
    r2 = momento_peggiore(E, due, [20089], 20089, None, "klines", buco)[0]
    assert abs(r2["dalla_mezzanotte"] - r["dalla_mezzanotte"]) < 1e-9 and r2["senza_prezzo"] == 1 and r2["minuti_senza_prezzo"] > 0
    with tempfile.TemporaryDirectory() as tmp:                          # il giorno si sceglie dal minimo a 5 minuti, non dalla mezzanotte
        t0_ = 20089 * M5
        for nome, basso in (("X", 80.0), (p.BTC, 40000.0)):
            (Path(tmp) / nome).mkdir()
            ohlc = np.tile(np.array([[basso], [basso], [basso], [basso]]), 3 * M5)
            np.savez(Path(tmp) / nome / "2025-01.npz", t=np.arange(3 * M5) + t0_, ohlc=ohlc)
        assert 20089 in giorni_da_guardare(gg, d, 20089, [Path(tmp)])
    assert posizioni_massime(due) == 2
    assert criterio({"per_anno": {2025: 0.1, 2026: 0.1}, "sharpe_settimane": 0.5})["passa"]
    assert not criterio({"per_anno": {2025: 0.1, 2026: -0.1}, "sharpe_settimane": 2})["passa"]
    with tempfile.TemporaryDirectory() as tmp:
        OUT = Path(tmp)
        try:
            scrivi({"criterio": criterio(m), "C": m, "fine": "x", "monete_mancanti": {}, "accanto": {"severa": m, "momento_peggiore_scambi": [r], "fisso_100": "non calcolato: x",
                                                                                   "tolti_dopo_5_s": dict(m, momento_peggiore=r, posizioni_massime=2)}})
        finally:
            OUT = vero_out
    # 8) senza apertura scritta `apri` rifiuta
    if str(PROVA) not in vault.aperture():
        try:
            pronto_per_aprire()
            raise AssertionError("doveva rifiutare")
        except vault.PeriodoChiuso:
            pass
    print("prove su dati inventati: tutte superate")


def ultimo_giorno_di_prova(g, finti):
    global FINE, INIZIO
    veri = FINE, INIZIO
    FINE, INIZIO = g + 5, g - 1
    try:
        finti.update({k.replace("X-5m", "BTCUSDT-5m"): v for k, v in list(finti.items())})
        return ultimo_giorno() == g + 2
    finally:
        FINE, INIZIO = veri


if __name__ == "__main__":
    {"sintetico": sintetico, "parita": parita, "impronte": impronte, "apri": apri, "accanto": riprendi}[sys.argv[1]]()
