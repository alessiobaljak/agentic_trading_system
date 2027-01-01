#!/usr/bin/env python3
"""Audit della prova 348 (ordine d'acquisto lontano che segue il Bitcoin). Motore scritto da zero, solo 2021-2024 (mai il 2025-2026).
Uso: python3 audits/repro/prova348_2027-01-01.py COMANDO [argomenti]   (dalla radice; cache in CACHE, fuori dal repository)
  prepara   matrici a 5 minuti di ogni moneta (solo i mesi scaricati dalla prova) e rapporto dell'ultima ora intera
  rifai     motore da zero contro le operazioni e le serie salvate dalla prova; esame rifatto
  dati      livello R: ore contro cinque minuti, prezzi fermi, monete appena quotate, candele anomale
  sensi     distanza, tenuta, posti, quota, universo, ritardo del livello, spese, scarto della copertura, posizione fissa
  costi     commissioni, scarto della copertura, riempimento severo, posizione fissa, tetto in USDT
  misure    concentrazione (giorni, monete, mesi), clima, senza i migliori
Ordine: prepara, rifai, poi il resto. Gli altri pezzi: prova348_minuti_ (`scarica` prima: 11.919 giorni-moneta a 1 minuto), prova348_scambi_ (`campione`, `leggi`, `esito`: scambi veri),
prova348_folla_ (`leggi`, `esito`: in quanti secondi si riempiono insieme gli ordini), prova348_controlli_ (impronte, pronti, minimo, taglio, posti, parente, severe, capienza, mark, affollate,
buchi, prudente, apertura). `conto` ed `eventi` si riusano per ogni prova con un ordine lontano a 5 minuti."""
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

RADICE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RADICE))
CACHE = Path(os.environ.get("P348_CACHE", "/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/a348"))      # cartella temporanea, mai nel repository
RIS = RADICE / "research/programma7/risultati_trecentoquarantottesima"
ESITO = Path(__file__).resolve().parent
M5 = 288
G0 = 18628                       # 1 gennaio 2021
G1 = 20089                       # 1 gennaio 2025 (escluso)
N = (G1 - G0) * M5
VERS = {"A": 0.08, "B": 0.05, "C": 0.12}


def anno(g):
    return pd.to_datetime(np.asarray(g) * 86400, unit="s").year


def scrivi(nome, x):
    f = ESITO / f"prova348_2027-01-01_esito_{nome}.json"
    f.write_text(json.dumps(x, indent=1, ensure_ascii=False, default=float) + "\n")
    print("scritto", f.name)


# ------------------------------------------------------------------ dati
def prepara():
    from research.programma7 import trecentoquarantottesima as p
    from research.programma6 import seconda as sc
    from research.src import vault
    (CACHE / "m").mkdir(parents=True, exist_ok=True)
    pan = vault.pannello_sviluppo()
    u = json.loads((RIS / "universo.json").read_text())
    B = p.cinque("BTCUSDT")
    np.save(CACHE / "btc5.npy", B)
    hB = p.ore("BTCUSDT")
    np.save(CACHE / "btc_ore.npy", hB)
    cols = sorted({c for x in u.values() for c in x})
    # universo rifatto da zero
    V, t0, nomi = pan["quote_volume"], int(pan["t0"]), list(pan["simboli"])
    diversi = 0
    for m, x in u.items():
        i = (pd.Timestamp(m + "-01") - pd.Timestamp("1970-01-01")).days - t0
        s = pd.DataFrame(V[i - 30:i], columns=nomi)
        s = s.loc[:, (s > 0).all()].mean().sort_values(ascending=False)
        mio = [n for n in s.index if sc.simbolo_base(n, pan.get("rilanci"))[0] not in p.FUORI | set(pan.get("non_monete") or {})][:50]
        diversi += len(set(mio) ^ set(x))
    print("universo rifatto: differenze", diversi, "colonne", len(cols))
    meta = {}
    for c in cols:
        base, dal, al = sc.simbolo_base(c, pan.get("rilanci"))
        A = p.cinque(base)
        fine = N if al is None else max(0, min(N, (al - G0) * M5))
        A[:, fine:] = np.nan
        if not np.isfinite(A[3]).any():
            continue
        H = p.ore(c)
        mesi = sorted(f.stem for f in (p.DATI / base).glob("????-??.npz"))
        k = np.flatnonzero(np.isfinite(A[3]))
        lo, hi = int(k[0]), int(k[-1]) + 1
        np.save(CACHE / "m" / f"{c}.npy", A[:, lo:hi])
        np.save(CACHE / "m" / f"{c}.ore.npy", H)
        kk, tasso = (lambda a: (a["ts"].to_numpy(np.int64) // 300_000 - G0 * M5, a["tasso"].to_numpy(float)))(sc._regolamenti(base, api=False)[0])
        ok = (kk >= 0) & (kk < N)
        np.save(CACHE / "m" / f"{c}.fund.npy", np.vstack([kk[ok], tasso[ok]]))
        meta[c] = dict(base=base, lo=lo, hi=hi, fine=fine, dal=dal, al=al, mesi=mesi, universo=[m for m, x in u.items() if c in x])
    kk, tasso = (lambda a: (a["ts"].to_numpy(np.int64) // 300_000 - G0 * M5, a["tasso"].to_numpy(float)))(sc._regolamenti("BTCUSDT", api=False)[0])
    ok = (kk >= 0) & (kk < N)
    np.save(CACHE / "m" / "BTCUSDT.fund.npy", np.vstack([kk[ok], tasso[ok]]))
    (CACHE / "meta.json").write_text(json.dumps(meta))
    print("monete", len(meta))


META = None
_BTC = None


def meta():
    global META
    if META is None:
        META = json.loads((CACHE / "meta.json").read_text())
    return META


def btc():
    global _BTC
    if _BTC is None:
        _BTC = np.load(CACHE / "btc5.npy")
    return _BTC


def moneta(c):
    m = meta()[c]
    A = np.full((4, N), np.nan)
    A[:, m["lo"]:m["hi"]] = np.load(CACHE / "m" / f"{c}.npy")
    H = np.load(CACHE / "m" / f"{c}.ore.npy")
    return A, H


def maschera(c, mesi=None):
    d = np.zeros(N, bool)
    for m in (meta()[c]["universo"] if mesi is None else mesi):
        a = (pd.Timestamp(m + "-01") - pd.Timestamp("1970-01-01")).days - G0
        b = a + pd.Period(m, "M").days_in_month
        d[a * M5:b * M5] = True
    return d


# ------------------------------------------------------------------ motore da zero
def eventi(X, tenuta=288, ritardo=1, severa=0.0, ore_R=0, colonne=None, mask=None, esci="regola"):
    """Ogni possibile riempimento con la sua uscita, come DataFrame. ritardo: candele fra la chiusura di BTC usata e la candela (1 = regola).
    ore_R: ore in più fra il rapporto e l'ordine. esci: «regola» (ordine limite al rapporto d'entrata)."""
    Bt = btc()
    bo, bc = Bt[0], Bt[3]
    hB = np.load(CACHE / "btc_ore.npy")[3]
    BL = np.full(N, np.nan)
    BL[ritardo:] = bc[:-ritardo]
    righe = []
    for c in (colonne or meta()):
        A, H = moneta(c)
        o, h, l, cl = A
        r = H[3] / hB                                               # ore dal 31/12/2020
        R = np.full(N, np.nan)
        pos = np.arange(N) // 12 + 24 - 1 - ore_R                    # indice dell'ultima ora intera
        R = r[pos]
        L = R * BL * (1 - X)
        d = maschera(c) if mask is None else mask[c]
        ok = d & np.isfinite(bc)
        ok[1:] &= np.isfinite(cl[:-1])
        ok[0] = False
        with np.errstate(invalid="ignore"):
            T = np.flatnonzero(ok & (o >= L) & (l < L * (1 - severa)))
        for t in T:
            fin = min(t + tenuta, N - 1)
            lv = R[t] * BL[t + 1:fin + 1]
            oo, hh, bb = o[t + 1:fin + 1], h[t + 1:fin + 1], bc[t + 1:fin + 1]
            with np.errstate(invalid="ignore"):
                sopra = oo >= lv
                tocca = (hh > lv) | sopra
            q = np.flatnonzero(tocca & np.isfinite(bb))
            if len(q):
                i = int(q[0])
                u_, tipo = t + 1 + i, ("apertura" if sopra[i] else "limite")
                px = oo[i] if sopra[i] else lv[i]
            else:
                seg = np.isfinite(cl[t:fin + 1]) & np.isfinite(bc[t:fin + 1])
                u_, tipo = t + int(np.flatnonzero(seg)[-1]), "tempo"
                if u_ < fin:
                    dopo = np.flatnonzero(np.isfinite(cl[fin:]) & np.isfinite(bc[fin:]))
                    if len(dopo):
                        u_ = fin + int(dopo[0])
                    else:
                        tipo = "fine"
                px = cl[u_]
            righe.append((c, t, u_, L[t], cl[t], bc[t], px, bc[u_], tipo, R[t], o[t], l[t], BL[t]))
    return pd.DataFrame(righe, columns="s t u L cl b0 px bx tipo R0 o l bl".split())


def _filtri():
    return json.loads((RADICE / "research/programma7/risultati_ottantaseiesima/filtri_binance_2026-11-06.json").read_text())["vero"]


_F, _SEG = {}, {}


def _fund(c):
    if c not in _F:
        _F[c] = np.load(CACHE / "m" / f"{c}.fund.npy")
    return _F[c]


def _chiusure(c):
    if c not in _SEG:
        m = meta()[c]
        x = pd.Series(np.load(CACHE / "m" / f"{c}.npy")[3]).ffill().to_numpy()
        _SEG[c] = (m["lo"], x)
    return _SEG[c]


def prezzo(c, k):
    """Ultima chiusura nota alla fine della candela k."""
    if c == "BTCUSDT":
        return btc()[3][k]
    lo, x = _chiusure(c)
    return x[min(max(k - lo, 0), len(x) - 1)]


def conto(ev, posti=10, quota=0.10, fisso=None, lim_in=0.0002, lim_out=0.0002, mercato=0.0005, sc_btc=0.0001, sc_moneta=None, copri=True, intera=False,
          scelta="peggio", seme=0, capitale=1000.0, riposo=288, fund=True, tetto=None, elastico=False):
    """Conto cronologico. fisso: USDT per posizione (il conto non si compone: rendimento = guadagno / capitale)."""
    F = _filtri()
    ev = ev.copy()
    ev["ord"] = {"peggio": ev.cl / ev.L, "meglio": -ev.cl / ev.L, "caso": np.random.default_rng(seme).random(len(ev)),
                 "primo": ev["sec"] if "sec" in ev else 0}[scelta]
    ev = ev.sort_values(["t", "ord", "s"])
    Gd = N // M5
    eq = np.full(Gd + 1, np.nan)
    eq[0] = capitale
    aperte, chiusi, fermo, ops, fatto = [], 0.0, {}, [], 0
    salt = dict(posti=0, riposo=0, minimi=0)

    def avanza(g):
        nonlocal aperte, chiusi, fatto
        for d in range(fatto + 1, g + 1):
            k, vive, s_ = d * M5, [], 0.0
            for a in aperte:
                if a["u"] < k:
                    chiusi += a["netto"]
                else:
                    vive.append(a)
                    s_ += a["q"] * (prezzo(a["s"], k - 1) - a["L"]) - a["qb"] * (prezzo("BTCUSDT", k - 1) - a["b0"]) - a["in_"] + sum(v for z, v in a["f"] if z < k)
            aperte = vive
            eq[d] = capitale + chiusi + s_
        fatto = max(fatto, g)

    for r in ev.itertuples(index=False):
        avanza(r.t // M5)
        if r.t <= fermo.get(r.s, -1):
            salt["riposo"] += 1
            continue
        if elastico:                                                  # si toglie ogni ordine solo alla fine del minuto in cui si riempie il decimo
            pieni = sum(a["u"] >= r.t and (a["t"], a["me"]) < (r.t, r.me) for a in aperte)
        else:
            pieni = sum(a["u"] >= r.t for a in aperte)
        if pieni >= posti:
            salt["posti"] += 1
            continue
        K = eq[r.t // M5]
        val = fisso if fisso else quota * K
        if tetto:
            val = min(val, tetto)
        f = F.get(r.s, {})
        ps = f.get("passo", 0)
        q = math.floor(val / r.L / ps + 1e-9) * ps if ps > 0 else val / r.L
        qb = 0.0
        if copri:
            qb = val / r.b0 if intera else math.floor(val / r.b0 / 0.001 + 1e-9) * 0.001
        if q * r.L < f.get("valore_minimo", 5.0) or (copri and not intera and qb * r.b0 < 50):
            salt["minimi"] += 1
            continue
        sm = (0.0001 if r.s in ("ETHUSDT", "SOLUSDT") else 0.0002) if sc_moneta is None else sc_moneta
        entra = q * r.L * lim_in + qb * r.b0 * (mercato + sc_btc)
        esce = q * r.px * (lim_out if r.tipo == "limite" else mercato + sm) + qb * r.bx * (mercato + sc_btc)
        ff = []
        if fund:
            for chi, sg in ((r.s, -q), ("BTCUSDT", qb)):
                k, ta = _fund(chi)
                w = np.flatnonzero((k > r.t) & (k <= r.u))
                ff += [(int(k[i]), sg * ta[i] * prezzo(chi, int(k[i]))) for i in w]
        lordo = q * (r.px - r.L) - qb * (r.bx - r.b0)
        fn = sum(v for _, v in ff)
        a = dict(me=getattr(r, "me", 0), s=r.s, t=r.t, u=r.u, L=r.L, b0=r.b0, px=r.px, bx=r.bx, tipo=r.tipo, q=q, qb=qb, in_=entra, f=ff, lordo=lordo, spese=-(entra + esce), funding=fn,
                 netto=lordo - entra - esce + fn, valore=q * r.L, cap=K)
        ops.append(a)
        aperte.append(a)
        fermo[r.s] = r.u + riposo
    avanza(Gd)
    d = pd.DataFrame([{k: v for k, v in a.items() if k != "f"} for a in ops])
    if len(d):
        d["g"] = d.t // M5 + G0
        d["anno"] = anno(d.g)
        d["quota"] = d.netto / (capitale if fisso else d.cap)
    return eq, d, salt


def settimane(eq, fisso=False, capitale=1000.0):
    lun = np.arange(18631, 20087, 7)                                 # 4 gennaio 2021 ... 23 dicembre 2024
    i = lun - G0
    if fisso:
        return pd.Series((eq[i + 7] - eq[i]) / capitale, index=lun)
    return pd.Series(eq[i + 7] / eq[i] - 1, index=lun)


def giudica(w):
    """Esame in vigore (29 dicembre 2026), scritto da zero."""
    x = w.to_numpy(float)
    n = len(x)
    sd = x.std(ddof=1)
    if not sd > 0:
        return {}
    sh = x.mean() / sd * 52 ** 0.5
    e = x - x.mean()
    g0 = e @ e / n
    lunga = g0 + 2 * sum((1 - k / 5) * (e[k:] @ e[:-k]) / n for k in range(1, 5))
    rap = g0 / lunga if lunga > 0 else 1.0
    nef = max(3, int(round(n * rap)))
    t = sh * math.sqrt(n * rap / 52)
    sk, ku = float(pd.Series(x).skew()), float(pd.Series(x).kurt()) + 3
    s1 = sh / 52 ** 0.5
    den = math.sqrt(max(1e-12, 1 - sk * s1 + (ku - 1) / 4 * s1 * s1))
    p = 0.5 * (1 + math.erf(s1 * math.sqrt(nef - 1) / den / 2 ** 0.5))
    an = w.groupby(anno(w.index)).sum()
    dd = (1 + w).cumprod()
    return dict(annuo=x.mean() * 52, anni={int(a): round(float(v), 4) for a, v in an.items()}, composto=float(dd.iloc[-1] - 1), sharpe=sh, t=t, p=p,
                passa=bool(x.mean() > 0 and (an > 0).all() and t >= 3 and p >= 0.8))


def corta(w, eq=None):
    r = giudica(w)
    out = {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}
    if eq is not None:
        out["discesa"] = round(float((eq / np.maximum.accumulate(eq) - 1).min()), 3)
    return out


def ev_base(v):
    f = CACHE / f"ev_{v}.pkl"
    if f.exists():
        return pd.read_pickle(f)
    e = eventi(VERS[v])
    e.to_pickle(f)
    return e


def rifai():
    from research.programma6 import asticella as ast
    out = {}
    for v in VERS:
        t0 = time.time()
        ev = ev_base(v)
        eq, d, salt = conto(ev)
        w = settimane(eq)
        so = pd.read_csv(RIS / f"operazioni_{v}.csv.gz")
        sw = pd.read_csv(RIS / f"settimane_{v}.csv.gz").set_index("lunedi").netto
        m = d.merge(so, on=["s", "t"], how="outer", suffixes=("", "_p"), indicator=True)
        r = dict(operazioni=len(d), della_prova=len(so), solo_in_una=int((m._merge != "both").sum()), uscite_diverse=int((m.u != m.u_p).sum()),
                 massima_diff_netto=float((m.netto - m.netto_p).abs().max()), diff_settimane=float((w - sw).abs().max()), saltate=salt, **corta(w, eq))
        e = ast.esame({f"348x_{v}": w}, [f"348x_{v}"])["candidate"][f"348x_{v}"]
        r["esame_funzione"] = {k: e["in_vigore"][k] for k in ("t", "probabilita", "settimane_efficaci", "esito")}
        r["regola_fino_al_29_dicembre"] = e["non_ufficiali"]["regola_fino_al_29_dicembre"]
        r["controllo_13_ritardi"] = e["non_ufficiali"]["controllo_13_ritardi"]
        out[v] = r
        d.to_pickle(CACHE / f"ops_{v}.pkl")
        np.save(CACHE / f"eq_{v}.npy", eq)
        print(v, r, round(time.time() - t0), "s", flush=True)
    scrivi("rifai", out)


def sensi():
    """Vicini dei parametri. Attenzione: i mesi scaricati dalla prova valgono per distanze da 5% in su e per il livello della regola; sotto il 5% e con livelli più vecchi mancano casi (detto nel file)."""
    out = {}

    def gira(nome, ev, **k):
        eq, d, s = conto(ev, **k)
        fx = bool(k.get("fisso"))
        r = corta(settimane(eq, fx), None if fx else eq)
        r["n"] = len(d)
        out[nome] = r
        print(nome, r, flush=True)

    for v, X in VERS.items():
        ev = ev_base(v)
        gira(f"{v} base", ev)
        for f in (0.8, 0.9, 1.1, 1.2):
            gira(f"{v} distanza {X * f:.3f}", eventi(X * f))
        for f in (0.8, 0.9, 1.1, 1.2):
            gira(f"{v} tenuta {round(288 * f) / 12:.1f} ore", eventi(X, tenuta=round(288 * f)))
        for n in (8, 9, 11, 12):
            gira(f"{v} posti {n}", ev, posti=n)
        for q in (0.08, 0.09, 0.11, 0.12):
            gira(f"{v} quota {q:.2f}", ev, quota=q)
        for r in (230, 259, 317, 346):
            gira(f"{v} riposo {r / 12:.1f} ore", ev, riposo=r)
        gira(f"{v} senza copertura", ev, copri=False)
        gira(f"{v} copertura intera", ev, intera=True)
        gira(f"{v} senza funding", ev, fund=False)
        for x in ("meglio", "caso"):
            gira(f"{v} scelta {x}", ev, scelta=x, seme=1)
        for r in (2, 3):
            gira(f"{v} livello con Bitcoin di {r} candele prima", eventi(X, ritardo=r))
        gira(f"{v} rapporto di un'ora prima", eventi(X, ore_R=1))
        u = json.loads((RIS / "universo.json").read_text())
        for n in (25, 40, 45):
            mk = {c: maschera(c, [m for m, x in u.items() if c in x[:n]]) for c in meta()}
            k = np.array([mk[a][b] for a, b in zip(ev.s, ev.t)])
            gira(f"{v} prime {n} monete", ev[k])
    scrivi("sensi", out)


def costi():
    out = {}
    for v in VERS:
        ev = ev_base(v)
        sev = eventi(VERS[v], severa=0.005)
        K = {"base": (ev, {}), "limite 0,05%": (ev, dict(lim_in=5e-4, lim_out=5e-4)), "entrata 0,05%": (ev, dict(lim_in=5e-4))}
        for s in (5e-4, 1e-3, 2e-3):
            K[f"copertura scarto {s:.2%}"] = (ev, dict(sc_btc=s))
        K["limite 0,05% e copertura 0,10%"] = (ev, dict(lim_in=5e-4, lim_out=5e-4, sc_btc=1e-3))
        K["severa della prova"] = (sev, dict(sc_btc=1e-3))
        K["solo riempimento severo"] = (sev, {})
        for n in (100.0,):
            K["fissa 100 USDT"] = (ev, dict(fisso=n))
            K["fissa 100 USDT, severa"] = (sev, dict(fisso=n, sc_btc=1e-3))
            K["fissa 100 USDT, limite 0,05% e copertura 0,10%"] = (ev, dict(fisso=n, lim_in=5e-4, lim_out=5e-4, sc_btc=1e-3))
        for n in (100.0, 250.0, 500.0):
            K[f"composta con tetto {n:.0f} USDT a posizione"] = (ev, dict(tetto=n))
        for nome, (e, k) in K.items():
            eq, d, s = conto(e, **k)
            fx = bool(k.get("fisso"))
            r = corta(settimane(eq, fx), eq)
            r.update(n=len(d), finale=round(float(eq[-1])), ordine_max=round(float(d.valore.max())))
            out[f"{v} {nome}"] = r
            print(v, nome, r, flush=True)
    scrivi("costi", out)


def misure():
    out = {}
    b = btc()[3][M5 - 1::M5]                                             # chiusure giornaliere di Bitcoin
    for v in VERS:
        ev = ev_base(v)
        eq, d, s = conto(ev)
        g = pd.Series(eq[1:] / eq[:-1] - 1, index=np.arange(G0, G1))
        w = settimane(eq)
        r = corta(w, eq)
        pic = np.maximum.accumulate(eq)
        sotto, lun, mx = eq < pic, 0, 0
        for k in sotto:
            lun = lun + 1 if k else 0
            mx = max(mx, lun)
        r["discesa_durata_giorni"] = mx
        r["sortino"] = float(w.mean() * 52 / (np.sqrt((np.minimum(w, 0) ** 2).mean()) * 52 ** 0.5))
        r["fattore_di_profitto"] = float(d.netto[d.netto > 0].sum() / -d.netto[d.netto < 0].sum())
        r["fattore_di_profitto_in_quota"] = float(d.quota[d.quota > 0].sum() / -d.quota[d.quota < 0].sum())
        r["netto_medio_%_posizione"], r["spese_medie_%_posizione"] = float((d.netto / d.valore).mean() * 100), float((-d.spese / d.valore).mean() * 100)
        k = np.zeros(N)
        for a, c in zip(d.t, d.u):
            k[a:c + 1] += 1
        r["tempo_con_posizioni"], r["posizioni_medie_quando_aperto"] = float((k > 0).mean()), float(k[k > 0].mean())
        # clima: Bitcoin a 90 giorni (fino alla chiusura del giorno prima)
        clima = {}
        for i, x in enumerate(g.index):
            if i < 90:
                continue
            m = b[i - 1] / b[i - 90] - 1
            clima.setdefault("rialzo" if m > 0.1 else "ribasso" if m < -0.1 else "laterale", []).append(g.iloc[i])
        r["clima_90_giorni_somma"] = {a: dict(giorni=len(x), somma=float(np.sum(x)), al_giorno=float(np.mean(x) * 100)) for a, x in clima.items()}
        sg = d.assign(gi=d.g).groupby("gi").quota.sum().sort_values(ascending=False)
        sm = d.groupby("s").quota.sum().sort_values(ascending=False)
        ms = d.groupby(pd.to_datetime(d.g * 86400, unit="s").dt.strftime("%Y-%m")).quota.sum().sort_values(ascending=False)
        top5 = d.quota.nlargest(5)
        r["somma_quote"] = float(d.quota.sum())
        r["quota_5_operazioni"], r["quota_10_giorni"], r["quota_10_monete"], r["quota_3_mesi"] = (float(x / d.quota.sum()) for x in (top5.sum(), sg[:10].sum(), sm[:10].sum(), ms[:3].sum()))
        r["giorni"] = {pd.Timestamp(int(a) * 86400, unit="s").strftime("%Y-%m-%d"): round(float(x), 3) for a, x in sg[:10].items()}
        r["monete"] = {a: round(float(x), 3) for a, x in sm[:10].items()}
        r["giorni_per_anno"] = {int(a): {pd.Timestamp(int(k_) * 86400, unit="s").strftime("%m-%d"): round(float(x_), 3) for k_, x_ in x.groupby("g").quota.sum().nlargest(10).items()} for a, x in d.groupby("anno")}
        r["monete_per_anno"] = {int(a): {k_: round(float(x_), 3) for k_, x_ in x.groupby("s").quota.sum().nlargest(10).items()} for a, x in d.groupby("anno")}

        def senza(nome, e):
            eq2, d2, _ = conto(e)
            r["senza " + nome] = corta(settimane(eq2), eq2) | {"n": len(d2)}

        giorno = ev.t // M5 + G0
        senza("i 10 giorni migliori (nessuna entrata quel giorno)", ev[~giorno.isin(sg.index[:10])])
        senza("le 10 monete migliori", ev[~ev.s.isin(sm.index[:10])])
        tg = [x for a, y in d.groupby("anno") for x in y.groupby("g").quota.sum().nlargest(10).index]
        senza("i 10 giorni migliori di ogni anno", ev[~giorno.isin(tg)])
        an = anno(giorno)
        via = pd.Series(False, index=ev.index)
        for a, y in d.groupby("anno"):
            via |= (an == a) & ev.s.isin(y.groupby("s").quota.sum().nlargest(10).index)
        senza("le 10 monete migliori di ogni anno", ev[~via])
        g2 = g.copy()
        g2[g.nlargest(10).index] = 0.0
        eq3 = np.r_[1.0, (1 + g2).cumprod()]
        r["10 giorni migliori del conto messi a zero"] = corta(settimane(eq3), eq3)
        ww = w.copy()
        ww[w.nlargest(5).index] = 0.0
        r["5 settimane migliori a zero"] = corta(ww)
        out[v] = r
        print(v, json.dumps(r, default=float), flush=True)
    scrivi("misure", out)


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
