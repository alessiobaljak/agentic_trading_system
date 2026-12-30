"""Prova 314: ordine in attesa sulla moneta che si stacca dalle sue simili (regole: TRECENTOQUATTORDICESIMA.md, compresa la sezione
«Chiuso prima del calcolo», commit 722200a). Solo periodo di sviluppo 2021-2024. Nessun numero a caso: nessun seme.

Uso, nell'ordine (la prova si rifà da zero):
  python3 -m research.programma7.trecentoquattordicesima scarico    # minuti dall'archivio pubblico (2 processi, riprende)
  python3 -m research.programma7.trecentoquattordicesima conti      # entrate, uscite, conto, esame, registro (1 processo)
  python3 -m research.programma7.trecentoquattordicesima lettura    # numeri descrittivi per anno (non registra)
La copia compatta dei minuti sta in research/data/p314/ (fuori da git): aperture, massimi, minimi, chiusure in float32 dei giorni
di ogni moneta nell'universo, più il giorno prima e i due dopo.
"""
from __future__ import annotations

import gzip
import hashlib
import io
import json
import os
import sys
import time
import warnings
import zipfile
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma5.strumenti import scarico as sca
from research.programma6 import seconda as sc
from research.src import prove, vault
from research.src.dati import leggi_checksum

QUI = Path(__file__).parent
RIS = QUI / "risultati_trecentoquattordicesima"
DATI = sc.RADICE / "research" / "data" / "p314"
D0 = sc.giorno(2020, 12, 31)                       # giorno di rincorsa: l'indice parte da 1
FINE = vault.GIORNO_FINE
N = (FINE + 1 - D0) * 1440
ANNI = (2021, 2022, 2023, 2024)
FUORI = {s + "USDT" for s in "USDC BUSD TUSD FDUSD USDP DAI EUR GBP".split()} | {"BTCDOMUSDT", "DEFIUSDT"}
LIMITE, MERCATO = 0.0002, 0.0005
QUOTA, POSTI, DURATA, BLOCCO_24H = 0.02, 25, 240, 1440
VARIANTI = {"A": (0.07, "simili"), "B": (0.10, "simili"), "C": (0.10, "bitcoin")}
# conto: (k, riferimento, controllo); B e C hanno lo stesso controllo non agganciato (B_libero)
CONTI = {n: (k, rif, "base") for n, (k, rif) in VARIANTI.items()}
CONTI |= {f"{n}_coda": (k, rif, "coda") for n, (k, rif) in VARIANTI.items()}
CONTI |= {f"{n}_ritardo": (k, rif, "ritardo") for n, (k, rif) in VARIANTI.items()}
CONTI |= {"A_libero": (0.07, None, "libero"), "B_libero": (0.10, None, "libero")}
TIPI = ("obiettivo", "obiettivo a mercato", "stop", "tempo", "ultimo prezzo", "fine periodo")


def anno_di(giorno: int) -> int:
    return int(sc.data(giorno)[:4])


def scarto(moneta: str) -> float:
    return 0.0001 if moneta in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002


# ---------------------------------------------------------------- universo
def universo():
    """{giorno: [colonne del pannello]} con le 100 monete, per D0..FINE, e i rilanci."""
    pan = vault.pannello_sviluppo()
    t0, nomi = pan["t0"], pan["simboli"]
    med = pd.DataFrame(pan["quote_volume"]).rolling(30, min_periods=30).median().shift(1).to_numpy()
    ok = np.array([sc.simbolo_base(n)[0] not in FUORI for n in nomi])
    U = {}
    for g in range(D0, FINE + 1):
        m = med[g - t0]
        c = np.flatnonzero(np.isfinite(m) & (m > 0) & ok)
        U[g] = [nomi[j] for j in c[np.argsort(-m[c], kind="stable")][:100]]
    return U, pan["rilanci"]


# ---------------------------------------------------------------- scarico
def _prendi(chiave: str, info: dict):
    """Il file dell'archivio con l'impronta di controllo verificata; None se non c'è."""
    for _ in range(3):
        c = sca._prendi(sca.BASE + chiave)
        if c is None:
            return None
        somma = sca._prendi(sca.BASE + chiave + ".CHECKSUM")
        if somma is None:
            info["senza_controllo"].append(chiave)
            return c
        h = hashlib.sha256(c).hexdigest()
        if leggi_checksum(somma, chiave) == h:
            info["impronte"][chiave] = h
            return c
    raise RuntimeError("impronta diversa " + chiave)


def _metti(c: bytes, giorni: np.ndarray, A: np.ndarray) -> None:
    z = zipfile.ZipFile(io.BytesIO(c))
    g = z.read(z.namelist()[0])
    d = pd.read_csv(io.BytesIO(g), header=0 if g[:1].isalpha() else None, usecols=[0, 1, 2, 3, 4]).to_numpy(float)
    t = d[:, 0].astype(np.int64)
    t = np.where(t < 10 ** 14, t, t // 1000) // 60000
    gg, mm = t // 1440, t % 1440
    i = np.searchsorted(giorni, gg)
    i[i == len(giorni)] = 0
    sel = (giorni[i] == gg) & np.isnan(A[i, mm, 3])
    A[i[sel], mm[sel]] = d[sel, 1:5]


def _mese_moneta(a):
    s, mese, giorni = a
    dest = DATI / s / f"{mese}.npz"
    if dest.exists():
        return
    giorni = np.array(giorni, np.int64)
    A = np.full((len(giorni), 1440, 4), np.nan, np.float32)
    info = {"senza_controllo": [], "impronte": {}, "mensile_manca": False, "giorni_uniti": [], "giornalieri_mancano": []}
    b = f"data/futures/um/{{}}/klines/{s}/1m/{s}-1m-{{}}.zip"
    c = _prendi(b.format("monthly", mese), info)
    if c is None:
        info["mensile_manca"] = True
    else:
        _metti(c, giorni, A)
    for i, g in enumerate(giorni):
        n = int(np.isfinite(A[i, :, 3]).sum())
        if n < 1440:                                    # il mensile salta un giorno: si unisce il giornaliero
            d = sc.data(int(g))
            c = _prendi(b.format("daily", d), info)
            if c is None:
                info["giornalieri_mancano"].append(d)
            else:
                _metti(c, giorni, A)
                agg = int(np.isfinite(A[i, :, 3]).sum()) - n
                if agg:
                    info["giorni_uniti"].append([d, agg])
    dest.parent.mkdir(parents=True, exist_ok=True)
    (dest.parent / f"{mese}.json").write_text(json.dumps(info))
    tmp = dest.parent / f"{mese}.tmp.npz"
    np.savez_compressed(tmp, giorni=giorni, ohlc=A)
    os.replace(tmp, dest)


def scarico():
    U, _ = universo()
    per = {"BTCUSDT": set(range(D0, FINE + 1))}
    for g, cols in U.items():
        for n in cols:
            per.setdefault(sc.simbolo_base(n)[0], set()).update(x for x in range(g - 1, g + 3) if D0 <= x <= FINE)
    lav = {}
    for s, gg in per.items():
        for g in gg:
            lav.setdefault((s, sc.data(g)[:7]), []).append(g)
    lav = [(s, m, sorted(g)) for (s, m), g in sorted(lav.items())]
    assert max(m for _, m, _ in lav) <= sc.data(FINE)[:7]          # nessun file del periodo chiuso
    t = time.time()
    with Pool(2) as p:
        for k, _ in enumerate(p.imap_unordered(_mese_moneta, lav, chunksize=1)):
            if k % 500 == 0:
                print(k, "/", len(lav), round(time.time() - t), "s", flush=True)
    print("scarico finito:", len(per), "monete,", len(lav), "file mese-moneta,", round(time.time() - t), "s")


# ---------------------------------------------------------------- lettura
INFO = {"file": 0, "byte": 0, "mensili_mancanti": [], "giorni_uniti": 0, "senza_controllo": 0}
_visti = set()
_impronte = {}


@lru_cache(maxsize=700)
def _carica(s, mese):
    p = DATI / s / f"{mese}.npz"
    if not p.exists():
        return None
    z = np.load(p)
    if p not in _visti:
        _visti.add(p)
        j = json.loads(p.with_suffix(".json").read_text())
        _impronte.update(j["impronte"])
        INFO["file"] += 1
        INFO["byte"] += p.stat().st_size
        INFO["giorni_uniti"] += len(j["giorni_uniti"])
        INFO["senza_controllo"] += len(j["senza_controllo"])
        if j["mensile_manca"]:
            INFO["mensili_mancanti"].append(f"{s} {mese}")
    return z["giorni"], z["ohlc"]


def _blocco(colonne, g0, g1, rilanci):
    A = np.full((g1 - g0 + 1, 1440, len(colonne), 4), np.nan, np.float32)
    mesi = sorted({sc.data(g)[:7] for g in range(g0, g1 + 1)})
    for j, n in enumerate(colonne):
        s, dal, al = sc.simbolo_base(n, rilanci)
        for m in mesi:
            r = _carica(s, m)
            if r is None:
                continue
            gg, X = r
            sel = (gg >= g0) & (gg <= g1)
            if dal is not None:
                sel &= gg >= dal
            if al is not None:
                sel &= gg < al
            A[gg[sel] - g0, :, j] = X[sel]
    A = A.reshape(-1, len(colonne), 4)
    return [A[:, :, i].astype(np.float64) for i in range(4)]


def _blocchi(U):
    mesi = {}
    for g in range(D0, FINE + 1):
        mesi.setdefault(sc.data(g)[:7], []).append(g)
    for mese, gg in mesi.items():
        g0, g1 = max(D0, gg[0] - 1), min(FINE, gg[-1] + 2)
        yield mese, gg, g0, g1, sorted({n for g in range(g0, gg[-1] + 1) for n in U[g]})


def indice(U, rilanci):
    """L'indice delle simili, i minuti validi e il prezzo del Bitcoin."""
    med, cnt, btc = np.zeros(N), np.zeros(N, int), np.full(N, np.nan)
    for _, gg, g0, g1, cols in _blocchi(U):
        C = _blocco(cols, g0, g1, rilanci)[3]
        pos = {n: j for j, n in enumerate(cols)}
        for g in gg:
            a, b = (g - g0) * 1440, (g - D0) * 1440
            J = [pos[n] for n in U[g]]
            c = C[a:a + 1440][:, J]
            prec = C[a - 1:a + 1439][:, J] if a else np.vstack([np.full((1, len(J)), np.nan), C[:1439][:, J]])
            r = c / prec - 1
            cnt[b:b + 1440] = np.isfinite(r).sum(1)
            med[b:b + 1440] = np.nan_to_num(np.nanmedian(r, axis=1))
            btc[b:b + 1440] = C[a:a + 1440, pos["BTCUSDT"]]
    valido = cnt >= 50
    return np.cumprod(1 + np.where(valido, med, 0.0)), valido, btc


def _media60(X):
    """Media dei 60 minuti precedenti, con almeno 50 validi."""
    f = np.isfinite(X)
    S = np.vstack([np.zeros((1, X.shape[1])), np.cumsum(np.where(f, X, 0.0), 0)])
    K = np.vstack([np.zeros((1, X.shape[1]), int), np.cumsum(f, 0)])
    R = np.full(X.shape, np.nan)
    s, k = S[60:-1] - S[:-61], K[60:-1] - K[:-61]
    R[60:] = np.where(k >= 50, s / np.maximum(k, 1), np.nan)
    return R


def _prima(X, n=1):
    Y = np.full(X.shape, np.nan)
    Y[n:] = X[:-n]
    return Y


def _ffill(x):
    i = np.where(np.isfinite(x), np.arange(len(x)), 0)
    return x[np.maximum.accumulate(i)]


@lru_cache(maxsize=None)
def _funding(s):
    """(minuto del regolamento contato da D0, tasso) dell'archivio in casa, e i giorni con almeno un regolamento."""
    ar = sc._regolamenti(s, api=False)[0].sort_values("ts")
    m = (ar["ts"].to_numpy(np.int64) + 30_000) // 60_000
    return m - D0 * 1440, ar["tasso"].to_numpy(float), set((m // 1440).tolist())


# ---------------------------------------------------------------- entrate e uscite
def _uscita(O, H, L, C, m, j, P, k, coda, n):
    """(minuto d'uscita nel blocco, prezzo, tipo) di un ordine riempito al minuto m."""
    G, S = P * (1 + k / 2), P * (1 - k)
    if L[m, j] <= S:
        return m, min(S, O[m, j]), "stop"
    u = slice(m + 1, min(m + DURATA, n))
    with np.errstate(invalid="ignore"):
        alto = H[u, j] >= G * 1.001 if coda else H[u, j] > G
        hit = np.flatnonzero((O[u, j] <= S) | (O[u, j] >= G) | (L[u, j] <= S) | alto)
    if len(hit):
        x = m + 1 + int(hit[0])
        o = O[x, j]
        if o <= S:
            return x, o, "stop"
        if o >= G:
            return x, o, "obiettivo a mercato"
        if L[x, j] <= S:
            return x, S, "stop"
        return x, G, "obiettivo"
    dopo = np.flatnonzero(np.isfinite(O[m + DURATA:, j]))
    if len(dopo):
        x = m + DURATA + int(dopo[0])
        o = O[x, j]
        return x, o, "stop" if o <= S else ("obiettivo a mercato" if o >= G else "tempo")
    x = m + int(np.flatnonzero(np.isfinite(C[m:, j]))[-1])
    return x, C[x, j], "ultimo prezzo"


def operazioni():
    U, rilanci = universo()
    print("indice", flush=True)
    I, valido, btc = indice(U, rilanci)
    stato = {n: {"aperte": [], "ultima": {}, "op": [], "persi": 0} for n in CONTI}
    for mese, gg, g0, g1, cols in _blocchi(U):
        if gg[-1] < D0 + 1:
            continue
        O, H, L, C = _blocco(cols, g0, g1, rilanci)
        a0, n = (g0 - D0) * 1440, len(C)
        pos = {x: j for j, x in enumerate(cols)}
        dentro = np.zeros(C.shape, bool)
        for g in gg:
            if g > D0:
                a = (g - g0) * 1440
                dentro[a:a + 1440, [pos[x] for x in U[g] if x != "BTCUSDT"]] = True
        base = {}
        ind = I[a0:a0 + n].copy()
        ind[~valido[a0:a0 + n]] = np.nan
        for rif, q in (("simili", ind), ("bitcoin", btc[a0:a0 + n])):
            base[rif] = _media60(C / q[:, None]) * _prima(q[:, None])
        base[None] = _media60(C)
        C1, C2 = _prima(C), _prima(C, 2)
        for nome, (k, rif, ctrl) in CONTI.items():
            P = base[rif] * (1 - k)
            if ctrl == "ritardo":                        # livello e controllo «già sotto» con i dati fino a m-2
                P = _prima(P)
            with np.errstate(invalid="ignore"):
                ordine = (C2 if ctrl == "ritardo" else C1) > P
                tocco = L <= P * 0.999 if ctrl == "coda" else L < P
                cand = dentro & ordine & tocco
            S = stato[nome]
            mm, jj = np.nonzero(cand)
            i = 0
            while i < len(mm):
                m = int(mm[i])
                t = a0 + m
                S["aperte"] = [x for x in S["aperte"] if x >= t]
                pieno = len(S["aperte"]) >= POSTI
                while i < len(mm) and mm[i] == m:
                    j = int(jj[i])
                    i += 1
                    col = cols[j]
                    if t - S["ultima"].get(col, -10 ** 9) < BLOCCO_24H:
                        continue
                    if pieno:
                        S["persi"] += 1
                        continue
                    p = P[m, j]
                    x, X, tipo = _uscita(O, H, L, C, m, j, p, k, ctrl == "coda", n)
                    if tipo == "ultimo prezzo":
                        assert g1 >= FINE or x < n - 1440, "uscita oltre i giorni del blocco"
                        if a0 + x >= N - 1:
                            tipo = "fine periodo"
                    if a0 + x > N - 1:
                        x, X, tipo = N - 1 - a0, _ffill(C[m:N - a0, j])[-1], "fine periodo"
                    chiusure = _ffill(C[m:x + 1, j])
                    minimi = np.where(np.isfinite(L[m:x + 1, j]), L[m:x + 1, j], chiusure)
                    simbolo = sc.simbolo_base(col)[0]
                    fm, fr, con_dato = _funding(simbolo)
                    sel = (fm >= t + 1) & (fm <= a0 + x)
                    fund = []
                    for T, r in zip(fm[sel], fr[sel]):
                        q = int(T) - a0
                        o = O[q, j] if np.isfinite(O[q, j]) else chiusure[q - m]
                        fund.append((int(T), float(r * o / p)))
                    S["aperte"].append(a0 + x)
                    S["ultima"][col] = t
                    S["op"].append({"t": t, "x": a0 + x, "col": col, "simbolo": simbolo, "P": float(p), "X": float(X), "tipo": tipo,
                                    "rc": chiusure[:-1] / p - 1, "rl": minimi[:-1] / p - 1, "fund": fund,
                                    "senza_funding": (D0 + t // 1440) not in con_dato})
        print("conti", mese, flush=True)
    return stato, {"minuti_indice_non_valido": int((~valido[1440:]).sum()), "minuti_btc_mancanti": int((~np.isfinite(btc[1440:])).sum())}


# ---------------------------------------------------------------- conto
def conto(op):
    """Il valore del conto minuto per minuto. Le grandezze di ogni operazione sono in parti del valore d'entrata ``val``."""
    cassa, uc, um = np.zeros(N), np.zeros(N), np.zeros(N)
    cum, fino, V0 = 0.0, 0, {}
    for z in op:                                        # in ordine di entrata
        t, x = z["t"], z["x"]
        g = t // 1440
        if g not in V0:
            a = g * 1440
            cum += cassa[fino:a].sum()
            fino = a
            V0[g] = 1.0 + cum + uc[a - 1]
        val = QUOTA * V0[g]
        r = z["X"] / z["P"] - 1
        mercato = z["tipo"] != "obiettivo"
        s = scarto(z["simbolo"]) if mercato else 0.0
        prezzo_fatto = (1 + r) * (1 - s)
        lordo, spese = r, LIMITE + (MERCATO if mercato else LIMITE) * prezzo_fatto + (1 + r) * s
        f = sum(v for _, v in z["fund"])
        z.update(val=val, lordo=lordo, spese=spese, funding=f, netto=lordo - spese - f)
        cassa[t] -= val * LIMITE
        cassa[x] += val * (lordo - (spese - LIMITE))
        for T, v in z["fund"]:
            cassa[T] -= val * v
        if x > t:
            uc[t:x] += val * z["rc"]
            um[t:x] += val * z["rl"]
    c = 1.0 + np.cumsum(cassa)
    vc, vm = c + uc, c + um
    totale = sum(z["val"] * z["netto"] for z in op)
    assert abs((vc[-1] - 1) - totale) < 1e-8, (vc[-1] - 1, totale)
    return vc, vm


def giorni_di(vc) -> pd.Series:
    v = vc[1439::1440]                                   # chiusura delle 23:59 di ogni giorno, D0 compreso (= 1)
    return pd.Series(v[1:] / v[:-1] - 1, index=np.arange(D0 + 1, FINE + 1), name="netto")


def settimane_di(g: pd.Series) -> pd.Series:
    lun = g.index - (g.index + 3) % 7
    s = (1 + g).groupby(lun).prod() - 1
    s = s[(s.index >= sc.giorno(2021, 1, 4)) & (s.index <= sc.giorno(2024, 12, 23))]
    s.index.name = "settimana"
    return s.rename("netto")


def misure(nome, op, persi, vc, vm) -> dict:
    g = giorni_di(vc)
    w = settimane_di(g)
    vault.controlla_serie(g, "giorni")
    vault.controlla_serie(w, "settimane")
    T = pd.DataFrame([{k: z[k] for k in ("t", "x", "simbolo", "tipo", "val", "lordo", "spese", "funding", "netto", "senza_funding")}
                      for z in op])
    T["anno"] = [anno_di(D0 + t // 1440) for t in T.t]
    T["usd"] = T.val * T.netto
    ora = T.t // 60
    T["affollata"] = ora.map(ora.value_counts()) > 20
    picco = np.maximum.accumulate(np.concatenate([[1.0], vc[:-1]]))
    prec = np.concatenate([[1.0], vc[:-1]])
    caduta = 1 - vm / picco
    minuto = vm / prec - 1
    base_giorno = np.repeat(np.concatenate([[1.0], vc[1439:-1:1440]]), 1440)
    dentro = vm / base_giorno - 1
    aperte = {}
    for etichetta, fine in (("durante", T.x + 1), ("fine_minuto", T.x)):
        D = np.zeros(N + 2, np.int64)
        np.add.at(D, T.t.to_numpy(), 1)
        np.add.at(D, fine.to_numpy(), -1)
        K = np.cumsum(D)[:N]
        aperte[etichetta] = {"massimo": int(K.max()), "minuti_oltre_25": int((K > POSTI).sum())}

    anni = {}
    for a in (*ANNI, "tutto"):
        S = T if a == "tutto" else T[T.anno == a]
        sel = np.ones(len(g), bool) if a == "tutto" else np.array([anno_di(x) == a for x in g.index])
        ga = g[sel]
        idx = np.flatnonzero(sel)
        i0, i1 = (idx[0] + 1) * 1440, (idx[-1] + 2) * 1440
        v_inizio = vc[i0 - 1]
        pk = np.maximum.accumulate(np.concatenate([[v_inizio], vc[i0:i1 - 1]]))
        v = S.netto > 0
        anni[str(a)] = {
            "entrate": int(len(S)), "netto_conto": float(np.prod(1 + ga) - 1),
            "lordo_conto": float((S.val * S.lordo).sum() / v_inizio), "spese_conto": float((S.val * S.spese).sum() / v_inizio),
            "funding_conto": float((S.val * S.funding).sum() / v_inizio),
            "netto_entrata": float(S.netto.mean()), "lordo_entrata": float(S.lordo.mean()), "spese_entrata": float(S.spese.mean()),
            "funding_entrata": float(S.funding.mean()), "durata_media_minuti": float((S.x - S.t).mean()),
            "quota_vinte": float(v.mean()), "vincita_media": float(S.netto[v].mean()), "perdita_media": float(S.netto[~v].mean()),
            "uscite": {k: int((S.tipo == k).sum()) for k in TIPI},
            "netto_medio_per_uscita": {k: float(S.netto[S.tipo == k].mean()) for k in TIPI if (S.tipo == k).any()},
            "peggiore_entrata": float(S.netto.min()), "peggiore_giorno": float(ga.min()),
            "discesa_ai_minimi": float((1 - vm[i0:i1] / pk).max()),
        }
    cinque = T.sort_values("usd", ascending=False)
    tot = float(T.usd.sum())
    pos = float(T.usd[T.usd > 0].sum())
    migliori_giorni = g.sort_values(ascending=False).index[:5]
    senza = g.drop(migliori_giorni)
    descrittivo = {
        "ore_affollate": {k: {"entrate": int(len(S)), "netto_somma_conto": float(S.usd.sum()), "netto_entrata": float(S.netto.mean())}
                          for k, S in (("piu_di_20", T[T.affollata]), ("altre", T[~T.affollata]))},
        "netto_totale_somma": tot, "guadagni_lordi_delle_vincenti": pos,
        "migliori_5": float(cinque.usd.head(5).sum()), "migliori_10": float(cinque.usd.head(10).sum()),
        "netto_senza_5_entrate": tot - float(cinque.usd.head(5).sum()), "netto_senza_10_entrate": tot - float(cinque.usd.head(10).sum()),
        "giorni_migliori": {sc.data(int(x)): float(g[x]) for x in migliori_giorni},
        "netto_composto_senza_5_giorni": float(np.prod(1 + senza) - 1),
        "netto_senza_5_giorni_per_anno": {a: float(np.prod(1 + senza[[anno_di(x) == a for x in senza.index]]) - 1) for a in ANNI},
    }
    buco = T[T.senza_funding]
    peggiori = T.sort_values("usd").head(5)
    im = int(np.argmin(minuto))
    idg = int(np.argmin(dentro))
    ic = int(np.argmax(caduta))

    def quando(i):
        return f"{sc.data(D0 + i // 1440)} {i % 1440 // 60:02d}:{i % 60:02d}"

    return {
        "anni": anni, "persi_per_il_tetto": persi,
        "massimo_stesso_minuto": int(T.t.value_counts().max()), "posizioni": aperte,
        "finale": float(vc[-1]), "settimane": {"sharpe": float(w.mean() / w.std(ddof=1) * np.sqrt(52)), "annuo": float(w.mean() * 52),
                                                "numero": int(len(w)), "composto": float(np.prod(1 + w) - 1),
                                                "discesa_a_chiusure": float((1 - (1 + w).cumprod() / np.maximum(1, (1 + w).cumprod().cummax())).max())},
        "fuori_dalle_settimane": {sc.data(int(x)): float(g[x]) for x in g.index
                                   if x < sc.giorno(2021, 1, 4) or x > sc.giorno(2024, 12, 29)},
        "prezzi_peggiori": {"minimo_conto": float(vm.min()), "minimo_quando": quando(int(np.argmin(vm))),
                            "peggiore_minuto": float(minuto[im]), "peggiore_minuto_quando": quando(im),
                            "peggiore_giorno_chiusure": float(g.min()), "peggiore_giorno": sc.data(int(g.idxmin())),
                            "peggiore_dentro_il_giorno": float(dentro[idg]), "peggiore_dentro_quando": quando(idg),
                            "discesa_massima": float(caduta[ic]), "discesa_quando": quando(ic)},
        "senza_funding": {"entrate": int(len(buco)), "netto_somma_conto": float(buco.usd.sum()),
                          "netto_entrata": float(buco.netto.mean()) if len(buco) else 0.0},
        "cinque_entrate_peggiori": [{"moneta": r.simbolo, "quando": quando(int(r.t)), "netto_entrata": float(r.netto),
                                     "netto_conto": float(r.usd)} for r in peggiori.itertuples()],
        "descrittivo": descrittivo,
    }


def conti():
    from research.programma6 import asticella
    warnings.filterwarnings("ignore")
    stato, dati = operazioni()
    RIS.mkdir(exist_ok=True)
    ris, serie = {}, {}
    gz = {"method": "gzip", "mtime": 0}
    for nome, S in stato.items():
        S["op"].sort(key=lambda z: (z["t"], z["col"]))
        vc, vm = conto(S["op"])
        ris[nome] = misure(nome, S["op"], S["persi"], vc, vm)
        g = giorni_di(vc)
        serie[nome] = settimane_di(g)
        if nome in VARIANTI:
            serie[nome].to_frame().to_csv(RIS / f"settimane_{nome}.csv.gz", compression=gz)
            g.to_frame().to_csv(RIS / f"giorni_{nome}.csv.gz", index_label="giorno", compression=gz)
        pd.DataFrame([{"giorno": D0 + z["t"] // 1440, "entrata_utc_minuto": D0 * 1440 + z["t"], "uscita_utc_minuto": D0 * 1440 + z["x"], "moneta": z["simbolo"],
                       "prezzo_entrata": z["P"], "prezzo_uscita": z["X"], "uscita": z["tipo"], "valore": z["val"], "lordo": z["lordo"],
                       "spese": z["spese"], "funding": z["funding"], "netto": z["netto"]} for z in S["op"]]).to_csv(
            RIS / f"operazioni_{nome}.csv.gz", index=False, compression=gz)
    dati |= INFO
    (RIS / "conti.json").write_text(json.dumps({"conti": ris, "dati": dati}, indent=1, ensure_ascii=False))
    with gzip.GzipFile(RIS / "impronte.json.gz", "wb", mtime=0) as z:
        z.write(json.dumps(_impronte, sort_keys=True).encode())

    nuove = {f"314 {n}": serie[n] for n in VARIANTI}
    es = asticella.esame(nuove, candidate=list(nuove))["candidate"]
    esame = {n: es[f"314 {n}"]["in_vigore"] for n in VARIANTI}            # si salva solo la parte in vigore
    (RIS / "esame.json").write_text(json.dumps(esame, indent=1, ensure_ascii=False))
    for n, (k, rif) in VARIANTI.items():
        r, e = ris[n], esame[n]
        libero = "A_libero" if n == "A" else "B_libero"
        prove.registra(
            "trecentoquattordicesima", n,
            dict(k=k, riferimento=rif, media_minuti=60, obiettivo=k / 2, stop=k, tempo_minuti=DURATA, quota=QUOTA, posti=POSTI,
                 blocco_minuti=BLOCCO_24H),
            "1 minuto", r["anni"]["tutto"]["entrate"],
            dict(finale=r["finale"], sharpe=r["settimane"]["sharpe"], annuo=r["settimane"]["annuo"], t=e["t"], probabilita=e["probabilita"],
                 netto_entrata=r["anni"]["tutto"]["netto_entrata"], discesa_ai_minimi=r["prezzi_peggiori"]["discesa_massima"],
                 netto_non_agganciato=ris[libero]["anni"]["tutto"]["netto_entrata"], finale_coda=ris[f"{n}_coda"]["finale"],
                 finale_ritardo=ris[f"{n}_ritardo"]["finale"]),
            e["esito"], "periodo di sviluppo 2021-2024; codice non ancora committato")
    for n, r in ris.items():
        t = r["anni"]["tutto"]
        print(f"{n}: entrate {t['entrate']} netto/entrata {t['netto_entrata']:+.4%} finale {r['finale']:.3f}")
    for n, e in esame.items():
        print(n, e["esito"], "t", round(e["t"], 2), "prob", round(e["probabilita"], 3))


def lettura():
    """Numeri descrittivi dai file di `conti` (non cambia verdetto né registro): t e probabilità anno per anno con le funzioni dell'esame,
    e quanto del netto viene dalla parte di prezzo sopra G nelle uscite «obiettivo a mercato»."""
    from research.programma6 import asticella, terza
    per_anno = {}
    for n, (k, _) in VARIANTI.items():
        w = pd.read_csv(RIS / f"settimane_{n}.csv.gz", index_col="settimana")["netto"]
        anni = np.array([anno_di(int(x)) for x in w.index])
        per_anno[n] = {}
        for a in ANNI:
            x = w[anni == a]
            m = terza.numeri_settimana(x)
            rob = asticella._robusto(x, m["settimane"], m["sharpe"], asticella.RITARDI)
            per_anno[n][a] = {"sharpe": m["sharpe"], "t_robusto": rob["t"], "probabilita": asticella.probabilita_da_sola(
                m["sharpe"], rob["settimane_efficaci"], m["asimmetria"], m["curtosi"])}
        T = pd.read_csv(RIS / f"operazioni_{n}.csv.gz")
        M = T[T.uscita == "obiettivo a mercato"]
        eccesso = (M.prezzo_uscita - M.prezzo_entrata * (1 + k / 2)) / M.prezzo_entrata * M.valore
        per_anno[n]["sopra_obiettivo"] = {
            "casi": int(len(M)), "nel_minuto_dopo_l_entrata": int((M.uscita_utc_minuto - M.entrata_utc_minuto == 1).sum()),
            "parte_sopra_G": float(eccesso.sum()), "netto_totale": float((T.valore * T.netto).sum()),
            "uscite_nel_minuto_d_entrata": int((T.uscita_utc_minuto == T.entrata_utc_minuto).sum()),
            "giorni_con_entrate": int((T.entrata_utc_minuto // 1440).nunique()), "monete": int(T.moneta.nunique())}
    (RIS / "lettura.json").write_text(json.dumps(per_anno, indent=1))
    for n, v in per_anno.items():
        print(n, {a: (round(v[a]["t_robusto"], 2), round(v[a]["probabilita"], 3)) for a in ANNI}, v["sopra_obiettivo"])


if __name__ == "__main__":
    {"scarico": scarico, "conti": conti, "lettura": lettura}[sys.argv[1]]()
