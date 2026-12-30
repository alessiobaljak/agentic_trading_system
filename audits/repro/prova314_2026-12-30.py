#!/usr/bin/env python3
"""Audit della prova 314 (ordine in attesa sulla moneta che si stacca dalle sue simili; variante B, A e C accanto), 30 dicembre 2026.
Regole `research/programma7/TRECENTOQUATTORDICESIMA.md` 0a7198f e 722200a, codice e risultati 8b2cf7f. Solo 2021-2024: niente si legge dopo.

Uso (dalla radice del repository):
    python3 -I audits/repro/prova314_2026-12-30.py PARTI --cache CACHE
Parti:
  `rifai`    `conti` della prova con i risultati dirottati in CACHE/ris e il registro spento; confronto dei file con quelli della prova.
  `motore`   motore dell'auditor scritto da zero (universo, indice, livello, uscite minuto per minuto, conto) contro le operazioni della prova.
  `esecuzione` `cinque` `lento` `sensi` `sensi_G`  corse del motore dell'auditor con altre regole (elenchi in `GRUPPI`): uscita al livello, vendita in
             ritardo, passaggi, ritardi, stop che scivola; livello rifatto ogni 2-15 minuti; stop e vendita in ritardo; parametri vicini.
  `conc`     concentrazione: giorni, monete, meta' delle monete, ricampionamento a giorni, climi, misure.
  `minimi`   ordini da 20 USDT contro i filtri veri del conto.
  `taglio`   livelli rifatti con i dati tagliati al minuto prima.   `dati`  candele riscaricate contro la copia della prova.
  `esame` (4 minuti, col mazzo)   `esame_scambi`  conto con le entrate rifatte sugli scambi (dopo `prova314_scambi_` e `prova314_rivedi_`).
  `extra`    filtro dei prezzi, margine, finestre del criterio chiuso (vuole CACHE/ei.json: exchangeInfo pubblico).   `folla`  entrate perse, spese doppie.
Esiti in `audits/repro/prova314_2026-12-30_esito_<parte>.json`. Non scrive fuori da `audits/` e dalla cartella di cache. Mai il registro.
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import sys
import time
import warnings
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
sys.path.insert(0, str(RADICE))
P7 = RADICE / "research" / "programma7"
RIS = P7 / "risultati_trecentoquattordicesima"

from research.src import prove, vault  # noqa: E402

prove.registra = lambda *a, **k: None          # l'auditor non scrive mai nel registro delle varianti
from research.programma6 import asticella as ast, seconda as sc, terza as te  # noqa: E402
from research.programma7 import trecentoquattordicesima as T  # noqa: E402

warnings.filterwarnings("ignore")
G0 = 18627                                       # 31 dicembre 2020
G1 = 20088                                       # 31 dicembre 2024
assert pd.Timestamp(G0 * 86400, unit="s") == pd.Timestamp("2020-12-31") and pd.Timestamp(G1 * 86400, unit="s") == pd.Timestamp("2024-12-31")
ND = G1 - G0 + 1
NM = ND * 1440
ANNI = (2021, 2022, 2023, 2024)
ANNO_G = pd.to_datetime(np.arange(G0, G1 + 1) * 86400, unit="s").year.to_numpy()
BASE = dict(k=0.10, rif="simili", win=60, minv=50, obi=0.5, stop=1.0, dur=240, passa=0.0, passa_g=0.0, ogni=1, fase=0, rit=0, posti=25,
            blocco=1440, nuni=100, uscita="regole", dopo=0, stop_scivola=0.0, quota=0.02, meta=None, lento=0)


def salva(parte, d):
    conv = lambda o: o.tolist() if hasattr(o, "tolist") else str(o)
    f = QUI / f"prova314_2026-12-30_esito_{parte}.json"
    f.write_text(json.dumps(d, indent=1, ensure_ascii=False, default=conv) + "\n")


# ------------------------------------------------------------------ rifai
def rifai(cache):
    dest = cache / "ris"
    T.RIS = dest
    T.prove.registra = lambda *a, **k: None
    T.conti()
    out = {}
    for f in sorted(dest.glob("*")):
        v = RIS / f.name
        a, b = f.read_bytes(), v.read_bytes()
        if f.suffix == ".gz":
            a, b = gzip.decompress(a), gzip.decompress(b)
        out[f.name] = "uguale" if a == b else "DIVERSO"
    print(out)
    salva("rifai", out)


# ------------------------------------------------------------------ universo dell'auditor
def mio_universo(n=100):
    pan = vault.pannello_sviluppo()
    nomi, t0, Q = pan["simboli"], pan["t0"], pan["quote_volume"]
    fuori = {"USDCUSDT", "BUSDUSDT", "TUSDUSDT", "FDUSDUSDT", "USDPUSDT", "DAIUSDT", "EURUSDT", "GBPUSDT", "BTCDOMUSDT", "DEFIUSDT"}
    U = {}
    for g in range(G0, G1 + 1):
        i = g - t0
        X = Q[i - 30:i]                          # i 30 giorni prima, senza il giorno stesso
        pieni = np.isfinite(X).all(0)
        m = np.where(pieni, np.median(np.where(np.isfinite(X), X, 0), axis=0), 0)
        c = [(-m[j], j) for j in np.flatnonzero(m > 0) if nomi[j].split("_prima_del_")[0] not in fuori]
        U[g] = [nomi[j] for _, j in sorted(c)[:n]]
    return U, pan["rilanci"]


# ------------------------------------------------------------------ motore dell'auditor
def esito(O, H, L, C, m, p, c):
    """Uscita minuto per minuto, ciclo esplicito. O, H, L, C: vettori della moneta. Restituisce (minuto, prezzo, tipo, a_limite)."""
    n = len(C)
    G, S = p * (1 + c["k"] * c["obi"]), p * (1 - c["k"] * c["stop"])
    sl = 1 - c["stop_scivola"]
    if L[m] <= S and not c["lento"]:
        return m, min(S, O[m]) * sl, "stop", False
    ultimo = m
    for q in range(m + 1, n):
        if not np.isfinite(O[q]):
            continue
        ultimo = q
        if q <= m + c["lento"] - 1:              # `lento` = 1: stop e obiettivo partono all'inizio del minuto dopo; 2: un minuto piu' tardi...
            continue
        o, h, l = O[q], H[q], L[q]
        pronto = q > m + c["dopo"]               # l'ordine di vendita parte `dopo` minuti piu' tardi (lo stop c'e' da subito)
        if o <= S:
            return q, o * sl, "stop", False
        if q >= m + c["dur"]:
            return q, o, ("obiettivo a mercato" if o >= G else "tempo"), False
        if pronto and o >= G:
            if c["uscita"] == "G":
                return q, G, "obiettivo a mercato", True
            return q, o, "obiettivo a mercato", False
        if l <= S:
            return q, S * sl, "stop", False
        if pronto and (h >= G * (1 + c["passa_g"]) if c["passa_g"] else h > G):
            return q, G, "obiettivo", True
    return ultimo, C[ultimo], "ultimo prezzo", False


def corri(lista, cache=None, posizioni=False):
    """lista: [(nome, cfg)]. Una sola passata sui blocchi mensili per tutte le configurazioni."""
    U, ril = mio_universo(100)
    st = {n: {"ap": [], "ult": {}, "op": [], "persi": 0} for n, _ in lista}
    mesi = {}
    for g in range(G0 + 1, G1 + 1):
        mesi.setdefault(str(pd.Timestamp(g * 86400, unit="s"))[:7], []).append(g)
    for mese, gg in mesi.items():
        a, b = gg[0] - 1, min(G1, gg[-1] + 2)
        cols = sorted({x for g in range(a, gg[-1] + 1) for x in U[g]})
        O, H, L, C = T._blocco(cols, a, b, ril)
        n = len(C)
        pos = {x: j for j, x in enumerate(cols)}
        r = np.vstack([np.full((1, len(cols)), np.nan), C[1:] / C[:-1] - 1])
        BT = C[:, pos["BTCUSDT"]]
        ind = {}
        for nu in {c["nuni"] for _, c in lista}:
            f = np.zeros(n)
            ok = np.zeros(n, bool)
            for g in range(a, gg[-1] + 1):
                z = slice((g - a) * 1440, (g - a + 1) * 1440)
                x = r[z][:, [pos[y] for y in U[g][:nu]]]
                cnt = np.isfinite(x).sum(1)
                ok[z] = cnt >= min(50, nu // 2)
                f[z] = np.where(ok[z], np.nan_to_num(np.nanmedian(x, axis=1)), 0)
            ok[0] = True
            ind[nu] = np.where(ok, np.exp(np.cumsum(np.log1p(f))), np.nan)
        liv, uni = {}, {}
        for nome, c in lista:
            nu = c["nuni"]
            if nu not in uni:
                D = np.zeros(C.shape, bool)
                for g in gg:
                    D[(g - a) * 1440:(g - a + 1) * 1440, [pos[x] for x in U[g][:nu] if x != "BTCUSDT"]] = True
                uni[nu] = D
            ch = (c["rif"], c["win"], c["minv"], nu)
            if ch not in liv:
                I = {"simili": ind[nu], "bitcoin": BT, None: np.ones(n)}[c["rif"]][:, None]
                X = pd.DataFrame(C / I).rolling(c["win"], min_periods=c["minv"]).mean().to_numpy()
                liv[ch] = np.vstack([np.full((1, C.shape[1]), np.nan), (X * I)[:-1]])          # livello del minuto m con i dati fino a m-1
            P = liv[ch] * (1 - c["k"])
            prima = np.vstack([np.full((1, C.shape[1]), np.nan), C[:-1]])
            if c["rit"]:
                d = c["rit"]
                P = np.vstack([np.full((d, C.shape[1]), np.nan), P[:-d]])
                prima = np.vstack([np.full((d, C.shape[1]), np.nan), prima[:-d]])
            if c["ogni"] > 1:                    # livello e controllo «gia' sotto» solo ai minuti d'aggiornamento
                u = np.arange(n)
                u = np.maximum(u - (u - c["fase"]) % c["ogni"], 0)
                P, prima = P[u], prima[u]
            cand = uni[nu] & (prima > P) & ((L <= P * (1 - c["passa"])) if c["passa"] else (L < P))
            if c["meta"] is not None:
                cand &= np.array([x in c["meta"] for x in cols])[None, :]
            S = st[nome]
            mm, jj = np.nonzero(cand)
            t0 = (a - G0) * 1440
            pr, tenuti = -1, 0
            for m, j in zip(mm.tolist(), jj.tolist()):
                t = t0 + m
                if t != pr:
                    S["ap"] = [x for x in S["ap"] if x >= t]          # chi esce nel minuto prima ha gia' liberato il posto
                    tenuti, pr = len(S["ap"]), t
                col = cols[j]
                if col in S["ult"] and t < S["ult"][col] + c["blocco"]:
                    continue
                if tenuti >= c["posti"]:
                    S["persi"] += 1
                    continue
                p = P[m, j]
                x, X, tipo, lim = esito(O[:, j], H[:, j], L[:, j], C[:, j], m, p, c)
                if tipo == "ultimo prezzo" and t0 + x >= NM - 1:
                    tipo = "fine periodo"
                ch_ = pd.Series(C[m:x + 1, j]).ffill().to_numpy()
                lo_ = np.where(np.isfinite(L[m:x + 1, j]), L[m:x + 1, j], ch_)
                simb = col.split("_prima_del_")[0]
                fm, fr, _ = T._funding(simb)
                s_ = (fm > t) & (fm <= t0 + x)
                fu = [(int(q), float(w * (O[q - t0, j] if np.isfinite(O[q - t0, j]) else ch_[q - t0 - m]) / p)) for q, w in zip(fm[s_], fr[s_])]
                S["ap"].append(t0 + x)
                S["ult"][col] = t
                S["op"].append((t, t0 + x, col, p, X, tipo, lim, ch_[:-1] / p - 1, lo_[:-1] / p - 1, fu, O[m, j], L[m, j]))
    return {n: (st[n]["op"], st[n]["persi"], dict(lista)[n]) for n, _ in lista}


def conto(op, c, minuti=True):
    op = sorted(op, key=lambda z: (z[0], z[2]))
    cassa, mc, ml = np.zeros(NM), np.zeros(NM), np.zeros(NM)
    V, righe = {}, []
    tot, fin = 1.0, 0
    for (t, x, col, p, X, tipo, lim, rc, rl, fu, o0, l0) in op:
        g = t // 1440
        if g not in V:
            tot += cassa[fin:g * 1440].sum()
            fin = g * 1440
            V[g] = tot + mc[g * 1440 - 1]
        v = c["quota"] * V[g]
        s = 0.0 if lim else (0.0001 if col.split("_prima")[0] in ("ETHUSDT", "SOLUSDT", "BTCUSDT") else 0.0002)
        inc = X / p * (1 - s) * (1 - (0.0002 if lim else 0.0005))          # incasso netto dell'uscita, per 1 d'entrata
        fs = sum(w for _, w in fu)
        cassa[t] -= v * 0.0002
        cassa[x] += v * (inc - 1)
        for q, w in fu:
            cassa[q] -= v * w
        if x > t:
            mc[t:x] += v * rc
            ml[t:x] += v * rl
        righe.append((t, x, col, p, X, tipo, v, inc - 1 - 0.0002 - fs, o0, l0))
    eq = 1 + np.cumsum(cassa)
    vc, vm = eq + mc, eq + ml
    D = pd.DataFrame(righe, columns=["t", "x", "col", "p", "X", "tipo", "val", "netto", "o0", "l0"])
    return D, vc, vm


def misura(vc, vm=None):
    v = vc[1439::1440]
    g = pd.Series(v[1:] / v[:-1] - 1, index=np.arange(G0 + 1, G1 + 1))
    lun = g.index - (g.index + 3) % 7
    w = (1 + g).groupby(lun).prod() - 1
    w = w[(w.index >= 18631) & (w.index <= 20080)]                          # 4 gennaio 2021, 23 dicembre 2024
    return g, w, voto(w, g, vc, vm)


def voto(w, g=None, vc=None, vm=None):
    m = te.numeri_settimana(w)
    r = ast._robusto(w, m["settimane"], m["sharpe"], ast.RITARDI)
    anni = ast.per_anno(w)
    p = ast.probabilita_da_sola(m["sharpe"], r["settimane_efficaci"], m["asimmetria"], m["curtosi"])
    d = {"t": r["t"], "prob": p, "sharpe": m["sharpe"], "passa": bool(m["annuo"] > 0 and all(x > 0 for x in anni.values()) and r["t"] >= 3 and p >= .8)}
    if g is not None:
        d["anni"] = {a: float(np.prod(1 + g[ANNO_G[1:] == a]) - 1) for a in ANNI}
        d["totale"] = float(np.prod(1 + g) - 1)
    if vm is not None:
        pk = np.maximum.accumulate(np.concatenate([[1.0], vc[:-1]]))
        d["discesa"] = float((1 - vm / pk).max())
    return d


def riga(nome, D, d, persi=0):
    return (f"{nome:34s} n {len(D):5d} netto/op {D.netto.mean():+.3%} tot {d['totale']:+.1%} | " + " ".join(f"{100 * d['anni'][a]:+.1f}" for a in ANNI)
            + f" | t {d['t']:.2f} p {d['prob']:.3f} Sh {d['sharpe']:.2f} disc {d.get('discesa', float('nan')):.1%} {'PASSA' if d['passa'] else 'no'}")


def _lavoro(l):
    out = {}
    for n, (op, persi, c) in corri(l).items():
        D, vc, vm = conto(op, c)
        g, w, d = misura(vc, vm)
        d.update(entrate=len(D), persi=persi, netto_entrata=float(D.netto.mean()), entrate_anno={a: int((ANNO_G[D.t // 1440] == a).sum()) for a in ANNI})
        out[n] = (D, g, d)
    return out


def esegui(lista, proc=3):
    lista = [(n, {**BASE, **c}) for n, c in lista]
    if proc == 1 or len(lista) < 3:
        return _lavoro(lista)
    with Pool(proc) as p:
        out = {}
        for r in p.imap_unordered(_lavoro, [lista[i::proc] for i in range(proc)]):
            out.update(r)
    return {n: out[n] for n, _ in lista}


def motore(cache):
    L = [("A", dict(k=0.07)), ("B", {}), ("C", dict(rif="bitcoin")), ("B_libero", dict(rif=None)), ("B_coda", dict(passa=0.001, passa_g=0.001)), ("B_ritardo", dict(rit=1))]
    U, _ = T.universo()
    mio, _ = mio_universo()
    out = {"universo_uguale": all(U[g] == mio[g] for g in U)}
    import pickle
    r = esegui(L)
    for n, (D, g, d) in r.items():
        q = pd.read_csv(RIS / f"operazioni_{n}.csv.gz")
        D["mon"] = D.col.str.split("_prima").str[0]
        a = D.assign(t=D.t + G0 * 1440).set_index(["t", "mon"]).sort_index()
        b = q.set_index(["entrata_utc_minuto", "moneta"]).sort_index()
        com = a.index.intersection(b.index)
        x, y = a.loc[com], b.loc[com]
        out[n] = {"mie": len(a), "loro": len(b), "comuni": len(com), "max_diff_netto": float((x.netto - y.netto).abs().max()),
                  "max_diff_uscita_min": int((x.x + G0 * 1440 - y.uscita_utc_minuto).abs().max()), "max_diff_prezzo": float((x.p / y.prezzo_entrata - 1).abs().max()),
                  "tipi_diversi": int((x.tipo != y.uscita).sum()), **d}
        if n in "ABC":
            gg = pd.read_csv(RIS / f"giorni_{n}.csv.gz", index_col=0)["netto"]
            out[n]["max_diff_giorno"] = float((g - gg).abs().max())
        print(riga(n, D, d), {k: out[n][k] for k in ("mie", "loro", "comuni", "max_diff_netto", "tipi_diversi")}, flush=True)
    pickle.dump({n: v for n, v in r.items()}, open(cache / "motore.pkl", "wb"))
    print("universo uguale:", out["universo_uguale"])
    salva("motore", out)


GRUPPI = {
    "esecuzione": [("B", {}), ("B uscita a G", dict(uscita="G")), ("B vendita dopo 1 minuto", dict(dopo=1)), ("B vendita dopo 2 minuti", dict(dopo=2)),
                   ("B vendita dopo 1 minuto, a G", dict(dopo=1, uscita="G")), ("B vendita dopo 2 minuti, a G", dict(dopo=2, uscita="G")),
                   *[(f"B passa {x}%", dict(passa=x / 100)) for x in (0.1, 0.25, 0.5, 1.0, 2.0)],
                   *[(f"B passa {x}% e uscita a G", dict(passa=x / 100, uscita="G")) for x in (0.25, 0.5, 1.0)],
                   *[(f"B ritardo {x}", dict(rit=x)) for x in (1, 2, 3, 5)], *[(f"B ritardo {x}, uscita a G", dict(rit=x, uscita="G")) for x in (1, 2)],
                   *[(f"B stop scivola {x}%", dict(stop_scivola=x / 100)) for x in (0.5, 1, 2, 3)],
                   *[(f"B uscita a G, stop scivola {x}%", dict(stop_scivola=x / 100, uscita="G")) for x in (0.5, 1, 2, 3)],
                   ("B severo: G, passa 0,25%, ritardo 1, stop 1%", dict(uscita="G", passa=0.0025, rit=1, stop_scivola=0.01)),
                   ("A uscita a G", dict(k=0.07, uscita="G")), ("C uscita a G", dict(rif="bitcoin", uscita="G"))],
    "cinque": [(f"B ogni {o} fase {f}", dict(ogni=o, fase=f)) for o, ff in ((2, (0, 1)), (5, (0, 1, 2, 3, 4)), (10, (0, 3, 7)), (15, (0, 5, 10))) for f in ff]
              + [(f"B ogni 5 fase {f}, uscita a G", dict(ogni=5, fase=f, uscita="G")) for f in range(5)],
    "sensi": [*[(f"k {k}% (tutto in scala)", dict(k=k / 100)) for k in (8, 9, 11, 12)],
              *[(f"distanza {k}% (obiettivo 5%, stop 10%)", dict(k=k / 100, obi=5 / k, stop=10 / k)) for k in (8, 9, 11, 12)],
              *[(f"media {w} minuti", dict(win=w, minv=round(w * 5 / 6))) for w in (30, 48, 54, 66, 72, 120)],
              *[(f"obiettivo {o}", dict(obi=o)) for o in (0.4, 0.45, 0.55, 0.6)], *[(f"stop {o}", dict(stop=o)) for o in (0.8, 0.9, 1.1, 1.2)],
              *[(f"durata {o}", dict(dur=o)) for o in (30, 192, 216, 264, 288)], *[(f"posti {o}", dict(posti=o)) for o in (15, 20, 30, 99)],
              *[(f"monete {o}", dict(nuni=o)) for o in (50, 80, 90)], ("blocco 12 ore", dict(blocco=720)), ("blocco 48 ore", dict(blocco=2880))],
}
GRUPPI["lento"] = [(f"B stop e vendita partono dall'inizio del minuto +{x}", dict(lento=x)) for x in (1, 2, 3, 6, 11)] + [
    ("B quota 1%", dict(quota=0.01)), ("B quota 4%", dict(quota=0.04)), ("B quota 6%", dict(quota=0.06)), ("B tutto al 5o minuto, uscita a mercato", dict(dur=5, obi=9.0, stop=9.0)),
    ("B solo tempo 60 minuti", dict(dur=60, obi=9.0, stop=9.0)), ("B solo tempo 240 minuti", dict(obi=9.0, stop=9.0)), ("B solo tempo 1 minuto", dict(dur=1, obi=9.0, stop=9.0))]
GRUPPI["sensi_G"] = [(n + ", uscita a G", {**c, "uscita": "G"}) for n, c in GRUPPI["sensi"][:22]]


def _gruppo(g, cache):
    import pickle
    r = esegui(GRUPPI[g])
    pickle.dump({n: (D, gg, d) for n, (D, gg, d) in r.items()}, open(cache / f"{g}.pkl", "wb"))
    for n, (D, gg, d) in r.items():
        print(riga(n, D, d))
    salva(g, {n: d for n, (D, gg, d) in r.items()})


def esecuzione(cache):
    _gruppo("esecuzione", cache)


def cinque(cache):
    _gruppo("cinque", cache)


def sensi(cache):
    _gruppo("sensi", cache)


def lento(cache):
    _gruppo("lento", cache)


def sensi_G(cache):
    _gruppo("sensi_G", cache)


def _op(cache, nome="B", file="motore.pkl"):
    import pickle
    return pickle.load(open(cache / file, "rb"))[nome]


def _giorni_da_op(D, filtro=None, col="netto"):
    """Serie giornaliera senza ricomporre il conto: guadagno di ogni operazione nel giorno d'uscita, a quota fissa del 2% (composto a giorni)."""
    x = D if filtro is None else D[filtro]
    y = (0.02 * x[col]).groupby(x.x // 1440).sum()
    return pd.Series(y.reindex(np.arange(1, ND), fill_value=0.0).to_numpy(), index=np.arange(G0 + 1, G1 + 1))


def _voto_giorni(g):
    lun = g.index - (g.index + 3) % 7
    w = (1 + g).groupby(lun).prod() - 1
    w = w[(w.index >= 18631) & (w.index <= 20080)]
    return voto(w, g)


def conc(cache):
    out = {}
    pan = vault.pannello_sviluppo()
    btc = pd.Series(pan["close"][:, pan["simboli"].index("BTCUSDT")], index=np.arange(pan["t0"], pan["t0"] + len(pan["close"])))
    m30 = (btc / btc.shift(30) - 1).shift(1)
    clima = pd.Series(np.where(m30 > 0.10, "rialzo", np.where(m30 < -0.10, "ribasso", "laterale")), index=btc.index)
    for v, file, nome in (("B", "motore.pkl", "B"), ("B uscita a G", "esecuzione.pkl", "B uscita a G"), ("A", "motore.pkl", "A"), ("C", "motore.pkl", "C")):
        D, g, d = _op(cache, nome, file)
        D["mon"] = D.col.str.split("_prima").str[0]
        o = {"base": d, "approssimata": _voto_giorni(_giorni_da_op(D))}
        D["usd"] = D.val * D.netto
        tot = D.usd.sum()
        gd = D.groupby(D.t // 1440).usd.sum().sort_values(ascending=False)
        o["giorni_con_entrate"] = len(gd)
        o["quota_5_giorni"], o["quota_10_giorni"] = gd.head(5).sum() / tot, gd.head(10).sum() / tot
        o["giorni_peggiori"] = {str(pd.Timestamp((G0 + int(q)) * 86400, unit="s"))[:10]: float(x) for q, x in gd.tail(5).items()}
        me = D.groupby(pd.to_datetime((D.t + G0 * 1440) * 60, unit="s").dt.strftime("%Y-%m")).usd.sum().sort_values(ascending=False)
        o["quota_3_mesi"], o["mesi_positivi"], o["mesi"] = me.head(3).sum() / tot, int((me > 0).sum()), len(me)
        o["quota_5_operazioni"] = D.usd.nlargest(5).sum() / tot
        for q in (5, 10, 20):
            z = g.copy()
            z[z.nlargest(q).index] = 0.0
            o[f"senza_{q}_giorni_migliori"] = _voto_giorni(z)
            z = g.copy()
            z[z.nlargest(q).index] = 0.0
            z[z.nsmallest(q).index] = 0.0
            o[f"senza_{q}_migliori_e_{q}_peggiori"] = _voto_giorni(z)
        mo = D.groupby("mon").usd.sum().sort_values(ascending=False)
        o["monete"], o["monete_positive"] = len(mo), int((mo > 0).sum())
        o["quota_5_monete"], o["quota_10_monete"], o["quota_20_monete"] = (mo.head(q).sum() / tot for q in (5, 10, 20))
        o["monete_migliori"] = mo.head(8).to_dict()
        o["senza_20_monete_migliori"] = _voto_giorni(_giorni_da_op(D, ~D.mon.isin(mo.index[:20])))
        rng = np.random.default_rng(314)
        nomi = np.array(sorted(D.mon.unique()))
        meta = []
        for _ in range(1000):
            s_ = set(rng.permutation(nomi)[: len(nomi) // 2])
            q = _voto_giorni(_giorni_da_op(D, D.mon.isin(s_)))
            meta.append((q["totale"], q["t"], min(q["anni"].values()), q["passa"]))
        M = np.array(meta, float)
        o["meta_monete"] = {"totale_5_50_95": np.quantile(M[:, 0], [.05, .5, .95]), "t_5_50_95": np.quantile(M[:, 1], [.05, .5, .95]),
                            "ogni_anno_positivo": (M[:, 2] > 0).mean(), "passa": M[:, 3].mean()}
        alf = nomi[: len(nomi) // 2]
        o["prima_meta_alfabeto"], o["seconda_meta_alfabeto"] = _voto_giorni(_giorni_da_op(D, D.mon.isin(alf))), _voto_giorni(_giorni_da_op(D, ~D.mon.isin(alf)))
        # ricampionamento a giorni (blocchi di 7 giorni) del totale e dell'anno peggiore
        x = np.log1p(g.to_numpy())
        nb = len(x) // 7
        X = x[: nb * 7].reshape(nb, 7).sum(1)
        b = X[rng.integers(0, nb, (20000, nb))].sum(1)
        o["ricampionamento_settimane"] = {"totale_2,5_50_97,5": np.expm1(np.quantile(b, [.025, .5, .975])), "sotto_zero": (b <= 0).mean()}
        # prova per grappoli: media per minuto d'entrata (le entrate dello stesso minuto contano una volta)
        for et, div in (("minuto", 1), ("ora", 60), ("giorno", 1440)):
            y = D.groupby(D.t // div).netto.mean()
            o[f"per_{et}"] = {"grappoli": len(y), "media": y.mean(), "t": y.mean() / y.std() * math.sqrt(len(y)), "positivi": (y > 0).mean()}
        pn = D.netto
        o["profit_factor"] = float(D.usd[D.usd > 0].sum() / -D.usd[D.usd < 0].sum())
        o["sortino"] = float(g.mean() * 365 / (np.sqrt((np.minimum(g, 0) ** 2).mean()) * math.sqrt(365)))
        o["sharpe_giorni"] = float(g.mean() / g.std() * math.sqrt(365))
        o["minuti_con_posizione"] = float(sum(np.unique(np.concatenate([np.arange(a, b + 1) for a, b in zip(D.t, D.x)])).size for _ in (0,)) / NM)
        o["esposizione_media"] = float((0.02 * (D.x - D.t + 1)).sum() / NM)
        eq = (1 + g).cumprod()
        sotto = eq < eq.cummax()
        o["giorni_sotto_il_massimo"] = int(sotto.groupby((~sotto).cumsum()).sum().max())
        o["discesa_chiusure"] = float((1 - eq / eq.cummax()).max())
        o["settimane_con_entrate"] = int(len(np.unique((D.t // 1440 + G0 + 3) // 7)))
        cl = clima.reindex(G0 + D.t // 1440).to_numpy()
        o["climi (Bitcoin 30 giorni, +-10%)"] = {c: {"entrate": int((cl == c).sum()), "netto_entrata": float(pn[cl == c].mean()), "conto": float(D.usd[cl == c].sum())} for c in ("rialzo", "laterale", "ribasso")}
        aff = D.t.map(D.t.value_counts())
        o["per_affollamento_nel_minuto"] = {n: {"entrate": int(z.sum()), "netto_entrata": float(pn[z].mean()), "conto": float(D.usd[z].sum())}
                                            for n, z in (("da sola", aff == 1), ("2-5", (aff > 1) & (aff <= 5)), ("6-20", (aff > 5) & (aff <= 20)), ("oltre 20", aff > 20))}
        g19 = D.t // 1440 + G0 == sc.giorno(2021, 5, 19)
        o["19_maggio_2021"] = {"entrate": int(g19.sum()), "conto": float(D.usd[g19].sum())}
        o["perdite_da_salto (netto sotto -10,5%)"] = int((pn < -0.105).sum())
        out[v] = o
        print(v, json.dumps({k: (x if not isinstance(x, dict) else {a: (round(b, 4) if isinstance(b, float) else b) for a, b in x.items() if a not in ("sharpe", "prob")}) for k, x in o.items() if k != "base"},
                            default=lambda q: np.round(q, 4).tolist() if hasattr(q, "tolist") else str(q), ensure_ascii=False)[:5200], "\n", flush=True)
    salva("conc", out)


def minimi(cache):
    D, g, d = _op(cache)
    D["mon"] = D.col.str.split("_prima").str[0]
    out = {}
    F0 = json.load(open(RADICE / "bot/portafoglio/filtri_conto_vero.json"))["filtri"]
    out["entrate con moneta in filtri_conto_vero.json"] = int(D.mon.isin(F0).sum())
    F = {}                                                     # le regole pubbliche di oggi (exchangeInfo salvato in CACHE/ei.json): piu' monete
    for x in json.load(open(cache / "ei.json"))["symbols"]:
        f = {y["filterType"]: y for y in x["filters"]}
        F[x["symbol"]] = {"passo": float(f["LOT_SIZE"]["stepSize"]), "quantita_minima": float(f["LOT_SIZE"]["minQty"]), "valore_minimo": float(f["MIN_NOTIONAL"]["notional"])}
    ha = D.mon.isin(F)
    out["entrate_con_filtro_di_oggi"] = f"{int(ha.sum())} su {len(D)}"
    for cap in (250, 300, 500, 1000, 1500, 2000, 10000):
        x = D[ha].copy()
        v = 0.02 * cap
        p_ = x.mon.map(lambda s: F[s]["passo"]).to_numpy(float)
        q = np.floor(v / x.p.to_numpy() / p_ + 1e-9) * p_
        ok = (q >= x.mon.map(lambda s: F[s]["quantita_minima"]).to_numpy(float) - 1e-12) & (q * x.p.to_numpy() >= x.mon.map(lambda s: F[s]["valore_minimo"]).to_numpy(float))
        t_ = np.where(ok, q * x.p.to_numpy() / v, 0)
        z = x.assign(n2=x.netto * t_)
        r = _voto_giorni(_giorni_da_op(z, None, "n2"))
        r0 = _voto_giorni(_giorni_da_op(x))
        out[f"{cap} USDT"] = {"ordine": v, "ammesse": float(ok.mean()), "quota_riempita_media": float(t_[ok].mean()), "totale_con_minimi": r["totale"], "t": r["t"],
                              "totale_senza_minimi_stesse_monete": r0["totale"], "rifiutate": x.mon[~ok].value_counts().head(8).to_dict()}
    print(json.dumps(out, ensure_ascii=False, indent=0).replace("\n", " "))
    salva("minimi", out)


def taglio(cache):
    """Il livello di 200 entrate di B rifatto con le chiusure dal minuto m in poi cancellate, e con l'universo del giorno dai soli giorni prima."""
    U, ril = mio_universo()
    pan = vault.pannello_sviluppo()
    D, _, _ = _op(cache)
    S = D.sample(200, random_state=314)
    S["mese"] = [str(pd.Timestamp((G0 + t // 1440) * 86400, unit="s"))[:7] for t in S.t]
    peggio, n, diversi = 0.0, 0, 0
    for mese, z in S.groupby("mese"):
        for _, r in z.iterrows():
            g = G0 + r.t // 1440
            cols = sorted(set(U[g]) | set(U[g - 1]) | {"BTCUSDT"})
            C = T._blocco(cols, g - 1, g, ril)[3]
            m = 1440 + r.t % 1440
            C[m:] = np.nan
            pos = {x: j for j, x in enumerate(cols)}
            I, x = 1.0, {}
            for q in range(m - 60, m):
                u = U[g] if q >= 1440 else U[g - 1]
                if q - 1 >= 0:
                    rr = [C[q, pos[y]] / C[q - 1, pos[y]] - 1 for y in u]
                    rr = [y for y in rr if np.isfinite(y)]
                    I *= 1 + float(np.median(rr))
                x[q] = I
            v = [C[q, pos[r.col]] / x[q] for q in x if np.isfinite(C[q, pos[r.col]])]
            P = float(np.mean(v)) * x[m - 1] * 0.9
            peggio = max(peggio, abs(P / r.p - 1))
            n += 1
    out = {"livelli_rifatti": n, "differenza_massima": peggio}
    print(out)
    salva("taglio", out)


def dati(cache):
    """Le candele dell'archivio (file giornalieri riscaricati) contro la copia della prova nel minuto d'entrata e in quello dopo; buchi durante le posizioni."""
    D, _, _ = _op(cache)
    D["mon"] = D.col.str.split("_prima").str[0]
    q = pd.read_csv(RIS / "operazioni_B.csv.gz").reset_index()
    C = pd.read_csv(cache / "candele_riviste.csv", index_col="i")
    M = D.assign(e=D.t + G0 * 1440).merge(q, left_on=["e", "mon"], right_on=["entrata_utc_minuto", "moneta"]).set_index("index").join(C)
    out = {"entrate": len(M), "apertura_diversa": int((abs(M.o0 / M.apre - 1) > 1e-6).sum()), "minimo_diverso": int((abs(M.l0 / M.minimo - 1) > 1e-6).sum()),
           "minuti_a_volume_zero": int((M.usd <= 0).sum())}
    print(out)
    salva("dati", out)


def esame(cache):
    w = pd.read_csv(RIS / "settimane_B.csv.gz", index_col="settimana")["netto"]
    e = ast.esame({"314 B": w}, candidate=["314 B"])["candidate"]["314 B"]
    out = {"in_vigore": e["in_vigore"], **{f"non ufficiale: {k}": x for k, x in {**e, **e.get("non_ufficiali", {})}.items() if k != "in_vigore" and isinstance(x, dict) and "esito" in x}}
    print(list(e))
    for r in (0, 1, 2, 4, 8, 13, 26):
        m = te.numeri_settimana(w)
        out[f"t_con_{r}_ritardi"] = ast._robusto(w, m["settimane"], m["sharpe"], r)["t"]
    print(json.dumps(out, ensure_ascii=False, default=str)[:1500])
    salva("esame", out)


def esame_scambi(cache):
    """Il conto di B con le entrate rifatte sugli scambi al posto di quelle delle regole (le altre: regole, o regole con uscita a G)."""
    D, _, d0 = _op(cache)
    DG = _op(cache, "B uscita a G", "esecuzione.pkl")[0]
    D["mon"] = D.col.str.split("_prima").str[0]
    q = pd.read_csv(RIS / "operazioni_B.csv.gz").reset_index()
    D = D.assign(e=D.t + G0 * 1440, nG=DG.netto).merge(q[["index", "entrata_utc_minuto", "moneta"]], left_on=["e", "mon"], right_on=["entrata_utc_minuto", "moneta"]).set_index("index")
    X = pd.read_csv(cache / "scambi_riviste.csv", index_col="i")
    out = {"regole": _voto_giorni(_giorni_da_op(D)), "regole, uscita a G": _voto_giorni(_giorni_da_op(D, None, "nG"))}
    ca = X.index[X.strato == "caso"]
    for l in ("l1", "l1G", "l1p", "l1pG", "l3p", "l1ord5"):
        for resto in ("netto", "nG"):
            y = D[resto].copy()
            y[X.index] = X[l].fillna(0.0)
            D["y"] = y
            out[f"{l}, resto {'regole' if resto == 'netto' else 'uscita a G'}"] = _voto_giorni(_giorni_da_op(D, None, "y"))
        # le entrate senza scambi estratte a caso da quelle a caso con gli scambi (stesso tipo d'uscita delle regole): 300 volte
        rng = np.random.default_rng(1)
        dif = (X[l].fillna(0.0) - X.netto_regole)[ca]
        man = D.index.difference(X.index)
        r = []
        for _ in range(300):
            y = D.netto.copy()
            y[X.index] = X[l].fillna(0.0)
            y[man] = D.netto[man]
            for tp, z in D.loc[man].groupby("tipo"):
                pool = dif[X.tipo_regole[ca] == tp]
                pool = pool if len(pool) else dif
                y[z.index] = z.netto + rng.choice(pool.to_numpy(), len(z))
            D["y"] = y
            v = _voto_giorni(_giorni_da_op(D, None, "y"))
            r.append((v["totale"], v["t"], min(v["anni"].values()), v["passa"], *v["anni"].values()))
        r = np.array(r, float)
        out[f"{l}, resto con lo scarto vero estratto"] = {"totale": np.quantile(r[:, 0], [.05, .5, .95]), "t": np.quantile(r[:, 1], [.05, .5, .95]), "passa": r[:, 3].mean(), "anni": np.median(r[:, 4:], axis=0)}
    for k, v in out.items():
        print(k, {a: (np.round(np.asarray(b, float), 3).tolist() if not isinstance(b, dict) else {c: round(x, 3) for c, x in b.items()}) for a, b in v.items()})
    salva("esame_scambi", out)


def extra(cache):
    """Filtro del prezzo di oggi, perdita dentro il giorno, margine con 99 ordini, finestre di due anni col criterio del periodo chiuso, minuti dell'aggiornamento."""
    D, g, d = _op(cache)
    D["mon"] = D.col.str.split("_prima").str[0]
    out = {}
    ei = json.load(open(cache / "ei.json"))
    giu = {x["symbol"]: float([y for y in x["filters"] if y["filterType"] == "PERCENT_PRICE"][0]["multiplierDown"]) for x in ei["symbols"]}
    m = D.mon.map(giu)
    out["filtro_prezzo_oggi"] = {"entrate con moneta in listino": int(m.notna().sum()), "con limite 0,90 o piu' stretto": int((m >= 0.90).sum()),
                                 "senza quelle": _voto_giorni(_giorni_da_op(D, ~(m >= 0.90)))}
    rif = (D.p < m.fillna(0.85) * D.o0)
    out["filtro_prezzo_oggi"]["rifiutate se il limite in basso valesse per gli acquisti (prezzo all'inizio del minuto)"] = {
        "entrate": int(rif.sum()), "resto": _voto_giorni(_giorni_da_op(D, ~rif))}
    # finestre di due anni: il criterio del periodo chiuso sul solo sviluppo
    def sh(z):
        lun = z.index - (z.index + 3) % 7
        w = (1 + z).groupby(lun).prod() - 1
        return float(w.mean() / w.std() * math.sqrt(52)), float(np.prod(1 + z) - 1)
    out["finestre"] = {}
    x = g.to_numpy()
    r = []
    for a in range(0, len(x) - 690, 7):
        z = g.iloc[a:a + 690]
        r.append(sh(z))
    r = np.array(r)
    out["finestre"]["690 giorni di sviluppo"] = {"numero": len(r), "sharpe_min_med_max": [r[:, 0].min(), np.median(r[:, 0]), r[:, 0].max()], "sopra_1,03": (r[:, 0] >= 1.03).mean(),
                                                  "netto_min": r[:, 1].min(), "netto_mediano": np.median(r[:, 1])}
    # ricampionamento a settimane di una finestra di 100 settimane
    lun = g.index - (g.index + 3) % 7
    w = ((1 + g).groupby(lun).prod() - 1).to_numpy()
    rng = np.random.default_rng(5)
    W = w[rng.integers(0, len(w), (20000, 100))]
    s_ = W.mean(1) / W.std(1) * math.sqrt(52)
    out["finestre"]["100 settimane a caso"] = {"sharpe sopra 1,03": (s_ >= 1.03).mean(), "netto positivo": (W.sum(1) > 0).mean(), "netto_5_50_95": np.quantile(W.sum(1), [.05, .5, .95])}
    # stesso, se il vantaggio fosse nullo (settimane centrate)
    W0 = W - w.mean()
    out["finestre"]["100 settimane, vantaggio nullo"] = {"sharpe sopra 1,03 e netto positivo": ((W0.mean(1) / W0.std(1) * math.sqrt(52) >= 1.03) & (W0.sum(1) > 0)).mean()}
    # margine: ordini in attesa 99 x 2% piu' posizioni
    out["margine"] = {"ordini in attesa": 0.02 * 99, **{f"margine iniziale a leva {l}": 0.02 * 99 / l for l in (2, 3, 5)}, "posizioni al massimo insieme": 59 * 0.02}
    c = {**BASE}
    op = [(r_.t, r_.x) for r_ in D.itertuples()]
    ens = D.groupby("t").size()
    out["entrate nello stesso minuto"] = {"massimo": int(ens.max()), "minuti con piu' di 10": int((ens > 10).sum())}
    # durata delle posizioni, uscite nel minuto
    out["durata_minuti"] = {str(q): float((D.x - D.t).quantile(q)) for q in (.25, .5, .75, .9)}
    # prezzo prima dell'entrata: quanto era lontano il livello dall'apertura del minuto
    out["distanza_apertura_dal_livello"] = {str(q): float((D.o0 / D.p - 1).quantile(q)) for q in (.05, .25, .5, .75, .95)}
    out["aperture_gia_sotto_il_livello"] = int((D.o0 < D.p).sum())
    out["profondita_del_minimo"] = {str(q): float((1 - D.l0 / D.p).quantile(q)) for q in (.1, .25, .5, .75, .9)}
    print(json.dumps(out, ensure_ascii=False, default=lambda q: np.round(q, 4).tolist() if hasattr(q, "tolist") else str(q)))
    salva("extra", out)


def folla(cache):
    """Entrate perse: minuti affollati interi, meta' delle entrate a caso, la prima ora dopo... (la borsa o il programma non rispondono)."""
    out = {}
    for nome, file in (("B", "motore.pkl"), ("B uscita a G", "esecuzione.pkl")):
        D, g, d = _op(cache, nome, file)
        n = D.t.map(D.t.value_counts())
        ora = (D.t // 60).map((D.t // 60).value_counts())
        o = {}
        for et, z in (("senza i minuti con piu' di 20 entrate", n <= 20), ("senza i minuti con piu' di 5", n <= 5), ("solo entrate da sole nel minuto", n == 1), ("senza le ore con piu' di 20", ora <= 20),
                      ("solo le ore con piu' di 20", ora > 20), ("senza il 19 maggio 2021", D.t // 1440 + G0 != 18766)):
            o[et] = {"entrate": int(z.sum()), **_voto_giorni(_giorni_da_op(D, z))}
        rng = np.random.default_rng(2)
        r = np.array([[(v := _voto_giorni(_giorni_da_op(D, rng.random(len(D)) < 0.5)))["t"], v["passa"], v["totale"], min(v["anni"].values()) > 0] for _ in range(300)], float)
        o["meta' delle entrate a caso"] = {"t": np.quantile(r[:, 0], [.05, .5, .95]), "passa": r[:, 1].mean(), "totale": np.quantile(r[:, 2], [.05, .5, .95]), "ogni_anno": r[:, 3].mean()}
        # il doppio delle spese
        z = D.assign(y=D.netto - 0.0006)
        o["spese doppie"] = _voto_giorni(_giorni_da_op(z, None, "y"))
        z = D.assign(y=D.netto - 0.003)
        o["0,3% in piu' a operazione"] = _voto_giorni(_giorni_da_op(z, None, "y"))
        out[nome] = o
        for k, v in o.items():
            print(nome, "|", k, {a: (np.round(np.asarray(b, float), 3).tolist() if not isinstance(b, dict) else {c: round(x, 3) for c, x in b.items()}) for a, b in v.items()})
    salva("folla", out)


if __name__ == "__main__":
    pa = argparse.ArgumentParser()
    pa.add_argument("parti", nargs="+")
    pa.add_argument("--cache", required=True)
    arg = pa.parse_args()
    cache = Path(arg.cache)
    cache.mkdir(parents=True, exist_ok=True)
    t = time.time()
    for q in arg.parti:
        globals()[q](cache)
        print(q, round(time.time() - t), "s", flush=True)
