"""Prova 348: ordine d'acquisto limite lontano, agganciato al Bitcoin, sui perpetui (regole: TRECENTOQUARANTOTTESIMA.md). Solo il 2021-2024.

Uso:  python3 -m research.programma7.trecentoquarantottesima  conta | scarico | cancello | sintetico | esegui
Le letture delle regole non scritte nel file sono marcate «LETTURA n»: valgono solo dopo la chiusura della sessione principale."""
import hashlib
import io
import json
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from research.programma6 import seconda as sc
from research.programma6.esclusi import ESCLUSI
from research.programma6.trentesima import STABILI
from research.src import prove, vault

ID, PROVA, SEME = "trecentoquarantottesima", 348, 348
RADICE = Path(__file__).resolve().parents[2]
DATI = RADICE / "research" / "data" / "p348"
RIS = Path(__file__).resolve().parent / f"risultati_{ID}"
BTC, MONETE, POSTI, QUOTA, CAPITALE = "BTCUSDT", 50, 10, 0.10, 1000.0
VERSIONI = {"A": 0.08, "B": 0.05, "C": 0.12}
LIMITE, MERCATO = 0.0002, 0.0005
FUORI = set(ESCLUSI) | {b + "USDT" for b in STABILI} | {"USTUSDT", BTC, "BTCDOMUSDT", "DEFIUSDT"}
M5 = 288                                                    # candele da 5 minuti in un giorno
G0, G1 = sc.giorno(2021, 1, 1), sc.giorno(2025, 1, 1)       # giorni dall'epoca: [G0, G1)
T0, N = G0 * M5, (G1 - G0) * M5                             # griglia globale a 5 minuti


def scarto(simbolo):
    return 0.0001 if simbolo in (BTC, "ETHUSDT", "SOLUSDT") else 0.0002


def mese_di(giorno):
    return sc.data(int(giorno))[:7]


# ---------------------------------------------------------------- universo e ore
def universo(pan, richiedi_30=True):
    """mese -> colonne del pannello: le 50 con il volume medio più alto nei 30 giorni prima. LETTURA 1: servono tutti i 30 giorni."""
    t0, V, nomi = int(pan["t0"]), pan["quote_volume"], list(pan["simboli"])
    fuori = FUORI | set(pan.get("non_monete") or {})
    ok_nome = np.array([sc.simbolo_base(n, pan.get("rilanci"))[0] not in fuori for n in nomi])
    out = {}
    for m in pd.period_range("2021-01", "2024-12", freq="M"):
        i = (m.start_time - pd.Timestamp("1970-01-01")).days - t0
        W = V[i - 30:i]
        buono = np.isfinite(W) & (W > 0)
        J = np.flatnonzero((buono.all(0) if richiedi_30 else buono.any(0)) & ok_nome)
        media = np.where(buono[:, J], W[:, J], 0).sum(0) / 30
        out[str(m)] = [nomi[j] for j in J[np.argsort(-media, kind="stable")][:MONETE]]
    return out


def ore(col):
    """Ore di una colonna sulla griglia 2021-2024 (più 31/12/2020): matrice (4, ore) apertura, massimo, minimo, chiusura."""
    o = vault.ore_sviluppo(col)
    idx = np.arange((G0 - 1) * 24, G1 * 24)
    return o.reindex(idx)[["open", "high", "low", "close"]].to_numpy(float).T


def ore_del_mese(mese):
    p = pd.Period(mese, "M")
    a = (p.start_time - pd.Timestamp("1970-01-01")).days
    b = (p.end_time.normalize() - pd.Timestamp("1970-01-01")).days + 1
    return (a - G0 + 1) * 24, (b - G0 + 1) * 24               # posizioni nella matrice di `ore`


def conta():
    """Solo conteggi dalle ore (nessun rendimento) e mesi da scaricare."""
    pan = vault.pannello_sviluppo()
    for r30 in (True, False):
        u = universo(pan, r30)
        print(f"universo (30 giorni pieni={r30}): monete diverse", len({c for x in u.values() for c in x}), flush=True)
    u = universo(pan)
    B = ore(BTC)
    n_ore = B.shape[1]
    colonne = sorted({c for x in u.values() for c in x})
    conti = {(v, k, a): 0 for v in VERSIONI for k in ("stretta", "larga") for a in range(2021, 2025)}
    anni = np.array([int(sc.data(G0 - 1 + h // 24)[:4]) for h in range(n_ore)])
    serve, buchi = {}, {}
    for col in colonne:
        o, h, l, c = ore(col)
        dentro = np.zeros(n_ore, bool)
        mesi = [m for m, x in u.items() if col in x]
        for m in mesi:
            a, b = ore_del_mese(m)
            dentro[a:b] = True
        R = np.r_[np.nan, c[:-1] / B[3, :-1]]
        pc = np.r_[np.nan, B[3, :-1]]
        for v, X in VERSIONI.items():
            for k, rif in (("stretta", B[2]), ("larga", B[0])):
                L = R * rif * (1 - X)
                with np.errstate(invalid="ignore"):
                    ev = np.flatnonzero(dentro & (l < L))
                ultimo = -10**9
                for t in ev:
                    if t - ultimo >= 24:
                        conti[(v, k, anni[t])] += 1
                        ultimo = t
        with np.errstate(invalid="ignore"):
            trig = dentro & (l < R * np.fmax(B[1], pc) * 0.95)
        base = sc.simbolo_base(col, pan.get("rilanci"))[0]
        for m in mesi:
            a, b = ore_del_mese(m)
            if trig[a:b].any():
                serve.setdefault(base, set()).add(m)
            if trig[max(a, b - 24):b].any() and m < "2024-12":   # LETTURA 2: l'uscita può finire nel mese dopo
                serve.setdefault(base, set()).add(str(pd.Period(m, "M") + 1))
        buchi[col] = int((~np.isfinite(c[dentro])).sum())
    for v, X in VERSIONI.items():
        for k in ("stretta", "larga"):
            print(f"{v} X={X:.0%} {k}:", " / ".join(str(conti[(v, k, a)]) for a in range(2021, 2025)), flush=True)
    RIS.mkdir(parents=True, exist_ok=True)
    (RIS / "universo.json").write_text(json.dumps(u))
    serve[BTC] = {str(m) for m in pd.period_range("2021-01", "2024-12", freq="M")}
    (RIS / "mesi_da_scaricare.json").write_text(json.dumps({k: sorted(v) for k, v in sorted(serve.items())}))
    (RIS / "conteggi.json").write_text(json.dumps(
        {"conti": {f"{v}|{k}|{a}": n for (v, k, a), n in conti.items()}, "ore_mancanti_in_universo": sum(buchi.values()),
         "colonne": len(colonne)}))
    print("file da scaricare:", sum(len(v) for v in serve.values()), "monete:", len(serve) - 1,
          "ore mancanti in universo:", sum(buchi.values()), flush=True)


# ---------------------------------------------------------------- scarico
URL = "https://data.binance.vision/data/futures/um/monthly/klines/{s}/5m/{s}-5m-{m}.zip"
TETTO = 4 * 10**9


def uno(ses, s, m):
    assert m <= "2024-12", "periodo chiuso"
    f = DATI / s / f"{m}.npz"
    if f.exists():
        return 0
    for k in range(5):
        try:
            r = ses.get(URL.format(s=s, m=m), timeout=60)
            if r.status_code in (200, 404):
                break
        except requests.RequestException:
            pass
        time.sleep(1 + 2 * k)
    else:
        raise RuntimeError(f"non risponde: {s} {m}")
    riga = {"simbolo": s, "mese": m, "stato": r.status_code, "byte_scaricati": 0}
    if r.status_code == 200:                                    # il file compresso resta solo in memoria
        z = zipfile.ZipFile(io.BytesIO(r.content))
        d = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4], low_memory=False)
        d = d[pd.to_numeric(d[0], errors="coerce").notna()].astype(float)
        t = d[0].to_numpy(np.int64) // 300_000
        d, t = d[t < G1 * M5], t[t < G1 * M5]
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(".tmp.npz")
        np.savez_compressed(tmp, t=t, ohlc=d[[1, 2, 3, 4]].to_numpy(float).T)
        tmp.replace(f)
        riga.update(byte_scaricati=len(r.content), candele=len(t), sha256_zip=hashlib.sha256(r.content).hexdigest())
    with (RIS / "scarico.jsonl").open("a") as out:
        out.write(json.dumps(riga) + "\n")
    return riga["byte_scaricati"]


def scarico():
    serve = json.loads((RIS / "mesi_da_scaricare.json").read_text())
    lavori = [(s, m) for s, x in sorted(serve.items(), key=lambda k: (k[0] != BTC, k[0])) for m in x]
    ses = requests.Session()
    ses.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=8))
    tot, t = 0, time.time()
    if (RIS / "scarico.jsonl").exists():
        tot = sum(json.loads(x)["byte_scaricati"] for x in (RIS / "scarico.jsonl").open())
    with ThreadPoolExecutor(4) as ex:
        for k in range(0, len(lavori), 40):
            if tot > TETTO:
                raise SystemExit("FERMO: oltre 4 GB")
            tot += sum(ex.map(lambda x: uno(ses, *x), lavori[k:k + 40]))
            print(f"{min(k + 40, len(lavori))}/{len(lavori)} {tot / 1e9:.2f} GB {time.time() - t:.0f}s", flush=True)
    print("FINITO", flush=True)


def cinque(simbolo):
    """Le candele a 5 minuti scaricate, sulla griglia globale: (4, N), NaN dove mancano."""
    a = np.full((4, N), np.nan)
    for f in sorted((DATI / simbolo).glob("????-??.npz")):
        z = np.load(f)
        i = z["t"] - T0
        k = (i >= 0) & (i < N)
        a[:, i[k]] = z["ohlc"][:, k]
    return a


# ---------------------------------------------------------------- motore
def candidati(s, A, B, Bp, R, dentro, X, severa=False, fine=None):
    """Tutti i riempimenti possibili di una moneta, ognuno con la sua uscita. A, B: (4, n) moneta e BTC a 5 minuti; Bp: chiusura di
    BTC della candela prima; R: rapporto dell'ultima ora intera, per candela; dentro: moneta nell'universo; fine: dati finiti."""
    o, h, l, c = A
    n = len(o)
    fine = n if fine is None else fine
    L = R * Bp * (1 - X)
    prima = np.r_[np.nan, c[:-1]]                      # LETTURA 3: la candela prima di moneta e BTC deve esserci
    soglia = L * (1 - 0.005) if severa else L
    with np.errstate(invalid="ignore"):
        T = np.flatnonzero(dentro & np.isfinite(prima) & np.isfinite(B[3]) & (o >= L) & (l < soglia))
    vive = np.flatnonzero(np.isfinite(c[:fine]))
    ultima = int(vive[-1]) if len(vive) else -1
    out = []
    for t in T:
        R0, u, prezzo, tipo = R[t], None, None, None
        stop = min(t + M5, n - 1)                       # LETTURA 4: 288 candele dopo quella d'entrata
        s_ = slice(t + 1, stop + 1)
        liv = R0 * Bp[s_]
        with np.errstate(invalid="ignore"):
            su, tocca = o[s_] >= liv, h[s_] > liv       # apre sopra: a mercato all'apertura; oltre: al limite
        buone = np.flatnonzero((su | tocca) & np.isfinite(B[3][s_]))
        if len(buone):
            k = buone[0]
            u = t + 1 + k
            prezzo, tipo = (o[u], "apertura") if su[k] else (liv[k], "limite")
            bx = B[3][u]
        else:
            w = np.flatnonzero(np.isfinite(c[t:stop + 1]) & np.isfinite(B[3][t:stop + 1]))
            u = t + int(w[-1])
            tipo = "tempo"
            if u < stop:
                dopo = np.flatnonzero(np.isfinite(c[stop:fine]) & np.isfinite(B[3][stop:fine]))
                if len(dopo):                           # buco: si chiude alla prima candela che torna
                    u = stop + int(dopo[0])
                else:
                    tipo = "fine dati" if ultima < n - 1 else "fine periodo"
            prezzo, bx = c[u], B[3][u]
        out.append(dict(s=s, t=int(t), u=int(u), L=float(L[t]), cl=float(c[t]), b0=float(B[3][t]), px=float(prezzo),
                        bx=float(bx), tipo=tipo,
                        segni={int(m): (float(_ultimo(c, m, t)), float(_ultimo(B[3], m, t)))
                               for m in range((t // M5 + 1) * M5, u + 1, M5)}))
    return out


def _ultimo(x, m, da):
    v = x[da:m]
    w = np.flatnonzero(np.isfinite(v))
    return v[w[-1]] if len(w) else np.nan


def _giu(q, passo):
    return q if passo <= 0 else np.floor(q / passo + 1e-9) * passo


def portafoglio(cand, funding, filtri, n=N, severa=False, capitale=CAPITALE, solo_copertura=False, fisso=None, esatta=False,
                tempi=None, ritardo=0.0, piene=None):
    """Conto cronologico. funding(simbolo, t, u) -> [(candela, tasso, prezzo moneta, prezzo BTC)] con t < candela <= u.
    Rende (equity alle 00:00, operazioni, saltate).
    Parametri del periodo chiuso (spenti: il conto pubblicato non cambia): solo_copertura = sotto il minimo di Bitcoin si salta la sola
    copertura, non l'operazione; fisso = posizione fissa in USDT; esatta = copertura senza passo né minimo; tempi {(s, t): secondo del
    riempimento} e ritardo = gli altri ordini si tolgono `ritardo` secondi dopo la decima posizione; piene = insieme dove segnare le
    candele con posti liberi ma meno dei riempimenti possibili."""
    secondi = tempi or {}
    cand = sorted(cand, key=lambda x: (x["t"], secondi.get((x["s"], x["t"]), 0.0), x["cl"] / x["L"], x["s"]))
    decima, prese = {}, set()
    giorni = n // M5
    E = np.full(giorni + 1, np.nan)
    E[0] = capitale
    ops, aperte, riposo, saltate, fatto = [], [], {}, {"minimi": 0, "posti": 0, "riposo": 0}, 0
    incassato = 0.0                                       # netto delle operazioni chiuse prima dell'ultima mezzanotte segnata

    def segna(fino):
        nonlocal fatto, incassato
        for d in range(fatto + 1, fino + 1):
            m, vive, tot = d * M5, [], 0.0
            for op in aperte:
                if op["u"] < m:
                    incassato += op["netto"]
                else:
                    pc, pb = op["segni"][m]
                    tot += (op["q"] * (pc - op["L"]) - op["qb"] * (pb - op["pb0"]) - op["spese_in"]
                            + sum(v for k, v in op["reg"] if k < m))
                    vive.append(op)
            aperte[:] = vive
            E[d] = capitale + incassato + tot
        fatto = max(fatto, fino)

    for x in cand:
        s, t, u = x["s"], x["t"], x["u"]
        segna(t // M5)
        if t <= riposo.get(s, -1):
            saltate["riposo"] += 1
            continue
        if sum(op["u"] >= t for op in aperte) >= POSTI:   # LETTURA 5: il posto è libero dalla candela dopo l'uscita
            if not (t in decima and (s, t) in secondi and secondi[(s, t)] <= decima[t] + ritardo):
                saltate["posti"] += 1
                if piene is not None and t in prese:
                    piene.add(t)
                continue
        valore = fisso or QUOTA * E[t // M5]               # LETTURA 6: 10% del conto dell'ultima 00:00
        f, fb = filtri.get(s, {}), filtri[BTC]
        q = _giu(valore / x["L"], f.get("passo", 0))
        qb = _giu(valore / x["b0"], fb["passo"])           # LETTURA 7: arrotondata in giù; sotto il minimo si salta
        if esatta:
            qb = valore / x["b0"]
        scoperta = not esatta and qb * x["b0"] < fb["valore_minimo"]
        if q * x["L"] < f.get("valore_minimo", 5.0) or (scoperta and not solo_copertura):
            saltate["minimi"] += 1
            continue
        if scoperta:
            qb = 0.0
            saltate["senza_copertura"] = saltate.get("senza_copertura", 0) + 1
        sm, sb = scarto(s), 0.001 if severa else scarto(BTC)
        fee_u = LIMITE if x["tipo"] == "limite" else MERCATO
        sl_u = 0.0 if x["tipo"] == "limite" else sm
        spese_in = q * x["L"] * LIMITE + qb * x["b0"] * (MERCATO + sb)
        spese_out = q * x["px"] * (fee_u + sl_u) + qb * x["bx"] * (MERCATO + sb)
        reg = [(k, -q * pc * tasso if chi == s else qb * pb * tasso) for chi in (s, BTC)
               for k, tasso, pc, pb in funding(chi, t, u)]
        lordo = q * (x["px"] - x["L"]) - qb * (x["bx"] - x["b0"])
        fnd = sum(v for _, v in reg)
        op = dict(x, q=q, qb=qb, pb0=x["b0"], cap=float(E[t // M5]), coperta=qb * x["b0"] / (q * x["L"]), spese_in=spese_in, reg=reg, lordo=lordo, spese=-(spese_in + spese_out),
                  funding=fnd, netto=lordo - spese_in - spese_out + fnd, valore=q * x["L"])
        ops.append(op)
        aperte.append(op)
        prese.add(t)
        if sum(o["u"] >= t for o in aperte) == POSTI:
            decima[t] = secondi.get((s, t), 0.0)
        riposo[s] = u + M5                                  # 24 ore di riposo dopo l'uscita
    segna(giorni)
    return E, ops, saltate


# ---------------------------------------------------------------- cancello a 5 minuti (solo conteggi)
def cancello():
    """Riempimenti per anno a 5 minuti, con il riposo di 24 ore dopo l'uscita e senza il limite di 10 posizioni. Nessun rendimento."""
    pan = vault.pannello_sviluppo()
    u = json.loads((RIS / "universo.json").read_text())
    B = cinque(BTC)
    Bp, Bo = np.r_[np.nan, B[3][:-1]], ore(BTC)
    conti = {v: {a: 0 for a in range(2021, 2025)} for v in VERSIONI}
    buco_moneta = dentro_tot = 0
    for col in sorted({c for x in u.values() for c in x}):
        base, _, al = sc.simbolo_base(col, pan.get("rilanci"))
        A = cinque(base)
        fine = N if al is None else max(0, min(N, (al - G0) * M5))
        A[:, fine:] = np.nan
        with np.errstate(invalid="ignore"):
            R = np.repeat((ore(col)[3] / Bo[3])[23:-1], 12)
        dentro = np.zeros(N, bool)
        for m, x in u.items():
            if col in x:
                a, b = ore_del_mese(m)
                dentro[(a - 24) * 12:(b - 24) * 12] = True
        if not np.isfinite(A[3]).any():
            continue
        for v, X in VERSIONI.items():
            libero = 0
            for c in candidati(col, A, B, Bp, R, dentro, X, False, fine):
                if c["t"] >= libero:
                    conti[v][int(sc.data(G0 + c["t"] // M5)[:4])] += 1
                    libero = c["u"] + M5 + 1
        ora_c = np.isfinite(ore(col)[3][24:]).repeat(12)          # candele attese: dove c'è l'ora
        scaricate = np.zeros(N, bool)                              # solo i mesi che le regole fanno scaricare
        for f in (DATI / base).glob("????-??.npz"):
            a, b = ore_del_mese(f.stem)
            scaricate[(a - 24) * 12:(b - 24) * 12] = True
        attese = dentro & ora_c & scaricate
        dentro_tot += int(attese.sum())
        buco_moneta += int((attese & ~np.isfinite(A[3])).sum())
    out = {"riempimenti_5m": conti, "candele_moneta_mancanti": buco_moneta, "candele_moneta_attese": dentro_tot,
           "candele_btc_mancanti": int((~np.isfinite(B[3])).sum())}
    (RIS / "cancello_5m.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out), flush=True)


# ---------------------------------------------------------------- calcolo vero (NON prima della chiusura delle letture)
def calcola(var, severa, pan, u, filtri, raccolta=None, **opzioni):
    X = VERSIONI[var]
    B = cinque(BTC)
    Bp = np.r_[np.nan, B[3][:-1]]                          # LETTURA 8: la prima candela del 2021 non ha ordine
    Bo = ore(BTC)
    reg_cache, prezzi = {}, {BTC: B}
    cand = []

    def regolamenti(simbolo):
        if simbolo not in reg_cache:
            a = sc._regolamenti(sc.simbolo_base(simbolo, pan.get("rilanci"))[0], api=False)[0]
            k = a["ts"].to_numpy(np.int64) // 300_000 - T0
            reg_cache[simbolo] = (k, a["tasso"].to_numpy(float))
        return reg_cache[simbolo]

    segnati = {}
    for col in sorted({c for x in u.values() for c in x}):
        base, _, al = sc.simbolo_base(col, pan.get("rilanci"))
        A = cinque(base)
        fine = N if al is None else max(0, min(N, (al - G0) * M5))
        A[:, fine:] = np.nan
        if not np.isfinite(A[3]).any():
            continue
        H = ore(col)
        with np.errstate(invalid="ignore"):
            rap = H[3] / Bo[3]
        R = np.repeat(rap[23:-1], 12)                      # l'ora intera prima di ogni candela
        dentro = np.zeros(N, bool)
        for m, x in u.items():
            if col in x:
                a, b = ore_del_mese(m)
                dentro[(a - 24) * 12:(b - 24) * 12] = True
        nuovi = candidati(col, A, B, Bp, R, dentro, X, severa, fine)
        k, tasso = regolamenti(col)
        for c in nuovi:
            m = (k > c["t"]) & (k <= c["u"])
            segnati.setdefault(col, {}).update({int(i): float(_ultimo(A[3], int(i) + 1, c["t"])) for i in k[m]})
        cand += nuovi

    def funding(simbolo, t, uu):
        k, tasso = regolamenti(simbolo)
        m = (k > t) & (k <= uu)
        out = []
        for i, r in zip(k[m], tasso[m]):                   # LETTURA 9: prezzo = chiusura della candela del regolamento
            pb = _ultimo(B[3], int(i) + 1, t)
            out.append((int(i), float(r), segnati.get(simbolo, {}).get(int(i), np.nan), float(pb)))
        return out

    if raccolta is not None:
        raccolta.update(cand=cand, funding=funding)
    return portafoglio(cand, funding, filtri, N, severa, **opzioni)


def riassunto(E, ops, saltate):
    idx = np.arange(G0, G1 + 1)
    giorni = pd.Series(E, index=idx)
    lun = np.arange(sc.giorno(2021, 1, 4), sc.giorno(2024, 12, 30), 7)
    w = pd.Series([giorni[g + 7] / giorni[g] - 1 for g in lun], index=lun)
    d = pd.DataFrame([{k: op[k] for k in ("s", "t", "u", "tipo", "L", "px", "lordo", "spese", "funding", "netto", "valore",
                                                "cap", "coperta")} for op in ops])
    if len(d):
        d["giorno"] = d.t // M5 + G0
        d["anno"] = [int(sc.data(int(g))[:4]) for g in d.giorno]
        d["ore"] = (d.u - d.t) / 12
        ora = d.t // 12
        d["insieme"] = ora.map(ora.value_counts()) - 1
        d["giorno_uscita"] = d.u // M5 + G0
        d["quota_netto"] = d.netto / d.cap
    anni = {}
    for a, x in (d.groupby("anno") if len(d) else []):
        anni[int(a)] = dict(entrate=len(x), lordo=x.lordo.sum(), spese=x.spese.sum(), funding=x.funding.sum(), netto=x.netto.sum(),
                            ore=x.ore.mean(), vinte=(x.netto > 0).mean(), vincita=x.netto[x.netto > 0].mean(),
                            perdita=x.netto[x.netto <= 0].mean(), uscite=x.tipo.value_counts().to_dict(),
                            con_altre_5=int((x.insieme >= 5).sum()))
    g = giorni.dropna()
    gg = pd.Series(g.values[1:] / g.values[:-1] - 1, index=idx[:-1])          # il rendimento del giorno d (00:00 - 00:00)
    anno_g = np.array([int(sc.data(int(k))[:4]) for k in gg.index])
    anno_w = np.array([int(sc.data(int(k))[:4]) for k in w.index])
    for a, x in anni.items():
        y = d[d.anno == a]
        eq = (1 + gg[anno_g == a]).cumprod()
        x.update(netto_settimane=float(w[anno_w == a].sum()), netto_composto=float((1 + w[anno_w == a]).prod() - 1),
                 discesa=float((eq / np.maximum(eq.cummax(), 1.0) - 1).min()), lordo_q=float((y.lordo / y.cap).sum()),
                 spese_q=float((y.spese / y.cap).sum()), funding_q=float((y.funding / y.cap).sum()),
                 vincita_q=float(y.quota_netto[y.netto > 0].mean()), perdita_q=float(y.quota_netto[y.netto <= 0].mean()))
    extra = {}
    if len(d):
        tot = float(gg.sum())
        extra = dict(quota_primi_10_giorni=float(gg.nlargest(10).sum() / tot) if tot > 0 else None,
                     somma_giorni=tot, somma_primi_10=float(gg.nlargest(10).sum()), coperta_media=float(d.coperta.mean()),
                     peggiori=[dict(moneta=r.s, data=sc.data(int(r.giorno)), quota=float(r.netto / r.valore),
                                    sul_conto=float(r.quota_netto), tipo=r.tipo) for r in d.nsmallest(10, "quota_netto").itertuples()])
    return w, giorni, d, dict(anni=anni, **extra, annuo=float(w.mean() * 52), finale=float(g.iloc[-1]), discesa=float((g / g.cummax() - 1).min()), saltate=saltate,
                              netto_composto=float((1 + w).prod() - 1),
                              sharpe=float(w.mean() / w.std() * 52**0.5) if w.std() > 0 else 0.0)


def salva(w, g, d, var):
    w.rename("netto").rename_axis("lunedi").to_csv(RIS / f"settimane_{var}.csv.gz")
    idx = g.index[:-1]
    pd.Series(g.values[1:] / g.values[:-1] - 1, index=idx, name="netto").rename_axis("giorno").to_csv(RIS / f"giorni_{var}.csv.gz")
    d.set_index("giorno_uscita").to_csv(RIS / f"operazioni_{var}.csv.gz")


def esegui():
    from research.programma6 import asticella as ast
    pan = vault.pannello_sviluppo()
    u = json.loads((RIS / "universo.json").read_text())
    filtri = json.loads((RIS.parent / "risultati_ottantaseiesima" / "filtri_binance_2026-11-06.json").read_text())["vero"]
    tutto = {}
    for var in VERSIONI:
        parametri = dict(variante=var, X=VERSIONI[var], posti=POSTI, quota=QUOTA, dal="2021-01-04", al="2024-12-29")
        try:
            w, g, d, r = riassunto(*calcola(var, False, pan, u, filtri))
            vault.controlla_serie(w, "settimane")
            vault.controlla_serie(g.iloc[:-1], "giorni")   # l'ultimo punto è il 31/12/2024 a mezzanotte
            salva(w, g, d, var)
            r["esame"] = ast.esame({f"p348_{var}": w}, [f"p348_{var}"])["candidate"][f"p348_{var}"]["in_vigore"]
            ws, gs, ds, r["severa"] = riassunto(*calcola(var, True, pan, u, filtri))
            vault.controlla_serie(ws, "settimane")
        except Exception as e:
            prove.registra(ID, f"{var}_errore", parametri, "5m", 0, {}, "errore", note=repr(e)[:300], seme=SEME)
            raise
        tutto[var] = r
        (RIS / "misure.json").write_text(json.dumps(tutto, indent=1, ensure_ascii=False, default=float) + "\n")
        prove.registra(ID, var, parametri, "5m", len(d),
                       dict(netto_composto=r["netto_composto"], sharpe=r["sharpe"], discesa=r["discesa"], esame=r["esame"]),
                       "PROMETTENTE" if r["esame"].get("esito") == "PROMETTENTE" else "NON PROMETTENTE",
                       note="codice non ancora committato al momento del calcolo", seme=SEME)
        print(var, len(d), round(r["netto_composto"], 3), r["esame"].get("esito"), flush=True)


# ---------------------------------------------------------------- prove su dati inventati
def sintetico():
    n = 3 * M5
    B = np.tile(np.array([[50000.0], [50000.0], [50000.0], [50000.0]]), n)
    A = np.tile(np.array([[100.0], [100.0], [100.0], [100.0]]), n)
    Bp, R, dentro = np.r_[np.nan, B[3][:-1]], np.full(n, 100 / 50000), np.ones(n, bool)
    A[:, 10] = [100, 100, 90, 95]                          # riempito a 92, uscita al limite 100 alla candela dopo
    A[:, 11] = [95, 101, 95, 100]
    c = candidati("X", A, B, Bp, R, dentro, 0.08)
    assert [(x["t"], x["u"], x["tipo"]) for x in c] == [(10, 11, "limite")] and abs(c[0]["L"] - 92) < 1e-9
    filtri = {BTC: dict(passo=0.001, valore_minimo=50.0), "X": dict(passo=0.01, valore_minimo=5.0)}
    nessuno = lambda *a: []
    E, ops, _ = portafoglio(c, nessuno, filtri, n)
    q, qb = 1.08, 0.002                                    # 100/92 al passo; 100/50000
    atteso = q * 8 - q * 92 * 0.0002 - q * 100 * 0.0002 - 2 * qb * 50000 * 0.0006
    assert abs(ops[0]["netto"] - atteso) < 1e-9 and abs(E[-1] - 1000 - atteso) < 1e-9
    A2 = A.copy()                                          # apre già sotto: nessun ordine
    A2[:, 10] = [91, 91, 90, 91]
    assert all(x["t"] != 10 for x in candidati("X", A2, B, Bp, R, dentro, 0.08))
    A3 = A.copy()                                          # resta giù: uscita a tempo dopo 288 candele, segnata a mezzanotte
    A3[:, 11:] = 90
    c3 = candidati("X", A3, B, Bp, R, dentro, 0.08)
    assert (c3[0]["u"], c3[0]["tipo"]) == (10 + M5, "tempo")
    E3, o3, _ = portafoglio(c3[:1], nessuno, filtri, n)
    assert abs(E3[1] - (1000 + q * -2 - o3[0]["spese_in"])) < 1e-9 and abs(E3[-1] - 1000 - o3[0]["netto"]) < 1e-9
    dodici = [dict(c[0], s=f"M{i}", cl=95 - i) for i in range(12)]
    _, o4, s4 = portafoglio(dodici + [dict(c[0], s="M11", t=200, u=201, segni={})], nessuno, filtri, n)
    assert len(o4) == 10 and s4["posti"] == 2 and "M11" in {o["s"] for o in o4} and "M0" not in {o["s"] for o in o4}
    assert s4["riposo"] == 1
    _, o5, _ = portafoglio(c, lambda s, t, u: [(11, 0.001, 100.0, 50000.0)], filtri, n)
    assert abs(o5[0]["funding"] - (-q * 100 * 0.001 + qb * 50000 * 0.001)) < 1e-9
    print("prove su dati inventati: tutte superate")


if __name__ == "__main__":
    {"cancello": cancello, "conta": conta, "scarico": scarico, "sintetico": sintetico, "esegui": esegui}[sys.argv[1]]()
