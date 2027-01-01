#!/usr/bin/env python3
"""Audit della prova 348, controlli minori.  Uso: python3 audits/repro/prova348_controlli_2027-01-01.py impronte | pronti | minimo | taglio | posti
  impronte  60 file a 5 minuti della prova (a caso, seme 348) contro il CHECKSUM pubblicato da Binance
  pronti    il conto 2018-2020 a pronti rifatto con un giro scritto da zero (versione C e A)
  minimo    copertura sotto i 50 USDT: il codice salta l'operazione intera, le regole dicono di saltare la copertura
  taglio    i dati dopo un istante messi a caso non cambiano livelli ed entrate fino a quell'istante
  posti     più posti con quote più piccole
  parente severe capienza mark affollate buchi prudente apertura   (si veda la descrizione di ogni funzione; `prudente` vuole `buchi` prima)"""
import importlib.util
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

_s = importlib.util.spec_from_file_location("p348a", Path(__file__).with_name("prova348_2027-01-01.py"))
z = importlib.util.module_from_spec(_s)
_s.loader.exec_module(z)


def impronte():
    R = [json.loads(x) for x in (z.RIS / "scarico.jsonl").open()]
    k = np.random.default_rng(348).choice(len(R), 60, replace=False)
    ok = 0
    for i in k:
        r = R[i]
        u = f"https://data.binance.vision/data/futures/um/monthly/klines/{r['simbolo']}/5m/{r['simbolo']}-5m-{r['mese']}.zip.CHECKSUM"
        ok += urllib.request.urlopen(u, timeout=60).read().decode().split()[0] == r["sha256_zip"]
    print("impronte uguali", ok, "su", len(k), "| stati", pd.Series([r["stato"] for r in R]).value_counts().to_dict(), "| mese più tardo", max(r["mese"] for r in R))
    return dict(uguali=int(ok), su=len(k))


def pronti():
    from research.programma7 import trecentoquarantottesima_2018 as q
    u = json.loads((z.RIS / "controllo_2018_universo.json").read_text())
    mis = json.loads((z.RIS / "controllo_2018_misure.json").read_text())
    nomi = sorted({c for x in u.values() for c in x})
    N, M5 = q.N, 288
    out = {}
    for v in ("C", "A"):
        X, ev = z.VERS[v], []
        for s in nomi:
            A = q.cinque(s)                                      # 12 candele prima del 2018
            o, h, l, c = A
            d = np.zeros(A.shape[1], bool)
            for m, x in u.items():
                if s in x:
                    a = (pd.Timestamp(m + "-01") - pd.Timestamp("2018-01-01")).days * M5 + 12
                    d[a:a + pd.Period(m, "M").days_in_month * M5] = True
            for t in np.flatnonzero(d & np.isfinite(np.r_[np.nan, c[:-1]])):
                if not (l[t] < o[t] * (1 - X / 3)) and not (l[t] < np.nanmax(o[max(t - 24, 0):t + 1]) * (1 - X * .8)):
                    continue
                k = t // 12 * 12
                w = c[k - 12:k]
                w = w[np.isfinite(w)]
                if not len(w):
                    continue
                R, L = w[-1], w[-1] * (1 - X)
                if not (o[t] >= L and l[t] < L):
                    continue
                f = min(t + M5, A.shape[1] - 1)
                u_, tipo = None, None
                for j in range(t + 1, f + 1):
                    if o[j] >= R:
                        u_, px, tipo = j, o[j], "apertura"
                        break
                    if h[j] > R:
                        u_, px, tipo = j, R, "limite"
                        break
                if u_ is None:
                    viv = np.flatnonzero(np.isfinite(c[t:f + 1]))
                    u_ = t + viv[-1]
                    if u_ < f:
                        dd = np.flatnonzero(np.isfinite(c[f:]))
                        u_ = f + dd[0] if len(dd) else u_
                    px, tipo = c[u_], "tempo"
                ev.append((t - 12, s, u_ - 12, L, c[t], px, tipo))
        ev = pd.DataFrame(ev, columns="t s u L cl px tipo".split())
        ev["o"] = ev.cl / ev.L
        ev = ev.sort_values(["t", "o", "s"])
        # solo il conto delle operazioni e la somma dei guadagni in quota di posizione (il composto dipende dal conto giornaliero)
        ap, fermo, n, somma = [], {}, {2018: 0, 2019: 0, 2020: 0}, {2018: 0.0, 2019: 0.0, 2020: 0.0}
        for r in ev.itertuples():
            ap = [a for a in ap if a >= r.t]
            if r.t <= fermo.get(r.s, -1) or len(ap) >= 10:
                continue
            ap.append(r.u)
            fermo[r.s] = r.u + M5
            a = (pd.Timestamp("2018-01-01") + pd.Timedelta(days=int(r.t // M5))).year
            n[a] += 1
            somma[a] += r.px / r.L - 1
        so = pd.read_csv(z.RIS / f"controllo_2018_operazioni_{v}.csv.gz")
        loro = (so.px / so.L - 1).groupby(so.anno).sum().to_dict()
        out[v] = dict(entrate_mie=n, entrate_loro=so.groupby("anno").size().to_dict(), somma_mia=somma, somma_loro=loro)
        print(v, out[v], flush=True)
    return out


def minimo():
    out = {}
    for v in z.VERS:
        ev = z.ev_base(v)
        for cap in (1000.0, 750.0, 500.0):
            for X in ("codice", "regole"):
                if X == "codice":
                    eq, d, s = z.conto(ev, capitale=cap)
                else:                                              # la copertura sotto il minimo si salta, la moneta resta: due passaggi
                    e2 = ev.copy()
                    eq, d, s = conto_regole(e2, cap)
                r = z.corta(z.settimane(eq), eq) | dict(n=len(d), saltate=s["minimi"])
                out[f"{v} {cap:.0f} {X}"] = r
                print(v, cap, X, r, flush=True)
    return out


def conto_regole(ev, cap):
    """Come `conto`, ma sotto i 50 USDT di Bitcoin la moneta si compra lo stesso, senza copertura."""
    testo = Path(z.__file__).read_text()
    vecchio = 'if q * r.L < f.get("valore_minimo", 5.0) or (copri and not intera and qb * r.b0 < 50):'
    assert vecchio in testo
    testo = testo.replace(vecchio, 'qb = 0.0 if qb * r.b0 < 50 else qb\n        if q * r.L < f.get("valore_minimo", 5.0):')
    sp = {"__name__": "x", "__file__": z.__file__}
    exec(compile(testo, "x", "exec"), sp)
    return sp["conto"](ev, capitale=cap)


def taglio():
    """Per 40 monete e 3 istanti: candele dopo l'istante sostituite con numeri a caso; livelli ed entrate fino all'istante devono restare uguali."""
    rng = np.random.default_rng(348)
    nomi = list(z.meta())
    sc = rng.choice(len(nomi), 40, replace=False)
    div = tot = 0
    vera, vB, vL = z.moneta, z.btc().copy(), np.load
    hB = np.load(z.CACHE / "btc_ore.npy")
    for T in (100_000, 220_000, 350_000):
        for i in sc:
            c = nomi[i]
            e0 = z.eventi(0.05, colonne=[c])
            A, H = vera(c)
            A, H = A.copy(), H.copy()
            fa = rng.uniform(.3, 2, N_ := A.shape[1] - T)
            A[:, T:] = A[:, T:] * fa
            h0 = T // 12 + 24                                       # prima ora che contiene l'istante
            H[:, h0:] *= rng.uniform(.3, 2, H.shape[1] - h0)
            B = vB.copy()
            B[:, T:] *= rng.uniform(.5, 1.5, N_)
            hb = hB.copy()
            hb[:, h0:] *= rng.uniform(.5, 1.5, hb.shape[1] - h0)
            z._BTC = B
            z.moneta = lambda _c, A=A, H=H: (A, H)
            np.load = lambda f, *a, **k: hb if str(f).endswith("btc_ore.npy") else vL(f, *a, **k)
            e1 = z.eventi(0.05, colonne=[c])
            z._BTC, z.moneta, np.load = vB, vera, vL
            a, b = e0[e0.t < T], e1[e1.t < T]
            tot += len(a)
            div += len(set(zip(a.t, a.L.round(12))) ^ set(zip(b.t, b.L.round(12))))
            chi, chb = a[a.u < T], b[b.u < T]
            div += len(set(zip(chi.t, chi.u, chi.px.round(12))) ^ set(zip(chb.t, chb.u, chb.px.round(12))))
    print("entrate prima del taglio", tot, "diverse", div)
    return dict(entrate=tot, diverse=div)


def posti():
    out = {}
    for v in z.VERS:
        ev = z.ev_base(v)
        for n, q in ((10, .10), (20, .05), (30, .033), (50, .02), (50, .04)):
            eq, d, s = z.conto(ev, posti=n, quota=q, intera=True)
            r = z.corta(z.settimane(eq), eq) | dict(n=len(d))
            out[f"{v} {n} posti da {q:.1%}"] = r
            print(v, n, q, r, flush=True)
    return out


def parente():
    """Quanto la prova 314 (B mediana di 100 monete, C Bitcoin; solo i file dello sviluppo) e la 305 sono la stessa cosa della 348: entrate in comune e correlazione delle settimane."""
    P = z.RADICE / "research/programma7"
    out = {}
    for v in z.VERS:
        d = pd.read_csv(z.RIS / f"operazioni_{v}.csv.gz")
        w = pd.read_csv(z.RIS / f"settimane_{v}.csv.gz").set_index("lunedi").netto
        for nome, f, cart in (("314 B", "B", "risultati_trecentoquattordicesima"), ("314 C", "C", "risultati_trecentoquattordicesima")):
            o = pd.read_csv(P / cart / f"operazioni_{f}.csv.gz")
            assert pd.to_datetime(o.entrata_utc_minuto.max() * 60, unit="s") < pd.Timestamp("2025-01-01")
            chi = {}
            for s, m in zip(o.moneta, o.entrata_utc_minuto):
                chi.setdefault(s, []).append(m)
            mm = (d.t + z.G0 * 288) * 5
            dentro = np.array([any(abs(m - a) <= 30 for a in chi.get(s.split("_prima")[0], [])) for s, m in zip(d.s, mm)])
            x = pd.read_csv(P / cart / f"settimane_{f}.csv.gz")
            x = x.set_index(x.columns[0]).iloc[:, 0]
            if not np.issubdtype(x.index.dtype, np.number):
                x.index = (pd.to_datetime(x.index) - pd.Timestamp("1970-01-01")).days
            k = w.index.intersection(x.index)
            out[f"{v} con {nome}"] = dict(entrate=len(d), in_comune_entro_30_minuti=int(dentro.sum()), quota_del_guadagno_in_comune=float(d.quota_netto[dentro].sum() / d.quota_netto.sum()),
                                          correlazione_settimane=float(w[k].corr(x[k])), settimane=len(k))
            print(v, nome, out[f"{v} con {nome}"], flush=True)
    return out


def severe():
    """Passaggio minimo sotto il livello d'entrata e sopra quello d'uscita; uscita solo a tempo; stop del conto."""
    out = {}
    for v, X in z.VERS.items():
        ev = z.ev_base(v)
        pr = ev.l / ev.L - 1
        for s in (0.001, 0.002, 0.005, 0.01):
            eq, d, _ = z.conto(ev[pr < -s])
            out[f"{v} entrata oltre {s:.1%}"] = z.corta(z.settimane(eq), eq) | dict(n=len(d))
            print(v, "entrata", s, out[f"{v} entrata oltre {s:.1%}"], flush=True)
        for s in (0.001, 0.002, 0.005):
            e2 = eventi_uscita(X, s)
            eq, d, _ = z.conto(e2)
            out[f"{v} uscita oltre {s:.1%}"] = z.corta(z.settimane(eq), eq) | dict(n=len(d))
            print(v, "uscita", s, out[f"{v} uscita oltre {s:.1%}"], flush=True)
        e3 = eventi_uscita(X, 99.0)
        eq, d, _ = z.conto(e3)
        out[f"{v} solo uscita a 24 ore"] = z.corta(z.settimane(eq), eq) | dict(n=len(d))
        print(v, "solo 24 ore", out[f"{v} solo uscita a 24 ore"], flush=True)
    return out


def eventi_uscita(X, s):
    testo = Path(z.__file__).read_text()
    a = "tocca = (hh > lv) | sopra"
    assert a in testo
    testo = testo.replace(a, f"sopra = oo >= lv * (1 + {s}) if {s} > 1 else sopra\n                tocca = (hh > lv * (1 + {s})) | sopra")
    sp = {"__name__": "x", "__file__": z.__file__}
    exec(compile(testo, "x", "exec"), sp)
    return sp["eventi"](X)


def capienza():
    """Dal campione e dalle candele affollate: per che ordine i venditori sotto il livello valgono almeno dieci volte l'ordine."""
    x = pd.read_csv(Path(__file__).with_name("prova348_2027-01-01_scambi.csv"))
    x = x[x.letto & (x.strato == "caso")]
    out = {}
    for v, y in x.groupby("v"):
        out[v] = {f"{o} USDT": dict(una_volta=float((y.usd_venduti_sotto >= o).mean()), dieci_volte=float((y.usd_venduti_sotto >= 10 * o).mean())) for o in (100, 1000, 3000, 5000, 10000, 30000)}
        print(v, out[v])
    return out


def mark():
    """C e A nei giorni peggiori col prezzo mark da 1 minuto (è quello che decide la liquidazione)."""
    import io
    import urllib.error
    import zipfile
    B = "https://data.binance.vision/data/futures/um/"
    out = {}

    def candele(base, giorno):
        for u in (f"daily/markPriceKlines/{base}/1m/{base}-1m-{giorno}.zip", f"monthly/markPriceKlines/{base}/1m/{base}-1m-{giorno[:7]}.zip"):
            try:
                b = urllib.request.urlopen(B + u, timeout=90).read()
            except urllib.error.HTTPError:
                continue
            zz = zipfile.ZipFile(io.BytesIO(b))
            d = pd.read_csv(zz.open(zz.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4], low_memory=False)
            d = d[pd.to_numeric(d[0], errors="coerce").notna()].astype(float)
            i = (d[0].to_numpy() // 60000 - (pd.Timestamp(giorno) - pd.Timestamp("1970-01-01")).days * 1440).astype(int)
            k = (i >= 0) & (i < 1440)
            a = np.full((4, 1440), np.nan)
            a[:, i[k]] = d.loc[k, [1, 2, 3, 4]].to_numpy().T
            if np.isfinite(a[3]).any():
                return a
        return None

    for v, giorni in (("C", ("2021-05-19", "2021-04-18", "2021-09-07", "2024-01-03", "2023-06-10")), ("A", ("2021-05-19", "2021-04-18"))):
        eq, d, _ = z.conto(z.ev_base(v))
        pic = np.maximum.accumulate(eq)
        mn = pd.read_pickle(z.CACHE / f"min_{v}.pkl")[["s", "t", "me"]]
        d = d.drop(columns="me").merge(mn, on=["s", "t"])
        for g in giorni:
            gg = (pd.Timestamp(g) - pd.Timestamp("1970-01-01")).days - z.G0
            b = candele("BTCUSDT", g)
            su = d[(d.t // 288 <= gg) & (d.u // 288 >= gg)]
            mi, ch, manca = np.zeros(1440), np.zeros(1440), 0
            for o in su.itertuples():
                A = candele(z.meta()[o.s]["base"], g)
                if A is None:
                    manca += 1
                    continue
                i0, i1 = max(o.t * 5 + o.me - gg * 1440, 0), min(o.u * 5 + 4 - gg * 1440, 1439)
                sl = slice(i0, i1 + 1)
                parte = 0.0
                if o.t // 288 < gg:
                    parte = o.q * (z.prezzo(o.s, gg * 288 - 1) - o.L) - o.qb * (z.prezzo("BTCUSDT", gg * 288 - 1) - o.b0)
                cl = pd.Series(A[3]).ffill().bfill().to_numpy()
                lo = pd.Series(A[2]).ffill().bfill().to_numpy()
                mi[sl] += o.q * (lo[sl] - o.L) - o.qb * (b[1][sl] - o.b0) - parte
                ch[sl] += o.q * (cl[sl] - o.L) - o.qb * (b[3][sl] - o.b0) - parte
                if i1 < 1439:
                    fin = o.q * (o.px - o.L) - o.qb * (o.bx - o.b0) + o.spese - parte
                    mi[i1 + 1:] += fin
                    ch[i1 + 1:] += fin
            r = dict(posizioni=len(su), senza_mark=manca, minimo_dal_conto_di_mezzanotte=float(mi.min() / eq[gg]), chiusure_dei_minuti=float(ch.min() / eq[gg]),
                     dal_massimo_del_conto_minimi=float((eq[gg] + mi.min()) / pic[gg] - 1), dal_massimo_chiusure=float((eq[gg] + ch.min()) / pic[gg] - 1), a_fine_giornata=float(eq[gg + 1] / eq[gg] - 1))
            out[f"{v} {g}"] = r
            print(v, g, {a: (round(x, 3) if isinstance(x, float) else x) for a, x in r.items()}, flush=True)
    return out


def affollate():
    """Quanto del guadagno viene dalle candele con più di 10 riempimenti possibili, e il conto senza quelle candele; copertura in ritardo di una candela intera."""
    out = {}
    for v in z.VERS:
        ev = z.ev_base(v)
        d = pd.read_csv(z.RIS / f"operazioni_{v}.csv.gz")
        fermo, lib = {}, []
        for x in ev.sort_values("t").itertuples():
            if x.t > fermo.get(x.s, -1):
                fermo[x.s] = x.u + 288
                lib.append(x.t)
        n = pd.Series(lib).value_counts()
        piene = set(n.index[n > 10])
        k = d.t.isin(piene)
        eq, d2, _ = z.conto(ev[~ev.t.isin(piene)])
        o = dict(candele=len(piene), entrate=int(k.sum()), quota_del_guadagno=float(d.quota_netto[k].sum() / d.quota_netto.sum()), senza_quelle_candele=z.corta(z.settimane(eq), eq) | dict(n=len(d2)))
        e = ev.copy()
        bc = z.btc()[3]
        e["b0"] = bc[np.minimum(e.t + 1, z.N - 1)]
        e["bx"] = bc[np.minimum(e.u + 1, z.N - 1)]
        eq, d3, _ = z.conto(e)
        o["copertura_cinque_minuti_dopo"] = z.corta(z.settimane(eq), eq)
        o["entrate_con_bitcoin_sopra_100000"] = int((d.t.map(lambda t: bc[t]) > 100_000).sum())
        out[v] = o
        print(v, o, flush=True)
    return out


def riempito(q, pan, u):
    """Mese -> le 50 monete, contando anche quelle già quotate a cui mancano fino a 10 giorni su 30 nell'archivio (media sui giorni presenti); solo i mesi che cambiano."""
    V, t0, nomi = pan["quote_volume"], int(pan["t0"]), list(pan["simboli"])
    fuori = q.FUORI | set(pan.get("non_monete") or {})
    ok = np.array([q.sc.simbolo_base(n, pan.get("rilanci"))[0] not in fuori for n in nomi])
    out = {}
    for m, x in u.items():
        i = (pd.Timestamp(m + "-01") - pd.Timestamp("1970-01-01")).days - t0
        W = V[i - 30:i]
        b = np.isfinite(W) & (W > 0)
        n = b.sum(0)
        prima = (np.nan_to_num(V[:i - 29]) > 0).any(0)
        J = np.flatnonzero(ok & ((n == 30) | (prima & (n >= 20))))
        med = np.where(b[:, J], W[:, J], 0).sum(0) / n[J]
        mio = [nomi[j] for j in J[np.argsort(-med, kind="stable")][:50]]
        if set(mio) - set(x):
            out[m] = mio
    return out


def buchi():
    """Le monete escluse dall'universo di marzo e maggio 2022 (e giugno 2023) solo perché l'archivio di Binance non ha il 26-28 febbraio e l'1-2 aprile 2022: l'universo rifatto con la media sui giorni
    presenti (moneta già quotata prima, almeno 20 giorni su 30), candele a 5 minuti scaricate dall'archivio, tutto il resto come la prova."""
    import io
    import shutil
    import zipfile
    from research.programma7 import trecentoquarantottesima as q
    from research.src import vault
    pan = vault.pannello_sviluppo()
    u = json.loads((z.RIS / "universo.json").read_text())
    nuovo = riempito(q, pan, u)
    u2 = dict(u) | nuovo
    C2 = z.CACHE.parent / "a348b"
    (C2 / "m").mkdir(parents=True, exist_ok=True)
    for f in ("btc5.npy", "btc_ore.npy"):
        shutil.copy(z.CACHE / f, C2 / f)
    M = dict(z.meta())
    agg = {}
    for m, x in nuovo.items():
        for c in x:
            if c not in u[m]:
                agg.setdefault(c, set()).update({m, str(pd.Period(m, "M") + 1)})
    hB = np.load(z.CACHE / "btc_ore.npy")
    for c in list(M):
        for e in (".npy", ".ore.npy", ".fund.npy"):
            d = C2 / "m" / f"{c}{e}"
            if not d.exists():
                d.symlink_to(z.CACHE / "m" / f"{c}{e}")
    d = C2 / "m" / "BTCUSDT.fund.npy"
    if not d.exists():
        d.symlink_to(z.CACHE / "m" / "BTCUSDT.fund.npy")
    for c, mesi in sorted(agg.items()):
        base, dal, al = q.sc.simbolo_base(c, pan.get("rilanci"))
        A = z.moneta(c)[0] if c in M else np.full((4, z.N), np.nan)
        for m in sorted(mesi):
            try:
                b = urllib.request.urlopen(f"https://data.binance.vision/data/futures/um/monthly/klines/{base}/5m/{base}-5m-{m}.zip", timeout=60).read()
            except urllib.error.HTTPError as e:
                print("manca", base, m, e.code)
                continue
            zz = zipfile.ZipFile(io.BytesIO(b))
            k = pd.read_csv(zz.open(zz.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4], low_memory=False)
            k = k[pd.to_numeric(k[0], errors="coerce").notna()].astype(float)
            i = (k[0].to_numpy() // 300_000).astype(np.int64) - z.G0 * 288
            g = (i >= 0) & (i < z.N)
            A[:, i[g]] = k.loc[g, [1, 2, 3, 4]].to_numpy().T
        if al is not None:
            A[:, max(0, min(z.N, (al - z.G0) * 288)):] = np.nan
        H = q.ore(c)
        h5 = A[3][11::12]                                            # chiusura di ogni ora dalle candele a 5 minuti
        manca = ~np.isfinite(H[3][24:]) & np.isfinite(h5)
        H[3][24:][manca] = h5[manca]
        k = np.flatnonzero(np.isfinite(A[3]))
        lo, hi = int(k[0]), int(k[-1]) + 1
        for e in (".npy", ".ore.npy", ".fund.npy"):
            (C2 / "m" / f"{c}{e}").unlink(missing_ok=True)
        np.save(C2 / "m" / f"{c}.npy", A[:, lo:hi])
        np.save(C2 / "m" / f"{c}.ore.npy", H)
        a = q.sc._regolamenti(base, api=False)[0]
        kk, ta = a["ts"].to_numpy(np.int64) // 300_000 - z.G0 * 288, a["tasso"].to_numpy(float)
        ok = (kk >= 0) & (kk < z.N)
        np.save(C2 / "m" / f"{c}.fund.npy", np.vstack([kk[ok], ta[ok]]))
        M[c] = dict(base=base, lo=lo, hi=hi, universo=[])
        print(c, "ultima candela", pd.Timestamp((z.G0 * 288 + hi - 1) * 300, unit="s"), "ore prese dai 5 minuti", int(manca.sum()), flush=True)
    for c in M:
        M[c]["universo"] = [m for m, x in u2.items() if c in x]
    (C2 / "meta.json").write_text(json.dumps(M))
    vecchia = z.CACHE
    out = {}
    for v, X in z.VERS.items():
        z.CACHE, z.META = C2, M
        z._F.clear(), z._SEG.clear()
        ev = z.eventi(X)
        ev.to_pickle(C2 / f"ev_{v}.pkl")
        eq, d, sal = z.conto(ev)
        w = z.settimane(eq)
        nuove = set(agg)
        mesi = pd.to_datetime(d.g * 86400, unit="s").dt.strftime("%Y-%m")
        k = np.array([c in agg and m in nuovo and c not in u[m] for c, m in zip(d.s, mesi)])
        y = d[k].assign(giorno=pd.to_datetime((z.G0 * 288 + d[k].t) * 300, unit="s").astype(str))
        r = z.corta(w, eq) | dict(n=len(d), entrate_delle_escluse=int(k.sum()), somma_escluse=float(y.quota.sum()),
                                  luna=y[y.s == "LUNAUSDT"][["giorno", "L", "px", "tipo", "quota"]].round(5).values.tolist(), peggiori=y.nsmallest(6, "quota")[["s", "giorno", "quota"]].round(4).values.tolist())
        out[v] = r
        print(v, r, flush=True)
        z.CACHE, z.META = vecchia, None
        z._F.clear(), z._SEG.clear()
    return out


def prudente():
    """Tutte le ipotesi severe insieme, sull'universo riempito: entrata solo oltre lo 0,1%, uscita oltre lo 0,2%, 0,05% sugli ordini limite, scarto della copertura 0,10%; poi con posizione fissa da 100 USDT."""
    C2, vecchia = z.CACHE.parent / "a348b", z.CACHE
    out = {}
    for v, X in z.VERS.items():
        z.CACHE, z.META = C2, json.loads((C2 / "meta.json").read_text())
        z._F.clear(), z._SEG.clear()
        testo = Path(z.__file__).read_text().replace("tocca = (hh > lv) | sopra", "tocca = (hh > lv * 1.002) | sopra")
        sp = {"__name__": "x", "__file__": z.__file__}
        exec(compile(testo, "x", "exec"), sp)
        sp["CACHE"], sp["META"] = C2, z.META
        ev = sp["eventi"](X)
        ev = ev[ev.l < ev.L * 0.999]
        for nome, k in (("composto", {}), ("fisso 100 USDT", dict(fisso=100.0))):
            eq, d, _ = z.conto(ev, lim_in=5e-4, lim_out=5e-4, sc_btc=1e-3, **k)
            out[f"{v} {nome}"] = z.corta(z.settimane(eq, bool(k)), eq) | dict(n=len(d))
            print(v, nome, out[f"{v} {nome}"], flush=True)
        z.CACHE, z.META = vecchia, None
        z._F.clear(), z._SEG.clear()
    return out


def apertura():
    """Quanto spesso il criterio del periodo chiuso (2025 e 2026 positivi, Sharpe almeno 0,5) direbbe «sì» con il vantaggio del 2022-2024 intero, a metà, nullo (blocchi di 4 settimane)."""
    out = {}
    rng = np.random.default_rng(348)
    for v in z.VERS:
        w = pd.read_csv(z.RIS / f"settimane_{v}.csv.gz").set_index("lunedi").netto
        x = w[z.anno(w.index) >= 2022].to_numpy()
        for nome, q in (("intero", 1.0), ("a metà", 0.5), ("nullo", 0.0)):
            y = x - x.mean() * (1 - q)
            si = 0
            for _ in range(5000):
                i = (rng.integers(0, len(y), 26)[:, None] + np.arange(4)).ravel() % len(y)
                k = y[i]
                si += (1 + k[:52]).prod() > 1 and (1 + k[52:]).prod() > 1 and k.mean() / k.std(ddof=1) * 52 ** .5 >= .5
            out[f"{v} {nome}"] = si / 5000
    print(out)
    return out


if __name__ == "__main__":
    z.scrivi("controlli_" + sys.argv[1], globals()[sys.argv[1]]())
