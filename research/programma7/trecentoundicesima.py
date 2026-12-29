"""Prova 311: ordine in attesa agganciato all'indice del prezzo a pronti (regole `TRECENTOUNDICESIMA.md`, con «Chiuso prima del calcolo»).

Uso (al massimo 2 processi):
    python3 -m research.programma7.trecentoundicesima scarico      # 1 ora e funding (con impronta verificata)
    python3 -m research.programma7.trecentoundicesima monete [s]   # minuti in memoria, una moneta alla volta, riprende da dove era
    python3 -m research.programma7.trecentoundicesima conto        # lordo massimo, conti, esame, serie, registro
Solo periodo di sviluppo (fino al 31 dicembre 2024).
"""
from __future__ import annotations

import gzip
import hashlib
import io
import json
import pickle
import sys
import time
import warnings
import zipfile
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

from research.programma5.strumenti import motore5 as m5
from research.programma5.strumenti import scarico as sca
from research.programma6 import scarico_giorni as sg
from research.programma6 import seconda as sc
from research.src import vault
from research.src.dati import funding_da_zip, leggi_checksum

QUI = Path(__file__).parent
RIS = QUI / "risultati_trecentoundicesima"
DATI = sc.RADICE / "research" / "data" / "p311"
LAVORO = DATI / "calcolo"
MINUTI = DATI / "minuti_entrate"

D0 = sc.giorno(2020, 12, 31)                       # primo giorno delle griglie al minuto
INIZIO, FINE = sc.giorno(2021, 1, 1), vault.GIORNO_FINE
ND = FINE + 1 - D0
N = ND * 1440
FEE_LIMITE, FEE_MERCATO = 0.0002, 0.0005
STOP, DURATA, QUOTA, MAX_POS = 0.10, 60, 0.02, 100
# conto: (distanza, lato, controllo lontano, coda)
CONTI = {"A": (0.02, 1, False, 0.0), "B": (0.04, 1, False, 0.0), "C": (0.02, -1, False, 0.0),
         "Aq": (0.02, 1, False, 0.001), "Bq": (0.04, 1, False, 0.001), "Cq": (0.02, -1, False, 0.001),
         "KA": (0.02, 1, True, 0.0), "KB": (0.04, 1, True, 0.0)}
TIPI = {1: "obiettivo", 2: "obiettivo a mercato", 3: "stop", 4: "tempo", 5: "ultimo prezzo"}


# ---------------------------------------------------------------- universo e scarico
def universo():
    """{simbolo di base: {giorno: posto nella classifica del volume}} con le 100 monete di ogni giorno."""
    pan = vault.pannello_sviluppo()
    t0, V = pan["t0"], pan["quote_volume"]
    media = pd.DataFrame(V).rolling(30, min_periods=30).mean().shift(1).to_numpy()
    out = {}
    for g in range(INIZIO, FINE + 1):
        m = media[g - t0]
        c = np.flatnonzero(np.isfinite(m) & (m > 0))
        for posto, j in enumerate(c[np.argsort(-m[c], kind="stable")][:100]):
            out.setdefault(sc.simbolo_base(pan["simboli"][j])[0], {})[g] = posto
    rilanci = {s: int(pd.Timestamp(d).value // 86_400_000_000_000) for s, d in pan["rilanci"].items()}
    return out, rilanci


def _impronta_scaricata(chiave: str, impronte: dict):
    """Il contenuto di un file dell'archivio, con l'impronta verificata; None se non c'e'."""
    c = sca._prendi(sca.BASE + chiave)
    if c is None:
        return None
    somma = sca._prendi(sca.BASE + chiave + ".CHECKSUM")
    h = hashlib.sha256(c).hexdigest()
    if somma is not None and leggi_checksum(somma, chiave) != h:
        raise RuntimeError(f"impronta diversa per {chiave}")
    impronte[chiave] = h if somma is not None else h + " senza-controllo"
    return c


def _minuti(c: bytes):
    z = zipfile.ZipFile(io.BytesIO(c))
    g = z.read(z.namelist()[0])
    d = pd.read_csv(io.BytesIO(g), header=0 if g[:1].isalpha() else None, usecols=[0, 1, 2, 3, 4, 5]).to_numpy(float)
    t = d[:, 0].astype(np.int64)
    return np.where(t < 10 ** 14, t, t // 1000), d[:, 1:]


def scarico():
    """Candele a 1 ora (contratto e indice) e funding: file con l'impronta, in research/data/p311/ (riprende)."""
    U, _ = universo()
    lav = []
    for s, giorni in U.items():
        mesi = sorted({sc.data(g)[:7] for x in giorni for g in (x - 31, x, x + 1) if g <= FINE and g >= D0 - 40})
        lun = set()
        for mo in mesi:
            lav.append((f"data/futures/um/monthly/fundingRate/{s}/{s}-fundingRate-{mo}.zip", DATI / s / "funding"))
            for tipo, n in (("klines", "ct1h"), ("indexPriceKlines", "idx1h")):
                lun.add((f"data/futures/um/monthly/{tipo}/{s}/1h/{s}-1h-{mo}.zip", DATI / s / n))
        lav += sorted(lun)
    err = []

    def f(a):
        try:
            sg._scarica(*a)
        except Exception as e:                       # si riporta e si ferma alla fine
            err.append((a[0], repr(e)))

    with ThreadPoolExecutor(16) as ex:
        list(ex.map(f, lav))
    print("scarico", len(lav), "richieste, errori", len(err), err[:3])
    if err:
        raise SystemExit(1)


def _orarie(s: str, tipo: str, base: int, n: int) -> np.ndarray:
    A = np.full(n, np.nan)
    for p in sorted((DATI / s / tipo).glob("*.zip")):
        df = m5._csv_da_zip(p, m5.KLINE)
        h = m5._ms(df["open_time"]).to_numpy(np.int64) // 3_600_000 - base
        ok = (h >= 0) & (h < n)
        A[h[ok]] = df["close"].to_numpy(float)[ok]
    return A


# ---------------------------------------------------------------- simulazione di una moneta
@njit(cache=True)
def _sim(o, h, l, c, ic, fermo, mm, univ, vietato, d, lato, ctrl, coda, limite):
    """Le operazioni di un conto su una moneta. Restituisce righe (t, x, P, X, tipo, indice all'entrata, indice all'uscita).
    ``limite`` = minuto da cui i dati non valgono piu' (moneta rinata o fine periodo)."""
    n = len(o)
    out = np.zeros((4000, 7))
    k_out, libero, giorno_fatto = 0, 0, -1
    for t in range(1, limite[-1]):
        if not univ[t] or t < libero or t // 1440 == giorno_fatto or vietato[t]:
            continue
        i1, m = ic[t - 1], mm[t]
        if not (np.isfinite(i1) and np.isfinite(m) and np.isfinite(o[t])) or fermo[t]:
            continue
        agg = min(0.0, m) if lato > 0 else max(0.0, m)
        if ctrl:
            if not np.isfinite(c[t - 1]):
                continue
            P = c[t - 1] * (1 - lato * d)
        else:
            P = i1 * (1 + agg) * (1 - lato * d)
        if lato > 0:
            if not (o[t] > P and l[t] < P and l[t] <= P * (1 - coda)):
                continue
        else:
            if not (o[t] < P and h[t] > P and h[t] >= P * (1 + coda)):
                continue
        # fine dei dati di questo tratto
        fine = limite[-1]
        for z in limite:
            if z > t:
                fine = z
                break
        S = P * (1 - lato * STOP)
        L = c[t - 1] if ctrl else i1 * (1 + agg)
        x, X, tipo = -1, 0.0, 0
        for k in range(t, min(t + DURATA + 1, fine)):
            if not np.isfinite(o[k]):
                continue
            if k > t and not ctrl and np.isfinite(ic[k - 1]) and not fermo[k]:
                L = ic[k - 1] * (1 + agg)
            if lato > 0:
                if l[k] <= S:
                    x, X, tipo = k, (o[k] if (k > t and o[k] <= S) else S), 3
                    break
                if k > t:
                    if o[k] >= L:
                        x, X, tipo = k, L, 2
                        break
                    if h[k] > L and h[k] >= L * (1 + coda):
                        x, X, tipo = k, L, 1
                        break
            else:
                if h[k] >= S:
                    x, X, tipo = k, (o[k] if (k > t and o[k] >= S) else S), 3
                    break
                if k > t:
                    if o[k] <= L:
                        x, X, tipo = k, L, 2
                        break
                    if l[k] < L and l[k] <= L * (1 - coda):
                        x, X, tipo = k, L, 1
                        break
        if x < 0:
            k = t + DURATA + 1
            while k < fine and not np.isfinite(o[k]):
                k += 1
            if k < fine:
                x, X, tipo = k, o[k], 4
            else:                                     # ultima chiusura con scambi
                k = fine - 1
                while k > t and not np.isfinite(c[k]):
                    k -= 1
                x, X, tipo = k, c[k], 5
        ie = ic[x - 1] if x > t else ic[t]
        out[k_out, 0], out[k_out, 1], out[k_out, 2], out[k_out, 3] = t, x, P, X
        out[k_out, 4], out[k_out, 5], out[k_out, 6] = tipo, i1, ie
        k_out += 1
        libero, giorno_fatto = x + 1, t // 1440
    return out[:k_out]


def moneta(a):
    s, giorni, rilancio, vietati = a
    dest = LAVORO / f"{s}.pkl"
    if dest.exists():
        if pickle.load(open(dest, "rb")).get("vietati") == vietati:
            return s
    imp = {}
    mesi = sorted({sc.data(g)[:7] for g in giorni})
    C, I = np.full((N, 5), np.nan), np.full((N, 5), np.nan)
    giornalieri = 0
    for A, tipo in ((C, "klines"), (I, "indexPriceKlines")):
        def metti(c):
            if c is None:
                return
            t, v = _minuti(c)
            if (t % 60_000 != 0).any():
                raise RuntimeError(f"{s}: minuti fuori griglia")
            k = t // 60_000 - D0 * 1440
            ok = (k >= 0) & (k < N)                   # niente dopo il 31 dicembre 2024
            A[k[ok]] = v[ok]

        with ThreadPoolExecutor(6) as ex:
            for c in ex.map(lambda mo: _impronta_scaricata(
                    f"data/futures/um/monthly/{tipo}/{s}/1m/{s}-1m-{mo}.zip", imp), mesi):
                metti(c)
            servono = {x for g in giorni for x in (g - 1, g, g + 1) if D0 <= x <= FINE}
            manca = [g for g in sorted(servono) if np.isfinite(A[(g - D0) * 1440:(g - D0 + 1) * 1440, 3]).sum() < 1440]
            for c in ex.map(lambda g: _impronta_scaricata(
                    f"data/futures/um/daily/{tipo}/{s}/1m/{s}-1m-{sc.data(g)}.zip", imp), manca):
                metti(c)
                giornalieri += c is not None
    o, h, l, c, v = (C[:, k].copy() for k in range(5))
    ic = I[:, 3].copy()
    base = (D0 - 2) * 24
    n_ore = (FINE + 1) * 24 - base
    hc, hi = _orarie(s, "ct1h", base, n_ore), _orarie(s, "idx1h", base, n_ore)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        r = pd.Series(hc / hi - 1)
        mediana = r.rolling(24, min_periods=20).median().shift(1).to_numpy()
        g_rel = r.to_numpy()[48:].reshape(ND, 24)
        scarto_giorno = np.nanmedian(g_rel, axis=1)
    mm = np.repeat(mediana[48:], 60)
    # indice fermo: le 15 chiusure fino al minuto prima tutte uguali (14 uguaglianze di fila)
    uguale = np.r_[False, ic[1:] == ic[:-1]]
    corsa = pd.Series(uguale.astype(float)).rolling(14).sum().to_numpy() == 14
    fermo = np.r_[False, corsa[:-1]]
    univ = np.zeros(N, bool)
    for g in giorni:
        univ[(g - D0) * 1440:(g - D0 + 1) * 1440] = True
    limite = np.array(([(rilancio - D0) * 1440] if rilancio and D0 < rilancio <= FINE else []) + [N], dtype=np.int64)

    # funding dai file dell'archivio
    righe = []
    for p in sorted((DATI / s / "funding").glob("*.zip")):
        righe += funding_da_zip(p)
    fund = pd.DataFrame(righe, columns=["ts", "ore", "tasso"]).drop_duplicates("ts").sort_values("ts")
    fm = (fund["ts"].to_numpy(np.int64) // 60_000) - D0 * 1440
    fr = fund["tasso"].to_numpy(float)
    giorni_con_funding = set((fm // 1440).tolist())
    scarto = m5.scarto(s)

    trades, tenere = [], np.zeros(N, bool)
    for nome, (d, lato, ctrl, coda) in CONTI.items():
        viet = np.zeros(N, bool)
        for t in vietati.get(nome, []):
            viet[t] = True
        for riga in _sim(o, h, l, c, ic, fermo, mm, univ, viet, d, lato, ctrl, coda, limite):
            t, x, P, Xg, tipo, ie, iu = riga
            t, x, tipo = int(t), int(x), int(tipo)
            g = t // 1440 + D0
            a_mercato = tipo != 1
            X = Xg * (1 - lato * scarto) if a_mercato else Xg
            fee_e, fee_x = FEE_LIMITE, (FEE_MERCATO if a_mercato else FEE_LIMITE) * X / P
            # funding: entrato prima del regolamento, uscito nel minuto del regolamento o dopo
            j0, j1 = np.searchsorted(fm, t, side="right"), np.searchsorted(fm, x, side="right")
            eventi = []
            for j in range(j0, j1):
                k = int(fm[j])
                prezzo = o[k] if np.isfinite(o[k]) else P
                eventi.append((k, -lato * fr[j] * prezzo / P))
            # percorso al prezzo peggiore del minuto
            peggio = (l if lato > 0 else h)[t:x + 1].copy()
            chiusura = c[t:x + 1]
            peggio = np.where(np.isfinite(peggio), peggio, np.nan)
            peggio = pd.Series(peggio).ffill().fillna(P).to_numpy()
            val = -fee_e + lato * (peggio / P - 1)
            for k, q in eventi:
                val[k - t:] += q
            fund_tot = sum(q for _, q in eventi)
            finale = -fee_e - fee_x + fund_tot + lato * (X / P - 1)
            val[-1] = finale                          # chi esce in questo minuto, al suo prezzo d'uscita
            segni = []                                # valore alle 23:59 per chi passa la mezzanotte
            for gg in range(t // 1440, x // 1440):
                m_ = (gg + 1) * 1440 - 1
                prezzi = c[t:m_ + 1]
                prezzi = prezzi[np.isfinite(prezzi)]
                mark = prezzi[-1] if len(prezzi) else P
                segni.append(-fee_e + sum(q for k, q in eventi if k <= m_) + lato * (mark / P - 1))
            trades.append(dict(
                conto=nome, s=s, t=t, x=x, P=float(P), X=float(Xg), tipo=tipo, posto=int(giorni[g]),
                lordo=float(lato * (Xg / P - 1)), spese=float(fee_e + fee_x + (lato * (Xg - X) / P)),
                funding=float(fund_tot), netto=float(finale), val=val.astype(np.float64), segni=segni,
                indice_mosso=float(lato * (iu / ie - 1)) if np.isfinite(iu) and np.isfinite(ie) else np.nan,
                scarto20=bool(abs(scarto_giorno[t // 1440]) > 0.20),
                senza_funding=bool((t // 1440) not in giorni_con_funding),
                buco=bool(x - t > DURATA + 1)))
            tenere[max(0, t - 60): min(N, t + 63)] = True
    k = np.flatnonzero(tenere)
    MINUTI.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(MINUTI / f"{s}.npz", minuto=k + D0 * 1440, contratto=C[k], indice_chiusura=ic[k], mediana=mm[k])
    conta = dict(univ=int(univ.sum()), senza_contratto=int((univ & ~np.isfinite(o)).sum()),
                 senza_indice=int((univ & ~np.isfinite(np.r_[np.nan, ic[:-1]])).sum()), fermo=int((univ & fermo).sum()),
                 senza_mediana=int((univ & ~np.isfinite(mm)).sum()), giornalieri=giornalieri)
    LAVORO.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".tmp")
    pickle.dump(dict(trades=trades, impronte=imp, vietati=vietati, conta=conta), open(tmp, "wb"))
    tmp.replace(dest)
    return s


def monete(solo=None, secondi=10 ** 9, vietati=None):
    U, ril = universo()
    vietati = vietati or (json.loads((RIS / "vietati.json").read_text()) if (RIS / "vietati.json").exists() else {})
    lav = [(s, U[s], ril.get(s), vietati.get(s, {})) for s in sorted(U) if not solo or s in solo]
    t0 = time.time()
    with Pool(2, maxtasksperchild=4) as p:
        for i, _ in enumerate(p.imap_unordered(moneta, lav)):
            if i % 40 == 0:
                print(i, len(lav), int(time.time() - t0), flush=True)
            if time.time() - t0 > secondi:
                p.terminate()
                break
    print("monete fatte", len(list(LAVORO.glob("*.pkl"))), "di", len(U), "secondi", int(time.time() - t0))


# ---------------------------------------------------------------- conti
def _carica():
    T, imp, conta = {k: [] for k in CONTI}, {}, {}
    U, _ = universo()
    for s in sorted(U):
        d = pickle.load(open(LAVORO / f"{s}.pkl", "rb"))
        for t in d["trades"]:
            T[t["conto"]].append(t)
        imp.update(d["impronte"])
        for k, v in d["conta"].items():
            conta[k] = conta.get(k, 0) + v
    return T, imp, conta


def lordo_massimo(trades):
    """Le entrate in ordine di minuto e classifica; restituisce (accettate, rifiutate) con al massimo 100 posizioni."""
    import heapq
    aperte, ok, no, massimo = [], [], [], 0
    for tr in sorted(trades, key=lambda z: (z["t"], z["posto"])):
        while aperte and aperte[0] < tr["t"]:
            heapq.heappop(aperte)
        if len(aperte) >= MAX_POS:
            no.append(tr)
            continue
        heapq.heappush(aperte, tr["x"])
        ok.append(tr)
        massimo = max(massimo, len(aperte))
    return ok, no, massimo


def conto(trades):
    """Valore del conto giorno per giorno e al minuto (ai prezzi peggiori)."""
    per_giorno = [[] for _ in range(ND)]
    for tr in trades:
        for g in range(tr["t"] // 1440, tr["x"] // 1440 + 1):
            per_giorno[g].append(tr)
    E = 1.0
    fine_g, minimo_g, ore_peggio, W_min = [], [], 0.0, []
    prec = E
    for g in range(INIZIO - D0, ND):
        E0, a0 = E, g * 1440
        add, passi = np.zeros(1440), np.zeros(1441)
        E1 = E0
        for tr in per_giorno[g]:
            t, x = tr["t"], tr["x"]
            primo = t // 1440
            if g == primo:
                tr["N"] = QUOTA * E0
                tr["quota_E0"] = E0
            Nz = tr["N"]
            prima = tr["segni"][g - 1 - primo] if g > primo else 0.0
            lo, hi = max(t, a0), min(x, a0 + 1440)
            if hi > lo:
                add[lo - a0:hi - a0] += Nz * (tr["val"][lo - t:hi - t] - prima)
            if x < a0 + 1440:
                passi[x - a0] += Nz * (tr["netto"] - prima)
                E1 += Nz * (tr["netto"] - prima)
            else:
                E1 += Nz * (tr["segni"][g - primo] - prima)
        W = E0 + add + np.cumsum(passi[:1440])
        W_min.append(W.min())
        ora = W.reshape(24, 60)
        inizio_ora = np.r_[prec, ora[:-1, -1]]
        ore_peggio = min(ore_peggio, float((ora.min(axis=1) / inizio_ora - 1).min()))
        prec = W[-1]
        E = E1
        fine_g.append(E1)
        minimo_g.append(W.min())
    giorni = np.arange(INIZIO, FINE + 1)
    fine_g, minimo_g = np.array(fine_g), np.array(minimo_g)
    apertura = np.r_[1.0, fine_g[:-1]]
    picco = np.maximum.accumulate(np.r_[1.0, fine_g])[:-1]
    ret = pd.Series(fine_g / apertura - 1, index=giorni)
    return ret, dict(
        finale=float(fine_g[-1]), minimo_conto=float(minimo_g.min()), peggiore_ora=ore_peggio,
        peggiore_giorno_chiusura=float(ret.min()), peggiore_giorno_minimo=float((minimo_g / apertura - 1).min()),
        discesa_ai_minimi=float((minimo_g / picco - 1).min()),
        discesa_a_chiusura=float((fine_g / np.maximum.accumulate(np.r_[1.0, fine_g])[1:] - 1).min()))


def settimane(ret: pd.Series) -> pd.Series:
    x = ret[(ret.index >= sc.giorno(2021, 1, 4)) & (ret.index <= sc.giorno(2024, 12, 29))]
    lun = x.index - (x.index + 3) % 7
    s = (1 + x).groupby(lun).prod() - 1
    s.name = "netto"
    return s


def anni(minuto):
    return pd.to_datetime((np.asarray(minuto) // 1440 + D0) * 86400, unit="s").year.to_numpy()


def riepilogo(trades):
    """Per anno e in tutto: entrate, netto/lordo/spese/funding per entrata e sul conto, uscite per tipo, perdite peggiori, controlli."""
    df = pd.DataFrame([{k: tr[k] for k in ("s", "t", "x", "tipo", "lordo", "spese", "funding", "netto", "indice_mosso",
                                           "scarto20", "senza_funding", "buco", "N", "quota_E0")} for tr in trades])
    df["anno"] = anni(df.t)
    df["ora"] = df.t // 60
    df["insieme"] = df.groupby("ora")["s"].transform("nunique") > 20
    for k in ("netto", "lordo", "spese", "funding"):
        df["c_" + k] = df[k] * df.N / df.quota_E0      # frazione del conto del giorno d'entrata (somma semplice)
    out = {}
    for a, d in [("tutto", df)] + [(int(a), x) for a, x in df.groupby("anno")]:
        r = dict(entrate=len(d), netto_entrata=float(d.netto.mean()), lordo_entrata=float(d.lordo.mean()),
                 spese_entrata=float(d.spese.mean()), funding_entrata=float(d.funding.mean()),
                 conto_netto=float(d.c_netto.sum()), conto_lordo=float(d.c_lordo.sum()), conto_spese=float(d.c_spese.sum()),
                 conto_funding=float(d.c_funding.sum()), vinte=float((d.netto > 0).mean()),
                 durata_media_min=float((d.x - d.t).mean()),
                 uscite={TIPI[t]: int((d.tipo == t).sum()) for t in TIPI},
                 peggiore=float(d.netto.min()), centesimo_peggiore=float(d.netto.quantile(0.01)))
        for nome, m in (("insieme_oltre20", d.insieme), ("scarto_oltre20", d.scarto20), ("senza_funding", d.senza_funding),
                        ("uscita_in_ritardo", d.buco)):
            r[nome] = dict(entrate=int(m.sum()), netto_entrata=float(d.netto[m].mean()) if m.any() else None,
                           netto_entrata_altre=float(d.netto[~m].mean()) if (~m).any() else None,
                           conto_netto=float(d.c_netto[m].sum()), conto_netto_altre=float(d.c_netto[~m].sum()))
        r["indice_mosso_medio"] = float(d.indice_mosso.mean())
        r["indice_mosso_mediano"] = float(d.indice_mosso.median())
        out[a] = r
    # errore del netto medio per entrata, a blocchi di una settimana
    sett = (df.t // 1440 + D0 + 3) // 7
    w = df.groupby(sett).netto.agg(["sum", "size"])
    media = df.netto.mean()
    u = w["sum"] - media * w["size"]
    out["tutto"]["errore_netto_entrata"] = float(np.sqrt((u ** 2).sum()) / len(df))
    return out


def conti():
    from research.programma6 import asticella, terza
    from research.src import prove
    RIS.mkdir(exist_ok=True)
    # lordo massimo: chi non entra non ha fatto l'entrata del giorno, la moneta si ricalcola senza quel minuto
    vietati = json.loads((RIS / "vietati.json").read_text()) if (RIS / "vietati.json").exists() else {}
    while True:
        T, imp, conta = _carica()
        nuove = {}
        for nome, tr in T.items():
            for z in lordo_massimo(tr)[1]:
                nuove.setdefault(z["s"], {}).setdefault(nome, []).append(int(z["t"]))
        if not nuove:
            break
        for s, per in nuove.items():
            for nome, ts in per.items():
                v = vietati.setdefault(s, {}).setdefault(nome, [])
                v.extend(ts)
        (RIS / "vietati.json").write_text(json.dumps(vietati))
        print("lordo massimo: ricalcolo", len(nuove), "monete", flush=True)
        monete(solo=set(nuove), vietati=vietati)
    ris, serie = {"conteggi_minuti": conta, "file_con_impronta": len(imp),
                  "file_senza_controllo": sum("senza" in h for h in imp.values())}, {}
    ris["rifiutate_lordo"] = {n: sum(len(v.get(n, [])) for v in vietati.values()) for n in CONTI}
    for nome, tr in T.items():
        tr, _, massimo = lordo_massimo(tr)
        ret, c = conto(tr)
        c["posizioni_insieme_max"] = massimo
        w = settimane(ret)
        vault.controlla_serie(w, "settimane")
        vault.controlla_serie(ret, "giorni")
        serie[nome] = w
        r = riepilogo(tr)
        cambio = pd.to_datetime(ret.index * 86400, unit="s").year
        composto = {int(a): float((1 + x).prod() - 1) for a, x in ret.groupby(cambio)}
        ris[nome] = {"conto": c, "per_anno": r, "anno_composto": composto, "settimane": terza.numeri_settimana(w)}
        f = f"settimane_{nome}.csv.gz" if nome in "ABC" else f"controllo_settimane_{nome}.csv.gz"
        w.to_frame().to_csv(RIS / f, index_label="settimana", compression={"method": "gzip", "mtime": 0})
        ret.rename("netto").to_frame().to_csv(RIS / f"giorni_{nome}.csv.gz", index_label="giorno",
                                              compression={"method": "gzip", "mtime": 0})
        pd.DataFrame([{k: v for k, v in z.items() if k not in ("val", "segni", "N", "quota_E0")} for z in tr]).assign(
            t=lambda d: d.t + D0 * 1440, x=lambda d: d.x + D0 * 1440).to_csv(
            DATI / f"operazioni_{nome}.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    nuove = {f"311 {n}": serie[n] for n in "ABC"}
    es = asticella.esame(nuove, candidate=list(nuove))["candidate"]
    for n in "ABC":
        ris[n]["esame"] = es[f"311 {n}"]["in_vigore"]
    (RIS / "esame.json").write_text(json.dumps(ris, indent=1, ensure_ascii=False))
    with gzip.GzipFile(RIS / "impronte.json.gz", "wb", mtime=0) as z:
        z.write(json.dumps(imp, sort_keys=True).encode())
    for n in "ABC":
        d, lato, _, _ = CONTI[n]
        e, c = ris[n]["esame"], ris[n]["conto"]
        prove.registra("trecentoundicesima", n, dict(distanza=d, lato="acquisto" if lato > 0 else "vendita", stop=STOP,
                                                     minuti=DURATA, quota=QUOTA, mediana_ore=24),
                       "1 minuto", ris[n]["per_anno"]["tutto"]["entrate"],
                       dict(finale=c["finale"], sharpe=ris[n]["settimane"]["sharpe"], annuo=ris[n]["settimane"]["annuo"],
                            discesa_ai_minimi=c["discesa_ai_minimi"], t=e["t"], probabilita=e["probabilita"],
                            netto_entrata=ris[n]["per_anno"]["tutto"]["netto_entrata"]),
                       e["esito"], "periodo di sviluppo 2021-2024")
    for n in CONTI:
        t, c = ris[n]["per_anno"]["tutto"], ris[n]["conto"]
        print(f"{n}: entrate {t['entrate']} netto/entrata {t['netto_entrata']:+.4%} finale {c['finale']:.3f} "
              f"min conto {c['minimo_conto']:.3f} rifiutate {ris['rifiutate_lordo'][n]}")
    for n in "ABC":
        e = ris[n]["esame"]
        print(n, e["esito"], "t", round(e["t"], 2), "prob", round(e["probabilita"], 3), e["per_anno"])


if __name__ == "__main__":
    cosa = sys.argv[1]
    if cosa == "scarico":
        scarico()
    elif cosa == "monete":
        monete(solo=None, secondi=float(sys.argv[2]) if len(sys.argv) > 2 else 10 ** 9)
    elif cosa == "conto":
        conti()
