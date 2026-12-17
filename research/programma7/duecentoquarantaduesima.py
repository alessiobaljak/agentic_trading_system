"""Prova 242 (DUECENTOQUARANTADUESIMA.md, regole 6bf2c16): anticipare le grandi mosse delle monete.

Periodo chiuso (research/VAULT.md): dati solo con research/src/vault.py, niente dal 1 gennaio 2025.
Uso (dalla radice del repo):
    python3 -m research.programma7.duecentoquarantaduesima scarico   # le colonne dei metrics (fuori da git), solo fino al 2024
    python3 -m research.programma7.duecentoquarantaduesima studio    # costruisce i segnali e fa lo studio (parte 1)
    python3 -m research.programma7.duecentoquarantaduesima algo      # l'algoritmo A, B, C (parte 2)
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import subprocess
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
RIS = QUI / "risultati_duecentoquarantaduesima"
DATI = RADICE / "research" / "data" / "p7oi"
ID = "duecentoquarantaduesima"
SEME = 242
PRIMO_GIORNO = 18995            # lunedi' 3 gennaio 2022 (1 gennaio 2022 = 18993)
N_MONETE = 200
GIRI_CASO = 200
SUFF = ".m242.pkl"               # i file nuovi, accanto a quelli della 185 (che non si toccano)


def commit() -> str:
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=RADICE).stdout.strip()


# ---------------------------------------------------------------------------------------------------------------------------------
# Universo: le 200 monete per dollari scambiati il giorno prima (candele chiuse)
# ---------------------------------------------------------------------------------------------------------------------------------
def universo_giorno(qv: np.ndarray, i: int) -> np.ndarray:
    """Indici (colonne del pannello) delle prime N_MONETE per volume in dollari del giorno i-1 (riga di pannello i-1)."""
    v = qv[i - 1]
    idx = np.flatnonzero(np.isfinite(v) & (v > 0))
    return idx[np.argsort(-v[idx], kind="stable")[:N_MONETE]]


def giorni_che_servono(pan) -> dict:
    """{simbolo di base: giorni}: per ogni colonna, dal 35 giorni prima del primo giorno in cui e' fra le 200 fino all'ultimo."""
    from research.programma6 import seconda as sc
    from research.src import vault
    t0, qv = int(pan["t0"]), pan["quote_volume"]
    primo, ultimo = {}, {}
    for g in range(PRIMO_GIORNO, vault.GIORNO_FINE + 1):
        for j in universo_giorno(qv, g - t0):
            primo.setdefault(int(j), g)
            ultimo[int(j)] = g
    out = {}
    for j, g0 in primo.items():
        base, dal, al = sc.simbolo_base(pan["simboli"][j], pan.get("rilanci"))
        for g in range(max(g0 - 35, int(t0)), ultimo[j] + 1):
            if (dal is None or g >= dal) and (al is None or g < al):
                out.setdefault(base, set()).add(g)
    return out


COLONNE = {"sum_toptrader_long_short_ratio": "top", "count_long_short_ratio": "conti", "sum_taker_long_short_vol_ratio": "taker",
           "sum_open_interest_value": "oi"}


def _un_giorno(s: str, g: int):
    from research.programma5.strumenti.scarico import BASE, _prendi
    from research.programma6 import seconda as sc
    from research.src.dati import leggi_checksum
    nome = f"{s}-metrics-{sc.data(g)}.zip"
    chiave = f"data/futures/um/daily/metrics/{s}/{nome}"
    grezzo = _prendi(BASE + chiave)
    if grezzo is None:
        return g, None, None
    somma = _prendi(BASE + chiave + ".CHECKSUM")
    impronta = hashlib.sha256(grezzo).hexdigest()
    if somma is not None and leggi_checksum(somma, chiave) != impronta:
        raise RuntimeError(f"CHECKSUM diverso per {chiave}")
    try:
        with zipfile.ZipFile(io.BytesIO(grezzo)) as z:
            df = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])))
        r = {"righe": int(len(df))}
        for c, k in COLONNE.items():
            v = pd.to_numeric(df[c], errors="coerce") if c in df.columns else pd.Series(dtype=float)
            r[k + "_media"] = float(v.mean()) if v.notna().any() else np.nan
            r[k + "_prima"] = float(v.iloc[0]) if len(v) and pd.notna(v.iloc[0]) else np.nan
        return g, r, f"{nome} {impronta}"
    except Exception:                                    # file vuoto o senza colonne: si conta ma non si usa
        return g, None, f"{nome} {impronta}"


def _una_moneta(s: str, giorni: set) -> dict:
    DATI.mkdir(parents=True, exist_ok=True)
    dest = DATI / f"{s}{SUFF}"
    prov = DATI / f"{s}.provati_m242.pkl"
    fatto = pd.read_pickle(dest) if dest.exists() else pd.DataFrame()
    fatti = set(fatto.index) | (set(pd.read_pickle(prov)) if prov.exists() else set())
    da_fare = sorted(g for g in giorni if g not in fatti)
    if not da_fare:
        return {"nuovi": 0, "provati": 0}
    with ThreadPoolExecutor(max_workers=8) as ex:
        esiti = list(ex.map(lambda g: _un_giorno(s, g), da_fare))
    righe = {g: r for g, r, _ in esiti if r}
    nuovi = pd.DataFrame.from_dict(righe, orient="index") if righe else pd.DataFrame()
    tutto = pd.concat([fatto, nuovi]).sort_index() if len(nuovi) else fatto
    if len(tutto):
        tutto.to_pickle(dest)
    pd.to_pickle(sorted(fatti | set(da_fare)), prov)
    with open(DATI / "impronte_m242.txt", "a") as f:
        for _, _, x in esiti:
            if x:
                f.write(x + "\n")
    return {"nuovi": len(righe), "provati": len(da_fare)}


def scarico(k_sh: int = 0, n_sh: int = 1) -> int:
    from research.src import vault
    pan = vault.pannello_sviluppo()
    servono = giorni_che_servono(pan)
    simboli = sorted(servono)[k_sh::n_sh]
    print(f"[scarico] {len(simboli)} monete, {sum(len(v) for v in servono.values())} giorni", flush=True)
    t0 = time.time()
    tot = 0
    from concurrent.futures import as_completed
    with ThreadPoolExecutor(max_workers=4) as ex:
        futuri = {ex.submit(_una_moneta, x, servono[x]): x for x in simboli}
        for k, f in enumerate(as_completed(futuri)):
            r = f.result()
            tot += r["nuovi"]
            print(f"[scarico] {k + 1}/{len(simboli)} {futuri[f]}: nuovi {r['nuovi']} su {r['provati']} chiesti ({time.time() - t0:.0f}s, totale {tot})", flush=True)
    imp = sorted(set((DATI / "impronte_m242.txt").read_text().splitlines())) if (DATI / "impronte_m242.txt").exists() else []
    RIS.mkdir(parents=True, exist_ok=True)
    (RIS / "impronte_scarico.json").write_text(json.dumps({"file": len(imp), "sha256_elenco": hashlib.sha256("\n".join(imp).encode()).hexdigest(),
                                                           "elenco_completo": "research/data/p7oi/impronte_m242.txt (fuori da git)"}, indent=1))
    print(f"[scarico] finito: {len(imp)} file con impronta", flush=True)
    return 0


# ---------------------------------------------------------------------------------------------------------------------------------
# I segnali (tutti con i soli dati chiusi prima della decisione delle 00:00 UTC del giorno g, riga i = g - t0 del pannello)
# ---------------------------------------------------------------------------------------------------------------------------------
GRANDE_SETT, GRANDE_GIORNO = 0.15, 0.08
RAPPORTI = {"top": "toptrader", "conti": "conti", "taker": "taker"}


def matrici_metrics(pan) -> dict:
    """(giorni x simboli) di: interesse aperto delle 00:00 (prima riga del giorno g), media del giorno dei tre rapporti nuovi."""
    from research.programma6 import seconda as sc
    from research.src import vault
    t0, T, S = int(pan["t0"]), pan["close"].shape[0], len(pan["simboli"])
    out = {k: np.full((T, S), np.nan) for k in ("oi", "top", "conti", "taker")}
    for j, s in enumerate(pan["simboli"]):
        base, dal, al = sc.simbolo_base(s, pan.get("rilanci"))
        f = DATI / f"{base}{SUFF}"
        if not f.exists():
            continue
        d = pd.read_pickle(f)
        d = d[d.index <= vault.GIORNO_FINE]
        for g, r in d.iterrows():
            if (dal is None or g >= dal) and (al is None or g < al) and 0 <= g - t0 < T:
                out["oi"][g - t0, j] = r["oi_prima"]
                out["top"][g - t0, j] = r["top_media"]
                out["conti"][g - t0, j] = r["conti_media"]
                out["taker"][g - t0, j] = r["taker_media"]
    return out


def matrici_annunci(pan) -> dict:
    """(giorni x simboli) 0/1: annuncio di quotazione a pronti / rimozione / nuovo perpetuo nei 7 giorni prima; rimozione gia' annunciata
    per i 7 giorni dopo (data scritta nel titolo). Solo annunci pubblicati prima delle 00:00 del giorno di decisione."""
    import re
    from research.programma6 import annunci as an
    t0, T, S = int(pan["t0"]), pan["close"].shape[0], len(pan["simboli"])
    simboli = list(pan["simboli"])
    col = {s: j for j, s in enumerate(simboli)}
    out = {k: np.zeros((T, S)) for k in ("ann_quot_7", "ann_rim_7", "ann_perp_7", "ann_rim_dopo_7")}
    nota = {"quot": 0, "rim": 0, "perp": 0, "rim_dopo": 0}

    def segna(M, j, a, b):                      # giorni di decisione a..b compresi (indici assoluti)
        a, b = max(a - t0, 0), min(b - t0, T - 1)
        if j is not None and a <= b:
            M[a:b + 1, j] = 1.0

    for ms, _, sig in an.eventi_quotazione():
        p = an.perpetuo(sig, col)
        if p:
            g = ms // 86_400_000
            segna(out["ann_quot_7"], col[p], g + 1, g + 7)
            nota["quot"] += 1
    for x in an._carica("rimozioni", "notizie"):
        m = re.match(r"Binance Will Delist (.+?) on (20\d\d)-(\d\d)-(\d\d)", x["titolo"])
        if not m:
            continue
        g = x["ms"] // 86_400_000
        D = int((pd.Timestamp(int(m.group(2)), int(m.group(3)), int(m.group(4))) - pd.Timestamp("1970-01-01")).days)
        for sig in an._sigle(m.group(1)):
            p = an.perpetuo(sig, col)
            if p:
                segna(out["ann_rim_7"], col[p], g + 1, g + 7)
                segna(out["ann_rim_dopo_7"], col[p], max(D - 6, g + 1), D)
                nota["rim"] += 1
                nota["rim_dopo"] += 1
    for x in an._carica("notizie", "quotazioni"):
        m = re.search(r"Futures (?:Will )?Launch(?:es)? (?:USD\S+ )?(.+?) Perpetual", x["titolo"])
        if not m or "Multiple" in x["titolo"]:
            continue
        g = x["ms"] // 86_400_000
        for sig in re.findall(r"([A-Z0-9]{1,15})/USDT", m.group(1)):
            p = an.perpetuo(sig, col)
            if p:
                segna(out["ann_perp_7"], col[p], g + 1, g + 7)
                nota["perp"] += 1
    out["_conteggio"] = nota
    return out


def costruisci(pan, log=print) -> dict:
    """Tutti i segnali come matrici (giorni x simboli) alle righe del pannello, il rendimento a 1 e a 7 giorni meno il Bitcoin, l'universo."""
    from research.programma6 import seconda as sc
    from research.src import vault
    t0, T, S = int(pan["t0"]), pan["close"].shape[0], len(pan["simboli"])
    btc = list(pan["simboli"]).index("BTCUSDT")
    c, h, l = (pd.DataFrame(pan[k]) for k in ("close", "high", "low"))
    qv, fu = pd.DataFrame(pan["quote_volume"]), pd.DataFrame(pan["funding"])
    lr = np.log(c / c.shift(1))
    c1, q1 = c.shift(1), qv.shift(1)
    meno = lambda x: x.sub(x[btc], axis=0)
    F = {}
    r7 = c1 / c.shift(8) - 1
    F["r1_btc"], F["r7_btc"], F["r28_btc"] = meno(c1 / c.shift(2) - 1), meno(r7), meno(c1 / c.shift(29) - 1)
    F["dist_max30"] = c1 / h.shift(1).rolling(30).max() - 1
    F["dist_min30"] = c1 / l.shift(1).rolling(30).min() - 1
    v7, v30 = lr.shift(1).rolling(7).std(), lr.shift(1).rolling(30).std()
    F["vol7"], F["vol30"], F["vol7_su_30"] = v7, v30, v7 / v30
    m30 = q1.rolling(30).mean()
    F["volume_giorno"], F["volume_7"] = q1 / m30, q1.rolling(7).mean() / m30
    F["rango_volume"] = q1.rank(axis=1, pct=True)
    f1 = fu.shift(1)
    f7 = f1.rolling(7, min_periods=5).sum()
    F["fund_giorno"], F["fund_7"], F["fund_cambio7"], F["fund_rango"] = f1, f7, f7 - f7.shift(7), f7.rank(axis=1, pct=True)
    mt = matrici_metrics(pan)
    oi = pd.DataFrame(mt["oi"])
    F["oi_cambio1"], F["oi_cambio7"] = oi / oi.shift(1) - 1, oi / oi.shift(7) - 1
    F["oi_su_volume"] = oi / q1.rolling(7).mean()
    for k in ("top", "conti", "taker"):
        l7 = pd.DataFrame(mt[k]).shift(1).rolling(7, min_periods=4).mean()
        F[f"{k}_7"], F[f"{k}_cambio30"] = l7, l7 - l7.shift(30)
    an = matrici_annunci(pan)
    nota_annunci = an.pop("_conteggio")
    for k, M in an.items():
        F[k] = pd.DataFrame(M)
    primo = np.where(np.isfinite(pan["close"]).any(0), np.isfinite(pan["close"]).argmax(0), 10**9)
    eta = np.minimum(np.arange(T)[:, None] - primo[None, :], 365).astype(float)
    eta[eta < 0] = np.nan
    F["eta_perpetuo"] = pd.DataFrame(eta)
    F["btc_r7"] = pd.DataFrame(np.repeat(r7[btc].to_numpy()[:, None], S, axis=1))
    F["btc_vol30"] = pd.DataFrame(np.repeat(v30[btc].to_numpy()[:, None], S, axis=1))
    nomi = list(F)
    A = np.stack([F[k].to_numpy(float) for k in nomi])
    A[~np.isfinite(A)] = np.nan
    rd = sc.rendimenti(pan)
    cum = np.vstack([np.zeros((1, S)), np.cumsum(np.log1p(np.clip(rd, -0.999999, None)), axis=0)])
    R7 = np.full((T, S), np.nan)
    R7[:T - 7] = np.expm1(cum[7:T] - cum[:T - 7])
    E7 = R7 - R7[:, [btc]]
    E1 = rd - rd[:, [btc]]
    giorni = np.arange(PRIMO_GIORNO, vault.GIORNO_FINE - 1, dtype=np.int64)          # fino a GIORNO_FINE - 2 (= 20086): l'ultimo giorno intero della settimana 20080
    righe = giorni - t0
    U = np.zeros((len(giorni), S), bool)
    O = pan["open"]
    for k, i in enumerate(righe):
        idx = universo_giorno(pan["quote_volume"], int(i))
        idx = idx[np.isfinite(pan["close"][i - 1, idx]) & np.isfinite(O[i, idx]) & (idx != btc)]
        U[k, idx] = True
    log(f"[costruisci] segnali {len(nomi)}, giorni {len(giorni)}, monete per giorno (mediana) {int(np.median(U.sum(1)))}; annunci usati {nota_annunci}")
    return {"nomi": nomi, "A": A[:, righe], "giorni": giorni, "U": U, "E1": E1[righe], "E7": E7[righe], "R_btc7": R7[righe, btc],
            "btc": btc, "annunci": nota_annunci}


# ---------------------------------------------------------------------------------------------------------------------------------
# Lo studio (parte 1)
# ---------------------------------------------------------------------------------------------------------------------------------
def stati(C: dict, sel: np.ndarray) -> tuple:
    """Per le righe (periodo, moneta) scelte: matrice booleana (n x stati) e i nomi degli stati. Segnale continuo: «alto» = quinto piu' alto
    del giorno fra le monete dell'universo, «basso» = quinto piu' basso; i segnali 0/1: «si'»; i due del mercato (uguali per tutte le
    monete del giorno): sopra l'80° e sotto il 20° percentile di tutti i giorni."""
    nomi = C["nomi"]
    righe, mon = np.nonzero(sel)
    cols, nm = [], []
    for f, nome in enumerate(nomi):
        M = C["A"][f]
        x = M[righe, mon]
        if nome.startswith("ann_"):
            cols.append(np.nan_to_num(x) > 0)
            nm.append(f"{nome}: si")
            continue
        if nome.startswith("btc_"):
            giorno = np.unique(righe)
            v = M[giorno, 0]
            lo, hi = np.nanpercentile(v, [20, 80])
            cols += [x >= hi, x <= lo]
            nm += [f"{nome}: alto", f"{nome}: basso"]
            continue
        rk = pd.Series(x).groupby(righe).rank(pct=True).to_numpy()
        ok = np.isfinite(x)
        cols += [ok & (rk > 0.8), ok & (rk <= 0.2)]
        nm += [f"{nome}: alto", f"{nome}: basso"]
    return np.stack(cols, axis=1), nm, righe, mon


def tabella_studio(C: dict, periodo: np.ndarray, sel: np.ndarray, E: np.ndarray, soglia: float, seme: int, giri: int = 1000) -> pd.DataFrame:
    """periodo: indice di periodo (riga) per ogni riga dell'universo scelto; classi: 1 grande salita, 2 grande discesa, 0 normale."""
    X, nm, righe, mon = stati(C, sel)
    e = E[righe, mon]
    ok = np.isfinite(e)
    X, righe, e = X[ok], righe[ok], e[ok]
    cls = np.where(e >= soglia, 1, np.where(e <= -soglia, 2, 0))
    per = pd.factorize(righe)[0]
    P = per.max() + 1
    cnt = {}
    for c_ in (0, 1, 2):
        m = cls == c_
        H = np.zeros((P, X.shape[1]))
        np.add.at(H, per[m], X[m].astype(float))
        cnt[c_] = (H, np.bincount(per[m], minlength=P).astype(float))
    rng = np.random.default_rng(seme)
    w = rng.multinomial(P, np.full(P, 1.0 / P), size=giri).astype(float)
    out = []
    gruppi = {"salita": [1], "discesa": [2], "mossa_qualsiasi": [1, 2]}
    Hn, nn = cnt[0]
    for gn, cc in gruppi.items():
        H = sum(cnt[c_][0] for c_ in cc)
        n = sum(cnt[c_][1] for c_ in cc)
        with np.errstate(all="ignore"):
            fm, fn = H.sum(0) / n.sum(), Hn.sum(0) / nn.sum()
            rap = fm / fn
            Hb, nb, Hnb, nnb = w @ H, w @ n, w @ Hn, w @ nn
            rb = (Hb / nb[:, None]) / (Hnb / nnb[:, None])
        lo, hi = np.nanpercentile(np.where(np.isfinite(rb), rb, np.nan), [2.5, 97.5], axis=0)
        for k, s_ in enumerate(nm):
            out.append({"segnale": s_, "mossa": gn, "n_mosse": int(n.sum()), "con_segnale_prima_mossa": int(H.sum(0)[k]), "frequenza_prima_mossa": float(fm[k]),
                        "frequenza_prima_normale": float(fn[k]), "rapporto": float(rap[k]), "ic95_basso": float(lo[k]), "ic95_alto": float(hi[k])})
    return pd.DataFrame(out)


def studio(C: dict, log=print) -> dict:
    """Parte 1: 3 gennaio 2022 - ultimo lunedi' (settimane) e tutti i giorni (giorno), universo = 200 monete."""
    from research.src import prove
    RIS.mkdir(exist_ok=True)
    g = C["giorni"]
    lun = (g - PRIMO_GIORNO) % 7 == 0
    lun &= g <= 20080
    sel = C["U"] & lun[:, None]
    ts = tabella_studio(C, None, sel, C["E7"], GRANDE_SETT, SEME)
    ts["orizzonte"] = "settimana"
    tg = tabella_studio(C, None, C["U"], C["E1"], GRANDE_GIORNO, SEME + 1)
    tg["orizzonte"] = "giorno"
    t = pd.concat([ts, tg], ignore_index=True)
    t.to_csv(RIS / "studio_segnali.csv", index=False)
    base = {}
    for nome, E, soglia, s_ in (("settimana", C["E7"], GRANDE_SETT, sel), ("giorno", C["E1"], GRANDE_GIORNO, C["U"])):
        e = E[s_]
        e = e[np.isfinite(e)]
        base[nome] = {"osservazioni": int(len(e)), "quota_grande_salita": float((e >= soglia).mean()), "quota_grande_discesa": float((e <= -soglia).mean())}
    base["copertura"] = copertura(C)
    (RIS / "studio_base.json").write_text(json.dumps(base, indent=1))
    prove.registra(ID, "studio", {"soglie": [GRANDE_SETT, GRANDE_GIORNO], "universo": N_MONETE, "dal": "2022-01-03", "giri_bootstrap": 1000}, "settimana e giorno",
                   int(sel.sum()), base, "calcolato", note="parte 1 (studio), non e' una variante", seme=SEME, commit=commit())
    return base


# ---------------------------------------------------------------------------------------------------------------------------------
# L'algoritmo (parte 2): A a settimana, B ogni giorno, C a settimana solo acquisto
# ---------------------------------------------------------------------------------------------------------------------------------
def primi_lunedi_del_mese(da: str = "2023-01", a: str = "2024-12") -> list:
    out = []
    for m in pd.period_range(da, a, freq="M"):
        d = pd.Timestamp(m.year, m.month, 1)
        while d.dayofweek != 0:
            d += pd.Timedelta(days=1)
        out.append(int((d - pd.Timestamp("1970-01-01")).days))
    return out


def modello():
    from sklearn.ensemble import HistGradientBoostingClassifier
    return HistGradientBoostingClassifier(max_depth=3, max_iter=300, learning_rate=0.05, random_state=SEME, early_stopping=False)


def probabilita(C: dict, orizzonte: str, log=print) -> tuple:
    """(P_salita, P_discesa) come matrici (giorni di C x simboli), NaN dove il modello non decide. A settimana: decisioni ai lunedi' fino al 23
    dicembre 2024; a giorno: ogni giorno fino al 29 dicembre 2024. Il modello si stima di nuovo ogni primo lunedi' del mese con i soli periodi
    il cui risultato e' gia' noto a quel lunedi'."""
    g, U = C["giorni"], C["U"]
    ritmo = 7 if orizzonte == "settimana" else 1
    E, soglia = (C["E7"], GRANDE_SETT) if orizzonte == "settimana" else (C["E1"], GRANDE_GIORNO)
    dec = ((g - PRIMO_GIORNO) % 7 == 0) & (g <= 20080) if orizzonte == "settimana" else np.ones(len(g), bool)
    A = C["A"]
    Pu, Pd = np.full(U.shape, np.nan), np.full(U.shape, np.nan)
    rit = primi_lunedi_del_mese()[:int(os.environ.get("M242_RIT", "99"))]       # (solo per provare il codice: in prova vera sono tutti e 24)
    imp = {}
    for k, M in enumerate(rit):
        fine_blocco = rit[k + 1] if k + 1 < len(rit) else 10**9
        noti = dec & (g + ritmo <= M)                                 # il risultato del periodo e' noto alle 00:00 del lunedi' M
        pred = dec & (g >= M) & (g < fine_blocco)
        tr = np.flatnonzero(noti)
        sel = U[tr] & np.isfinite(E[tr])
        r, m = np.nonzero(sel)
        X = A[:, tr[r], m].T
        e = E[tr[r], m]
        y = np.where(e >= soglia, 1, np.where(e <= -soglia, 2, 0))
        if len(np.unique(y)) < 3:
            log(f"[{orizzonte}] {M}: classi mancanti, salto")
            continue
        usa = np.isfinite(X).any(0)                                   # un segnale tutto mancante nell'addestramento non dice niente: si toglie
        if not usa.all():
            log(f"[{orizzonte}] {M}: segnali tutti mancanti tolti: {[n for n, u in zip(C['nomi'], usa) if not u]}")
        mod = modello().fit(X[:, usa], y)
        pr = np.flatnonzero(pred)
        r2, m2 = np.nonzero(U[pr])
        Xp = A[:, pr[r2], m2].T
        pp = mod.predict_proba(Xp[:, usa])
        Pu[pr[r2], m2], Pd[pr[r2], m2] = pp[:, 1], pp[:, 2]
        if k == len(rit) - 1:
            imp = importanza(mod, X[:, usa], y, [n for n, u in zip(C["nomi"], usa) if u])
        log(f"[{orizzonte}] {M}: addestrato su {len(y)} (salite {int((y == 1).sum())}, discese {int((y == 2).sum())}), previsti {len(pr)} periodi")
    return Pu, Pd, imp


def importanza(mod, X, y, nomi) -> dict:
    """Quanto peggiora la perdita (log) mescolando un segnale alla volta, sul campione di addestramento dell'ultima stima (descrittivo)."""
    from sklearn.metrics import log_loss
    rng = np.random.default_rng(SEME)
    n = min(len(y), 30000)
    ix = rng.choice(len(y), n, replace=False)
    Xs, ys = X[ix], y[ix]
    base = log_loss(ys, mod.predict_proba(Xs), labels=[0, 1, 2])
    out = {}
    for f, nome in enumerate(nomi):
        d = []
        for _ in range(3):
            Z = Xs.copy()
            Z[:, f] = rng.permutation(Z[:, f])
            d.append(log_loss(ys, mod.predict_proba(Z), labels=[0, 1, 2]) - base)
        out[nome] = float(np.mean(d))
    return dict(sorted(out.items(), key=lambda kv: -kv[1]))


def scelte(Pu, Pd, U, dec: np.ndarray, n: int = 5) -> list:
    """Per ogni riga decisa: (indici long, indici short) con la regola di A (una moneta in tutte e due le liste si salta), piu' le 5 della
    sola salita (per la frequenza di successo)."""
    out = []
    for k in np.flatnonzero(dec):
        idx = np.flatnonzero(U[k] & np.isfinite(Pu[k]) & np.isfinite(Pd[k]))
        if len(idx) < 20:
            out.append((k, np.array([], int), np.array([], int), np.array([], int), np.array([], int)))
            continue
        lu = idx[np.argsort(-Pu[k, idx], kind="stable")[:n]]
        ls = idx[np.argsort(-Pd[k, idx], kind="stable")[:n]]
        both = set(lu.tolist()) & set(ls.tolist())
        out.append((k, np.array([j for j in lu if j not in both], int), np.array([j for j in ls if j not in both], int), lu, ls))
    return out


def pesi(sc_: list, forma: tuple, solo_long: bool = False) -> np.ndarray:
    W = np.zeros(forma)
    for k, lo, sh, _, _ in sc_:
        if len(lo):
            W[k, lo] = 1.0 / len(lo)
        if len(sh) and not solo_long:
            W[k, sh] = -1.0 / len(sh)
    return W


def contesto_motore(pan, C: dict) -> dict:
    from research.programma6 import seconda as sc, terza as te
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    return {"ps": ps, "costo": sc.costi_moneta(pan["simboli"]), "rd": sc.rendimenti(pan), "simboli": pan["simboli"], "t0": int(pan["t0"])}


def conto_variante(M: dict, C: dict, W: np.ndarray, orizzonte: str, pan) -> tuple:
    """(dettaglio per periodo, serie settimanale netta). W ha le righe di C; si usano solo le righe con posizioni o decise."""
    from research.programma7 import duecentotrentunesima as m231, prima as g1
    g = C["giorni"]
    if orizzonte == "settimana":
        dec = np.flatnonzero(((g - PRIMO_GIORNO) % 7 == 0) & (g <= 20080) & (g >= primi_lunedi_del_mese()[0]))
        lun = g[dec]
        k = np.searchsorted(M["ps"]["lunedi"], lun)
        assert (M["ps"]["lunedi"][k] == lun).all()
        d = m231.conto(W[dec], M["ps"]["R"][k], M["ps"]["F"][k], M["costo"], lun, M["simboli"])
        d.index = lun
        return d, d["netto"]
    dec = np.flatnonzero(g >= primi_lunedi_del_mese()[0])
    gg = g[dec]
    i = gg - M["t0"]
    d = m231.conto(W[dec], M["rd"][i], np.nan_to_num(pan["funding"][i]), M["costo"], gg, M["simboli"])
    sett = g1.per_settimana(d, gg)
    return d, sett["netto"]


def misure(d: pd.DataFrame, s: pd.Series) -> dict:
    from research.programma6 import asticella as ast
    x = s.to_numpy(float)
    eq = np.concatenate([[1.0], np.cumprod(1 + x)])
    anno = pd.to_datetime(s.index.to_numpy() * 86400, unit="s").year
    return {"periodi": int(len(d)), "settimane": int(len(s)), "rendimento_composto": float(eq[-1] - 1), "discesa_max": float((eq / np.maximum.accumulate(eq) - 1).min()),
            "sharpe_52": float(ast.sharpe(pd.Series(x))), "per_anno_composto": {int(a): float(np.prod(1 + x[anno == a]) - 1) for a in sorted(set(anno))},
            "spese_totali": float(d["spese"].sum()), "funding_totale": float(d["funding"].sum()),
            "costo_medio_per_giro": float(d["spese"].sum() / max(1e-12, d["giro"].sum())), "giro_medio": float(d["giro"].mean())}


def frequenza_successo(Pu, Pd, C: dict, sc_: list, E: np.ndarray, soglia: float, seme: int) -> dict:
    """Delle 5 monete con la probabilita' piu' alta di grande salita (e di grande discesa) di ogni periodo: quante hanno fatto la mossa, contro la
    frequenza di base fra tutte le monete dell'universo dello stesso periodo (media dei periodi). Intervallo con ricampionamento dei periodi."""
    righe = []
    for k, lo, sh, lu, ls in sc_:
        if not len(lu):
            continue
        u = np.flatnonzero(C["U"][k] & np.isfinite(E[k]))
        if len(u) < 20:
            continue
        righe.append((float((E[k, lu] >= soglia).mean()), float((E[k, ls] <= -soglia).mean()), float((E[k, u] >= soglia).mean()),
                      float((E[k, u] <= -soglia).mean())))
    a = np.array(righe)
    rng = np.random.default_rng(seme)
    ix = rng.integers(0, len(a), size=(1000, len(a)))
    out = {"periodi": int(len(a))}
    for nome, (c1, c2) in {"salita": (0, 2), "discesa": (1, 3)}.items():
        hit, base = a[:, c1].mean(), a[:, c2].mean()
        bs = a[ix][:, :, c1].mean(1) / a[ix][:, :, c2].mean(1)
        out[nome] = {"successo": float(hit), "base": float(base), "rapporto": float(hit / base), "ic95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]}
    out["tutte_e_due"] = {"successo": float((a[:, 0].mean() + a[:, 1].mean()) / 2), "base": float((a[:, 2].mean() + a[:, 3].mean()) / 2)}
    out["tutte_e_due"]["rapporto"] = out["tutte_e_due"]["successo"] / out["tutte_e_due"]["base"]
    return out


def caso(M, C, Pu, Pd, orizzonte, variante, pan, giri=GIRI_CASO) -> np.ndarray:
    """Sharpe (52 settimane) con le probabilita' mescolate fra le monete dentro lo stesso periodo (semi 242+i), 200 giri."""
    g = C["giorni"]
    dec = ((g - PRIMO_GIORNO) % 7 == 0) & (g <= 20080) if orizzonte == "settimana" else np.ones(len(g), bool)
    dec &= g >= primi_lunedi_del_mese()[0]
    out = []
    from research.programma6 import asticella as ast
    for i in range(giri):
        rng = np.random.default_rng(SEME + i)
        Qu, Qd = Pu.copy(), Pd.copy()
        for k in np.flatnonzero(dec):
            idx = np.flatnonzero(C["U"][k] & np.isfinite(Pu[k]))
            p = rng.permutation(len(idx))
            Qu[k, idx], Qd[k, idx] = Pu[k, idx][p], Pd[k, idx][p]
        sc_ = scelte(Qu, Qd, C["U"], dec)
        W = pesi(sc_, Pu.shape, solo_long=(variante == "C"))
        d, s = conto_variante(M, C, W, orizzonte, pan)
        out.append(float(ast.sharpe(pd.Series(s.to_numpy(float)))))
    return np.array(out)


def riferimenti(pan) -> dict:
    """F5 e G1 (serie gia' nel conto, come nella prova 224) e il riferimento 80% F5 + 20% Bitcoin, sui lunedi' del 2023-2024."""
    from research.programma6 import asticella as ast
    from research.programma7.duecentocinquesima import quota
    from research.programma7.duecentoventiquattresima import serie_del
    lun = np.arange(primi_lunedi_del_mese()[0], 20080 + 1, 7)
    f5 = pd.read_csv(QUI.parent / "programma6" / "risultati_ventiquattresima" / "settimane_F5.csv.gz", index_col=0)["netto"]
    nuove = ast.serie_nuove()
    g1 = nuove["57 G1"].astype(float)
    qd = quota(pan, pd.Index(lun), False)
    return {"lunedi": lun, "F5": serie_del(f5, lun), "G1": serie_del(g1, lun), "btc": qd}


def compagne(cand: pd.Series, ref: dict, a205: pd.Series) -> dict:
    """La regola delle compagne (DUECENTOVENTIQUATTRESIMA.md, 15 dicembre 2026), accanto a F5 all'80/20, sui lunedi' del 2023-2024."""
    from research.programma7.duecentoventiquattresima import sharpe, disc, comp, anni_neg, serie_del
    lun = ref["lunedi"]
    b = ref["F5"]
    x = serie_del(cand, lun)
    mix = 0.8 * b + 0.2 * x
    rif = a205.reindex(lun)
    rif = rif if rif.notna().all() else 0.8 * b + 0.2 * ref["btc"]
    rng = np.random.default_rng(SEME)
    xv, bv = x.to_numpy(), b.to_numpy()
    guad = np.array([sharpe(0.8 * bv + 0.2 * rng.permutation(xv)) - sharpe(b) for _ in range(GIRI_CASO)])
    p95 = float(np.percentile(guad, 95))
    r = {"sharpe_miscela": sharpe(mix), "sharpe_F5": sharpe(b), "sharpe_rif_btc": sharpe(rif), "discesa_miscela": disc(mix), "discesa_F5": disc(b),
         "discesa_rif_btc": disc(rif), "anni_neg_miscela": anni_neg(mix), "anni_neg_F5": anni_neg(b), "composto_miscela": comp(mix), "composto_F5": comp(b),
         "guadagno_sharpe": sharpe(mix) - sharpe(b), "p95_caso_settimane": p95}
    r["c1_sharpe_piu_0_10"] = bool(r["guadagno_sharpe"] >= 0.10)
    r["c2_discesa"] = bool(r["discesa_miscela"] >= r["discesa_F5"])
    r["c3_anni_negativi"] = bool(r["anni_neg_miscela"] <= r["anni_neg_F5"])
    r["c4_meglio_rif_btc"] = bool(r["sharpe_miscela"] > r["sharpe_rif_btc"] and r["discesa_miscela"] >= r["discesa_rif_btc"])
    r["c5_contro_il_caso"] = bool(r["guadagno_sharpe"] > p95)
    r["passa"] = all(r[k] for k in ("c1_sharpe_piu_0_10", "c2_discesa", "c3_anni_negativi", "c4_meglio_rif_btc", "c5_contro_il_caso"))
    return r


def algo(debug: bool = False, log=print) -> int:
    import traceback
    from research.programma6 import asticella as ast
    from research.programma7.duecentoventiquattresima import sharpe, disc, comp
    from research.src import prove, vault
    cartella = RIS if not debug else Path("/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/debug242")
    cartella.mkdir(parents=True, exist_ok=True)
    reg = (lambda *a, **k: None) if debug else prove.registra
    cm = commit()
    cfg = {"modello": "HistGradientBoostingClassifier(profondita 3, 300 alberi, passo 0,05, seme 242, senza arresto anticipato)", "classi": "salita/normale/discesa",
           "soglie": {"settimana": GRANDE_SETT, "giorno": GRANDE_GIORNO}, "monete": N_MONETE, "periodo": "2023-01-02..2024-12-29", "ordini": "limite come F5/G1"}
    pan = vault.pannello_sviluppo()
    assert pan["t0"] + pan["close"].shape[0] - 1 == vault.GIORNO_FINE
    C = costruisci(pan, log)
    M = contesto_motore(pan, C)
    ref = riferimenti(pan)
    a205 = pd.read_csv(QUI / "risultati_duecentocinquesima" / "settimane_A.csv.gz", index_col=0)["netto"]
    P = {}
    for h in ("settimana", "giorno"):
        try:
            P[h] = probabilita(C, h, log)
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            P[h] = None
            for v in ("A", "C") if h == "settimana" else ("B",):
                reg(ID, v, cfg | {"variante": v}, h, 0, {}, "ERRORE", f"interrotta: {e!r}", seme=SEME, commit=cm)
    g = C["giorni"]
    out, serie = {}, {}
    for v, h in (("A", "settimana"), ("B", "giorno"), ("C", "settimana")):
        if P[h] is None:
            continue
        try:
            Pu, Pd, imp = P[h]
            dec = ((g - PRIMO_GIORNO) % 7 == 0) & (g <= 20080) if h == "settimana" else np.ones(len(g), bool)
            dec &= g >= primi_lunedi_del_mese()[0]
            sc_ = scelte(Pu, Pd, C["U"], dec)
            W = pesi(sc_, Pu.shape, solo_long=(v == "C"))
            d, s = conto_variante(M, C, W, h, pan)
            vault.controlla_serie(s, "settimane")
            s.rename("netto").to_frame().to_csv(cartella / f"settimane_{v}.csv.gz")
            d.to_csv(cartella / f"dettaglio_{v}.csv.gz")
            righe = [{"giorno": int(g[k]), "long": ",".join(pan["simboli"][j] for j in lo), "short": ",".join(pan["simboli"][j] for j in sh)} for k, lo, sh, _, _ in sc_]
            pd.DataFrame(righe).to_csv(cartella / f"scelte_{v}.csv.gz", index=False)
            serie[v] = s
            o = {"misure": misure(d, s)}
            E, soglia = (C["E7"], GRANDE_SETT) if h == "settimana" else (C["E1"], GRANDE_GIORNO)
            o["successo"] = frequenza_successo(Pu, Pd, C, sc_, E, soglia, SEME)
            o["importanza_segnali"] = dict(list(imp.items())[:12]) if imp else {}
            o["ordini_pos"] = int((W != 0).sum())
            ca = caso(M, C, Pu, Pd, h, v, pan, giri=3 if debug else GIRI_CASO)
            o["caso"] = {"sharpe_vero": o["misure"]["sharpe_52"], "p95": float(np.percentile(ca, 95)), "media": float(ca.mean()), "quota_giri_sotto_il_vero": float((ca < o["misure"]["sharpe_52"]).mean())}
            o["caso"]["sopra_p95"] = bool(o["misure"]["sharpe_52"] > o["caso"]["p95"])
            out[v] = o
            log(f"[{v}] fatto: rend {o['misure']['rendimento_composto']:+.1%} sharpe {o['misure']['sharpe_52']:.2f} caso p95 {o['caso']['p95']:.2f}")
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            reg(ID, v, cfg | {"variante": v}, h, 0, {}, "ERRORE", f"interrotta: {e!r}", seme=SEME, commit=cm)
    if not out:
        return 1
    # confronto con F5 e G1 sugli stessi lunedi', esame, regola delle compagne
    lun = ref["lunedi"]
    rif = {"F5": ref["F5"], "G1": ref["G1"]}
    out["riferimenti"] = {n: {"rendimento_composto": comp(x), "discesa_max": disc(x), "sharpe_52": sharpe(x)} for n, x in rif.items()}
    nuove = {f"242 {v}": serie[v] for v in serie}
    try:
        ex = ast.esame(nuove, list(nuove))
    except Exception as e:  # noqa: BLE001
        traceback.print_exc()
        ex = None
        out["esame_errore"] = repr(e)
    for v in serie:
        x = serie[v].reindex(lun).fillna(0.0)
        out[v]["correlazione"] = {n: float(np.corrcoef(x, r)[0, 1]) for n, r in rif.items()}
        out[v]["compagne"] = compagne(serie[v], ref, a205)
        if ex is not None:
            c = ex["candidate"][f"242 {v}"]
            iv = c["in_vigore"]
            out[v]["esame"] = {k: iv.get(k) for k in ("esito", "probabilita", "t", "settimane_efficaci", "per_anno", "ogni_anno_positivo")} | {
                "regola_prima": c["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]}
        s_ok = out[v]["successo"]
        c1 = max(s_ok["salita"]["rapporto"], s_ok["discesa"]["rapporto"], s_ok["tutte_e_due"]["rapporto"]) >= 2.0 if v != "C" else s_ok["salita"]["rapporto"] >= 2.0
        c2 = str(out[v].get("esame", {}).get("esito", "")).startswith("PROMETT") or out[v]["compagne"]["passa"]
        c3 = out[v]["caso"]["sopra_p95"]
        out[v]["promettente"] = {"indovina_il_doppio": bool(c1), "esame_o_compagne": bool(c2), "contro_il_caso": bool(c3), "tutte_e_tre": bool(c1 and c2 and c3)}
        reg(ID, v, cfg | {"variante": v}, "settimanale" if v != "B" else "giornaliera (serie a settimane)", out[v]["misure"]["periodi"],
            {"rend": out[v]["misure"]["rendimento_composto"], "dd": out[v]["misure"]["discesa_max"], "sharpe": out[v]["misure"]["sharpe_52"],
             "successo_rapporto_salita": out[v]["successo"]["salita"]["rapporto"], "successo_rapporto_discesa": out[v]["successo"]["discesa"]["rapporto"],
             "caso_p95": out[v]["caso"]["p95"], "esame": out[v].get("esame", {}).get("esito"), "compagne": out[v]["compagne"]["passa"]},
            "PROMETTENTE" if out[v]["promettente"]["tutte_e_tre"] else "non promettente", note=f"criteri {out[v]['promettente']}", seme=SEME, commit=cm)
    (cartella / "esame.json").write_text(json.dumps(out, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o), ensure_ascii=False))
    for v in serie:
        m, s_ = out[v]["misure"], out[v]["successo"]
        print(f"{v}: rend {m['rendimento_composto']:+.1%} disc {m['discesa_max']:.1%} sharpe {m['sharpe_52']:.2f} | successo salita {s_['salita']['rapporto']:.2f}x discesa {s_['discesa']['rapporto']:.2f}x | "
              f"esame {out[v].get('esame', {}).get('esito')} | caso p95 {out[v]['caso']['p95']:.2f} | compagne {out[v]['compagne']['passa']} | {out[v]['promettente']['tutte_e_tre']}")
    print("F5", out["riferimenti"]["F5"], "G1", out["riferimenti"]["G1"])
    return 0


def copertura(C: dict) -> dict:
    """Per ogni segnale: quota delle righe (giorno, moneta dell'universo) con il valore, per anno; e da quando i tre rapporti nuovi esistono."""
    g, U = C["giorni"], C["U"]
    anno = pd.to_datetime(g * 86400, unit="s").year.to_numpy()
    out = {}
    for f, nome in enumerate(C["nomi"]):
        ok = np.isfinite(C["A"][f]) & U
        out[nome] = {int(a): float(ok[anno == a].sum() / max(1, U[anno == a].sum())) for a in sorted(set(anno))}
    prima = {}
    for f, nome in enumerate(C["nomi"]):
        if nome in ("top_7", "conti_7", "taker_7", "oi_su_volume"):
            ok = (np.isfinite(C["A"][f]) & U).sum(1)
            prima[nome] = {"primo_giorno_con_50_monete": int(g[np.argmax(ok >= 50)]) if (ok >= 50).any() else None,
                           "primo_giorno_con_100_monete": int(g[np.argmax(ok >= 100)]) if (ok >= 100).any() else None}
    return {"per_anno": out, "inizio": prima}


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    fun = {"scarico": lambda: scarico(*(int(x) for x in sys.argv[2:4])),
           "studio": lambda: print(studio(costruisci(__import__("research.src.vault", fromlist=["x"]).pannello_sviluppo()))) or 0,
           "algo": lambda: algo(), "debug": lambda: algo(debug=True)}
    raise SystemExit(fun.get(cmd, lambda: print(__doc__) or 2)())
