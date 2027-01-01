#!/usr/bin/env python3
"""Audit della prova 348: il programma del periodo chiuso (`trecentoquarantottesima_vault.py`) provato SENZA aprirlo.
Uso: python3 audits/repro/prova348_chiuso_2027-01-01.py COMANDO
  secco     `_apri` intero sul 2023-2024 con apertura finta in memoria, cartelle dirottate e un blocco su ogni indirizzo del 2025-2026; il mese finale letto dai file dei giorni
  confronto le stesse operazioni rifatte col motore dell'auditor (scritto da zero)
  parita    `parita` con le cartelle dirottate
  nomi      universo del 2025-2026: solo nomi, tipi e presenze (mai prezzi o volumi)
  casi      operazione senza copertura, momento peggiore con un prezzo mancante, seconda corsa, criterio ai bordi"""
import importlib.util
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

RADICE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RADICE))
SC = Path("/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/v348")
from research.programma6 import seconda as sc  # noqa: E402
from research.programma7 import trecentoquarantottesima as p  # noqa: E402
from research.programma7 import trecentoquarantottesima_vault as v  # noqa: E402
from research.src import prove, vault  # noqa: E402

CHIUSO = re.compile(r"202[56]-\d\d|202[789]")
_vera = urllib.request.urlopen
visti = []


def guardia(u, *a, **k):
    t = u if isinstance(u, str) else u.full_url
    if CHIUSO.search(t):
        raise AssertionError("indirizzo del periodo chiuso: " + t)
    visti.append(t)
    return _vera(t, *a, **k)


def dirotta(nome):
    urllib.request.urlopen = guardia
    v.OUT = SC / nome
    v.DATIV = SC / "dati"
    v.OUT.mkdir(parents=True, exist_ok=True)
    righe = []
    prove.registra = lambda *a, **k: righe.append((a, k))
    return righe


def secco():
    righe = dirotta("secco")
    v.INIZIO, v.FINE = sc.giorno(2023, 1, 1), sc.giorno(2024, 12, 31)
    vault.pannello_aperto = lambda n: vault.pannello_sviluppo()
    vault.ore_aperte = lambda n, s: vault.ore_sviluppo(s)
    veri_mesi = pd.period_range
    # nel programma i mesi cominciano dal 2025-01: qui la stessa riga con il 2023-01
    v.pd = type("pd", (), {k: getattr(pd, k) for k in dir(pd) if not k.startswith("__")})
    v.pd.period_range = staticmethod(lambda a, b=None, **k: veri_mesi({"2025-01": "2023-01", "2024-12": "2022-12"}.get(str(a), a), b, **k))
    vera = v.prendi
    v.prendi = lambda u: None if "/monthly/klines/" in u and u.endswith("5m-2024-12.zip") else vera(u)      # come il mese in corso: solo i file dei giorni
    t = time.time()
    v._apri()
    print("secondi", round(time.time() - t), "richieste", len(visti), "GB", round(v.BYTE[0] / 1e9, 2), "registrate", [(a[1], a[6] if len(a) > 6 else None) for a, _ in righe])


def _modulo(nome, f):
    s = importlib.util.spec_from_file_location(nome, Path(__file__).with_name(f))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def confronto():
    """Operazioni della prova a secco contro il motore dell'auditor sugli stessi file scaricati; poi con 500 USDT (copertura quasi sempre sotto il minimo)."""
    dirotta("confronto")
    os.environ["P348_CACHE"] = str(SC / "c")
    z = _modulo("z348", "prova348_2027-01-01.py")
    co = _modulo("c348", "prova348_controlli_2027-01-01.py")
    C = SC / "c"
    (C / "m").mkdir(parents=True, exist_ok=True)
    u = json.loads((SC / "secco" / "universo.json").read_text())
    idx = np.arange((z.G0 - 1) * 24, z.G1 * 24)

    def cinque(s):
        a = np.full((4, z.N), np.nan)
        for f in sorted((SC / "dati" / s).glob("????-??.npz")):
            q = np.load(f)
            i = q["t"] - z.G0 * 288
            k = (i >= 0) & (i < z.N)
            a[:, i[k]] = q["ohlc"][:, k]
        return a

    def ore(c, a):
        H = vault.ore_sviluppo(c).reindex(idx)[["open", "high", "low", "close"]].to_numpy(float).T.copy()
        h5 = a[3][11::12]
        m = ~np.isfinite(H[3][24:]) & np.isfinite(h5)
        H[3][24:][m] = h5[m]
        return H, int(m.sum())

    B = cinque("BTCUSDT")
    np.save(C / "btc5.npy", B)
    np.save(C / "btc_ore.npy", ore("BTCUSDT", B)[0])
    M, riempite = {}, 0
    for c in sorted({x for y in u.values() for x in y}) + ["BTCUSDT"]:
        base, _, al = sc.simbolo_base(c)
        a = B if c == "BTCUSDT" else cinque(base)
        if al is not None:
            a[:, max(0, min(z.N, (al - z.G0) * 288)):] = np.nan
        f = sc._regolamenti(base, api=False)[0]
        k = f["ts"].to_numpy(np.int64) // 300_000 - z.G0 * 288
        ok = (k >= 0) & (k < z.N)
        np.save(C / "m" / f"{c}.fund.npy", np.vstack([k[ok], f["tasso"].to_numpy(float)[ok]]))
        if c == "BTCUSDT" or not np.isfinite(a[3]).any():
            continue
        h, n = ore(c, a)
        riempite += n
        w = np.flatnonzero(np.isfinite(a[3]))
        np.save(C / "m" / f"{c}.npy", a[:, w[0]:w[-1] + 1])
        np.save(C / "m" / f"{c}.ore.npy", h)
        M[c] = dict(base=base, lo=int(w[0]), hi=int(w[-1]) + 1, universo=[m for m, x in u.items() if c in x])
    (C / "meta.json").write_text(json.dumps(M))
    for mod in (z, co.z):
        mod.CACHE, mod.META, mod._BTC = C, M, None
    ev = z.eventi(0.12)
    eq, d, _ = z.conto(ev)
    so = pd.read_csv(SC / "secco" / "vault_operazioni_C.csv.gz")
    sposta = (sc.giorno(2023, 1, 1) - z.G0) * 288
    so["t"] += sposta
    so["u"] += sposta
    m = d.merge(so, on=["s", "t"], how="outer", suffixes=("", "_p"), indicator=True)
    mis = json.loads((SC / "secco" / "misure.json").read_text())
    w = z.settimane(eq)
    w = w[w.index >= sc.giorno(2023, 1, 2)]
    g = pd.Series(eq[1:] / eq[:-1] - 1, index=np.arange(z.G0, z.G1))
    an = {a: float((1 + g[z.anno(g.index) == a]).prod() - 1) for a in (2023, 2024)}
    r = dict(mie=len(d), sue=len(so), solo_in_una=int((m._merge != "both").sum()), uscite_diverse=int((m.u != m.u_p).sum()), netto_diff=float((m.netto - m.netto_p).abs().max()),
             anni_miei=an, anni_suoi=mis["C"]["per_anno"], sharpe_mio=float(w.mean() / w.std() * 52 ** .5), sharpe_suo=mis["C"]["sharpe_settimane"], finale=(float(eq[-1]), mis["C"]["finale"]), ore_prese_dai_5_minuti=riempite)
    print(r)
    eq5, d5, _ = co.conto_regole(ev, 300.0)
    g0, g1 = sc.giorno(2023, 1, 1), sc.giorno(2025, 1, 1)
    with v.motore(g0, g1, [SC / "dati"], vault.ore_sviluppo, lambda s, api=False: sc._regolamenti(s, api=False), True):
        racc = {}
        E5, o5, s5 = p.calcola("C", False, vault.pannello_sviluppo(), u, v.filtri(), raccolta=racc, solo_copertura=True, capitale=300.0)
        o5 = pd.DataFrame([{k: o[k] for k in ("s", "t", "qb", "netto", "funding")} for o in o5])
        o5["t"] += sposta
        m = d5.merge(o5, on=["s", "t"], how="outer", suffixes=("", "_p"), indicator=True)
        print("300 USDT:", len(d5), len(o5), "scoperte", int((o5.qb == 0).sum()), s5, "diverse", int((m._merge != "both").sum()), "netto", float((m.netto - m.netto_p).abs().max()), "funding", float((m.funding - m.funding_p).abs().max()),
              "finale", float(eq5[-1]), float(E5[-1]))


def casi():
    dirotta("casi")
    M5 = 288
    # 1. momento peggiore: due posizioni, una senza prezzo di riferimento
    d = pd.DataFrame([dict(s="AUSDT", t=12, u=100, L=88.0, q=1.0, qb=0.0, b0=40000.0, netto=-5.0), dict(s="BUSDT", t=12, u=100, L=88.0, q=1.0, qb=0.0, b0=40000.0, netto=-5.0)])
    E = np.array([1000.0, 990.0])

    def leggi(tipo, s, g):
        if s == "BTCUSDT":
            return np.full((3, 1440), 40000.0)
        return np.full((3, 1440), np.nan) if s == "BUSDT" else np.vstack([np.full(1440, 90.0), np.full(1440, 40.0), np.full(1440, 50.0)])

    r = v.momento_peggiore(E, d, [v.INIZIO], v.INIZIO, None, "x", leggi)[0]
    print("una posizione perde 48 su 1.000, l'altra non ha il prezzo di riferimento: dalla mezzanotte", r)
    r = v.momento_peggiore(E, d[:1], [v.INIZIO], v.INIZIO, None, "x", leggi)[0]
    print("la stessa da sola:", r)
    # 2. seconda corsa
    aperto = vault.aperture
    vault.aperture = lambda: {"348": {}}
    (v.OUT / "misure.json").write_text("{}")
    try:
        v.pronto_per_aprire()
        print("seconda corsa: NON fermata")
    except SystemExit as e:
        print("seconda corsa:", e)
    (v.OUT / "misure.json").unlink()
    try:
        v.pronto_per_aprire()
        print("dopo un guasto prima del risultato: riparte")
    except SystemExit as e:
        print(e)
    vault.aperture = aperto
    # 3. ordini tolti dopo N secondi: sequenza con posti già presi, scritta a mano
    n = 3 * M5
    F = {"BTCUSDT": dict(passo=0.001, valore_minimo=50.0)}
    base = dict(u=400, L=88.0, cl=90.0, b0=40000.0, px=90.0, bx=40000.0, tipo="tempo", segni={k: (89.0, 40000.0) for k in (288,)})
    primi = [dict(base, s=f"P{i}USDT", t=5) for i in range(6)]
    poi = [dict(base, s=f"Q{i}USDT", t=20, cl=90 - i) for i in range(12)]                    # l'ordine per chiusura è l'opposto di quello per secondo
    tempi = {f"Q{i}USDT": float(3 * i) for i in range(12)}
    for rit, atteso in ((0, 4), (5, 5), (6, 6), (60, 12)):
        _, o, _, senza = v.tolti_dopo(primi + poi, lambda *a: [], F, n, rit, {}, 0, None, lambda b, g, tr: {k: tempi[k[0]] for k, _a, _L in tr})
        q = sorted(x["s"] for x in o if x["s"][0] == "Q")
        print("ritardo", rit, "entrate nella candela", len(q), "attese", atteso, "sono le prime", set(q) == {f"Q{i}USDT" for i in range(atteso)})
    for m in ({"per_anno": {2025: 1e-9, 2026: 1e-9}, "sharpe_settimane": .5}, {"per_anno": {2025: 0.0, 2026: .1}, "sharpe_settimane": 3}, {"per_anno": {2025: .1}, "sharpe_settimane": 3}, {"per_anno": {2025: .3, 2026: .1}, "sharpe_settimane": .4999}):
        print("criterio", m, v.criterio(m)["passa"])


def parita():
    dirotta("parita")
    v.DATIV = SC / "dati_parita"
    v.parita()
    a = json.loads((v.OUT / "parita.json").read_text())
    print({k: a["allora"][k] for k in ("operazioni", "composto", "finale", "uguale")}, {k: a["buchi_riempiti"][k] for k in ("operazioni", "composto", "mesi_cambiati")})
    print("richieste", len(visti), "mesi più tardi", max(re.findall(r"-(\d{4}-\d\d)", " ".join(visti)) or ["nessuno"]))


def nomi():
    """Universo: taglio (i volumi dopo il primo del mese non contano), posti occupati da monete già morte, file dei tipi, tutto sul solo sviluppo; per il 2025-2026 solo nomi, tipi e presenze."""
    from research.programma6 import tipi_contratto as tc
    pan = vault.pannello_sviluppo()
    mesi = [str(m) for m in pd.period_range("2021-01", "2024-12", freq="M")]
    u, _ = v.universo(pan, mesi, True)
    rng = np.random.default_rng(348)
    div = 0
    for m in ("2021-06", "2022-05", "2023-06", "2024-07", "2024-12"):
        i = v.giorno_di(m + "-01") - int(pan["t0"])
        V = pan["quote_volume"].copy()
        V[i:] *= rng.uniform(.01, 100, V[i:].shape)
        div += v.universo(dict(pan, quote_volume=V), [m], True)[0][m] != u[m]
    print("universo con i volumi futuri a caso: mesi diversi", div, "su 5")
    V, t0, N_ = pan["quote_volume"], int(pan["t0"]), list(pan["simboli"])
    morti = []
    for m, x in u.items():
        i = v.giorno_di(m + "-01") - t0
        j = i + pd.Period(m, "M").days_in_month
        morti += [(m, c) for c in x if not (np.nan_to_num(V[i:j, N_.index(c)]) > 0).any()]
    print("posti occupati da monete senza nessuno scambio nel mese (sviluppo):", len(morti), "su", sum(map(len, u.values())), morti[:12])
    t = tc.leggi()
    intero = sc.pannello()
    a = sc.giorno(2025, 1, 1) - int(intero["t0"])
    pres = (np.nan_to_num(intero["quote_volume"][a:]) > 0)
    base = [sc.simbolo_base(n, intero.get("rilanci"))[0] for n in intero["simboli"]]
    fu = v.fuori_di(intero)
    vivi = [(n, b) for n, b, k in zip(intero["simboli"], base, pres.any(0)) if k]
    print("2025-2026, solo nomi: contratti vivi", len(vivi), "fuori", sorted(n for n, b in vivi if b in fu), "| senza tipo", [n for n, b in vivi if b not in t])
    nuovi = sorted(s for s, x in t.items() if s not in set(intero["simboli"]) and tc.e_moneta_ricerca(x))
    print("monete nei tipi e non nel pannello:", len(nuovi), nuovi[:40])


def giorni():
    """I giorni guardati dal programma contro i dieci peggiori veri: minimo del conto con le candele da 5 minuti già in casa, poi al minuto con la funzione del programma."""
    dirotta("giorni")
    g0 = sc.giorno(2023, 1, 1)
    d = pd.read_csv(SC / "secco" / "vault_operazioni_C.csv.gz")
    gg = pd.read_csv(SC / "secco" / "vault_giorni_C.csv.gz").set_index("giorno").netto
    E = 1000 * np.r_[1.0, (1 + gg.to_numpy()).cumprod()]
    visti_ = set(v.giorni_da_guardare(gg, d, g0))
    with v.motore(g0, sc.giorno(2025, 1, 1), [SC / "dati"], vault.ore_sviluppo, None, False):
        cinque = {c: p.cinque(sc.simbolo_base(c)[0]) for c in set(d.s) | {"BTCUSDT"}}
    tutti = {}
    for g in range(g0, sc.giorno(2025, 1, 1)):
        k = g - g0
        su = d[(d.t // 288 <= k) & (d.u // 288 >= k)]
        if not len(su):
            continue
        tot = np.zeros(288)
        B = cinque["BTCUSDT"][:, k * 288:(k + 1) * 288]
        for o in su.itertuples():
            a = cinque[o.s]
            parte = 0.0
            if o.t // 288 < k:
                parte = o.q * (a[3, k * 288 - 1] - o.L) - o.qb * (cinque["BTCUSDT"][3, k * 288 - 1] - o.b0)
            da, al = max(o.t - k * 288, 0), min(o.u - k * 288, 287)
            tot[da:al + 1] += o.q * (a[2, k * 288 + da:k * 288 + al + 1] - o.L) - o.qb * (B[1, da:al + 1] - o.b0) - parte
            if al < 287:
                tot[al + 1:] += o.netto - parte
        tutti[g] = float(np.nanmin(tot) / E[k])
    x = pd.Series(tutti).nsmallest(10)
    print("dieci giorni peggiori col minimo a 5 minuti:", [(sc.data(int(g)), round(a, 3), "guardato" if g in visti_ else "NON GUARDATO") for g, a in x.items()])
    fuori = [int(g) for g in x.index if g not in visti_]
    print("al minuto con la funzione del programma:", [(r["giorno"], round(r["dalla_mezzanotte"], 3), r["posizioni"]) for r in v.momento_peggiore(E, d, fuori, g0, None, "klines")])


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
