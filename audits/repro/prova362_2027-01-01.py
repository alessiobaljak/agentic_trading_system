"""Audit della prova 362 (quota del volume su Coinbase), 1° gennaio 2027. Motore e segnale scritti da zero, **solo 2021-2024**.

    python3 -m audits.repro.prova362_2027-01-01 …   non si può (nome con i trattini): si lancia dalla radice con
    python3 audits/repro/prova362_2027-01-01.py <cartella temporanea> <comando>

Comandi: `prepara` (pannello, funding e ore dei lettori in <cartella>/base.pkl; vuole le candele di Coinbase riscaricate in <cartella>/cb),
`motore` (le tre versioni contro i file della prova), `sensi`, `lati`, `concentra`, `unfi`, `liquida`, `fermata` (leva e stop), `sotto_meta` (al minuto), `dati`, `fonte`, `disturbo`, `perche`, `clima`, `altri_nomi`, `finto`.
I margini di Binance di oggi vanno in <cartella>/web/brackets.json (https://www.binance.com/bapi/futures/v1/friendly/future/common/brackets). Esiti: `prova362_2027-01-01_esito.txt`.
Il conto è per cassa: cassa + quantità x prezzo, mai somma di guadagni come nel programma della prova.
"""
from __future__ import annotations

import json
import pickle
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

RADICE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RADICE))
RIS = RADICE / "research/programma7/risultati_trecentosessantaduesima"
EP = date(1970, 1, 1)
LUN0, LUNF = (date(2021, 1, 4) - EP).days, (date(2024, 12, 30) - EP).days
MIN = {"BTCUSDT": 50.0, "ETHUSDT": 20.0, "BCHUSDT": 20.0, "LTCUSDT": 20.0, "ETCUSDT": 20.0, "LINKUSDT": 20.0}


def sigla(n):
    s = n.split("_prima_del_")[0]
    s = s[:-4] if s.endswith("USDT") else s
    for p, k in (("1000000", 1e6), ("1000", 1e3), ("1M", 1e6)):
        if s.startswith(p) and s[len(p):len(p) + 1].isalpha():
            return s[len(p):], k
    return s, 1.0


def prepara(D):
    from research.src import lettori as le
    p = le.giornaliere()
    nomi, t0, (T, N) = p["simboli"], int(p["t0"]), p["close"].shape
    fund, ora1, mancano = np.zeros((T, N)), np.full((T, N), np.nan), []
    ore_tutte = {}
    for j, n in enumerate(nomi):
        if not (D / "cb" / f"{sigla(n)[0]}.csv").exists() or len((D / "cb" / f"{sigla(n)[0]}.csv").read_text().splitlines()) < 2:
            continue
        o = le.ore(n)
        ore_tutte[n] = o
        apre, chiude = o["open"].to_dict(), o["close"].to_dict()
        for i in range(T):
            if (i + t0 + 3) % 7 == 0:
                ora1[i, j] = apre.get((i + t0) * 24 + 1, np.nan)
        try:
            f = le.funding(n)
        except le.DatoMancante:
            mancano.append(n)
            continue
        ultimo = None
        for ts, tasso in zip(f["ts"], f["tasso"]):
            minuto = round(ts / 60000)
            h = minuto // 60
            px = apre.get(h)
            if px is None or px != px:
                k = h - 1
                while k not in chiude and k > h - 24 * 400:
                    k -= 1
                px = chiude.get(k, np.nan)
            g = minuto // 1440 - (1 if minuto % 1440 == 0 else 0) - t0      # la mezzanotte è del giorno che finisce
            if 0 <= g < T and px == px:
                fund[g, j] += tasso * px
    f = json.loads((RADICE / "research/src/minimi_binance.json").read_text())["filtri"]
    passo = np.array([f.get(n.split("_prima_del_")[0], {}).get("passo", 0.0) for n in nomi])
    mini = np.array([MIN.get(n, f.get(n.split("_prima_del_")[0], {}).get("valore_minimo", 5.0)) for n in nomi])
    b = {"nomi": nomi, "t0": t0, "O": p["open"], "H": p["high"], "L": p["low"], "C": p["close"], "V": np.nan_to_num(p["quote_volume"]),
         "fund": fund, "ora1": ora1, "passo": passo, "mini": mini, "fd": p["funding"], "stim": p["funding_stimato"]}
    pickle.dump(b, open(D / "base.pkl", "wb"))
    pickle.dump(ore_tutte, open(D / "ore.pkl", "wb"))
    print("senza funding:", mancano, "| monete con Coinbase:", len(ore_tutte))


class Base:
    def __init__(self, D, cb="cb"):
        self.__dict__.update(pickle.load(open(D / "base.pkl", "rb")))
        self.D = D
        T, N = self.C.shape
        self.T, self.N = T, N
        self.viva = np.isfinite(self.C) & (self.V > 0)
        self.fund = np.where(self.viva, self.fund, 0.0)
        self.ult = np.array([np.flatnonzero(self.viva[:, j]).max() if self.viva[:, j].any() else -1 for j in range(N)])
        self.btc = self.nomi.index("BTCUSDT")
        self.cb = np.zeros((T, N))               # volume di Coinbase in dollari
        self.cbc = np.full((T, N), np.nan)
        self.scartate, self.cbm = [], np.zeros((T, N))
        for j, n in enumerate(self.nomi):
            x, k = sigla(n)
            f = D / cb / f"{x}.csv"
            if not f.exists():
                continue
            righe = [r.split(",") for r in f.read_text().splitlines()[1:]]
            v, c = np.zeros(T), np.full(T, np.nan)
            for r in righe:
                i = int(r[0]) // 86400 - self.t0
                if 0 <= i < T:
                    c[i], v[i] = float(r[4]), float(r[5]) * float(r[4])
            com = [i for i in range(T) if v[i] > 0 and self.V[i, j] > 0][:7]
            if not com:
                continue
            m = np.median([c[i] * k / self.C[i, j] for i in com])
            if 0.9 <= m <= 1.1:
                self.cb[:, j], self.cbc[:, j] = v, c * k
            else:
                self.scartate.append((n, round(float(m), 3)))

    def segnale(self, i, breve=7, lunga=60, universo=100, tardi=0, minimo=25, senza=(), su_cb=None, giorni_uni=30, tardi_bin=0):
        """Il lunedì di riga i: elenco (segnale, colonna). ``tardi``: ultimi giorni di Coinbase non ancora noti."""
        ok = [j for j in range(self.N) if self.viva[i - giorni_uni:i, j].all()]
        ok.sort(key=lambda j: (-round(float(np.median(self.V[i - giorni_uni:i, j])), 12), self.nomi[j]))
        cb, out = self.cb if su_cb is None else su_cb, []
        e = i - tardi
        for j in ok[:universo]:
            if j in senza:
                continue
            a, b = cb[e - breve:e, j], cb[e - breve - lunga:e - breve, j]
            c, d = self.V[e - breve:e, j], self.V[e - breve - lunga:e - breve, j]
            if (a > 0).all() and (b > 0).all() and (c > 0).all() and (d > 0).all():
                q1, q0 = a.sum() / (a.sum() + c.sum()), b.sum() / (b.sum() + d.sum())
                out.append((float(np.log(q1) - np.log(q0)), j))
        return out if len(out) >= minimo else []


def lunedi(B, scala=0, primo=LUN0, ultimo=LUNF - 7):
    return [g - B.t0 for g in range(primo + scala, ultimo + scala + 1, 7)]


def pesi(B, quota=5, lati="due", scala=0, **k):
    """{riga: {colonna: peso}}; peso sul conto, prima della leva. lati: due, su_btc (versione B), giu_btc, su, giu."""
    out = {}
    for i in lunedi(B, scala):
        s = B.segnale(i, **k)
        s.sort(key=lambda x: (-round(x[0], 12), B.nomi[x[1]]))
        n = len(s) // quota
        out[i] = ([j for _, j in s[:n]], [j for _, j in s[len(s) - n:]] if n else [])
        if lati in ("su", "su_btc"):
            out[i] = (out[i][0], [])
        if lati in ("giu", "giu_btc"):
            out[i] = ([], out[i][1])
    return out


def conto(B, P, leva=1.0, copri=False, scarto=None, ora_dopo=False, comm=0.0005, minimi=True, capitale=1000.0, fine=LUNF, tutto=False, quota=0.5, funding=True):
    """Conto per cassa. ``copri``: la somma delle monete si copre con il Bitcoin (una posizione sola, arrotondata in giù)."""
    N = B.N
    sc = np.array([0.0001 if n in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002 for n in B.nomi]) if scarto is None else np.full(N, scarto)
    costo = comm + sc
    q, cassa, px = np.zeros(N), capitale, np.zeros(N)
    attesa, righe, libro = set(), [], []
    pnl_m = np.zeros((B.T, N)) if tutto else None
    i0, i1 = (date(2021, 1, 1) - EP).days - B.t0, (date(2024, 12, 31) - EP).days - B.t0
    speso = np.zeros(N)
    for i in range(i0, i1 + 1):
        viva = B.viva[i]
        ap = np.where(viva, B.O[i], px)
        if ora_dopo and (i in P or i == fine - B.t0):
            ap = np.where(viva & np.isfinite(B.ora1[i]), B.ora1[i], ap)
        V0 = cassa + float(q @ px)
        speso[:] = 0.0
        q_ieri = q.copy()

        def scambia(j, nuovo, prezzo):
            nonlocal cassa
            d = nuovo - q[j]
            cassa -= d * prezzo + abs(d) * prezzo * costo[j]
            speso[j] += abs(d) * prezzo * costo[j]
            q[j] = nuovo

        for j in np.flatnonzero(q):
            if i > B.ult[j]:
                scambia(j, 0.0, px[j])
                attesa.discard(j)
        vale = cassa + float(q @ ap) + speso.sum()            # il conto alla decisione, prima delle spese
        for j in list(attesa):
            if viva[j]:
                scambia(j, 0.0, ap[j])
                attesa.discard(j)
        if i in P or i == fine - B.t0:
            su, giu = P.get(i, ([], []))
            attesa = set()
            vuole = {}
            for gruppo, segno in ((su, 1), (giu, -1)):
                for j in gruppo:
                    x = quota * leva * vale / len(gruppo) / ap[j] if ap[j] > 0 else 0.0
                    vuole[j] = segno * (np.floor(x / B.passo[j] + 1e-9) * B.passo[j] if B.passo[j] > 0 else x)
            gamba_btc = vuole.pop(B.btc, 0.0) if copri else 0.0      # con la copertura il Bitcoin si decide per ultimo, sulle quantità vere
            for j in np.flatnonzero(q):
                if j not in vuole and not (copri and j == B.btc):
                    if viva[j]:
                        scambia(j, 0.0, ap[j])
                    else:
                        attesa.add(int(j))
            for j, x in vuole.items():
                if not viva[j]:
                    continue
                if q[j] * x < 0 or (x == 0 and q[j] != 0):
                    scambia(j, 0.0, ap[j])
                d = abs(x - q[j])
                if d < 1e-9 or (minimi and d * ap[j] < B.mini[j]):
                    continue
                scambia(j, x, ap[j])
            if copri:
                b = B.btc
                somma = sum(q[j] * ap[j] for j in vuole) + gamba_btc * ap[b]
                x = gamba_btc - np.sign(somma) * np.floor(abs(somma) / ap[b] / 0.001 + 1e-9) * 0.001
                if q[b] != 0 and q[b] * x <= 0:
                    scambia(b, 0.0, ap[b])
                if abs(x - q[b]) > 1e-9 and not (minimi and abs(x - q[b]) * ap[b] < B.mini[b]):
                    scambia(b, x, ap[b])
        pag = q * B.fund[i] if funding else np.zeros(N)
        cassa -= float(pag.sum())
        px_n = np.where(viva, B.C[i], ap)
        px_n = np.where(np.isfinite(px_n), px_n, 0.0)
        V1 = cassa + float(q @ px_n)
        peggio = cassa + float(np.where(q > 0, q * np.where(viva, B.L[i], px_n), q * np.where(viva, B.H[i], px_n)).sum())
        if tutto:
            pnl_m[i] = q_ieri * (np.where(q_ieri != 0, ap - px, 0.0)) + q * (px_n - ap) - speso - pag
            libro.append(q.copy())
        righe.append((i + B.t0, V1 / V0 - 1, V1, V0, peggio, speso.sum(), pag.sum()))
        px = px_n
        if V1 <= 0:
            break
    d = pd.DataFrame(righe, columns=["giorno", "netto", "conto", "inizio", "peggio", "spese", "funding"])
    return (d, pnl_m, np.array(libro)) if tutto else d


def sett(d, scala=0):
    k = (d["giorno"] - LUN0 - scala) // 7
    s = (1 + d["netto"]).groupby(k).prod() - 1
    s = s[(s.index >= 0) & (s.index < 208)]
    s.index = LUN0 + scala + 7 * s.index
    return s


def t_nw(x, L=4):
    x = np.asarray(x, float)
    u, n = x - x.mean(), len(x)
    v = u @ u / n + sum(2 * (1 - k / (L + 1)) * (u[k:] @ u[:-k]) / n for k in range(1, L + 1))
    return float(x.mean() / np.sqrt(v / n))


def voto(s):
    """Il t dell esame: come asticella (via le settimane ferme prima della prima operata), rifatto qui."""
    x = s.to_numpy(float)
    nz = np.flatnonzero(x)
    x = x[nz[0]:] if len(nz) else x
    return t_nw(x) * np.sqrt((len(x) - 1) / len(x))


def riga(s):
    a = s.groupby([(EP + timedelta(int(g))).year for g in s.index]).mean() * 52
    return {"t": round(voto(s), 2), "sharpe": round(float(s.mean() / s.std(ddof=1) * np.sqrt(52)), 2), "composto": round(float((1 + s).prod() - 1), 3),
            "anni": [round(float(x), 3) for x in a]}


def sensi(D):
    """Solo sensibilità: finestre, quota, universo, minimo di monete, giorno di decisione, dato di Coinbase in ritardo, costi."""
    B = Base(D)
    def fai(nome, kp=None, kc=None, scala=0):
        kp, kc = dict(kp or {}), dict(kc or {})
        lati = kp.get("lati", "due")
        P = pesi(B, scala=scala, **kp)
        d = conto(B, P, copri=lati in ("su_btc", "giu_btc"), fine=LUNF + (scala if scala <= 0 else scala - 7), **kc) if scala else conto(B, P, copri=lati in ("su_btc", "giu_btc"), **kc)
        r = riga(sett(d, scala))
        e = np.concatenate([[d.inizio.iloc[0]], d.conto])
        r["discesa"] = round(float((e / np.maximum.accumulate(e) - 1).min()), 3)
        print(f"{nome:46s}", r, flush=True)
        return r
    out = {}
    for q in (5, 4):
        for a in (5, 7, 10):
            for b in (45, 60, 90):
                out[f"{a}/{b} un {q}°"] = fai(f"{a}/{b} 1/{q}", {"breve": a, "lunga": b, "quota": q})
    for a, b in ((6, 60), (8, 60), (7, 48), (7, 54), (7, 66), (7, 72), (14, 60), (3, 60), (28, 60), (7, 30)):
        out[f"{a}/{b}"] = fai(f"{a}/{b} 1/5", {"breve": a, "lunga": b})
    for q in (3, 6, 8, 10):
        out[f"1/{q}"] = fai(f"7/60 1/{q}", {"quota": q})
    for u in (50, 80, 90, 110, 120, 150, 400):
        out[f"universo {u}"] = fai(f"universo {u}", {"universo": u})
    for m in (10, 20, 30, 40):
        out[f"minimo {m}"] = fai(f"almeno {m} monete", {"minimo": m})
    for s in range(1, 7):
        out[f"giorno +{s}"] = fai(f"decisione {s} giorni dopo il lunedì", scala=s)
    for t in (1, 2, 3):
        out[f"tardi {t}"] = fai(f"volumi noti {t} giorni dopo", {"tardi": t})
    out["01:00"] = fai("alle 01:00", kc={"ora_dopo": True})
    for x in (0.0, 0.0005, 0.001, 0.002):
        out[f"scarto {x}"] = fai(f"scarto {x:.2%}", kc={"scarto": x})
    out["senza minimi"] = fai("senza minimi", kc={"minimi": False})
    for c in (300.0, 10000.0):
        out[f"capitale {c}"] = fai(f"capitale {c:.0f}", kc={"capitale": c})
    out["senza funding"] = fai("senza funding", kc={"funding": False})
    json.dump(out, open(D / "sensi.json", "w"), indent=1)


def _scarica(url, dove):
    import urllib.request
    import urllib.error
    if not dove.exists():
        try:
            dove.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ricerca"}), timeout=60).read())
        except urllib.error.HTTPError:
            dove.write_bytes(b"")
    return dove


def minuti(D, n, giorno, tipo="markPriceKlines"):
    """1440 x (apertura, massimo, minimo, chiusura) di una moneta in un giorno: mark o prezzo scambiato (archivio pubblico, file giornaliero)."""
    import io
    import zipfile
    gg = EP + timedelta(int(giorno))
    f = _scarica(f"https://data.binance.vision/data/futures/um/daily/{tipo}/{n}/1m/{n}-1m-{gg}.zip", D / "mark" / f"{tipo}-{n}-{gg}.zip")
    out = np.full((1440, 4), np.nan)
    if f.stat().st_size == 0:
        return out
    z = zipfile.ZipFile(io.BytesIO(f.read_bytes()))
    for r in z.read(z.namelist()[0]).decode().splitlines():
        r = r.split(",")
        if r[0].isdigit():
            m = int(r[0]) // 60000 - int(giorno) * 1440
            if 0 <= m < 1440:
                out[m] = [float(x) for x in r[1:5]]
    return out


def margini(D):
    b = json.loads((D / "web/brackets.json").read_text())["data"]["brackets"]
    return {x["symbol"]: [(y["bracketNotionalFloor"], y["bracketNotionalCap"], y["bracketMaintenanceMarginRate"], y["cumFastMaintenanceAmount"]) for y in x["riskBrackets"]] for x in b}


def mantenimento(M, n, valore, fisso=None):
    if fisso is not None:
        return fisso * valore
    for lo, hi, r, c in M.get(n, [(0, 1e18, 0.05, 0)]):
        if valore < hi:
            return max(0.0, valore * r - c)
    return valore * 0.5


def _giorno_al_minuto(B, D, M, i, q, cassa0, leva, stampa=False):
    """Un giorno senza decisioni: conto e margine minuto per minuto. q e cassa a mezzanotte. Dà (minuto di liquidazione o None, conto minimo sul mark, conto minimo sugli scambi)."""
    js = np.flatnonzero(q)
    mk, tr = {}, {}
    for j in js:
        n = B.nomi[j].split("_prima_del_")[0]
        for tipo, dove in (("markPriceKlines", mk), ("klines", tr)):
            x = minuti(D, n, i + B.t0, tipo)
            if np.isnan(x[:, 3]).all():
                x[:] = B.O[i, j]
            x = pd.DataFrame(x).ffill().bfill().to_numpy()
            dove[j] = x
    def serie(dove, peggio):
        eq, mm = np.full(1440, cassa0), np.zeros(1440)
        for j in js:
            p = dove[j][:, 3] if not peggio else (dove[j][:, 2] if q[j] > 0 else dove[j][:, 1])
            eq = eq + q[j] * p
            n = B.nomi[j].split("_prima_del_")[0]
            mm = mm + np.array([mantenimento(M, n, abs(q[j]) * x) for x in p])
        return eq, mm
    return serie(mk, False), serie(mk, True), serie(tr, False), serie(tr, True), mk, tr


def liquida(D, giorno="2022-06-07"):
    """Il 7 giugno 2022 al minuto, con il prezzo di riferimento (mark) e i margini di Binance di oggi, a leva 1, 2 e 3."""
    B, M = Base(D), margini(D)
    i = (date.fromisoformat(giorno) - EP).days - B.t0
    P = pesi(B)
    for leva in (1.0, 2.0, 3.0):
        d, _, libro = conto(B, P, leva=leva, tutto=True)
        k = i - ((date(2021, 1, 1) - EP).days - B.t0)
        if k >= len(d):
            print("leva", leva, "conto già finito il", EP + timedelta(int(d.giorno.iloc[-1])))
            continue
        q = libro[k]
        E0 = d.inizio.iloc[k]
        cassa = E0 - float(sum(q[j] * B.O[i, j] for j in np.flatnonzero(q)))
        print(f"leva {leva:.0f}: conto a mezzanotte {E0:.2f}, a fine giorno {d.conto.iloc[k]:.2f} ({d.netto.iloc[k]:+.1%}), ai prezzi peggiori {d.peggio.iloc[k]:.2f} ({d.peggio.iloc[k] / E0 - 1:+.1%}); posizioni {np.count_nonzero(q)}")
        for j in np.flatnonzero(q):
            if B.H[i, j] / B.O[i, j] > 1.5 or leva == 1 and abs(q[j] * B.O[i, j]) / E0 > 0.08:
                print("   ", B.nomi[j], "quota", round(q[j] * B.O[i, j] / E0, 4), "O H L C", B.O[i, j], B.H[i, j], B.L[i, j], B.C[i, j])
        r = _giorno_al_minuto(B, D, M, i, q, cassa, leva)
        for nome, (eq, mm) in zip(("mark, chiusure", "mark, caso peggiore del minuto", "scambi, chiusure", "scambi, caso peggiore"), r[:4]):
            sotto = np.flatnonzero(eq <= mm)
            a = int(np.argmin(eq - mm))
            print(f"   {nome:32s} conto minimo {eq.min():9.2f} ({eq.min() / E0 - 1:+.1%}) alle {int(np.argmin(eq)) // 60:02d}:{int(np.argmin(eq)) % 60:02d}; margine di mantenimento lì {mm[int(np.argmin(eq))]:.2f};",
                  f"liquidato alle {sotto[0] // 60:02d}:{sotto[0] % 60:02d}" if len(sotto) else f"NON liquidato (distanza minima {(eq - mm)[a] / E0:.1%} del conto)")
        for fisso in (0.05, 0.10, 0.25):
            eq = r[1][0]
            js = np.flatnonzero(q)
            lordo = sum(abs(q[j]) * (r[4][j][:, 2] if q[j] > 0 else r[4][j][:, 1]) for j in js)
            s = np.flatnonzero(eq <= fisso * lordo)
            print(f"   mantenimento {fisso:.0%} su tutto, mark caso peggiore:", f"liquidato alle {s[0] // 60:02d}:{s[0] % 60:02d}" if len(s) else "no")
        if leva == 1:
            j = B.nomi.index("UNFIUSDT")
            for nome, x in (("mark", r[4][j]), ("scambi", r[5][j])):
                print("   UNFI", nome, "massimo", np.nanmax(x[:, 1]), "alle", int(np.nanargmax(x[:, 1])) // 60, int(np.nanargmax(x[:, 1])) % 60, "chiusura massima del minuto", np.nanmax(x[:, 3]))
            x = r[4][j]
            sopra = np.flatnonzero(x[:, 1] > 3 * x[0, 0])
            print("   minuti col mark oltre 3 volte l'apertura:", len(sopra), sopra[:3], "| margini UNFI oggi", M.get("UNFIUSDT"))


def sotto_meta(D):
    """Le giornate peggiori ai prezzi peggiori a leva 1, 2, 3 e, per la A a leva 1, le dodici peggiori rilette al minuto (mark e scambi)."""
    from concurrent.futures import ThreadPoolExecutor
    B, M = Base(D), margini(D)
    i0 = (date(2021, 1, 1) - EP).days - B.t0
    for v, kw, cp in (("A", {}, False), ("B", {"lati": "su_btc"}, True), ("C", {"breve": 28, "lunga": 90}, False)):
        P = pesi(B, **kw)
        for leva in (1.0, 2.0, 3.0):
            d, _, libro = conto(B, P, leva=leva, copri=cp, tutto=True)
            r = d.peggio / d.inizio - 1
            x = r[r < -0.5]
            e = np.concatenate([[d.inizio.iloc[0]], d.conto])
            print(v, f"leva {leva:.0f}: conto finale {d.conto.iloc[-1]:.0f} (fino al {EP + timedelta(int(d.giorno.iloc[-1]))}), discesa a mezzanotte {(e / np.maximum.accumulate(e) - 1).min():.1%}; giorni sotto la metà ai prezzi peggiori: {len(x)}",
                  [(str(EP + timedelta(int(d.giorno[k]))), round(float(r[k]), 2), round(float(d.netto[k]), 2)) for k in x.index][:14])
            if v == "A" and leva == 1:
                dd, ll, rr = d, libro, r
    picco = np.maximum.accumulate(np.concatenate([[1000.0], dd.conto]))[:-1]
    for k in rr.nsmallest(12).index:
        q, i = ll[k], k + i0
        js = np.flatnonzero(q)
        with ThreadPoolExecutor(8) as ex:
            list(ex.map(lambda a: minuti(D, B.nomi[a[0]].split("_prima_del_")[0], i + B.t0, a[1]), [(j, t) for j in js for t in ("markPriceKlines", "klines")]))
        vuoti = [B.nomi[j] for j in js if np.isnan(minuti(D, B.nomi[j].split("_prima_del_")[0], i + B.t0)).all()]
        E0 = dd.conto[k - 1]
        # la cassa dopo gli scambi di mezzanotte: conto di fine giorno meno le posizioni alla chiusura, più il funding pagato nel giorno
        cassa = dd.conto[k] - float(sum(q[j] * B.C[i, j] for j in js)) + dd.funding[k]
        r = _giorno_al_minuto(B, D, M, i, q, cassa, 1.0)
        m, t = r[1], r[3]
        peggiore = min(js, key=lambda j: q[j] * ((B.L[i, j] if q[j] > 0 else B.H[i, j]) - B.O[i, j]))
        print(EP + timedelta(int(i + B.t0)), f"prezzi peggiori {rr[k]:+.1%} | al minuto: mark {m[0].min() / E0 - 1:+.1%}, scambi {t[0].min() / E0 - 1:+.1%}, dal massimo del conto {m[0].min() / picco[k] - 1:+.1%} | fine giorno {dd.netto[k]:+.1%} | liquidata {bool((m[0] <= m[1]).any())} | margine minimo {(m[0] - m[1]).min() / E0:.0%}",
              "| peggiore", B.nomi[peggiore], "comprata" if q[peggiore] > 0 else "venduta", "| senza mark", vuoti)


def unfi(D):
    """La settimana del 6 giugno 2022, e quanto vale il risultato con lo stop del conto, senza UNFI, o con la vendita chiusa quel giorno."""
    B = Base(D)
    P = pesi(B)
    d, m, libro = conto(B, P, tutto=True)
    s = sett(d)
    print("senza toccare niente", riga(s))
    w = (date(2022, 6, 6) - EP).days
    k = d.index[(d.giorno >= w) & (d.giorno < w + 7)]
    j = B.nomi.index("UNFIUSDT")
    for a in k:
        i = d.giorno[a] - B.t0
        print("  ", EP + timedelta(int(d.giorno[a])), f"conto {d.netto[a]:+.1%}", f"UNFI apertura {B.O[i, j]} massimo {B.H[i, j]} chiusura {B.C[i, j]} quota {libro[a][j] * B.C[i, j] / d.conto[a]:+.3f} guadagno {m[i, j] / d.inizio[a]:+.1%}")
    print("   settimana", round(s[w], 4), "| peggiori settimane", {str(EP + timedelta(int(g))): round(v, 3) for g, v in s.nsmallest(5).items()})
    for perdita in (-0.35, -0.40, -0.79, -1.0):
        x = s.copy()
        x[w] = perdita                                  # fermata quel giorno, in contanti fino al lunedì dopo
        print(f"   se quella settimana finisse a {perdita:+.0%}:", riga(x))
    senza = conto(B, pesi(B, senza=(j,)))
    print("   senza UNFI in tutto il periodo:", riga(sett(senza)))


def concentra(D):
    """Quanto resta senza la settimana migliore, le cinque monete migliori, i giorni e i mesi migliori; e senza i peggiori, per simmetria."""
    B = Base(D)
    P = pesi(B)
    d, m, libro = conto(B, P, tutto=True)
    s = sett(d)
    print("A", riga(s), "somma delle settimane", round(s.sum(), 3))
    for n in (1, 2, 3, 5, 10):
        su, giu = s.nlargest(n).index, s.nsmallest(n).index
        x, y, z = s.copy(), s.copy(), s.copy()
        x[su] = 0.0
        y[giu] = 0.0
        z[su] = 0.0
        z[giu] = 0.0
        print(f"   senza le {n} settimane migliori", riga(x), "| senza le peggiori", riga(y)["t"], "| senza le une e le altre", riga(z)["t"], riga(z)["composto"])
    print("   settimana migliore", EP + timedelta(int(s.idxmax())), round(s.max(), 3))
    r = m[d.giorno.to_numpy() - B.t0] / d.inizio.to_numpy()[:, None]        # guadagno di ogni moneta sul conto d'inizio giornata
    assert abs(r.sum(1) - d.netto.to_numpy()).max() < 1e-9
    g = pd.Series(r.sum(0), index=B.nomi)
    g = g[g != 0].sort_values()
    print("   monete toccate", len(g), "| in guadagno", int((g > 0).sum()), "| migliori", g[::-1][:10].round(3).to_dict(), "| peggiori", g[:10].round(3).to_dict(), "| somma", round(g.sum(), 3))
    for n in (5, 10):
        for nome, ins in (("migliori", g.index[-n:]), ("peggiori", g.index[:n]), ("migliori e peggiori", list(g.index[-n:]) + list(g.index[:n]))):
            js = [B.nomi.index(x) for x in ins]
            via = pd.DataFrame({"giorno": d.giorno, "netto": d.netto - r[:, js].sum(1)})
            rifatto = riga(sett(conto(B, pesi(B, senza=tuple(js)))))
            print(f"   senza le {n} monete {nome}: quota in contanti", riga(sett(via)), "| tolte dalla scelta", rifatto)
    u = B.nomi.index("UNFIUSDT")
    # giorni e mesi
    n5 = d.netto.nlargest(5).index
    x = d.copy()
    x.loc[n5, "netto"] = 0
    print("   cinque giorni migliori", {str(EP + timedelta(int(d.giorno[a]))): round(d.netto[a], 3) for a in n5}, "senza:", riga(sett(x)))
    p5 = d.netto.nsmallest(5).index
    x.loc[p5, "netto"] = 0
    print("   senza i 5 migliori e i 5 peggiori", {str(EP + timedelta(int(d.giorno[a]))): round(d.netto[a], 3) for a in p5}, riga(sett(x)))
    mese = d.giorno.map(lambda g: str(EP + timedelta(int(g)))[:7])
    mm = (1 + d.netto).groupby(mese).prod() - 1
    print("   mesi positivi", int((mm > 0).sum()), "su", len(mm), "| tre migliori", mm.nlargest(3).round(3).to_dict(), "| tre peggiori", mm.nsmallest(3).round(3).to_dict(),
          "| composto senza i tre migliori", round(float((1 + mm.drop(mm.nlargest(3).index)).prod() - 1), 3))
    o = pd.read_csv(RIS / "operazioni_A.csv").sort_values("pnl")
    print("   operazioni: le 5 migliori", round(o.pnl.tail(5).sum(), 1), "USDT su", round(o.pnl.sum(), 1), "| profit factor", round(o.pnl[o.pnl > 0].sum() / -o.pnl[o.pnl < 0].sum(), 3),
          "| media per operazione sul valore", round(float((o.pnl / o.valore).mean()), 4), "mediana", round(float((o.pnl / o.valore).median()), 4))
    neg = d.netto[d.netto < 0]
    print("   Sortino su 365", round(float(d.netto.mean() / np.sqrt((np.minimum(d.netto, 0) ** 2).mean()) * np.sqrt(365)), 2), "| volatilità annua", round(float(d.netto.std() * np.sqrt(365)), 3))
    e = np.concatenate([[1000.0], d.conto])
    pic = np.maximum.accumulate(e)
    sotto = e < pic
    lungo, c = 0, 0
    for a in sotto:
        c = c + 1 if a else 0
        lungo = max(lungo, c)
    print("   discesa più lunga, giorni sotto il massimo:", lungo)
    for h in ("2021-01-04 2021-12-31", "2022-01-01 2024-12-31", "2021-07-01 2024-12-31"):
        a, b = ((date.fromisoformat(x) - EP).days for x in h.split())
        print("   solo", h, riga(s[(s.index >= a) & (s.index <= b)]))


def _ols(y, X):
    X = np.column_stack([np.ones(len(y)), X])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b
    Z = np.linalg.inv(X.T @ X)
    u = X * e[:, None]
    S = u.T @ u
    for k in range(1, 5):
        G = u[k:].T @ u[:-k]
        S += (1 - k / 5) * (G + G.T)
    se = np.sqrt(np.diag(Z @ S @ Z))
    return b, b / se


def lati(D):
    """I due lati da soli: contro il Bitcoin, contro la media delle monete ammesse, e da dove viene il segnale."""
    B = Base(D)
    senza_copertura = {}
    for nome, l, cp in (("A, due lati", "due", False), ("solo comprate, Bitcoin venduto (la B)", "su_btc", True), ("solo vendute, Bitcoin comprato", "giu_btc", True),
                        ("solo comprate, scoperte", "su", False), ("solo vendute, scoperte", "giu", False)):
        x = sett(conto(B, pesi(B, lati=l), copri=cp))
        senza_copertura[nome] = x
        print(f"{nome:40s}", riga(x), "media a settimana", round(float(x.mean()), 5))
    # contro la media delle monete ammesse (lordo, da lunedì a lunedì sulle aperture)
    btc, righe = B.btc, []
    for i in lunedi(B):
        s = B.segnale(i)
        if not s:
            continue
        s.sort(key=lambda x: (-round(x[0], 12), B.nomi[x[1]]))
        js = np.array([j for _, j in s])
        def r(j):
            u = min(i + 7, B.ult[j] + 1)
            fine = B.O[i + 7, j] if B.viva[i + 7, j] and u == i + 7 else B.C[min(u, i + 7) - 1, j]
            return fine / B.O[i, j] - 1
        x = np.array([r(j) for j in js])
        n = len(js) // 5
        q = [x[a * len(js) // 5:(a + 1) * len(js) // 5].mean() for a in range(5)]
        ic = pd.Series(x).corr(pd.Series([-a for a in range(len(js))]), method="spearman")
        righe.append((i + B.t0, x[:n].mean(), x[-n:].mean(), x.mean(), r(btc), ic, *q))
    t = pd.DataFrame(righe, columns=["g", "su", "giu", "tutte", "btc", "ic", "q1", "q2", "q3", "q4", "q5"]).set_index("g")
    print("settimane con il segnale", len(t))
    for nome, x in (("comprate meno la media delle ammesse", t.su - t.tutte), ("media delle ammesse meno vendute", t.tutte - t.giu), ("comprate meno Bitcoin", t.su - t.btc), ("Bitcoin meno vendute", t.btc - t.giu),
                    ("media delle ammesse meno Bitcoin", t.tutte - t.btc), ("comprate meno vendute", t.su - t.giu), ("ordine intero (correlazione di rango)", t.ic)):
        a = x.groupby([(EP + timedelta(int(g))).year for g in x.index]).mean()
        print(f"   {nome:42s} media a settimana {x.mean():+.4f}, t {t_nw(x):.2f}, per anno", a.round(4).to_dict())
    print("   quinti dal più alto al più basso, media a settimana", (t[["q1", "q2", "q3", "q4", "q5"]].sub(t.tutte, axis=0)).mean().round(4).to_dict())
    A = senza_copertura["A, due lati"].reindex(t.index)
    b, tt = _ols(A.to_numpy(), t[["btc", "tutte"]].to_numpy())
    print("   A contro Bitcoin e media delle ammesse: costante a settimana", round(b[0], 5), "t", round(tt[0], 2), "| sensibilità", b[1:].round(3), "t", tt[1:].round(2))


def dati(D):
    """Buchi, prezzi lontani fra le due borse, copertura del segnale nell'universo, controllo del volume di Binance alla fonte."""
    B = Base(D)
    righe = []
    for i in lunedi(B):
        ok = [j for j in range(B.N) if B.viva[i - 30:i, j].all()]
        ok.sort(key=lambda j: (-np.median(B.V[i - 30:i, j]), B.nomi[j]))
        ok = ok[:100]
        cb7 = sum((B.cb[i - 7:i, j] > 0).all() for j in ok)
        cb_qualcosa = sum((B.cb[:i, j] > 0).any() for j in ok)
        righe.append(((EP + timedelta(int(i + B.t0))).year, len(ok), cb_qualcosa, cb7, len(B.segnale(i, minimo=0)),
                      sum(B.V[i - 7:i, j].sum() for j in ok if (B.cb[i - 7:i, j] > 0).all()) / sum(B.V[i - 7:i, j].sum() for j in ok)))
    t = pd.DataFrame(righe, columns=["anno", "universo", "mai su Coinbase = resto", "con 7 giorni", "con il segnale", "quota volume"])
    print(t.groupby("anno").median().round(3).to_string())
    buchi = {}
    for j, n in enumerate(B.nomi):
        v = np.flatnonzero(B.cb[:, j] > 0)
        if len(v):
            b = (v[-1] - v[0] + 1) - len(v)
            if b:
                buchi[n] = int(b)
    print("giorni senza candela di Coinbase dentro la vita della coppia:", sum(buchi.values()), dict(sorted(buchi.items(), key=lambda x: -x[1])[:12]))
    r = B.cbc / B.C
    for j, n in enumerate(B.nomi):
        x = np.flatnonzero((B.cb[:, j] > 0) & B.viva[:, j] & ((r[:, j] > 1.1) | (r[:, j] < 0.9)))
        if len(x):
            print("   prezzo lontano più del 10%:", n, len(x), "giorni, dal", EP + timedelta(int(x[0] + B.t0)), "al", EP + timedelta(int(x[-1] + B.t0)), "rapporto", round(float(r[x, j].min()), 2), round(float(r[x, j].max()), 2))
    # volume in posizione
    P = pesi(B)
    x = [B.cb[i - 7:i, j].mean() for i, (su, giu) in P.items() for j in su + giu]
    y = [B.V[i - 30:i, j].mean() for i, (su, giu) in P.items() for j in su + giu]
    print("volume al giorno delle monete scelte: Coinbase, 5° su 100 e mediana", np.percentile(x, [5, 50]).round(0), "| Binance", np.percentile(y, [5, 50]).round(0))
    fl = B.fd
    print("funding stimato nelle posizioni", sum(bool(B.stim[i:i + 7, j].any()) for i, (su, giu) in P.items() for j in su + giu))


def _righe_zip(f):
    import io
    import zipfile
    if f.stat().st_size == 0:
        return []
    z = zipfile.ZipFile(io.BytesIO(f.read_bytes()))
    return [r.split(",") for r in z.read(z.namelist()[0]).decode().splitlines() if r[:1].isdigit()]


def fonte(D):
    """Il pannello di casa contro l'archivio pubblico di Binance riscaricato: 60 monete-settimane a sorte fra quelle in posizione (candele da 1 ora sommate al giorno, e funding)."""
    from concurrent.futures import ThreadPoolExecutor
    B = Base(D)
    P = pesi(B)
    casi = [(i, j) for i, (su, giu) in P.items() for j in su + giu]
    rng = np.random.default_rng(3621)
    peg, pegv, pegf, n, vuoti, brutti = 0.0, 0.0, 0.0, 0, [], []
    def uno(a):
        i, j = casi[a]
        s, out = B.nomi[j].split("_prima_del_")[0], []
        for m in sorted({str(EP + timedelta(int(i + B.t0 + k)))[:7] for k in range(7)}):
            out.append([s, m, _scarica(f"https://data.binance.vision/data/futures/um/monthly/klines/{s}/1h/{s}-1h-{m}.zip", D / "mark" / f"1h-{s}-{m}.zip"),
                        _scarica(f"https://data.binance.vision/data/futures/um/monthly/fundingRate/{s}/{s}-fundingRate-{m}.zip", D / "mark" / f"f-{s}-{m}.zip")])
        return i, j, out
    with ThreadPoolExecutor(6) as ex:
        tutti = list(ex.map(uno, rng.choice(len(casi), 60, replace=False)))
    for i, j, out in tutti:
        k = [r for o in out for r in _righe_zip(o[2])]
        f = [r for o in out for r in _righe_zip(o[3])]
        for t in range(i, i + 7):
            g = (t + B.t0) * 86_400_000
            h = [r for r in k if g <= int(r[0]) < g + 86_400_000]
            if len(h) < 24:
                vuoti.append((out[0][0], str(EP + timedelta(int(t + B.t0))), len(h)))
                continue
            noi = np.array([B.O[t, j], B.H[t, j], B.L[t, j], B.C[t, j]])
            loro = np.array([float(h[0][1]), max(float(r[2]) for r in h), min(float(r[3]) for r in h), float(h[-1][4])])
            peg = max(peg, float(np.abs(noi / loro - 1).max()))
            pegv = max(pegv, abs(B.V[t, j] / sum(float(r[7]) for r in h) - 1))
            n += 1
            fu = sum(float(r[2]) for r in f if g < round(int(r[0]) / 60000) * 60000 <= g + 86_400_000)
            if t < i + 6 or len(out) == 1:
                x = abs(fu - B.fd[t, j])
                if x > 1e-9:
                    brutti.append((out[0][0], str(EP + timedelta(int(t + B.t0))), round(fu, 6), round(float(B.fd[t, j]), 6)))
                pegf = max(pegf, x)
    print("giorni-moneta controllati", n, "| differenza massima: prezzi", f"{peg:.1e}", "volume", f"{pegv:.1e}", "funding del giorno", f"{pegf:.1e}", "| giorni con meno di 24 ore nell'archivio", vuoti[:5], "| funding diversi", len(brutti), brutti[:6])


def disturbo(D):
    """Il dato di Coinbase un poco diverso da quello di oggi (ultimi minuti della domenica mancanti, correzioni): quanto si muove il voto. E le monete con un altro nome su Coinbase."""
    B = Base(D)
    base = pesi(B)
    rng = np.random.default_rng(3622)
    dom = np.array([i - 1 for i in lunedi(B)])
    for nome, quanto, solo_dom in (("domenica fino a 0,5% in meno", 0.005, True), ("domenica fino a 5% in meno", 0.05, True), ("ogni giorno ±1%", 0.01, False), ("ogni giorno ±5%", 0.05, False)):
        ts, uguali = [], []
        for _ in range(20):
            x = B.cb.copy()
            if solo_dom:
                x[dom] *= 1 - quanto * rng.random((len(dom), B.N))
            else:
                x *= 1 + quanto * (2 * rng.random(x.shape) - 1)
            P = pesi(B, su_cb=x)
            uguali.append(np.mean([len(set(P[i][k]) & set(base[i][k])) / max(1, len(base[i][k])) for i in base for k in (0, 1) if base[i][k]]))
            ts.append(voto(sett(conto(B, P))))
        print(f"   {nome:32s} voto: mediana {np.median(ts):.2f}, da {min(ts):.2f} a {max(ts):.2f} | posizioni uguali {np.mean(uguali):.1%}")


def perche(D):
    """Da dove viene il segnale: la sola crescita del volume di Coinbase, la sola crescita del volume di Binance, il rendimento della settimana; e il segnale ripulito dal rendimento."""
    B = Base(D)
    base = {i: B.segnale(i) for i in lunedi(B)}

    def libro(f):
        P = {}
        for i, s in base.items():
            x = [(f(i, j, v), j) for v, j in s]
            x.sort(key=lambda a: (-round(a[0], 12), B.nomi[a[1]]))
            n = len(x) // 5
            P[i] = ([j for _, j in x[:n]], [j for _, j in x[len(x) - n:]] if n else [])
        return P
    cre = lambda M, i, j: float(np.log(M[i - 7:i, j].sum() / 7) - np.log(M[i - 67:i - 7, j].sum() / 60))
    prezzo = lambda i, j, k: float(B.C[i - 1, j] / B.C[i - 1 - k, j] - 1)
    for nome, f in (("quota (A)", lambda i, j, v: v), ("solo crescita del volume di Coinbase", lambda i, j, v: cre(B.cb, i, j)), ("solo crescita del volume di Binance, al contrario", lambda i, j, v: -cre(B.V, i, j)),
                    ("solo crescita del volume di Binance", lambda i, j, v: cre(B.V, i, j)), ("rendimento dei 7 giorni", lambda i, j, v: prezzo(i, j, 7)), ("rendimento dei 7 giorni, al contrario", lambda i, j, v: -prezzo(i, j, 7)),
                    ("rendimento dei 60 giorni", lambda i, j, v: prezzo(i, j, 60))):
        P = libro(f)
        com = np.mean([(len(set(P[i][0]) & set(q[0])) + len(set(P[i][1]) & set(q[1]))) / (2 * len(q[0])) for i, q in libro(lambda i, j, v: v).items() if q[0]])
        print(f"   {nome:52s}", riga(sett(conto(B, P))), f"posizioni in comune con la A {com:.0%}")
    # correlazioni di rango del segnale
    r7, rv, rc, ic, icr = [], [], [], [], []
    for i, s in base.items():
        if not s:
            continue
        j = [x[1] for x in s]
        v = pd.Series([x[0] for x in s]).rank()
        p = pd.Series([prezzo(i, x, 7) for x in j]).rank()
        w = pd.Series([cre(B.V, i, x) for x in j]).rank()
        r7.append(v.corr(p)); rv.append(v.corr(w)); rc.append(v.corr(pd.Series([cre(B.cb, i, x) for x in j]).rank()))
        f = pd.Series([(B.O[i + 7, x] if B.viva[i + 7, x] else B.C[min(i + 6, B.ult[x]), x]) / B.O[i, x] - 1 for x in j]).rank()
        X = np.column_stack([np.ones(len(j)), p, w])
        res = v - X @ np.linalg.lstsq(X, v, rcond=None)[0]
        ic.append(v.corr(f)); icr.append(res.corr(f))
    print("   legame di rango del segnale con: rendimento dei 7 giorni", round(np.mean(r7), 2), "| crescita del volume di Binance", round(np.mean(rv), 2), "| crescita del volume di Coinbase", round(np.mean(rc), 2))
    print("   capacità di ordinare le monete: segnale", round(np.mean(ic), 4), "t", round(t_nw(ic), 2), "| tolti rendimento dei 7 giorni e volume di Binance", round(np.mean(icr), 4), "t", round(t_nw(icr), 2))


def clima(D):
    """Per clima: il Bitcoin contro la sua media di 200 giorni e il suo rendimento nella settimana."""
    B = Base(D)
    s = pd.read_csv(RIS / "settimane_A.csv").set_index("settimana")["netto"]
    c = pd.Series(B.C[:, B.btc])
    m200, r = c.rolling(200).mean(), []
    for g, x in s.items():
        i = g - B.t0
        mese = c[i - 1] / c[i - 31] - 1
        r.append((g, x, "sopra" if c[i - 1] > m200[i - 1] else "sotto", "rialzo" if mese > 0.1 else "ribasso" if mese < -0.1 else "laterale", B.O[i + 7, B.btc] / B.O[i, B.btc] - 1))
    t = pd.DataFrame(r, columns=["g", "x", "media200", "mese", "btc"]).set_index("g")
    for k in ("media200", "mese"):
        for v, y in t.groupby(k):
            print("  ", k, v, "settimane", len(y), "media", round(y.x.mean(), 4), "t", round(t_nw(y.x), 2), "composto", round((1 + y.x).prod() - 1, 3))
    print("   correlazione settimanale con il Bitcoin", round(t.x.corr(t.btc), 3), "| correlazione con la settimana prima", round(t.x.autocorr(1), 3))
    print("   asimmetria", round(t.x.skew(), 2), "| t con 0, 4, 8, 13 ritardi", [round(t_nw(t.x, L), 2) for L in (0, 4, 8, 13)])
    rng = np.random.default_rng(3623)
    x, n = t.x.to_numpy(), len(t)
    b = np.array([x[(rng.integers(0, n, n // 4)[:, None] + np.arange(4)) % n].ravel().mean() for _ in range(20000)])
    print("   ricampionamento a blocchi di 4 settimane: media sotto zero nel", round(float((b <= 0).mean()), 4), "dei casi")


def altri_nomi(D):
    """CELO si chiama CGLD e LUNA si chiamava WLUNA su Coinbase: aggiunte alla scelta (le candele vanno scaricate prima in cb/)."""
    import shutil
    d = D / "cb2"
    if not d.exists():
        shutil.copytree(D / "cb", d)
        for loro, noi in (("CGLD", "CELO"), ("WLUNA", "LUNA")):
            shutil.copy(D / "altri" / f"{loro}.csv", d / f"{noi}.csv")
    B = Base(D, "cb2")
    P = pesi(B)
    for n in ("CELOUSDT", "LUNAUSDT"):
        j = B.nomi.index(n)
        print("  ", n, "giorni con volume", int((B.cb[:, j] > 0).sum()), "| settimane comprata", sum(j in a for a, _ in P.values()), "venduta", sum(j in b for _, b in P.values()))
    print("   con CELO e LUNA:", riga(sett(conto(B, P))), "| scartate", B.scartate)
    u = B.nomi.index("LUNAUSDT")
    print("   con il solo CELO:", riga(sett(conto(B, pesi(B, senza=(u,))))))


def fermata(D):
    """Il 7 giugno 2022: la leva più alta che si salva, la C allo stesso minuto, e lo stop a -35% dal massimo del conto (regola dei demo), letto ogni minuto sul mark."""
    B, M = Base(D), margini(D)
    i = (date(2022, 6, 7) - EP).days - B.t0
    k = i - ((date(2021, 1, 1) - EP).days - B.t0)
    for v, kw in (("A", {}), ("C", {"breve": 28, "lunga": 90})):
        P = pesi(B, **kw)
        for leva in (0.5, 1.0, 1.1, 1.2, 1.3, 1.5):
            d, _, libro = conto(B, P, leva=leva, tutto=True)
            q = libro[k]
            E0 = d.conto[k - 1]
            cassa = E0 - float(sum(q[j] * B.O[i, j] for j in np.flatnonzero(q)))
            r = _giorno_al_minuto(B, D, M, i, q, cassa, leva)
            eq, mm = r[1]
            sotto = np.flatnonzero(eq <= mm)
            picco = max(1000.0, d.conto[:k].max())
            st = np.flatnonzero(r[0][0] <= 0.65 * picco)
            # si esce un minuto dopo, al prezzo scambiato, con le spese
            dopo = None
            if len(st):
                m = min(st[0] + 1, 1439)
                dopo = r[2][0][m] - 0.0007 * sum(abs(q[j]) * r[5][j][m, 3] for j in np.flatnonzero(q))
            print(v, f"leva {leva}: conto minimo sul mark {eq.min() / E0 - 1:+.1%}", "| liquidata" + (f" alle {sotto[0] // 60:02d}:{sotto[0] % 60:02d}" if len(sotto) else " no"),
                  "| stop -35%", f"alle {st[0] // 60:02d}:{st[0] % 60:02d}, conto {dopo / E0 - 1:+.1%} sul giorno, {dopo / picco - 1:+.1%} dal massimo" if len(st) else "non scatta")
            if v == "A" and leva in (0.5, 1.0) and len(st):
                s, w = sett(d), (date(2022, 6, 6) - EP).days
                x = s.copy()
                x[w] = dopo / d.inizio[k - 1] - 1
                print("     settimana", round(x[w], 3), "ripartenza il lunedì dopo:", riga(x), "| base", riga(s))


def finto(D):
    """Il segnale di alcune settimane prima e 200 scelte a caso (seme dell'audit): il voto deve spegnersi."""
    B = Base(D)
    L = lunedi(B)
    S = {i: dict((j, v) for v, j in B.segnale(i)) for i in L}
    rng = np.random.default_rng(3624)

    def fai(f):
        Q = {}
        for a, i in enumerate(L):
            x = [(f(a, j), j) for j in S[i]]
            x = sorted((y for y in x if y[0] is not None), key=lambda y: (-y[0], B.nomi[y[1]]))
            n = len(x) // 5 if len(x) >= 25 else 0
            Q[i] = ([j for _, j in x[:n]], [j for _, j in x[len(x) - n:]] if n else [])
        return riga(sett(conto(B, Q)))
    for r in (1, 2, 4, 8, 13):
        print("   segnale di", r, "settimane prima", fai(lambda a, j: S[L[a - r]].get(j) if a >= r else None))
    c = [fai(lambda a, j: rng.random())["t"] for _ in range(200)]
    print("   200 a caso: voto mediano", round(float(np.median(c)), 2), "95° su 100", round(float(np.quantile(c, 0.95)), 2), "massimo", max(c), "| da 2,75 in su:", sum(x >= 2.75 for x in c))


def forza(D):
    """Il criterio del periodo chiuso (metodo, punto 12: composto positivo, Sharpe almeno metà, discesa non oltre 1,5 volte) su 104 settimane ricampionate dal 2021-2024, con il vantaggio intero, a metà e nullo."""
    g = pd.read_csv(RIS / "giorni_dettaglio_A.csv")
    g = g[(g.giorno >= LUN0) & (g.giorno < LUNF)]
    x = g.netto.to_numpy().reshape(208, 7)
    sh = 1.358
    rng = np.random.default_rng(3625)
    for nome, k in (("intero", 1.0), ("a metà", 0.5), ("nullo", 0.0)):
        y = x - (1 - k) * x.sum(1).mean() / 7
        ok, t3 = [], []
        for _ in range(4000):
            r = y[(rng.integers(0, 208, 26)[:, None] + np.arange(4)).ravel() % 208]
            e = np.concatenate([[1.0], np.cumprod(1 + r.ravel())])
            w = (1 + r).prod(1) - 1
            ok.append(e[-1] > 1 and w.mean() / w.std(ddof=1) * np.sqrt(52) >= sh / 2 and (e / np.maximum.accumulate(e) - 1).min() >= -1.5 * 0.3195)
        print(f"   vantaggio {nome}: il criterio passa nel {np.mean(ok):.0%} dei casi")


def motore(D):
    B = Base(D)
    print("scartate per il prezzo:", B.scartate)
    for v, kw, cp in (("A", {}, False), ("B", {"lati": "su_btc"}, True), ("C", {"breve": 28, "lunga": 90}, False)):
        P = pesi(B, **kw)
        d = conto(B, P, copri=cp)
        x = pd.read_csv(RIS / f"giorni_dettaglio_{v}.csv")
        s, y = sett(d), pd.read_csv(RIS / f"settimane_{v}.csv")
        print(v, "giorni, differenza massima", f"{np.abs(d.netto - x.netto).max():.1e}", "| settimane", f"{np.abs(s.to_numpy() - y.netto.to_numpy()).max():.1e}",
              "| conto finale", round(d.conto.iloc[-1], 4), round(x.conto.iloc[-1], 4), "| spese", round(d.spese.sum(), 3), "funding", round(d.funding.sum(), 3), riga(s))
        pd.DataFrame({"g": s.index, "netto": s.values}).to_csv(D / f"mie_settimane_{v}.csv", index=False)


if __name__ == "__main__":
    from importlib import util
    D = Path(sys.argv[1])
    globals()[sys.argv[2]](D, *sys.argv[3:])
