"""Prova 348, punto 10: controllo 2018-2020 a pronti sulle coppie in Bitcoin. Informa e non decide.
Ordine a `chiusura dell'ora prima x (1 - X)`, senza copertura né funding, conto in Bitcoin composto. Il riempimento e l'uscita sono quelli
del programma della prova (`candidati`, con il prezzo del riferimento fisso a 1), che non si tocca.
Uso: python3 -m research.programma7.trecentoquarantottesima_2018  scarico | sintetico | esegui"""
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

from research.programma7 import trecentoquarantottesima as p348

RADICE = Path(__file__).resolve().parents[2]
DATI = RADICE / "research" / "data" / "p348s"
RIS = p348.RIS
M5 = 288
G0, G1 = p348.sc.giorno(2018, 1, 1), p348.sc.giorno(2021, 1, 1)
T0, N = G0 * M5, (G1 - G0) * M5
VERSIONI = p348.VERSIONI
COSTI = {"prova": (0.0002, 0.0005), "pronti": (0.001, 0.001)}      # (commissione ordine limite, a mercato); lo scarto è a parte
URL = "https://data.binance.vision/data/spot/monthly/klines/{s}/5m/{s}-5m-{m}.zip"
TETTO = 3 * 10**9


def universo():
    """mese -> le 50 coppie in Bitcoin con il volume medio (in Bitcoin) più alto nei 30 giorni prima, tutti presenti."""
    from research.programma7 import trecentotrentaduesima as s332
    pan = s332.pannello()                                       # già senza stabili, gettoni a leva e incartate
    nomi, t0 = pan["simboli"], pan["t0"]
    with np.errstate(all="ignore"):
        V = pan["quote_volume"] / pan["close"][:, [0]]          # di nuovo in Bitcoin
    out = {}
    for m in pd.period_range("2018-01", "2020-12", freq="M"):
        i = (m.start_time - pd.Timestamp("1970-01-01")).days - t0
        W = V[i - 30:i, 1:]
        J = np.flatnonzero((np.isfinite(W) & (W > 0)).all(0))
        J = J[np.argsort(-W[:, J].mean(0), kind="stable")][:50]
        out[str(m)] = [nomi[j + 1][:-4] + "BTC" for j in J]
    return out


def uno(ses, s, m):
    assert m <= "2020-12"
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
    if r.status_code == 200:
        z = zipfile.ZipFile(io.BytesIO(r.content))
        d = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4], low_memory=False)
        d = d[pd.to_numeric(d[0], errors="coerce").notna()].astype(float)
        t = d[0].to_numpy(np.int64) // 300_000
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(".tmp.npz")
        np.savez_compressed(tmp, t=t, ohlc=d[[1, 2, 3, 4]].to_numpy(float).T)
        tmp.replace(f)
        riga.update(byte_scaricati=len(r.content), sha256_zip=hashlib.sha256(r.content).hexdigest())
    with (RIS / "controllo_2018_scarico.jsonl").open("a") as out:
        out.write(json.dumps(riga) + "\n")
    return riga["byte_scaricati"]


def scarico():
    u = universo()
    (RIS / "controllo_2018_universo.json").write_text(json.dumps(u))
    lavori = set()                                              # il mese dell'universo, quello prima (riferimento) e quello dopo (uscite)
    for m, x in u.items():
        p = pd.Period(m, "M")
        for q in (p - 1, p, p + 1):
            if str(q) <= "2020-12":
                lavori |= {(s, str(q)) for s in x}
    lavori = sorted(lavori)
    print("monete", len({s for s, _ in lavori}), "file", len(lavori), flush=True)
    ses = requests.Session()
    ses.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=8))
    tot, t = 0, time.time()
    with ThreadPoolExecutor(4) as ex:
        for k in range(0, len(lavori), 40):
            if tot > TETTO:
                raise SystemExit("FERMO: oltre 3 GB")
            tot += sum(ex.map(lambda x: uno(ses, *x), lavori[k:k + 40]))
            print(f"{min(k + 40, len(lavori))}/{len(lavori)} {tot / 1e9:.2f} GB {time.time() - t:.0f}s", flush=True)
    print("FINITO", flush=True)


def cinque(simbolo):
    """Griglia 2018-2020 con un mese in più davanti (dicembre 2017) per il riferimento. Rende (4, prima + N)."""
    prima = 31 * M5
    a = np.full((4, prima + N), np.nan)
    for f in sorted((DATI / simbolo).glob("????-??.npz")):
        z = np.load(f)
        i = z["t"] - (T0 - prima)
        k = (i >= 0) & (i < prima + N)
        a[:, i[k]] = z["ohlc"][:, k]
    return a[:, prima - 12:]                                    # 12 candele (un'ora) prima del 2018


def riferimento(c):
    """Per ogni candela, l'ultima chiusura disponibile dell'ora intera prima (NaN se quell'ora non ha candele)."""
    ore = c[: len(c) // 12 * 12].reshape(-1, 12)
    ultima = pd.DataFrame(ore).ffill(axis=1).to_numpy()[:, -1]
    return np.repeat(np.r_[np.nan, ultima[:-1]], 12)


def candidati_di(s, A13, dentro, X, severa):
    """A13: la griglia con un'ora in più davanti."""
    A, R = A13[:, 12:], riferimento(A13[3])[12:]
    uni = np.ones_like(A)
    return p348.candidati(s, A, uni, np.ones(A.shape[1]), R, dentro, X, severa)


def portafoglio(cand, commissioni, n=N):
    """Conto in Bitcoin, composto, senza copertura. Rende (equity alle 00:00, operazioni)."""
    lim, mer = commissioni
    cand = sorted(cand, key=lambda x: (x["t"], x["cl"] / x["L"], x["s"]))
    giorni = n // M5
    E = np.full(giorni + 1, np.nan)
    E[0] = 1.0
    ops, aperte, riposo, fatto, incassato = [], [], {}, 0, 0.0

    def segna(fino):
        nonlocal fatto, incassato
        for d in range(fatto + 1, fino + 1):
            m, vive, tot = d * M5, [], 0.0
            for op in aperte:
                if op["u"] < m:
                    incassato += op["netto"]
                else:
                    tot += op["q"] * (op["segni"][m][0] - op["L"]) - op["spese_in"]
                    vive.append(op)
            aperte[:] = vive
            E[d] = 1.0 + incassato + tot
        fatto = max(fatto, fino)

    for x in cand:
        s, t, u = x["s"], x["t"], x["u"]
        segna(t // M5)
        if t <= riposo.get(s, -1) or sum(op["u"] >= t for op in aperte) >= p348.POSTI:
            continue
        cap = float(E[t // M5])
        q = p348.QUOTA * cap / x["L"]
        base = s[:-3] + "USDT"                                  # scarto della prova: 0,01% ETH, 0,02% le altre
        sm = p348.scarto(base)
        spese_in = q * x["L"] * lim
        spese_out = q * x["px"] * (lim if x["tipo"] == "limite" else mer + sm)
        lordo = q * (x["px"] - x["L"])
        op = dict(x, q=q, cap=cap, spese_in=spese_in, lordo=lordo, spese=-(spese_in + spese_out), netto=lordo - spese_in - spese_out)
        ops.append(op)
        aperte.append(op)
        riposo[s] = u + M5
    segna(giorni)
    return E, ops


def misure(E, ops):
    idx = np.arange(G0, G1)
    g = pd.Series(E[1:] / E[:-1] - 1, index=idx)
    anni = np.array([int(p348.sc.data(int(k))[:4]) for k in idx])
    d = pd.DataFrame([dict(s=o["s"], giorno=o["t"] // M5 + G0, giorno_uscita=o["u"] // M5 + G0, tipo=o["tipo"], L=o["L"], px=o["px"],
                           lordo=o["lordo"], spese=o["spese"], netto=o["netto"], cap=o["cap"]) for o in ops])
    d["anno"] = [int(p348.sc.data(int(k))[:4]) for k in d.giorno]
    out = {}
    for a in (2018, 2019, 2020):
        eq = (1 + g[anni == a]).cumprod()
        y = d[d.anno == a]
        out[a] = dict(netto_composto=float(eq.iloc[-1] - 1), discesa=float((eq / np.maximum(eq.cummax(), 1.0) - 1).min()),
                      entrate=len(y), vinte=float((y.netto > 0).mean()), lordo_q=float((y.lordo / y.cap).sum()),
                      spese_q=float((y.spese / y.cap).sum()), peggiore=float((y.netto / y.cap).min()))
    tutto = pd.Series(E)
    return g, d, dict(anni=out, composto=float(E[-1] - 1), discesa=float((tutto / tutto.cummax() - 1).min()), entrate=len(d),
                      uscite=d.tipo.value_counts().to_dict())


def esegui():
    u = json.loads((RIS / "controllo_2018_universo.json").read_text())
    liste = {(v, sev): [] for v in VERSIONI for sev in (False, True)}
    mancanti = attese = 0
    for s in sorted({c for x in u.values() for c in x}):
        A = cinque(s)
        dentro = np.zeros(N, bool)
        for m, x in u.items():
            if s in x:
                p = pd.Period(m, "M")
                a = (p.start_time - pd.Timestamp("1970-01-01")).days - G0
                dentro[a * M5:(a + p.days_in_month) * M5] = True
        attese += int(dentro.sum())
        mancanti += int((dentro & ~np.isfinite(A[3, 12:])).sum())
        for v, sev in liste:
            liste[(v, sev)] += candidati_di(s, A, dentro, VERSIONI[v], sev)
    tutto = {"candele_mancanti": mancanti, "candele_attese": attese, "versioni": {}}
    for (v, sev), cand in liste.items():
        for nome, comm in (COSTI.items() if not sev else [("severa", COSTI["prova"])]):
            g, d, r = misure(*portafoglio(cand, comm))
            tutto["versioni"].setdefault(v, {})[nome] = r
            g.rename("netto").rename_axis("giorno").to_csv(RIS / f"controllo_2018_giorni_{v}_{nome}.csv.gz")
            if nome == "prova":
                d.set_index("giorno_uscita").to_csv(RIS / f"controllo_2018_operazioni_{v}.csv.gz")
    (RIS / "controllo_2018_misure.json").write_text(json.dumps(tutto, indent=1, default=float) + "\n")
    print("candele mancanti", mancanti, "su", attese)
    for v, x in sorted(tutto["versioni"].items()):
        for nome, r in x.items():
            print(v, nome, " ".join(f"{a}: {y['netto_composto'] * 100:+.1f}% (disc {y['discesa'] * 100:.0f}, n {y['entrate']})"
                                    for a, y in r["anni"].items()), f"| tutto {r['composto'] * 100:+.0f}% disc {r['discesa'] * 100:.0f}% n {r['entrate']}")


def sintetico():
    n = 2 * M5
    A = np.full((4, 12 + n), 1.0)
    A[:, 22] = [1, 1, .9, .95]                                  # candela 10 della griglia: riempito a 0,92
    A[:, 23] = [.95, 1.01, .95, 1]
    c = candidati_di("XBTC", A, np.ones(n, bool), 0.08, False)
    assert [(x["t"], x["u"], x["tipo"], round(x["L"], 6), x["px"]) for x in c] == [(10, 11, "limite", 0.92, 1.0)]
    E, ops = portafoglio(c, COSTI["pronti"], n)
    q = 0.1 / 0.92
    assert abs(E[-1] - 1 - (q * 0.08 - q * 0.92 * 0.001 - q * 0.001)) < 1e-12
    r = riferimento(A[3])
    assert np.isnan(r[:12]).all() and r[24] == A[3, 23]
    print("prove su dati inventati: tutte superate")


if __name__ == "__main__":
    {"scarico": scarico, "sintetico": sintetico, "esegui": esegui}[sys.argv[1]]()
