#!/usr/bin/env python3
"""Audit della prova 348: il RISULTATO del periodo chiuso (2025-2026, già aperto il 1° gennaio 2027 alle 11:02), versione C.
Uso: python3 audits/repro/prova348_risultato_2027-01-01.py COMANDO
  prepara    matrici a 5 minuti dai file già scaricati dalla prova, ore, funding (mesi mancanti dall'archivio)
  rifai      conto rifatto col motore dell'auditor contro operazioni e serie salvate; esame, costi, severa, senza i migliori, stop del conto
  campione   regola scritta prima: 30 entrate a caso per anno (seme 348) fuori dalle 10 migliori e 10 peggiori, più le 10 e 10, più tutte quelle che la colonna severa toglie nel 2026
  leggi      scambi singoli di quel campione (e delle uscite), in corrente
  esito      riempimenti, uscite, severa
  ottobre    10 ottobre 2025: scambi singoli di tutti i riempimenti possibili, prezzo mark al minuto, margine vero, posizioni sopportabili
  annunci    entrate vicine a un avviso di chiusura di Binance, alla fine del contratto o a un attacco
  avanti     casi al mese e mesi necessari nel paper"""
import importlib.util
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

RADICE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RADICE))
SC = Path("/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/r348")
os.environ["P348_CACHE"] = str(SC)
QUI = Path(__file__).resolve().parent
OUT = RADICE / "research/programma7/vault_trecentoquarantottesima"
G0, G1 = 20089, 20819
M5 = 288
N = (G1 - G0) * M5


def carica(testo_cambi=()):
    """Il motore dell'auditor (`prova348_2027-01-01.py`) con le date del periodo chiuso e la copertura saltata da sola sotto i 50 USDT."""
    f = QUI / "prova348_2027-01-01.py"
    t = f.read_text()
    cambi = [("G0 = 18628 ", "G0 = 20089 "), ("G1 = 20089 ", "G1 = 20819 "),
             ('if q * r.L < f.get("valore_minimo", 5.0) or (copri and not intera and qb * r.b0 < 50):', 'if not intera and qb * r.b0 < 50:\n            qb = 0.0\n        if q * r.L < f.get("valore_minimo", 5.0):'),
             ("lun = np.arange(18631, 20087, 7)", "lun = np.arange(20094, 20813, 7)")] + list(testo_cambi)
    for a, b in cambi:
        assert t.count(a) == 1, a
        t = t.replace(a, b)
    sp = {"__name__": "z348", "__file__": str(f)}
    exec(compile(t, "z348", "exec"), sp)
    return sp


def gtesto(g):
    return pd.Timestamp(int(g) * 86400, unit="s").strftime("%Y-%m-%d")


def prepara():
    from research.programma6 import seconda as sc
    from research.programma7 import trecentoquarantottesima_vault as v
    from research.src import vault
    u = json.loads((OUT / "universo.json").read_text())
    mesi = list(u)
    idx = np.arange((G0 - 1) * 24, G1 * 24)
    cols = sorted({c for x in u.values() for c in x})

    def cinque(s):
        a = np.full((4, N), np.nan)
        for f in sorted((v.DATIV / s).glob("????-??.npz")):
            q = np.load(f)
            i = q["t"] - G0 * M5
            k = (i >= 0) & (i < N)
            a[:, i[k]] = q["ohlc"][:, k]
        return a

    def ore(c, a):
        o = vault.ore_aperte(348, c)
        H = o.reindex(idx)[["open", "high", "low", "close"]].to_numpy(float).T.copy() if len(o) else np.full((4, len(idx)), np.nan)
        h5 = a[3][11::12]
        m = ~np.isfinite(H[3][24:]) & np.isfinite(h5)
        div = np.nanmax(np.abs(H[3][24:][~m] / h5[~m] - 1)) if (~m & np.isfinite(h5)).any() else 0.0
        H[3][24:][m] = h5[m]
        return H, int(m.sum()), float(div)

    B = cinque("BTCUSDT")
    print("candele di Bitcoin mancanti", int(np.isnan(B[3]).sum()))
    np.save(SC / "btc5.npy", B)
    np.save(SC / "btc_ore.npy", ore("BTCUSDT", B)[0])
    lav, M, diff, buchi = [], {}, [], 0
    arch = {}
    for c in cols + ["BTCUSDT"]:
        base, _, al = sc.simbolo_base(c)
        parti = [x[["ts", "tasso"]] for x in sc._regolamenti(base, api=True)[:2] if len(x)]
        arch[c] = (base, parti)
        for m in mesi:
            if not any((pd.to_datetime(x.ts, unit="ms").dt.strftime("%Y-%m") == m).sum() >= 80 for x in parti):
                lav.append((c, base, m))
        if c == "BTCUSDT":
            continue
        a = cinque(base)
        if al is not None:
            a[:, max(0, min(N, (al - G0) * M5)):] = np.nan
        if not np.isfinite(a[3]).any():
            print("senza candele", c)
            continue
        h, n, dv = ore(c, a)
        if dv > 0.002:
            diff.append((c, round(dv, 4)))
        w = np.flatnonzero(np.isfinite(a[3]))
        uni = [m for m, x in u.items() if c in x]
        np.save(SC / "m" / f"{c}.npy", a[:, w[0]:w[-1] + 1])
        np.save(SC / "m" / f"{c}.ore.npy", h)
        M[c] = dict(base=base, lo=int(w[0]), hi=int(w[-1]) + 1, universo=uni)
        for m in uni:
            i = (pd.Timestamp(m + "-01") - pd.Timestamp("1970-01-01")).days - G0
            z = a[3][i * M5:(i + pd.Period(m, "M").days_in_month) * M5]
            buchi += int(np.isnan(z[:max(w[-1] + 1 - i * M5, 0)]).sum())
    (SC / "meta.json").write_text(json.dumps(M))
    print("colonne", len(cols), "candele di moneta mancanti nei mesi dell'universo (fino alla fine del contratto)", buchi, "| ore diverse dai 5 minuti oltre 0,2%:", diff[:20], "| mesi di funding da scaricare", len(lav), flush=True)

    def prendi(x):
        c, base, m = x
        for k in range(5):
            try:
                b = urllib.request.urlopen(f"https://data.binance.vision/data/futures/um/monthly/fundingRate/{base}/{base}-fundingRate-{m}.zip", timeout=40).read()
                z = zipfile.ZipFile(io.BytesIO(b))
                d = pd.read_csv(z.open(z.namelist()[0]), header=None, low_memory=False)
                d = d[pd.to_numeric(d[0], errors="coerce").notna()].astype(float)
                return c, pd.DataFrame({"ts": d[0].astype(np.int64), "tasso": d[2]})
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    return c, None
            except Exception:
                time.sleep(1 + k)
        raise RuntimeError(x)

    with ThreadPoolExecutor(12) as ex:
        for c, d in ex.map(prendi, lav):
            if d is not None:
                arch[c][1].append(d)
    senza = 0
    for c, (base, parti) in arch.items():
        a = pd.concat(parti) if parti else pd.DataFrame({"ts": np.array([], np.int64), "tasso": np.array([])})
        a = a.loc[~(a.ts // 60_000).duplicated()].sort_values("ts")
        k = a.ts.to_numpy(np.int64) // 300_000 - G0 * M5
        ok = (k >= 0) & (k < N)
        np.save(SC / "m" / f"{c}.fund.npy", np.vstack([k[ok], a.tasso.to_numpy(float)[ok]]))
        if c in M:
            me = set(pd.to_datetime((k[ok] + G0 * M5) * 300, unit="s").strftime("%Y-%m"))
            senza += sum(m not in me for m in M[c]["universo"])
    print("mesi-moneta dell'universo senza funding", senza, "su", sum(len(x["universo"]) for x in M.values()))


def corto(z, eq, d, fisso=False):
    w = z["settimane"](eq, fisso)
    g = pd.Series((eq[1:] - eq[:-1]) / 1000 if fisso else eq[1:] / eq[:-1] - 1, index=np.arange(G0, G1))
    an = z["anno"](g.index)
    r = {f"{a}": round(float(g[an == a].sum() if fisso else (1 + g[an == a]).prod() - 1), 4) for a in (2025, 2026)}
    j = z["giudica"](w)
    return r | dict(composto=round(float(eq[-1] / eq[0] - 1), 4), sharpe=round(float(w.mean() / w.std() * 52 ** .5), 3), t=round(j["t"], 2), p=round(j["p"], 4), discesa=round(float((eq / np.maximum.accumulate(eq) - 1).min()), 3), n=len(d),
                    criterio=bool(r["2025"] > 0 and r["2026"] > 0 and w.mean() / w.std() * 52 ** .5 >= .5))


def _eventi(z):
    f = SC / "ev_C.pkl"
    if not f.exists():
        z["eventi"](0.12).to_pickle(f)
    return pd.read_pickle(f)


def rifai():
    z = carica()
    ev = _eventi(z)
    eq, d, salt = z["conto"](ev)
    d.to_pickle(SC / "ops.pkl")
    np.save(SC / "eq.npy", eq)
    so = pd.read_csv(OUT / "vault_operazioni_C.csv.gz")
    sg = pd.read_csv(OUT / "vault_giorni_C.csv.gz").set_index("giorno").netto
    sw = pd.read_csv(OUT / "vault_settimane_C.csv.gz").set_index("lunedi").netto
    m = d.merge(so, on=["s", "t"], how="outer", suffixes=("", "_p"), indicator=True)
    g = pd.Series(eq[1:] / eq[:-1] - 1, index=np.arange(G0, G1))
    w = z["settimane"](eq)
    out = {"confronto": dict(mie=len(d), sue=len(so), solo_in_una=int((m._merge != "both").sum()), uscite_diverse=int((m.u != m.u_p).sum()), netto=float((m.netto - m.netto_p).abs().max()), giorni=float((g - sg).abs().max()),
                             settimane=float((w - sw).abs().max()), finale=float(eq[-1]), saltate=salt, senza_copertura=int((d.qb == 0).sum()))}
    print(out["confronto"], flush=True)
    sev = z["eventi"](0.12, severa=0.005)
    pr = ev.l / ev.L - 1
    giorno = ev.t // M5 + G0
    sg_, sm = d.groupby("g").quota.sum().sort_values(ascending=False), d.groupby("s").quota.sum().sort_values(ascending=False)
    K = {"come la prova": (ev, {}), "severa (0,5% e copertura 0,10%)": (sev, dict(sc_btc=1e-3)), "solo copertura 0,10%": (ev, dict(sc_btc=1e-3)), "solo riempimento 0,5%": (sev, {}), "riempimento 0,1%": (ev[pr < -.001], {}), "riempimento 0,2%": (ev[pr < -.002], {}),
         "riempimento 0,3%": (ev[pr < -.003], {}), "riempimento 1%": (ev[pr < -.01], {}), "limite 0,05%": (ev, dict(lim_in=5e-4, lim_out=5e-4)), "copertura 0,20%": (ev, dict(sc_btc=2e-3)), "fissa 100": (ev, dict(fisso=100.0)), "fissa 100 severa": (sev, dict(fisso=100.0, sc_btc=1e-3)),
         "50 posti da 4%": (ev, dict(posti=50, quota=.04)), "50 posti da 2%": (ev, dict(posti=50, quota=.02)), "20 posti da 5%": (ev, dict(posti=20, quota=.05)),
         "scelta a caso": (ev, dict(scelta="caso", seme=1)), "senza i 10 giorni migliori": (ev[~giorno.isin(sg_.index[:10])], {}), "senza le 10 monete migliori": (ev[~ev.s.isin(sm.index[:10])], {}),
         "senza i 10 giorni peggiori": (ev[~giorno.isin(sg_.index[-10:])], {}), "senza le 10 monete migliori e le 10 peggiori": (ev[~ev.s.isin(list(sm.index[:10]) + list(sm.index[-10:]))], {}),
         "distanza 10,8%": (z["eventi"](.108), {}), "distanza 13,2%": (z["eventi"](.132), {}), "distanza 9,6%": (z["eventi"](.096), {}), "distanza 14,4%": (z["eventi"](.144), {}), "tenuta 19,2 ore": (z["eventi"](.12, tenuta=230), {}), "tenuta 28,8 ore": (z["eventi"](.12, tenuta=346), {}),
         "livello di 10 minuti prima": (z["eventi"](.12, ritardo=2), {})}
    for nome, (e, k) in K.items():
        q, x, _ = z["conto"](e, **k)
        out[nome] = corto(z, q, x, bool(k.get("fisso")))
        print(nome, out[nome], flush=True)
    out["giorni"] = {gtesto(a): round(float(b), 3) for a, b in sg_[:10].items()}
    out["monete"] = {a: round(float(b), 3) for a, b in sm[:10].items()}
    out["quote"] = dict(somma=float(d.quota.sum()), dieci_giorni=float(sg_[:10].sum()), dieci_monete=float(sm[:10].sum()), cinque_operazioni=float(d.quota.nlargest(5).sum()), media_posizione={str(a): float((x.netto / x.valore).mean()) for a, x in d.groupby("anno")},
                        vinte={str(a): float((x.netto > 0).mean()) for a, x in d.groupby("anno")}, casi={str(a): len(x) for a, x in d.groupby("anno")})
    print(out["giorni"], out["monete"], out["quote"])
    (QUI / "prova348_risultato_2027-01-01_esito_rifai.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n")


def campione():
    z = carica()
    ev = _eventi(z)
    d = pd.read_csv(OUT / "vault_operazioni_C.csv.gz")
    d["quota"] = d.netto / d.cap
    d["anno"] = z["anno"](d.giorno)
    _, ds, _ = z["conto"](z["eventi"](0.12, severa=0.005), sc_btc=1e-3)
    tolte = d.merge(ds[["s", "t"]].assign(c=1), on=["s", "t"], how="left").c.isna().to_numpy()
    poco = d.merge(ev[["s", "t", "l", "L"]].rename(columns={"L": "Le"}), on=["s", "t"])
    d["passa"] = (poco.l / poco.Le - 1).to_numpy()
    su, giu = list(d.quota.nlargest(10).index), list(d.quota.nsmallest(10).index)
    righe = [(i, "migliori") for i in su] + [(i, "peggiori") for i in giu]
    rng = np.random.default_rng(348)
    for a in (2025, 2026):
        x = d.index[(d.anno == a) & ~d.index.isin(su + giu)]
        righe += [(int(i), "caso") for i in rng.choice(x, 30, replace=False)]
    gia = {i for i, _ in righe}
    righe += [(int(i), "sottili 2026") for i in d.index[(d.passa > -0.005) & (d.anno == 2026)] if i not in gia]
    c = d.loc[[i for i, _ in righe]].copy()
    c.insert(0, "strato", [s for _, s in righe])
    c["tolta_dalla_severa"] = tolte[c.index]
    c.to_csv(SC / "campione.csv", index_label="i")
    print(c.strato.value_counts().to_dict(), "tolte dalla severa in tutto", int(tolte.sum()), "nel 2026", int((tolte & (d.anno == 2026)).sum()), "passaggi sotto lo 0,5%:", d[d.passa > -.005].groupby("anno").size().to_dict())


def leggi(tetto="1.6"):
    os.environ["P348_CACHE"] = str(SC)
    s = importlib.util.spec_from_file_location("sb", QUI / "prova348_scambi_2027-01-01.py")
    sb = importlib.util.module_from_spec(s)
    s.loader.exec_module(sb)
    C = SC / "scambi"
    C.mkdir(exist_ok=True)
    M = json.loads((SC / "meta.json").read_text())
    c = pd.read_csv(SC / "campione.csv")
    lav = {}
    T0 = lambda k: (G0 * M5 + int(k)) * 300_000
    for r in c.itertuples():
        b = M[r.s]["base"]
        for k, g in ((r.t, 0), (r.u, 2)):
            if g == 2 and r.tipo not in ("limite", "apertura"):
                continue
            lav.setdefault((g, b, gtesto(G0 + k // M5)), []).append((T0(k) - 5000, T0(k) + 420_000))
            lav.setdefault((g + 1, "BTC", gtesto(G0 + k // M5)), []).append((T0(k) - 5000, T0(k) + 420_000))
    for (g, b, x) in list(lav):
        if g >= 2 and (g - 2, b, x) in lav:
            lav[(g - 2, b, x)] += lav.pop((g, b, x))
    t0 = time.time()

    def fai(k):
        g, b, x = k
        f = C / f"{b}_{x}.npy"
        if f.exists() or sb.usati[0] > float(tetto) * 1e9:
            return
        q = sb.corrente(f"spot/daily/klines/BTCUSDT/1s/BTCUSDT-1s-{x}.zip", lav[k], 0, [1, 4]) if b == "BTC" else sb.corrente(f"futures/um/daily/aggTrades/{b}/{b}-aggTrades-{x}.zip", lav[k], 5, [1, 2, 6])
        if q is None:
            print("manca", b, x, flush=True)
        else:
            np.save(f, q)

    for g in (0, 1, 2, 3):
        L = [k for k in lav if k[0] == g]
        with ThreadPoolExecutor(6) as ex:
            list(ex.map(fai, L))
        print("gruppo", g, len(L), round(sb.usati[0] / 1e9, 2), "GB", round(time.time() - t0), "s", flush=True)


GO = 20371                                                            # 10 ottobre 2025


def _sb():
    s = importlib.util.spec_from_file_location("sb", QUI / "prova348_scambi_2027-01-01.py")
    sb = importlib.util.module_from_spec(s)
    s.loader.exec_module(sb)
    return sb


def ottobre_leggi(tetto="1.5"):
    sb = _sb()
    C = SC / "ott"
    C.mkdir(exist_ok=True)
    M = json.loads((SC / "meta.json").read_text())
    ev = pd.read_pickle(SC / "ev_C.pkl")
    k0 = (GO - G0) * M5
    e = ev[(ev.t >= k0 + 250) & (ev.t <= k0 + 256)]                      # 20:50 - 21:20
    a, b = GO * 86_400_000 + 20 * 3_600_000 + 50 * 60_000, GO * 86_400_000 + 21 * 3_600_000 + 25 * 60_000
    nomi = sorted({M[x]["base"] for x in e.s} | {"WLFIUSDT"})
    print("monete", len(nomi), flush=True)
    t0 = time.time()

    def fai(x):
        f = C / f"{x}.npy"
        if f.exists() or sb.usati[0] > float(tetto) * 1e9:
            return
        q = sb.corrente(f"futures/um/daily/aggTrades/{x}/{x}-aggTrades-2025-10-10.zip", [(a, b)], 5, [1, 2, 6])
        if q is not None:
            np.save(f, q)

    with ThreadPoolExecutor(6) as ex:
        list(ex.map(fai, nomi))
    q = sb.corrente("spot/daily/klines/BTCUSDT/1s/BTCUSDT-1s-2025-10-10.zip", [(a, b)], 0, [1, 4])
    np.save(C / "BTC1s.npy", q)
    print("letti", len(list(C.glob("*.npy"))), round(sb.usati[0] / 1e9, 2), "GB", round(time.time() - t0), "s")
    for tipo in ("markPriceKlines", "klines"):
        for x in nomi + ["BTCUSDT"]:
            for g in ("2025-10-10", "2025-10-11"):
                f = C / f"{tipo}_{x}_{g}.npy"
                if f.exists():
                    continue
                m = np.full((4, 1440), np.nan)
                try:
                    r = urllib.request.urlopen(f"https://data.binance.vision/data/futures/um/daily/{tipo}/{x}/1m/{x}-1m-{g}.zip", timeout=60).read()
                    zz = zipfile.ZipFile(io.BytesIO(r))
                    d = pd.read_csv(zz.open(zz.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4], low_memory=False)
                    d = d[pd.to_numeric(d[0], errors="coerce").notna()].astype(float)
                    i = (d[0].to_numpy() // 60000 - (GO + (g[-1] == "1")) * 1440).astype(int)
                    m[:, i] = d[[1, 2, 3, 4]].to_numpy().T
                except urllib.error.HTTPError:
                    print("manca", tipo, x, g)
                np.save(f, m)


def margini():
    """Fasce di mantenimento di oggi, dalla pagina pubblica di Binance: simbolo -> [(tetto in USDT, tasso, somma da togliere)]."""
    f = SC / "fasce.json"
    if not f.exists():
        r = urllib.request.Request("https://www.binance.com/bapi/futures/v1/friendly/future/common/brackets", data=b"{}", headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
        f.write_bytes(urllib.request.urlopen(r, timeout=60).read())
    return {x["symbol"]: [(y["bracketNotionalCap"], y["bracketMaintenanceMarginRate"], y["cumFastMaintenanceAmount"], y["maxOpenPosLeverage"]) for y in x["riskBrackets"]] for x in json.loads(f.read_text())["data"]["brackets"]}


def ottobre():
    C = SC / "ott"
    M = json.loads((SC / "meta.json").read_text())
    F = margini()
    print("simboli con le fasce", len(F), "BTC", F["BTCUSDT"][0])
    ev = pd.read_pickle(SC / "ev_C.pkl")
    ops = pd.read_pickle(SC / "ops.pkl")
    z = carica()
    filtri = z["_filtri"]()
    k0 = (GO - G0) * M5
    da0 = GO * 86_400_000
    oggi = ev[(ev.t >= k0) & (ev.t < k0 + M5)].copy()
    sec = []
    for r in oggi.itertuples():
        f = C / f"{M[r.s]['base']}.npy"
        v = np.nan
        if f.exists() and k0 + 250 <= r.t <= k0 + 256:
            x = np.load(f)
            a = da0 + (r.t - k0) * 300_000
            w = np.flatnonzero((x[:, 0] >= a) & (x[:, 0] < a + 300_000) & (x[:, 1] < r.L) & (x[:, 3] == 1))
            v = (x[w[0], 0] - da0) / 1000 if len(w) else np.nan
        sec.append(v)
    oggi["sec"] = sec
    ora = lambda q: pd.Timestamp(q, unit="s").strftime("%H:%M:%S.%f")[:-4]
    prima = ops[(ops.t < k0 + 250) & (ops.u >= k0 + 250)]
    fermi = {o.s: o.u + 288 for o in ops[ops.t < k0 + 250].itertuples()}
    liberi = oggi[(oggi.t >= k0 + 250) & (oggi.t <= k0 + 256)].sort_values("sec")
    seq, presi = [], set(prima.s)
    for r in liberi.itertuples():
        if r.s in presi or r.t <= fermi.get(r.s, -1):
            continue
        presi.add(r.s)
        seq.append(r)
    print("aperte prima delle 20:50:", list(prima.s), "| riempimenti possibili 20:50-21:25 in ordine:", len(seq))
    T = [r.sec for r in seq]
    for i, r in enumerate(seq[:60]):
        print(f"{i + 1 + len(prima):3d}", ora(r.sec) if np.isfinite(r.sec) else "non letto", r.s, "riempimento a", f"{r.L:.6g}", "| fascia", F.get(M[r.s]["base"], [("?", None)])[0][1])
    mk = lambda tipo, s: np.hstack([np.load(C / f"{tipo}_{s}_2025-10-10.npy"), np.load(C / f"{tipo}_{s}_2025-10-11.npy")])
    bm, bk = mk("markPriceKlines", "BTCUSDT"), mk("klines", "BTCUSDT")
    out = {"ordine": [(ora(r.sec), r.s) for r in seq if np.isfinite(r.sec)]}
    n0 = len(prima)
    T10 = T[10 - n0 - 1]
    print("decima posizione alle", ora(T10), flush=True)
    for conto_ in (float(ops[ops.t >= k0].iloc[0].cap), 1000.0):
        for cop in ("minuto", "nessuna" if conto_ == 1000.0 else "chiusura"):
            righe = []
            for k in list(range(8, 31)) + [35, 40, 45]:
                if k - n0 > len(seq):
                    break
                W, MA, lordo, WC = np.full(2880, conto_), np.zeros(2880), np.zeros(2880), np.full(2880, conto_)
                for j, r in enumerate(list(prima.itertuples()) + seq[:k - n0]):
                    base = M[r.s]["base"]
                    a = mk("markPriceKlines", base)
                    sc_ = pd.Series(a[3]).ffill().bfill().to_numpy()
                    lo = np.fmin(pd.Series(a[2]).ffill().bfill().to_numpy(), sc_)
                    passo = filtri.get(r.s, {}).get("passo", 0)
                    q = .1 * conto_ / r.L
                    q = np.floor(q / passo + 1e-9) * passo if passo else q
                    inizio = int(r.sec // 60) if j >= n0 and np.isfinite(r.sec) else max((r.t - k0) * 5, 0)
                    b0 = r.b0 if cop == "chiusura" or j < n0 else bk[3][inizio]
                    qb = 0.0 if cop == "nessuna" else np.floor(.1 * conto_ / b0 / .001 + 1e-9) * .001
                    fine = min((r.u - k0) * 5 + 4, 2879)
                    s = slice(inizio, fine + 1)
                    W[s] += q * (lo[s] - r.L) - qb * (bm[1][s] - b0)
                    W[fine + 1:] += q * (r.px - r.L) - qb * (r.bx - b0)
                    WC[s] += q * (sc_[s] - r.L) - qb * (bm[3][s] - b0)
                    WC[fine + 1:] += q * (r.px - r.L) - qb * (r.bx - b0)
                    fa = next((y for y in F.get(base, [(1e9, .05, 0, 10)]) if q * r.L <= y[0]), (1e9, .05, 0, 10))
                    MA[s] += q * sc_[s] * fa[1] - fa[2] + qb * bm[3][s] * F["BTCUSDT"][0][1]
                    lordo[s] += q * sc_[s] + qb * bm[3][s]
                j = int(np.argmin(W - MA))
                righe.append(dict(posizioni=k, entro_s=round(T[k - n0 - 1] - T10, 2) if np.isfinite(T[k - n0 - 1]) else None, minimo=round(W.min() / conto_ - 1, 3), margine_su_conto=round(float(MA[j] / max(W[j], 1e-9)), 3), minuto=pd.Timestamp(j * 60, unit="s").strftime("%H:%M"),
                                  liquidato=bool((W <= MA).any()), minimo_alle_chiusure=round(WC.min() / conto_ - 1, 3), liquidato_alle_chiusure=bool((WC <= MA).any()), sotto_35_alle=pd.Timestamp(int(np.argmax(WC < .65 * conto_)) * 60, unit="s").strftime("%H:%M") if (WC < .65 * conto_).any() else None,
                                  sotto_35_valore=round(float(WC[int(np.argmax(WC < .65 * conto_))] / conto_ - 1), 3) if (WC < .65 * conto_).any() else None, dopo_24_ore=round(WC[-1] / conto_ - 1, 3), leva=round(float((lordo / np.maximum(W, 1e-9)).max()), 1)))
            print("conto", round(conto_), "copertura", cop)
            print(pd.DataFrame(righe).to_string(), flush=True)
            out[f"conto {conto_:.0f}, copertura {cop}"] = righe
    (QUI / "prova348_risultato_2027-01-01_esito_ottobre.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n")


def _tratto(b, k):
    f = SC / "scambi" / f"{b}_{gtesto(G0 + int(k) // M5)}.npy"
    if not f.exists():
        return None
    x = np.load(f)
    a = (G0 * M5 + int(k)) * 300_000
    x = x[(x[:, 0] >= a - 5000) & (x[:, 0] < a + 420_000)].copy()
    x[:, 0] = (x[:, 0] - a) / 1000
    return x


def esito():
    M = json.loads((SC / "meta.json").read_text())
    ev = pd.read_pickle(SC / "ev_C.pkl").set_index(["s", "t"])
    c = pd.read_csv(SC / "campione.csv")
    R = []
    for r in c.itertuples():
        e = ev.loc[(r.s, r.t)]
        x, bt = _tratto(M[r.s]["base"], r.t), _tratto("BTC", r.t)
        d = dict(i=r.i, strato=r.strato, s=r.s, anno=r.anno, tipo=r.tipo, quota=r.quota, valore=r.valore, passa=r.passa, tolta=r.tolta_dalla_severa, letto=x is not None and len(x) > 0, t=r.t, u=r.u)
        if d["letto"]:
            m = x[(x[:, 0] >= 0) & (x[:, 0] < 300)]
            usd = m[:, 1] * m[:, 2]
            k = np.flatnonzero((m[:, 1] < e.L) & (m[:, 3] == 1))
            d["passate"] = bool((m[:, 1] < e.L).any())
            d["usd_sotto"] = usd[k].sum()
            d["usd_candela"] = usd.sum()
            if len(k):
                d["sec"] = m[k[0], 0]
                cum = np.cumsum(usd[k])
                for n_, q in (("pieno", 1), ("pieno10", 10)):
                    j = np.searchsorted(cum, q * r.valore)
                    d[n_] = m[k[j], 0] if j < len(k) else np.nan
                d["secondi_sotto"] = float(np.sum(np.diff(np.append(m[:, 0], 300.0)) * (m[:, 1] <= e.L)))
                for s_ in (1, 10, 60):
                    w = np.searchsorted(x[:, 0], d["sec"] + s_, side="right") - 1
                    d[f"moneta_{s_}"] = x[w, 1] / e.L - 1
                if bt is not None and len(bt):
                    B = lambda q: bt[max(np.searchsorted(bt[:, 0], q, side="right") - 1, 0), 2]
                    for s_ in (1, 10, 60):
                        d[f"b_{s_}"] = B(d["sec"] + s_) / B(299) - 1
        if r.tipo in ("limite", "apertura"):
            x = _tratto(M[r.s]["base"], r.u)
            d["u_letta"] = x is not None and len(x) > 0
            if d["u_letta"]:
                m = x[(x[:, 0] >= 0) & (x[:, 0] < 300)]
                usd = m[:, 1] * m[:, 2]
                k = np.flatnonzero((m[:, 1] > r.px) & (m[:, 3] == 0)) if r.tipo == "limite" else np.arange(len(m))
                d["u_usd"] = usd[k].sum()
        R.append(d)
    R = pd.DataFrame(R)
    R.to_csv(QUI / "prova348_risultato_2027-01-01_scambi.csv", index=False, float_format="%.6g")
    out = {}
    gruppi = [(k, x) for k, x in R.groupby("strato")] + [("tutte le sottili del 2026 (sotto lo 0,5%)", R[(R.passa > -.005) & (R.anno == 2026)])]
    for k, x in gruppi:
        y = x[x.letto]
        q = lambda a: [round(float(b), 1) for b in a.quantile([0, .1, .25, .5, .75])]
        w = x[x.u_letta == True]
        out[k] = dict(n=len(x), lette=len(y), passate_con_venditori=int(y.sec.notna().sum()), piene_ultimi_in_coda=int(y.pieno.notna().sum()), piene_dieci_volte=int(y.pieno10.notna().sum()), usd_sotto=q(y.usd_sotto), volte_ordine=q(y.usd_sotto / y.valore), ordine=q(y.valore),
                      secondo=q(y.sec), entro_10s=int((y.sec < 10).sum()), secondi_sotto=[round(float(b), 2) for b in y.secondi_sotto.quantile([.1, .5])], moneta={s_: round(float(y[f"moneta_{s_}"].mean() * 100), 2) for s_ in (1, 10, 60)},
                      copertura={s_: round(float(y[f"b_{s_}"].mean() * 100), 3) for s_ in (1, 10, 60)}, quota_media=round(float(y.quota.mean() * 100), 3), quota_media_piene10=round(float(y.quota[y.pieno10.notna()].mean() * 100), 3), somma_quote=round(float(x.quota.sum()), 3),
                      somma_piene10=round(float(y.quota[y.pieno10.notna()].sum()), 3), somma_piene=round(float(y.quota[y.pieno.notna()].sum()), 3),
                      uscite=dict(lette=len(w), piene=int((w.u_usd >= w.valore).sum()), dieci=int((w.u_usd >= 10 * w.valore).sum()), volte=q(w.u_usd / w.valore) if len(w) else None))
        print(k, json.dumps(out[k]), flush=True)
    ops = pd.read_pickle(SC / "ops.pkl")
    e2 = ev.reset_index()[["s", "t", "l", "L"]].rename(columns={"L": "Le"})
    o = ops.merge(e2, on=["s", "t"])
    o["passa"] = o.l / o.Le - 1
    for a in (2025, 2026):
        x = o[o.anno == a]
        st = pd.cut(-x.passa, [0, .001, .002, .003, .005, .01, .02, .05, 1])
        g = x.groupby(st, observed=True).quota.agg(["size", "sum", "mean"]).round(4)
        print(a, g.to_string(), flush=True)
        out[f"profondità {a}"] = {str(k): v for k, v in g.to_dict("index").items()}
    x = o[(o.anno == 2026) & (o.passa > -.005)].sort_values("quota")
    print("sottili 2026: somma", round(x.quota.sum(), 3), "vinte", round((x.quota > 0).mean(), 3), "peggiori", x[["s", "quota"]].head(5).round(3).values.tolist(), "migliori", x[["s", "quota"]].tail(5).round(3).values.tolist())
    (QUI / "prova348_risultato_2027-01-01_esito_scambi.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n")


def annunci():
    """Entrate dopo un avviso di chiusura di Binance (catalogo «Delisting»), vicine alla fine del contratto, o dopo un attacco (elenco di DefiLlama). Solo per spiegare, non è una regola."""
    import re
    H = {"User-Agent": "Mozilla/5.0"}
    f = SC / "avvisi.json"
    if not f.exists():
        A = []
        for pg in range(1, 40):
            r = urllib.request.Request(f"https://www.binance.com/bapi/composite/v1/public/cms/article/list/query?type=1&catalogId=161&pageNo={pg}&pageSize=20", headers=H)
            x = json.loads(urllib.request.urlopen(r, timeout=40).read())["data"]["catalogs"][0]["articles"]
            A += [(a["releaseDate"], a["title"]) for a in x]
            if not x or x[-1]["releaseDate"] < 1733000000000:
                break
            time.sleep(.3)
        f.write_text(json.dumps(A))
    A = json.loads(f.read_text())
    h = SC / "attacchi.json"
    if not h.exists():
        h.write_bytes(urllib.request.urlopen(urllib.request.Request("https://api.llama.fi/hacks", headers=H), timeout=60).read())
    att = [a for a in json.loads(h.read_text()) if a["date"] and a["date"] >= 1735600000]
    print("avvisi", len(A), pd.Timestamp(min(a for a, _ in A), unit="ms"), "| attacchi 2025-2026", len(att))
    M = json.loads((SC / "meta.json").read_text())
    d = pd.read_pickle(SC / "ops.pkl")
    d["ts"] = (G0 * M5 + d.t) * 300
    nome = lambda s: re.sub(r"^(1000000|1000)", "", M[s]["base"][:-4])
    parole = [(a / 1000, set(re.findall(r"[A-Z0-9]{1,15}", t)), t) for a, t in A]
    av, fine, attacco = [], [], []
    for o in d.itertuples():
        n = nome(o.s)
        tocca = [(o.ts - a, t) for a, w, t in parole if 0 <= o.ts - a <= 30 * 86400 and (n in w or M[o.s]["base"] in w or n + "USDT" in w or n + "USDC" in w)]
        av.append(min(tocca)[0] / 3600 if tocca else np.nan)
        u = M[o.s]["hi"]
        fine.append((u - o.t) / M5 if u < N - 1 and M[o.s]["lo"] <= o.t else np.nan)
        x = [(o.ts - a["date"]) / 3600 for a in att if -24 * 3600 <= o.ts - a["date"] <= 4 * 86400 and (re.sub(r"[^A-Z0-9]", "", a["name"].upper()) == n or (len(n) > 3 and n in re.sub(r"[^A-Z0-9 ]", "", a["name"].upper()).split()))]
        attacco.append(min(x) if x else np.nan)
    d["avviso_h"], d["fine_g"], d["attacco_h"] = av, fine, attacco
    out = dict(totale=float(d.quota.sum()))
    for k, m in (("entro 24 ore da un avviso di chiusura", d.avviso_h <= 24), ("da 1 a 30 giorni dopo un avviso", (d.avviso_h > 24)), ("negli ultimi 30 giorni del contratto (fra i file letti)", d.fine_g <= 30), ("entro 4 giorni da un attacco noto", d.attacco_h.notna())):
        x = d[m.fillna(False)]
        out[k] = dict(n=len(x), somma=round(float(x.quota.sum()), 3), media_posizione=round(float((x.netto / x.valore).mean()), 4) if len(x) else None, vinte=round(float((x.netto > 0).mean()), 2) if len(x) else None, casi=[(a, gtesto(g), round(b, 3)) for a, g, b in zip(x.s, x.g, x.quota)][:14])
        print(k, out[k], flush=True)
    for r in d.nsmallest(12, "quota").itertuples():
        print("peggiore", r.s, pd.Timestamp(r.ts, unit="s"), round(r.quota, 3), "avviso ore", r.avviso_h, "attacco ore", r.attacco_h, "giorni alla fine dei file", r.fine_g)
    (QUI / "prova348_risultato_2027-01-01_esito_annunci.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n")


def stop():
    """Lo stop del conto del bot (−35% dal massimo, `demo_binance.py:116`) il 10 ottobre 2025: il conto chiude al minuto in cui scatta, riparte il lunedì dopo."""
    z = carica()
    ev = pd.read_pickle(SC / "ev_C.pkl")
    a, b = (GO - G0) * M5 + 186, (20374 - G0) * M5                       # dalle 15:30 del 10 ottobre al lunedì 13
    eq, d, _ = z["conto"](ev[(ev.t < a) | (ev.t >= b)])
    out = {}
    for perdita in (.35, .401, .466, .515):
        e2 = eq.copy()
        k = GO - G0 + 1
        e2[k:] *= 1 - perdita
        out[f"{perdita:.1%}"] = corto(z, e2, d)
        print("uscita a", perdita, out[f"{perdita:.1%}"], flush=True)
    (QUI / "prova348_risultato_2027-01-01_esito_stop.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n")


def avanti():
    """Casi al mese e mesi necessari. Il vantaggio per operazione (sulla posizione, netto) si ricampiona a giorni interi, perché le entrate dello stesso giorno si muovono insieme."""
    c = pd.read_pickle(SC / "ops.pkl")
    s = pd.read_csv(RADICE / "research/programma7/risultati_trecentoquarantottesima/operazioni_C.csv.gz")
    s["g"] = s.giorno
    for x in (c, s):
        x["r"] = x.netto / x.valore
        x["mese"] = pd.to_datetime(x.g * 86400, unit="s").dt.strftime("%Y-%m")
        x["anno"] = pd.to_datetime(x.g * 86400, unit="s").dt.year
    t = pd.concat([s[["g", "r", "mese", "anno"]], c[["g", "r", "mese", "anno"]]])
    out = {"per_anno": {int(a): dict(casi=len(x), al_mese=round(len(x) / 12, 1), giorni_con_entrate=int(x.g.nunique()), media=round(float(x.r.mean()), 4), dev=round(float(x.r.std()), 4)) for a, x in t.groupby("anno")}}
    print(out["per_anno"])
    m = c.groupby("mese").size().reindex([str(q) for q in pd.period_range("2025-01", "2026-12", freq="M")]).fillna(0)
    out["casi_al_mese_2025_2026"] = m.astype(int).to_dict()
    print(out["casi_al_mese_2025_2026"])
    rng = np.random.default_rng(348)
    g26 = c[c.anno == 2026].groupby("g").r.agg(["sum", "size"])
    g = c.groupby("g").r.agg(["sum", "size"])
    gm = len(g26) / 12                                                      # giorni con entrate al mese
    print("giorni con entrate al mese nel 2026", round(gm, 1))
    for nome, base, med in (("2025-2026", g, c.r.mean()),):
        v, n = base["sum"].to_numpy(), base["size"].to_numpy()
        err = {}
        for mesi in (1, 2, 3, 4, 6, 9, 12, 18, 24, 36):
            k = max(int(round(gm * mesi)), 2)
            i = rng.integers(0, len(v), (20000, k))
            mm = v[i].sum(1) / n[i].sum(1)
            zero = mm - med                                                 # stesso rumore, vantaggio nullo
            soglia_fine = np.quantile(mm, .05)                              # sotto questa media il vantaggio di prima è smentito al 95%
            err[mesi] = dict(errore=round(float(mm.std()), 4), prob_media_negativa_col_vantaggio=round(float((mm < 0).mean()), 3), prob_media_negativa_senza=round(float((zero < 0).mean()), 3),
                             scopre_la_sparizione=round(float((zero < soglia_fine).mean()), 3), soglia=round(float(soglia_fine), 4))
        out["quanti mesi per la sparizione"] = err
        print(pd.DataFrame(err).T.to_string())
    # riempimenti: quota di quelli calcolati che si riempiono davvero (attesa 99%)
    from math import comb
    al = len(c[c.anno == 2026]) / 12
    rr = {}
    for vera in (.95, .90, .80):
        for mesi in (1, 2, 3, 4, 6):
            n = int(round(al * mesi))
            cd = np.cumsum([comb(n, k) * .01 ** k * .99 ** (n - k) for k in range(n + 1)])
            lim = int(np.argmax(cd >= .95)) + 1                             # mancati oltre i quali si dà l'allarme (5% di falsi)
            p = 1 - sum(comb(n, k) * (1 - vera) ** k * vera ** (n - k) for k in range(lim))
            rr[f"{vera:.0%} in {mesi} mesi"] = dict(casi=n, allarme_da=lim, prob=round(p, 2))
    out["riempimenti"] = rr
    print(rr)
    # conto: con il vantaggio del 2025-2026, quante volte un anno chiude in perdita
    eq = np.load(SC / "eq.npy")
    d = eq[1:] / eq[:-1] - 1
    w = (1 + pd.Series(d)).groupby(np.arange(len(d)) // 7).prod().to_numpy() - 1
    for mesi, k in ((3, 13), (6, 26), (12, 52)):
        i = (rng.integers(0, len(w), (20000, -(-k // 4)))[:, :, None] + np.arange(4)).reshape(20000, -1)[:, :k] % len(w)
        f = (1 + w[i]).prod(1) - 1
        out[f"conto a {mesi} mesi"] = dict(mediana=round(float(np.median(f)), 3), q10=round(float(np.quantile(f, .1)), 3), q90=round(float(np.quantile(f, .9)), 3), in_perdita=round(float((f < 0).mean()), 3))
        print(mesi, out[f"conto a {mesi} mesi"])
    (QUI / "prova348_risultato_2027-01-01_esito_avanti.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n")


def severa():
    """Da dove viene il 2026 della colonna severa: entrate perse, entrate nuove al loro posto, costo della copertura."""
    z = carica()
    b = pd.read_pickle(SC / "ops.pkl")
    _, x, _ = z["conto"](z["eventi"](0.12, severa=0.005), sc_btc=1e-3)
    _, y, _ = z["conto"](z["eventi"](0.12, severa=0.005))
    e = pd.read_pickle(SC / "ev_C.pkl")[["s", "t", "l", "L"]].rename(columns={"L": "Le"})
    out = {}
    for a in (2025, 2026):
        B, X, Y = (q[q.anno == a].set_index(["s", "t"]) for q in (b, x, y))
        perse, nuove, comuni = B.index.difference(X.index), X.index.difference(B.index), B.index.intersection(X.index)
        m = e.set_index(["s", "t"])
        sott = [(m.loc[i].l / m.loc[i].Le - 1) > -.005 for i in perse]
        out[a] = dict(base=round(B.quota.sum(), 3), severa=round(X.quota.sum(), 3), perse=len(perse), perse_sottili=int(sum(sott)), somma_perse=round(B.loc[perse].quota.sum(), 3), somma_perse_sottili=round(B.loc[perse].quota[sott].sum(), 3), nuove=len(nuove), somma_nuove=round(X.loc[nuove].quota.sum(), 3),
                      comuni=len(comuni), costo_copertura_e_altro=round(X.loc[comuni].quota.sum() - B.loc[comuni].quota.sum(), 3),
                      perse_che_pesano=[(i[0], gtesto(G0 + i[1] // M5), round(float(q), 3)) for i, q in B.loc[perse].quota.sort_values(ascending=False)[:6].items()], nuove_che_pesano=[(i[0], gtesto(G0 + i[1] // M5), round(float(q), 3)) for i, q in X.loc[nuove].quota.sort_values()[:8].items()])
        print(a, out[a], flush=True)
    (QUI / "prova348_risultato_2027-01-01_esito_severa.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n")


def misure():
    """Misure della checklist, quote più piccole, e quanto perderebbero nel momento peggiore del 10 ottobre 2025."""
    z = carica()
    ev = pd.read_pickle(SC / "ev_C.pkl")
    eq, d = np.load(SC / "eq.npy"), pd.read_pickle(SC / "ops.pkl")
    g = pd.Series(eq[1:] / eq[:-1] - 1, index=np.arange(G0, G1))
    w = z["settimane"](eq)
    b = z["btc"]()[3][M5 - 1::M5]
    k = np.zeros(N + 1)
    np.add.at(k, d.t.to_numpy(), 1)
    np.add.at(k, d.u.to_numpy() + 1, -1)
    k = np.cumsum(k)[:N]
    pic, lun, mx = np.maximum.accumulate(eq), 0, 0
    for q in eq < pic:
        lun = lun + 1 if q else 0
        mx = max(mx, lun)
    cl = {}
    for i, x in enumerate(g):
        if i >= 90:
            m = b[i - 1] / b[i - 90] - 1
            cl.setdefault("rialzo" if m > .1 else "ribasso" if m < -.1 else "laterale", []).append(x)
    out = dict(sortino=float(w.mean() * 52 / (np.sqrt((np.minimum(w, 0) ** 2).mean()) * 52 ** .5)), fattore=float(d.quota[d.quota > 0].sum() / -d.quota[d.quota < 0].sum()), netto_medio=float((d.netto / d.valore).mean()), spese_medie=float((-d.spese / d.valore).mean()), tempo=float((k > 0).mean()),
               discesa_giorni=mx, clima={a: dict(giorni=len(x), al_giorno=round(float(np.mean(x) * 100), 3)) for a, x in cl.items()}, giorni_sotto_5=int((g < -.05).sum()), funding=float((d.funding / d.cap).sum()), mesi_in_perdita=int(((1 + g).groupby(pd.to_datetime(g.index * 86400, unit="s").strftime("%Y-%m")).prod() < 1).sum()))
    print(out)
    for n, q in ((10, .05), (10, .06), (5, .10), (15, .05)):
        e, x, _ = z["conto"](ev, posti=n, quota=q, capitale=1000.0)
        out[f"{n} posti da {q:.0%}"] = corto(z, e, x)
        print(n, q, out[f"{n} posti da {q:.0%}"], flush=True)
    (QUI / "prova348_risultato_2027-01-01_esito_misure.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n")


def funding():
    """Quanto del guadagno viene dal funding incassato, operazione per operazione, e controllo di tre casi con l'interfaccia pubblica di Binance."""
    z = carica()
    ev = pd.read_pickle(SC / "ev_C.pkl")
    d = pd.read_pickle(SC / "ops.pkl")
    d["fq"] = d.funding / d.cap
    eq, x, _ = z["conto"](ev, fund=False)
    out = {"senza funding": corto(z, eq, x), "per_anno": d.groupby("anno").fq.sum().round(4).to_dict(), "operazioni_con_oltre_mezzo_punto": int((d.fq > .005).sum()), "somma_delle_10_maggiori": round(float(d.fq.nlargest(10).sum()), 3)}
    print(out)
    M = json.loads((SC / "meta.json").read_text())
    for o in d.nlargest(3, "fq").itertuples():
        a, b = (G0 * M5 + o.t) * 300_000, (G0 * M5 + o.u + 1) * 300_000
        r = urllib.request.Request(f"https://www.binance.com/fapi/v1/fundingRate?symbol={M[o.s]['base']}&startTime={a}&endTime={b}&limit=1000", headers={"User-Agent": "Mozilla/5.0"})
        v = json.loads(urllib.request.urlopen(r, timeout=40).read())
        k, t = np.load(SC / "m" / f"{o.s}.fund.npy")
        w = (k > o.t) & (k <= o.u)
        v = [q for q in v if int(q["fundingTime"]) // 300_000 - G0 * M5 > o.t]
        print(o.s, gtesto(o.g), "quota", round(o.quota, 4), "di cui funding", round(o.fq, 4), "| regolamenti", int(w.sum()), "somma tassi", round(float(t[w].sum()), 4), "| interfaccia", len(v), round(sum(float(q["fundingRate"]) for q in v), 4))
    (QUI / "prova348_risultato_2027-01-01_esito_funding.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n")


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
