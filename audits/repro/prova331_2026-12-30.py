#!/usr/bin/env python3
"""Audit della prova 331 (sorelle della 330 e marea della 329 accanto a F5, F5 con la tendenza e G1 solo quando scattano), 30 dicembre 2026.
Regole c366e79 e feb44ff, codice e risultati d62903f (329: debfc27, 375ec9f; 330: 143c0a3, fda396f). Solo 2021-2024: niente si legge dopo.

Uso (dalla radice del repository):
    python3 -I audits/repro/prova331_2026-12-30.py PARTI --cache CACHE
Le parti e i loro esiti (`audits/repro/prova331_2026-12-30_esito_<parte>.json`) sono spiegati nelle funzioni `parte_*`.
Non scrive fuori da `audits/` e dalla cartella di cache. Mai il registro.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
sys.path.insert(0, str(RADICE))
P7 = RADICE / "research" / "programma7"

from research.src import prove, vault  # noqa: E402

prove.registra = lambda *a, **k: None          # l'auditor non scrive mai nel registro delle varianti
warnings.filterwarnings("ignore")

G0, NG = 18631, 208 * 7                         # 4 gennaio 2021 ... 29 dicembre 2024
GIORNI = np.arange(G0, G0 + NG)
LUN = GIORNI[::7]
ANNI = (2021, 2022, 2023, 2024)
ANNO = pd.to_datetime(GIORNI * 86400, unit="s").year.to_numpy()
ANNO_W = ANNO[::7]
FILE_BASI = {"F5": P7 / "risultati_duecentocinquantasettesima/base_F5.csv.gz", "F5T": P7 / "risultati_duecentottantanovesima/confronto_T1s_F5.csv.gz",
             "G1": P7 / "risultati_duecentocinquantasettesima/base_G1.csv.gz"}
CACHE = None


def salva(parte, d):
    conv = lambda o: o.tolist() if hasattr(o, "tolist") else str(o)
    f = QUI / f"prova331_2026-12-30_esito_{parte}.json"
    f.write_text(json.dumps(d, indent=1, default=conv, ensure_ascii=False) + "\n")
    print("scritto", f.name, flush=True)


def data(g):
    return str(np.datetime64(int(g), "D"))


# ---------------------------------------------------------------- misure dell'auditor (scritte da zero)
def sett(r):
    return np.prod(1 + np.asarray(r, float).reshape(-1, 7), axis=1) - 1


def sh(w):
    w = np.asarray(w, float)
    return float(w.mean() / w.std(ddof=1) * math.sqrt(52))


def dd(w):
    e = np.r_[1.0, np.cumprod(1 + np.asarray(w, float))]
    return float((e / np.maximum.accumulate(e) - 1).min())


def ann(w):
    w = np.asarray(w, float)
    return float(np.prod(1 + w) ** (52 / len(w)) - 1)


def mis(w, anni=True):
    out = {"annuo": ann(w), "discesa": dd(w), "sharpe": sh(w)}
    if anni and len(w) == 208:
        out["anni"] = {int(a): float(np.prod(1 + np.asarray(w)[ANNO_W == a]) - 1) for a in ANNI}
    return out


def nw_t(w, rit=4):
    x = np.asarray(w, float)
    n, d = len(x), x - x.mean()
    v = (d @ d) / n + 2 * sum((1 - k / (rit + 1)) * (d[k:] @ d[:-k]) / n for k in range(1, rit + 1))
    return float(x.mean() / math.sqrt(v / n))


def basi():
    out = {}
    for n, f in FILE_BASI.items():
        s = pd.read_csv(f).set_index("giorno")["rendimento"]
        out[n] = s.reindex(GIORNI).to_numpy(float)
        assert np.isfinite(out[n]).all()
    return out


# ---------------------------------------------------------------- rifai
def parte_rifai():
    """`main` di 329, 330 e 331 con i risultati dirottati in CACHE e il registro spento; confronto file per file con quelli della prova."""
    from research.programma7 import trecentoventinovesima as d329, trecentotrentesima as d330, trecentotrentunesima as d331
    out, argv = {}, sys.argv
    sys.argv = ["x"]
    vecchie = {"329": d329.RIS, "330": d330.RIS, "331": d331.RIS}
    for k, m in (("329", d329), ("330", d330), ("331", d331)):
        nuova = CACHE / f"ris{k}"
        nuova.mkdir(exist_ok=True)
        t = time.time()
        m.RIS = nuova
        rc = m.main()
        print(k, "main", rc, f"{time.time() - t:.0f}s", flush=True)
        m.RIS = vecchie[k]
        confronto = {}
        for f in sorted(vecchie[k].iterdir()):
            g = nuova / f.name
            if not g.exists():
                confronto[f.name] = "manca"
            elif f.name.endswith(".csv.gz"):
                a, b = pd.read_csv(f), pd.read_csv(g)
                num = [c for c in a.columns if a[c].dtype.kind in "fi"]
                confronto[f.name] = "forma diversa" if a.shape != b.shape else float(np.nanmax(np.abs(a[num].to_numpy(float) - b[num].to_numpy(float))))
            else:
                confronto[f.name] = "uguale" if f.read_text() == g.read_text() else "diverso (testo)"
        out[k] = confronto
    sys.argv = argv
    salva("rifai", out)
    print(json.dumps(out, indent=0)[:3000])


# ---------------------------------------------------------------- motore dell'auditor
class Pan:
    """Il pannello di sviluppo e le grandezze del segnale, calcolate da zero con cicli su ogni giorno (niente codice delle prove 329-331)."""

    def __init__(self, pan=None, soglia_x=0.20, mult_v=3.0, soglia_s=0.10, fin=90, nuni=100, minoss=60, nsor=5, corr=True):
        p = vault.pannello_sviluppo() if pan is None else pan
        self.p, self.t0, self.sim = p, int(p["t0"]), list(p["simboli"])
        self.O, self.H, self.L, self.C, self.V, self.F = (np.asarray(p[k], float) for k in ("open", "high", "low", "close", "quote_volume", "funding"))
        self.F = np.where(np.isfinite(self.F), self.F, 0.0)
        assert self.t0 + len(self.C) - 1 <= vault.GIORNO_FINE
        self.k0 = G0 - self.t0
        self.kf = self.k0 + NG                                       # apertura del 30 dicembre 2024
        self.b = self.sim.index("BTCUSDT")
        self.vol = np.where(np.isfinite(self.V), self.V, 0.0)
        self.costo = np.array([0.0005 + (0.0001 if s.split("_prima")[0] in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002) for s in self.sim])
        self.par = dict(soglia_x=soglia_x, mult_v=mult_v, soglia_s=soglia_s, fin=fin, nuni=nuni, minoss=minoss, nsor=nsor)
        viva = np.isfinite(self.C) & (self.vol > 0)
        self.viva = viva
        r = np.full_like(self.C, np.nan)
        for t in range(1, len(self.C)):
            ok = viva[t] & viva[t - 1]
            r[t, ok] = self.C[t, ok] / self.C[t - 1, ok] - 1
        self.x = r - r[:, [self.b]]
        self.CF = self.C.copy()
        self.CF[~viva] = np.nan
        for t in range(1, len(self.CF)):
            m = ~np.isfinite(self.CF[t])
            self.CF[t, m] = self.CF[t - 1, m]
        if corr:
            self.sorelle_segnali()

    def universo_giorno(self, t):
        v = self.vol[t - 30:t]
        ok = self.viva[t - 30:t].all(axis=0) & np.isfinite(self.x[t])
        ok[self.b] = False
        c = np.flatnonzero(ok)
        m = v[:, c].mean(axis=0)
        return c[np.argsort(-m, kind="stable")][: self.par["nuni"]]

    def sorelle_segnali(self):
        """Per ogni giorno: esplose (dalla piu' grande) e, per ognuna, le candidate ordinate per correlazione."""
        P = self.par
        self.seg = {}
        for t in range(self.k0 - 1, self.kf - 1):
            u = self.universo_giorno(t)
            med = np.median(self.V[t - 30:t][:, u], axis=0)
            es = [j for j, m in zip(u, med) if self.x[t, j] >= P["soglia_x"] and self.V[t, j] >= P["mult_v"] * m]
            if not es:
                continue
            es.sort(key=lambda j: -self.x[t, j])
            cand = [j for j in sorted(u) if self.x[t, j] < P["soglia_s"]]
            w = self.x[t - P["fin"]:t]
            righe = []
            for e in es:
                a = w[:, e]
                cs = []
                for j in cand:
                    b = w[:, j]
                    ok = np.isfinite(a) & np.isfinite(b)
                    if ok.sum() < P["minoss"]:
                        continue
                    aa, bb = a[ok] - a[ok].mean(), b[ok] - b[ok].mean()
                    den = math.sqrt((aa @ aa) * (bb @ bb))
                    if den > 0:
                        cs.append((float(aa @ bb) / den, j))
                righe.append((e, cs))
            self.seg[t] = righe

    def prezzo_uscita(self, j, z):
        if np.isfinite(self.O[z, j]):
            return z, self.O[z, j]
        for g in range(z, self.kf + 1):
            if np.isfinite(self.O[g, j]):
                return g, self.O[g, j]
        return z, self.CF[z - 1, j]

    def sorelle_pos(self, H, rit=0, scelta="alte", rng=None, tetto=20, tolte=frozenset()):
        """Posizioni (entrata, uscita, moneta, prezzo in, prezzo out, valore 50). `scelta`: alte, basse, caso (fra le candidate con correlazione)."""
        pos, aperte = [], []
        n = self.par["nsor"]
        for t in sorted(self.seg):
            aperte = [q for q in aperte if q[1] > t]
            occupate = {q[2] for q in aperte}
            nuove = []
            for e, cs in self.seg[t]:
                lib = [(c, j) for c, j in cs if j not in occupate and j not in nuove and j not in tolte]
                if scelta == "caso":
                    k = rng.permutation(len(lib))[:n]
                    nuove += [lib[i][1] for i in k]
                else:
                    lib.sort(key=lambda z: -z[0] if scelta == "alte" else z[0])
                    nuove += [j for _, j in lib[:n]]
            ent = t + 1
            posti = tetto - sum(q[1] > ent for q in aperte)
            for j in nuove:
                if posti <= 0:
                    break
                if not np.isfinite(self.O[ent, j]):
                    continue
                z, po = self.prezzo_uscita(j, min(ent + H, self.kf))
                q = (ent, z, j, self.O[ent, j], po, 50.0, t)
                pos.append(q)
                aperte.append(q)
                posti -= 1
        if rit:
            out = []
            for e, z, j, pi, po, v, t in pos:
                e2 = e + rit
                if e2 >= self.kf or not np.isfinite(self.O[e2, j]):
                    continue
                z2, po2 = self.prezzo_uscita(j, min(e2 + H, self.kf))
                out.append((e2, z2, j, self.O[e2, j], po2, v, t))
            return out
        return pos

    # ------------------------------------------------ marea
    def marea_segnali(self, quota=0.75, scarto=0.02, nuni=100):
        out = {}
        for g in LUN:
            m = int(g) - self.t0
            v = self.vol[m - 30:m]
            ok = (v > 0).all(axis=0) & np.isfinite(self.C[m - 1])
            ok[self.b] = False
            c = np.flatnonzero(ok)
            u = c[np.argsort(-v[:, c].mean(axis=0), kind="stable")][:nuni]
            for d in (m + 1, m + 2, m + 3, m + 4):
                r = self.C[d, u] / self.O[m, u] - 1
                buone = np.isfinite(r) & (self.vol[d, u] > 0)
                rr = r[buone]
                if len(rr) and (rr > 0).sum() >= quota * len(rr) - 1e-9 and np.median(rr) - (self.C[d, self.b] / self.O[m, self.b] - 1) >= scarto - 1e-12:
                    out[m] = (d, u, r, buone)
                    break
        self.mseg = out
        return out

    def marea_pos(self, var, filtri, rit=0, rng=None, tolte=frozenset(), durata=None):
        """Posizioni della marea: (entrata, uscita, moneta, prezzo in, prezzo out, valore, giorno del segnale). `filtri` = (valore minimo, quantita' minima)."""
        vmin, qmin = filtri
        pos = []
        for m, (d, u, r, buone) in self.mseg.items():
            v = 10.0 if var == "C" else 50.0
            if var == "C":
                sc_ = list(u)
            elif rng is not None:
                sc_ = list(rng.permutation(u)[:20])
            else:
                k = self.F[d - 6:d + 1][:, u].sum(axis=0) if var == "A" else np.where(buone, r, -np.inf)
                sc_ = list(u[np.argsort(-k, kind="stable")][:20])
            e = d + 1
            x = m + 7
            for j in sc_:
                if j in tolte or not self.viva[e, j] or v < vmin[j] - 1e-9 or v / self.O[e, j] < qmin[j] - 1e-12:
                    continue
                e2, x2 = e + rit, min(x + (1 if rit else 0), self.kf)
                if e2 >= x2 or not self.viva[e2, j]:
                    continue
                z, po = self.prezzo_uscita(j, x2)
                pos.append((e2, z, j, self.O[e2, j], po, v, d))
        return pos

    # ------------------------------------------------ conto di una compagna, giorno per giorno, a quantita' di moneta
    def conto(self, pos, btc="netto", scarto_piu=0.0, minimo=100.0):
        """btc: 'netto' (ordine netto, vendite sotto `minimo` arrotondate, come la 330) o 'gambe' (una gamba venduta per posizione, come la 329)."""
        T = self.kf + 1
        S = len(self.sim)
        Q = np.zeros((T, S))
        sp, u = np.zeros(T), np.zeros(T)
        ob = np.zeros(T)                                              # quantita' di Bitcoin voluta
        lordo = np.zeros(T)
        PX = self.O.copy()
        m = ~np.isfinite(PX)
        PX[1:][m[1:]] = self.CF[:-1][m[1:]]
        ordb = np.zeros(T)
        cb = self.costo[self.b]
        for e, z, j, pi, po, v, t in pos:
            q = v / pi
            Q[e:z, j] += q
            lordo[z - 1] += q * (po - PX[z, j])                       # prezzo d'uscita vero se diverso dall'apertura riempita
            sp[e] += (self.costo[j] + scarto_piu) * v
            sp[z - 1] += (self.costo[j] + scarto_piu) * q * po
            u[e:z] += v / 1000
            ob[e:z] += v / self.O[e, self.b]
            if btc == "gambe":
                sp[e] += cb * v
                sp[z - 1] += cb * v / self.O[e, self.b] * self.O[z, self.b]
        OB = self.O[:, self.b]
        ten = ob.copy()
        if btc == "netto":
            cambi = {q[0] for q in pos} | {q[1] for q in pos}
            h = 0.0
            for t in range(self.k0, T):
                if t in cambi:
                    d = (ob[t] - h) * OB[t]
                    nuovo = 0.0 if ob[t] < 1e-12 else (h + minimo / OB[t] if 1e-9 < d < minimo - 1e-9 else ob[t])
                    o = (nuovo - h) * OB[t]
                    sp[t if o > 0 else t - 1] += abs(o) * cb
                    h = nuovo
                ten[t] = h
        dP = np.diff(PX[: T + 0], axis=0)
        k = slice(self.k0, self.kf)
        lg = np.einsum("ij,ij->i", Q[self.k0:self.kf], np.nan_to_num(dP[self.k0:self.kf])) + lordo[k] - ten[k] * np.diff(OB[: T])[self.k0:self.kf]
        fu = -np.einsum("ij,ij->i", Q[k], np.nan_to_num(self.F[k] * PX[k])) + ten[k] * OB[k] * self.F[k, self.b]
        return {"c": (lg - sp[k] + fu) / 1000, "u": u[k], "lordo": lg / 1000, "spese": sp[k] / 1000, "funding": fu / 1000, "n": len(pos), "btc": ten[k]}


Q_, LEV, PAS = 0.2, 1.5, 3 * 0.0007


def media3(xs):
    return {k: sum(x[k] for x in xs) / 3 for k in ("c", "u", "lordo", "spese", "funding")}


def conto_insieme(b, comp, q=Q_, lev=LEV, passo=PAS):
    """r(t) = (1 - somma q u) b + somma q lev c - passaggi (regola 2 di «Chiuso prima del calcolo»)."""
    fb = np.ones(NG)
    gc = np.zeros(NG)
    for x in comp:
        fb -= q * x["u"]
        gc += q * lev * x["c"]
    pas = np.zeros(NG)
    prec = 1.0
    for t in range(NG):
        pas[t] = abs(fb[t] - prec) * passo
        prec = fb[t]
    pas[-1] += abs(1 - prec) * passo
    return fb * b + gc - pas, fb, gc, pas


def filtri_vero(sim):
    f = json.loads((RADICE / "bot/portafoglio/filtri_conto_vero.json").read_text())["filtri"]
    return (np.array([f[s]["valore_minimo"] if s in f else 5.0 for s in sim]), np.array([f[s]["quantita_minima"] if s in f else 0.0 for s in sim]))


def compagne(P, rit=0, scarto_piu=0.0, caso=None, tolte=frozenset(), scelta="alte", **k):
    fi = filtri_vero(P.sim)
    if not hasattr(P, "mseg"):
        P.marea_segnali()
    so = [P.conto(P.sorelle_pos(H, rit, "caso" if caso is not None else scelta, caso, tolte=tolte), "netto", scarto_piu) for H in (3, 1, 7)]
    ma = [P.conto(P.marea_pos(v, fi, rit, caso, tolte=tolte), "gambe", scarto_piu) for v in "ABC"]
    return {"sorelle": media3(so), "marea": media3(ma), "tre_sorelle": so, "tre_marea": ma}


def parte_motore():
    """Segnali, posizioni e conto insieme rifatti da zero (classe Pan) contro i file salvati della 331 (giorni, carico, operazioni)."""
    P = Pan()
    fi = filtri_vero(P.sim)
    P.marea_segnali()
    out = {}
    for n, H in (("A", 3), ("B", 1), ("C", 7)):
        mie = sorted((e + P.t0, z + P.t0, P.sim[j]) for e, z, j, *_ in P.sorelle_pos(H))
        o = pd.read_csv(P7 / f"risultati_trecentotrentesima/operazioni_{n}.csv.gz")
        sue = sorted(zip(o.giorno_entrata, o.giorno_uscita, o.moneta))
        out[f"sorelle_{n}"] = {"mie": len(mie), "sue": len(sue), "uguali": mie == [(int(a), int(b), c) for a, b, c in sue]}
        mie = sorted((e + P.t0, z + P.t0, P.sim[j]) for e, z, j, *_ in P.marea_pos(n, fi))
        o = pd.read_csv(P7 / f"risultati_trecentoventinovesima/operazioni_{n}.csv.gz")
        o = o[o.verso == 1]
        sue = sorted(zip(o.giorno_entrata, o.giorno_uscita, o.moneta))
        out[f"marea_{n}"] = {"mie": len(mie), "sue": len(sue), "uguali": mie == [(int(a), int(b), c) for a, b, c in sue]}
    K = compagne(P)
    car = pd.read_csv(P7 / "risultati_trecentotrentunesima/carico.csv.gz").set_index("giorno")
    for fam in ("sorelle", "marea"):
        for k in ("c", "u"):
            out[f"{fam}_{k}_scarto_massimo"] = float(np.abs(K[fam][k] - car[f"{k}_{fam}"].to_numpy()).max())
    B = basi()
    for v, fam in (("A", ["sorelle"]), ("B", ["marea"]), ("C", ["sorelle", "marea"])):
        g = pd.read_csv(P7 / f"risultati_trecentotrentunesima/giorni_{v}.csv.gz").set_index("giorno")
        for nb, b in B.items():
            r, fb, gc, pas = conto_insieme(b, [K[f] for f in fam])
            out[f"{v}_{nb}"] = {**mis(sett(r)), "scarto_massimo_dal_salvato": float(np.abs(r - g[nb].to_numpy()).max())}
    salva("motore", out)
    np.savez(CACHE / "compagne.npz", **{f"{f}_{k}": K[f][k] for f in ("sorelle", "marea") for k in ("c", "u", "lordo", "spese", "funding")})
    for k, v in out.items():
        print(k, v)


VER = {"A": ("sorelle",), "B": ("marea",), "C": ("sorelle", "marea")}


def versione(K, ver, b, **k):
    r, fb, gc, pas = conto_insieme(b, [K[f] for f in VER[ver]], **k)
    return sett(r)


def riga(K, ver="C", nomi=("F5", "F5T"), B=None, **k):
    B = B or basi()
    out = {}
    for n in nomi:
        w, w0 = versione(K, ver, B[n], **k), sett(B[n])
        out[n] = {**mis(w), "guadagno_sharpe": sh(w) - sh(w0), "annuo_meno_base": ann(w) - ann(w0), "sharpe_2022_2024": sh(w[ANNO_W >= 2022]),
                  "annuo_2022_2024": ann(w[ANNO_W >= 2022]), "base_2022_2024": [sh(w0[ANNO_W >= 2022]), ann(w0[ANNO_W >= 2022])]}
    return out


def parte_taglio():
    """I segnali e le scelte di 120 giorni delle sorelle e di tutte le settimane della marea rifatti con il pannello fermo alla chiusura del giorno del segnale."""
    P = Pan()
    P.marea_segnali()
    p = vault.pannello_sviluppo()
    fi = filtri_vero(P.sim)
    rng = np.random.default_rng(1)
    gs = sorted(rng.choice(sorted(P.seg), 120, replace=False).tolist())
    diversi = []
    chiavi = ("open", "high", "low", "close", "quote_volume", "funding")
    for t in gs:
        q = dict(p)
        for k in chiavi:
            x = np.array(p[k], float)
            x[t + 1:] = np.nan
            q[k] = x
        T = Pan.__new__(Pan)
        T.__dict__.update({k: v for k, v in P.__dict__.items() if k not in ("seg", "mseg")})
        T.O, T.H, T.L, T.C, T.V, T.F = (q[k] for k in chiavi)
        T.vol = np.where(np.isfinite(T.V), T.V, 0.0)
        T.viva = np.isfinite(T.C) & (T.vol > 0)
        r = np.full_like(T.C, np.nan)
        r[1:] = np.where(T.viva[1:] & T.viva[:-1], T.C[1:] / T.C[:-1] - 1, np.nan)
        T.x = r - r[:, [T.b]]
        k0, T.k0, T.kf = P.k0, t + 1, t + 2
        T.sorelle_segnali()
        a, b = P.seg[t], T.seg.get(t, [])
        ok = len(a) == len(b) and all(x[0] == y[0] and len(x[1]) == len(y[1]) and all(u[1] == v[1] and abs(u[0] - v[0]) < 1e-12 for u, v in zip(x[1], y[1])) for x, y in zip(a, b))
        if not ok:
            diversi.append(data(t + P.t0))
    dm = 0
    for m, (d, u, r, buone) in P.mseg.items():
        T = Pan.__new__(Pan)
        T.__dict__.update({k: v for k, v in P.__dict__.items() if k not in ("seg", "mseg")})
        for a, k in (("O", "open"), ("C", "close"), ("V", "quote_volume"), ("F", "funding")):
            x = np.array(p[k], float)
            x[d + 1:] = np.nan
            setattr(T, a, x)
        T.vol = np.where(np.isfinite(T.V), T.V, 0.0)
        s = T.marea_segnali()
        if m not in s or s[m][0] != d or not np.array_equal(s[m][1], u):
            dm += 1
            continue
        for v in "AB":
            ka = lambda Z: Z.F[d - 6:d + 1][:, u].sum(axis=0) if v == "A" else np.where(buone, r, -np.inf)
            dm += not np.array_equal(np.argsort(-ka(P), kind="stable")[:20], np.argsort(-ka(T), kind="stable")[:20])
    salva("taglio", {"giorni_sorelle_controllati": len(gs), "diversi": diversi, "settimane_marea": len(P.mseg), "marea_diverse": dm})
    print(len(gs), "giorni, diversi", diversi, "| marea", len(P.mseg), "diverse", dm)


def parte_costi():
    """Scarto di prezzo piu' alto sulle monete delle compagne (e sui passaggi della base)."""
    P = Pan()
    B = basi()
    out = {}
    for nome, piu, pas in (("come la prova", 0.0, PAS), ("scarto monete doppio (0,04%)", 0.0002, PAS), ("idem, anche nei passaggi", 0.0002, 3 * 0.0009),
                           ("scarto monete 0,10%", 0.0008, 3 * 0.0007), ("scarto 0,10% ovunque", 0.0008, 3 * 0.0015), ("scarto 0,20% ovunque", 0.0018, 3 * 0.0025),
                           ("passaggi gratis", 0.0, 0.0), ("passaggi doppi", 0.0, 2 * PAS)):
        K = compagne(P, scarto_piu=piu)
        out[nome] = {v: riga(K, v, B=B, passo=pas) for v in "ABC"}
        print(nome, {v: [round(out[nome][v][n][k], 3) for n in ("F5", "F5T") for k in ("annuo", "sharpe", "discesa")] for v in "AC"}, flush=True)
    salva("costi", out)


def ore_cache():
    """Candele da 1 ora (`vault.ore_sviluppo`) delle monete tenute dalle compagne e del Bitcoin, in CACHE/ore.pkl (un minuto la prima volta)."""
    import pickle
    f = CACHE / "ore.pkl"
    if not f.exists():
        P = Pan()
        P.marea_segnali()
        fi = filtri_vero(P.sim)
        chi = {P.sim[q[2]] for pos in [P.sorelle_pos(H) for H in (3, 1, 7)] + [P.marea_pos(v, fi) for v in "ABC"] for q in pos} | {"BTCUSDT"}
        f.write_bytes(pickle.dumps({s: vault.ore_sviluppo(s) for s in sorted(chi)}))
    return pickle.loads(f.read_bytes())


def griglia_ore(P, monete):
    """Prezzi di apertura e chiusura orari per moneta: matrice (giorni, 24) dall'apertura del 4 gennaio 2021 al 30 dicembre 2024 compreso."""
    ore = ore_cache()
    idx = np.arange(G0 * 24, (G0 + NG + 1) * 24)
    out = {}
    for j in monete:
        o = ore.get(P.sim[j])
        if o is None or not len(o):
            out[j] = None
            continue
        x = o[["open", "high", "low", "close"]].reindex(idx).to_numpy(float).reshape(NG + 1, 24, 4)
        out[j] = x
    return out


def conto_ore(P, G, pos, hi, ho, scarto_piu=0.0):
    """Come `conto` con una gamba di Bitcoin per posizione, ma entrata all'apertura dell'ora `hi` e uscita all'ora `ho` dello stesso giorno previsto."""
    c, u = np.zeros(NG), np.zeros(NG)
    PX = P.O.copy()
    m = ~np.isfinite(PX)
    PX[1:][m[1:]] = P.CF[:-1][m[1:]]
    senza = 0

    def pz(j, g, h, sc_):
        nonlocal senza
        if h == 0:
            return sc_
        x = G.get(j)
        v = np.nan if x is None else x[g - P.k0, h, 0]
        if not np.isfinite(v):
            senza += 1
            return sc_
        return v
    b = P.b
    for e, z, j, pi, po, v, t in pos:
        ho2 = ho if z < P.kf else 0
        for jj, segno in ((j, 1), (b, -1)):
            a_in = pz(jj, e, hi, pi if jj == j else P.O[e, b])
            a_out = pz(jj, z, ho2, po if jj == j else P.O[z, b])
            q = v / a_in
            M = np.r_[a_in, PX[e + 1:z, jj], (PX[z, jj] if ho2 else a_out)]
            k = slice(e - P.k0, z - P.k0)
            c[k] += segno * q * np.diff(M)
            c[k] -= segno * q * P.F[e:z, jj] * np.r_[a_in, PX[e + 1:z, jj]]
            co = P.costo[jj] + (scarto_piu if jj == j else 0)
            c[e - P.k0] -= co * v
            if ho2:
                c[z - P.k0] += segno * q * (a_out - PX[z, jj]) - co * q * a_out
            else:
                c[z - P.k0 - 1] -= co * q * a_out
        u[e - P.k0:z - P.k0] += v / 1000
    return {"c": c / 1000, "u": u, "senza": senza}


def parte_orario():
    """Entrata (e uscita) delle compagne all'01:00, 02:00, 04:00, 08:00, 12:00 invece che alle 00:00, sulle candele a 1 ora; Bitcoin alla stessa ora."""
    P = Pan()
    P.marea_segnali()
    fi = filtri_vero(P.sim)
    B = basi()
    SO = {H: P.sorelle_pos(H) for H in (3, 1, 7)}
    MA = {v: P.marea_pos(v, fi) for v in "ABC"}
    monete = {q[2] for x in list(SO.values()) + list(MA.values()) for q in x} | {P.b}
    G = griglia_ore(P, monete)
    a = np.array([[G[j][q, 0, 0], P.O[P.k0 + q, j]] for j in list(monete)[:80] if G[j] is not None for q in range(0, NG, 7)])
    a = a[np.isfinite(a).all(axis=1)]
    out = {"apertura_oraria_contro_giornaliera_scarto_massimo": float(np.abs(a[:, 0] / a[:, 1] - 1).max())}
    for hi, ho in ((0, 0), (1, 0), (1, 1), (2, 2), (4, 0), (4, 4), (8, 8), (12, 12)):
        so = [conto_ore(P, G, SO[H], hi, ho) for H in (3, 1, 7)]
        ma = [conto_ore(P, G, MA[v], hi, ho) for v in "ABC"]
        K = {"sorelle": {k: sum(x[k] for x in so) / 3 for k in ("c", "u")}, "marea": {k: sum(x[k] for x in ma) / 3 for k in ("c", "u")}}
        r = {v: riga(K, v, B=B) for v in "ABC"}
        r["netto_sorelle"], r["netto_marea"] = float(K["sorelle"]["c"].sum()), float(K["marea"]["c"].sum())
        r["netto_sorelle_per_variante"] = [float(x["c"].sum()) for x in so]
        r["netto_sorelle_2022_2024"], r["netto_marea_2022_2024"] = float(K["sorelle"]["c"][ANNO >= 2022].sum()), float(K["marea"]["c"][ANNO >= 2022].sum())
        r["prezzi_mancanti"] = sum(x["senza"] for x in so + ma)
        out[f"entrata_{hi:02d}_uscita_{ho:02d}"] = r
        print(hi, ho, "sorelle %.3f (22-24 %.3f) marea %.3f (%.3f)" % (r["netto_sorelle"], r["netto_sorelle_2022_2024"], r["netto_marea"], r["netto_marea_2022_2024"]),
              {v: [round(r[v][n][k], 3) for n in ("F5", "F5T") for k in ("annuo", "sharpe", "discesa")] for v in "AC"}, "mancanti", r["prezzi_mancanti"], flush=True)
    salva("orario", out)


def parte_sensi():
    """Parametri vicini (±10%, ±20%) dei segnali, delle quote e della leva; versione C (A accanto)."""
    B = basi()
    out = {}

    def prova(nome, K, **k):
        out[nome] = {v: riga(K, v, B=B, **k) for v in "AC"}
        x = out[nome]["C"]
        print(f"{nome:34s} C F5 {x['F5']['annuo']:+.3f} {x['F5']['sharpe']:.3f} {x['F5']['discesa']:.3f} | F5T {x['F5T']['annuo']:+.3f} {x['F5T']['sharpe']:.3f} | A F5 "
              f"{out[nome]['A']['F5']['annuo']:+.3f} {out[nome]['A']['F5']['sharpe']:.3f}", flush=True)
    P0 = Pan()
    K0 = compagne(P0)
    prova("come la prova", K0)
    for k, vs in (("soglia_x", (.16, .18, .22, .24)), ("mult_v", (2.4, 2.7, 3.3, 3.6)), ("soglia_s", (.08, .09, .11, .12)), ("fin", (72, 81, 99, 108)),
                  ("nuni", (80, 90, 110, 120)), ("nsor", (4, 6, 3, 8))):
        for v in vs:
            P = Pan(**{k: v})
            P.marea_segnali(nuni=P.par["nuni"])
            prova(f"{k} {v}", compagne(P))
    for qm, sc_ in ((.60, .02), (.675, .02), (.825, .02), (.90, .02), (.75, .016), (.75, .018), (.75, .022), (.75, .024)):
        P0.marea_segnali(qm, sc_)
        prova(f"marea quota {qm} scarto {sc_}", {"sorelle": K0["sorelle"], "marea": compagne(P0)["marea"]})
    for q in (.10, .16, .18, .22, .24, .30):
        prova(f"quota {q}", K0, q=q)
    for le in (1.0, 1.2, 1.35, 1.65, 1.8, 2.0):
        prova(f"leva compagna {le}", K0, lev=le)
    for i, n in enumerate(("sorelle 3 giorni", "sorelle 1 giorno", "sorelle 7 giorni")):
        prova(f"solo variante: {n}", {"sorelle": K0["tre_sorelle"][i], "marea": K0["marea"]})
    for i, n in enumerate("ABC"):
        prova(f"solo variante marea {n}", {"sorelle": K0["sorelle"], "marea": K0["tre_marea"][i]})
    salva("sensi", out)


def parte_caso(giri=300):
    """Monete a caso (stesse esplosioni e stessi segnali di marea, stesse regole di posto, stessa copertura) al posto delle sorelle; la meno correlata accanto."""
    P = Pan()
    P.marea_segnali()
    B = basi()
    K0 = compagne(P)
    KB = compagne(P, scelta="basse")
    vero = {"somma_c_sorelle": float(K0["sorelle"]["c"].sum()), "sharpe_sorelle": sh(sett(K0["sorelle"]["c"])), "sorelle_2022_2024": float(K0["sorelle"]["c"][ANNO >= 2022].sum()),
            **{f"{v}_{n}_{k}": x[n][k] for v in "AC" for x in (riga(K0, v, B=B),) for n in ("F5", "F5T") for k in ("annuo", "sharpe", "annuo_2022_2024", "sharpe_2022_2024")}}
    basse = {"somma_c_sorelle": float(KB["sorelle"]["c"].sum()), "sorelle_2022_2024": float(KB["sorelle"]["c"][ANNO >= 2022].sum()),
             **{f"{v}_{n}_{k}": x[n][k] for v in "AC" for x in (riga({"sorelle": KB["sorelle"], "marea": K0["marea"]}, v, B=B),) for n in ("F5", "F5T") for k in ("annuo", "sharpe")}}
    righe = []
    for g in range(giri):
        rng = np.random.default_rng(1000 + g)
        so = media3([P.conto(P.sorelle_pos(H, 0, "caso", rng), "netto") for H in (3, 1, 7)])
        K = {"sorelle": so, "marea": K0["marea"]}
        righe.append({"somma_c_sorelle": float(so["c"].sum()), "sharpe_sorelle": sh(sett(so["c"])), "sorelle_2022_2024": float(so["c"][ANNO >= 2022].sum()),
                      **{f"{v}_{n}_{k}": x[n][k] for v in "AC" for x in (riga(K, v, B=B),) for n in ("F5", "F5T") for k in ("annuo", "sharpe", "annuo_2022_2024", "sharpe_2022_2024")}})
        if g % 50 == 49:
            print(g + 1, flush=True)
    d = pd.DataFrame(righe)
    out = {"giri": giri, "vero": vero, "meno_correlate": basse,
           "caso": {k: {"mediana": float(d[k].median()), "q05": float(d[k].quantile(.05)), "q95": float(d[k].quantile(.95)), "percentile_del_vero": float((d[k] < vero[k]).mean() * 100)} for k in d}}
    B0 = {n: mis(sett(B[n])) for n in B}
    out["base"] = B0
    out["quota_a_caso_sopra_la_base_C_F5_annuo"] = float((d["C_F5_annuo"] > B0["F5"]["annuo"]).mean())
    salva("caso", out)
    for k, v in out["caso"].items():
        print(f"{k:28s} vero {vero[k]:.3f} basse {basse.get(k, float('nan')):.3f} caso {v['mediana']:.3f} [{v['q05']:.3f} {v['q95']:.3f}] perc {v['percentile_del_vero']:.1f}")


def parte_marea_caso(giri=300):
    """La marea A e B con 20 monete a caso delle 100 (la C non sceglie), e la marea nelle settimane a caso (entrata lo stesso giorno della settimana)."""
    P = Pan()
    P.marea_segnali()
    fi = filtri_vero(P.sim)
    vero = [float(P.conto(P.marea_pos(v, fi), "gambe")["c"].sum()) for v in "ABC"]
    r = []
    for g in range(giri):
        rng = np.random.default_rng(g)
        r.append(float(P.conto(P.marea_pos("A", fi, 0, rng), "gambe")["c"].sum()))
    r = np.array(r)
    # settimane a caso per la C (tutte le monete): stessi giorni d'entrata, settimane estratte senza ripetere fra le 208, stesso anno
    seg = dict(P.mseg)
    tot = []
    tutte = {}
    for g in LUN:
        m = int(g) - P.t0
        for d in range(1, 5):
            t = m + d
            v = P.vol[m - 30:m]
            ok = (v > 0).all(axis=0) & np.isfinite(P.C[m - 1])
            ok[P.b] = False
            c = np.flatnonzero(ok)
            u = c[np.argsort(-v[:, c].mean(axis=0), kind="stable")][:100]
            P.mseg = {m: (t, u, None, None)}
            tutte[(m, d)] = float(P.conto(P.marea_pos("C", fi), "gambe")["c"].sum()) if m + 7 <= P.kf else 0.0
    P.mseg = seg
    aw = {int(g) - P.t0: pd.Timestamp(int(g) * 86400, unit="s").year for g in LUN}
    rng = np.random.default_rng(7)
    for _ in range(5000):
        s = 0.0
        for a in ANNI:
            ms = [m for m in aw if aw[m] == a]
            gg = [d - m for m, (d, *_x) in seg.items() if aw[m] == a]
            for m, d in zip(rng.choice(ms, len(gg), replace=False), gg):
                s += tutte[(m, d)]
        tot.append(s)
    tot = np.array(tot)
    out = {"vero_ABC": vero, "A_o_B_con_20_a_caso": {"mediana": float(np.median(r)), "q05": float(np.quantile(r, .05)), "q95": float(np.quantile(r, .95)),
           "percentile_A": float((r < vero[0]).mean() * 100), "percentile_B": float((r < vero[1]).mean() * 100)},
           "C_in_settimane_a_caso": {"mediana": float(np.median(tot)), "q95": float(np.quantile(tot, .95)), "percentile_vero": float((tot < vero[2]).mean() * 100)}}
    salva("marea_caso", out)
    print(json.dumps(out, indent=0))


def indice_alt(P):
    """Rendimento da apertura ad apertura delle 100 monete piu' scambiate in parti uguali (elenco del lunedi') meno il Bitcoin, funding compreso, senza spese."""
    R, BT = np.zeros(NG), np.zeros(NG)
    PX = P.O.copy()
    m = ~np.isfinite(PX)
    PX[1:][m[1:]] = P.CF[:-1][m[1:]]
    for i in range(NG):
        t = P.k0 + i
        if i % 7 == 0:
            v = P.vol[t - 30:t]
            ok = (v > 0).all(axis=0) & np.isfinite(P.C[t - 1])
            ok[P.b] = False
            c = np.flatnonzero(ok)
            u = c[np.argsort(-v[:, c].mean(axis=0), kind="stable")][:100]
        r = PX[t + 1, u] / PX[t, u] - 1 - P.F[t, u]
        rb = PX[t + 1, P.b] / PX[t, P.b] - 1 - P.F[t, P.b]
        R[i], BT[i] = np.nanmean(r) - rb, rb
    return R, BT


def parte_banale():
    """Cosa resta con compagne senza scelta: solo meno F5, Bitcoin comprato, tutte le monete contro Bitcoin con lo stesso calendario o sempre; regressione della compagna."""
    P = Pan()
    K = compagne(P)
    B = basi()
    A, BT = indice_alt(P)
    out = {"base": {n: mis(sett(B[n])) for n in B}}
    zero = {"c": np.zeros(NG), "u": np.zeros(NG)}
    us, um = K["sorelle"]["u"], K["marea"]["u"]
    for nome, KK in (("vera", K), ("solo meno base (compagna a zero)", {"sorelle": {"c": 0 * us, "u": us}, "marea": {"c": 0 * um, "u": um}}),
                     ("Bitcoin comprato, stesso calendario", {"sorelle": {"c": us * BT, "u": us}, "marea": {"c": um * BT, "u": um}}),
                     ("tutte le 100 contro Bitcoin, stesso calendario, senza spese", {"sorelle": {"c": us * A, "u": us}, "marea": {"c": um * A, "u": um}}),
                     ("tutte le 100 contro Bitcoin, sempre, stesso carico medio", {"sorelle": {"c": us.mean() * A, "u": us * 0 + us.mean()}, "marea": {"c": um.mean() * A, "u": um * 0 + um.mean()}}),
                     ("20% fisso di tutte le 100 contro Bitcoin (solo A)", {"sorelle": {"c": A, "u": us * 0 + 1}, "marea": zero})):
        out[nome] = {v: riga(KK, v, B=B, nomi=("F5", "F5T", "G1")) for v in "ABC"}
        print(f"{nome:62s}", {v: [round(out[nome][v][n][k], 3) for n in ("F5", "F5T") for k in ("annuo", "sharpe", "discesa", "annuo_2022_2024")] for v in "AC"})
    # regressione settimanale delle compagne sull'indice delle monete contro Bitcoin (pesato con il carico), sul Bitcoin e su F5
    reg = {}
    for f in ("sorelle", "marea"):
        for per, mk in (("2021_2024", np.ones(208, bool)), ("2022_2024", ANNO_W >= 2022)):
            y = K[f]["c"].reshape(208, 7).sum(1)[mk]
            X = np.column_stack([np.ones(mk.sum()), (K[f]["u"] * A).reshape(208, 7).sum(1)[mk], sett(BT)[mk], sett(B["F5"])[mk]])
            co, *_ = np.linalg.lstsq(X, y, rcond=None)
            e = y - X @ co
            XX = np.linalg.inv(X.T @ X)
            S = np.zeros((4, 4))
            Z = X * e[:, None]
            for k in range(5):
                g = Z[k:].T @ Z[: len(Z) - k]
                S += (1 if k == 0 else 1 - k / 5) * (g if k == 0 else g + g.T)
            se = np.sqrt(np.diag(XX @ S @ XX))
            reg[f"{f}_{per}"] = {"costante_a_settimana": co[0], "t_costante": co[0] / se[0], "beta_monete_contro_btc": co[1], "beta_btc": co[2], "beta_f5": co[3],
                                 "media_settimana": float(y.mean()), "r2": float(1 - e.var() / y.var())}
            print(f, per, {k: round(float(v), 4) for k, v in reg[f"{f}_{per}"].items()})
    out["regressione"] = reg
    salva("banale", out)


def gruppi_settimane(b, d):
    return {n: [int(m.sum()), float(d[m].mean()), float((d[m] > 0).mean())] for n, m in (("sotto_-5", b < -.05), ("-5_0", (b >= -.05) & (b < 0)), ("da_0", b >= 0))}


def bootstrap(w, w0, giri=20000, blocco=4, seme=5):
    """Ricampionamento accoppiato a blocchi di `blocco` settimane: differenza di Sharpe e di crescita (logaritmo l'anno) fra versione e base."""
    n = len(w)
    rng = np.random.default_rng(seme)
    st = rng.integers(0, n, (giri, math.ceil(n / blocco)))
    ix = ((st[:, :, None] + np.arange(blocco)) % n).reshape(giri, -1)[:, :n]
    a, b = w[ix], w0[ix]
    ds = (a.mean(1) / a.std(1, ddof=1) - b.mean(1) / b.std(1, ddof=1)) * math.sqrt(52)
    dl = (np.log1p(a).sum(1) - np.log1p(b).sum(1)) * 52 / n
    q = lambda x: {"media": float(x.mean()), "q05": float(np.quantile(x, .05)), "q95": float(np.quantile(x, .95)), "quota_sotto_zero": float((x <= 0).mean())}
    return {"sharpe": q(ds), "crescita_log_anno": q(dl)}


def parte_misure():
    """Differenze settimanali, ricampionamento accoppiato, semestri, gruppi di F5, parita' di discesa, partenze diverse, esame della sola serie."""
    from research.programma6 import asticella
    P = Pan()
    K = compagne(P)
    B = basi()
    from research.programma7.duecentocinquesima import quota
    q = quota(P.p, pd.Index(LUN), False).to_numpy()
    f5 = sett(B["F5"])
    out = {"esame": {}}
    nuove = {}
    for v in "ABC":
        for n in ("F5", "F5T", "G1"):
            w, w0 = versione(K, v, B[n]), sett(B[n])
            d = np.log1p(w) - np.log1p(w0)
            nuove[f"331 {v} {n}"] = pd.Series(w, index=LUN)
            sp = np.abs(0.2 * (1 + q) / (0.8 * (1 + w0) + 0.2 * (1 + q)) - 0.2)
            sp[-1] = 0
            wb = 0.8 * w0 + 0.2 * q - 0.0005 * sp

            def scala(x, bers):
                lo, hi = 0.0, 5.0
                for _ in range(60):
                    mz = (lo + hi) / 2
                    lo, hi = (mz, hi) if dd(mz * x) > bers else (lo, mz)
                return lo
            fa, fb_ = scala(wb, dd(w)), scala(w0, dd(w))
            sem = {}
            for a in ANNI:
                for s in (1, 2):
                    mm = pd.to_datetime(LUN * 86400, unit="s").month.to_numpy()
                    mk = (ANNO_W == a) & ((mm <= 6) if s == 1 else (mm > 6))
                    sem[f"{a}s{s}"] = [float(d[mk].sum()), float(np.prod(1 + w[mk]) - 1), float(np.prod(1 + w0[mk]) - 1)]
            top = np.argsort(-d)
            out[f"{v}_{n}"] = {"versione": mis(w), "base": mis(w0), "base_piu_btc": mis(wb),
                               "differenza_log_media_settimana": float(d.mean()), "t_differenza": nw_t(d), "t_differenza_2022_2024": nw_t(d[ANNO_W >= 2022]),
                               "settimane_sopra_la_base": float((d > 0).mean()), "settimane_diverse": int((np.abs(d) > 1e-9).sum()),
                               "quota_del_vantaggio_nelle_5_e_10_settimane_migliori": [float(d[top[:5]].sum() / d.sum()), float(d[top[:10]].sum() / d.sum())],
                               "settimane_migliori": [[data(LUN[i]), float(d[i])] for i in top[:8]], "settimane_peggiori": [[data(LUN[i]), float(d[i])] for i in top[-6:]],
                               "ricampionamento": bootstrap(w, w0), "ricampionamento_2022_2024": bootstrap(w[ANNO_W >= 2022], w0[ANNO_W >= 2022]),
                               "ricampionamento_contro_base_piu_btc": bootstrap(w, wb), "ricampionamento_contro_base_piu_btc_stessa_discesa": bootstrap(w, fa * wb),
                               "stessa_discesa": {"base_piu_btc_fattore": fa, "base_piu_btc_annuo": ann(fa * wb), "base_fattore": fb_, "base_annuo": ann(fb_ * w0)},
                               "semestri_log_diff_versione_base": sem, "gruppi_F5": gruppi_settimane(f5, w - w0),
                               "dal_luglio_2021": {"versione": mis(w[26:], False), "base": mis(w0[26:], False), "base_piu_btc": mis(wb[26:], False)}}
            x = out[f"{v}_{n}"]
            print(v, n, "t diff %.2f (22-24 %.2f)" % (x["t_differenza"], x["t_differenza_2022_2024"]), "boot sharpe<=0 %.3f crescita<=0 %.3f | 22-24 %.3f %.3f" % (
                x["ricampionamento"]["sharpe"]["quota_sotto_zero"], x["ricampionamento"]["crescita_log_anno"]["quota_sotto_zero"],
                x["ricampionamento_2022_2024"]["sharpe"]["quota_sotto_zero"], x["ricampionamento_2022_2024"]["crescita_log_anno"]["quota_sotto_zero"]),
                "top5/10 %.2f %.2f" % tuple(x["quota_del_vantaggio_nelle_5_e_10_settimane_migliori"]), "stessa disc btc x%.2f %.3f base x%.2f %.3f" % (fa, ann(fa * wb), fb_, ann(fb_ * w0)),
                "lug21+ %.3f/%.3f sh %.2f/%.2f/%.2f" % (x["dal_luglio_2021"]["versione"]["annuo"], x["dal_luglio_2021"]["base"]["annuo"], x["dal_luglio_2021"]["versione"]["sharpe"],
                                                        x["dal_luglio_2021"]["base"]["sharpe"], x["dal_luglio_2021"]["base_piu_btc"]["sharpe"]), flush=True)
    for n in ("F5", "F5T"):
        nuove[f"331 base {n}"] = pd.Series(sett(B[n]), index=LUN)
    for f in ("sorelle", "marea"):
        nuove[f"331 sola {f}"] = pd.Series(K[f]["c"].reshape(208, 7).sum(1) * LEV, index=LUN)
    nuove["331 sole insieme"] = nuove["331 sola sorelle"] + nuove["331 sola marea"]
    es = asticella.esame(nuove, list(nuove), base=({}, []))
    for n in nuove:
        iv = es["candidate"][n]["in_vigore"]
        out["esame"][n] = {"esito": iv["esito"], "t": iv["t"], "probabilita": iv["probabilita"], "t_mio": nw_t(nuove[n].to_numpy())}
        print(n, out["esame"][n])
    salva("misure", out)


def parte_concentrazione():
    """Le operazioni migliori (stessa moneta e stesso segnale, le tre varianti insieme) tolte dal conto, i giorni di segnale migliori, le monete, i mesi."""
    P = Pan()
    P.marea_segnali()
    fi = filtri_vero(P.sim)
    B = basi()
    K = compagne(P)
    ops = {}
    for fam, liste in (("sorelle", [P.sorelle_pos(H) for H in (3, 1, 7)]), ("marea", [P.marea_pos(v, fi) for v in "ABC"])):
        for pos in liste:
            for q in pos:
                ops.setdefault((fam, q[6], q[2]), []).append(q)
    val = {}
    for k, qs in ops.items():
        s = 0.0
        for e, z, j, pi, po, v, t in qs:
            a, ob = v / pi, v / P.O[e, P.b]
            PXj = np.where(np.isfinite(P.O[e:z, j]), P.O[e:z, j], P.CF[e - 1:z - 1, j])
            s += a * (po - pi) - ob * (P.O[z, P.b] - P.O[e, P.b]) - P.costo[j] * (v + a * po) - P.costo[P.b] * (v + ob * P.O[z, P.b])
            s += -(a * P.F[e:z, j] * PXj).sum() + (ob * P.F[e:z, P.b] * P.O[e:z, P.b]).sum()
        val[k] = s / 3000
    d = pd.DataFrame([(f, t, P.sim[j], x) for (f, t, j), x in val.items()], columns=["fam", "t", "moneta", "netto"]).sort_values("netto", ascending=False)
    tot = float(d.netto.sum())
    out = {"operazioni": len(d), "somma_netti_su_1": tot, "per_famiglia": d.groupby("fam").netto.agg(["count", "sum"]).T.to_dict(),
           "migliori_15": [[r.fam, data(r.t + P.t0), r.moneta, r.netto] for r in d.head(15).itertuples()], "peggiori_10": [[r.fam, data(r.t + P.t0), r.moneta, r.netto] for r in d.tail(10).itertuples()],
           "quota_vinte": float((d.netto > 0).mean())}

    def senza(togli):
        """toglie il guadagno delle operazioni indicate (carico e meno-base restano: ipotesi prudente)."""
        KK = {}
        for fam in ("sorelle", "marea"):
            c = K[fam]["c"].copy()
            pos = [q for k in togli if k[0] == fam for q in ops[k]]
            if pos:
                c = c - P.conto(pos, "gambe")["c"] / 3
            KK[fam] = {"c": c, "u": K[fam]["u"]}
        return KK
    chiavi = list(zip(d.fam, d.t, [P.sim.index(m) for m in d.moneta]))
    for n in (5, 10, 20, 50):
        x = senza(chiavi[:n])
        out[f"senza_{n}_migliori"] = {"somma_netti": tot - float(d.netto.head(n).sum()), **{v: riga(x, v, B=B) for v in "AC"}}
        r = out[f"senza_{n}_migliori"]
        print("senza", n, "somma %.3f -> %.3f" % (tot, r["somma_netti"]), {v: [round(r[v][m][k], 3) for m in ("F5", "F5T") for k in ("annuo", "sharpe", "discesa")] for v in "AC"})
    peg = senza(chiavi[-10:])
    out["senza_10_peggiori"] = {v: riga(peg, v, B=B) for v in "AC"}
    g = d.groupby(["fam", "t"]).netto.sum().sort_values(ascending=False)
    out["segnali"] = {"numero": len(g), "quota_vinte": float((g > 0).mean()), "migliori": [[k[0], data(k[1] + P.t0), v] for k, v in g.head(10).items()], "peggiori": [[k[0], data(k[1] + P.t0), v] for k, v in g.tail(8).items()]}
    for n in (5, 10):
        s = set(g.head(n).index)
        x = senza([k for k in chiavi if (k[0], k[1]) in s])
        out[f"senza_i_{n}_segnali_migliori"] = {"somma_netti": tot - float(g.head(n).sum()), **{v: riga(x, v, B=B) for v in "AC"}}
        r = out[f"senza_i_{n}_segnali_migliori"]
        print("senza segnali", n, "somma %.3f" % r["somma_netti"], {v: [round(r[v][m][k], 3) for m in ("F5", "F5T") for k in ("annuo", "sharpe", "discesa")] for v in "AC"})
    mo = d.groupby("moneta").netto.agg(["sum", "count"]).sort_values("sum", ascending=False)
    out["monete"] = {"numero": len(mo), "positive": int((mo["sum"] > 0).sum()), "migliori": [[m, r["sum"], int(r["count"])] for m, r in mo.head(12).iterrows()],
                     "peggiori": [[m, r["sum"], int(r["count"])] for m, r in mo.tail(6).iterrows()], "quota_delle_5_e_10": [float(mo["sum"].head(k).sum() / tot) for k in (5, 10)]}
    best = set(mo.index[:10])
    x = senza([k for k in chiavi if P.sim[k[2]] in best])
    out["senza_10_monete_migliori"] = {v: riga(x, v, B=B) for v in "AC"}
    print("senza 10 monete", {v: [round(out["senza_10_monete_migliori"][v][m][k], 3) for m in ("F5", "F5T") for k in ("annuo", "sharpe")] for v in "AC"}, out["monete"]["quota_delle_5_e_10"])
    mese = pd.Series(LEV * Q_ * (K["sorelle"]["c"] + K["marea"]["c"]), index=pd.to_datetime(GIORNI * 86400, unit="s").to_period("M").astype(str)).groupby(level=0).sum().sort_values(ascending=False)
    out["mesi_contributo_al_conto"] = {"migliori": mese.head(6).to_dict(), "peggiori": mese.tail(5).to_dict(), "quota_dei_3_migliori": float(mese.head(3).sum() / mese.sum()), "positivi": [int((mese > 0).sum()), len(mese)]}
    gio = np.sort(K["sorelle"]["c"] + K["marea"]["c"])[::-1]
    out["quota_dei_5_giorni_migliori"] = float(gio[:5].sum() / gio.sum())
    rng = np.random.default_rng(3)
    meta = []
    tutte = sorted(set(d.moneta))
    for _ in range(100):
        s = {P.sim.index(m) for m in rng.permutation(tutte)[: len(tutte) // 2]}
        meta.append(float(sum(v for k, v in val.items() if k[2] in s)))
    out["meta_delle_monete_a_caso"] = {"mediana": float(np.median(meta)), "minimo": float(np.min(meta)), "quota_positive": float((np.array(meta) > 0).mean())}
    salva("concentrazione", out)
    print(json.dumps({k: out[k] for k in ("operazioni", "quota_vinte", "migliori_15", "peggiori_10", "segnali", "monete", "mesi_contributo_al_conto", "quota_dei_5_giorni_migliori", "meta_delle_monete_a_caso")}, default=float)[:5000])


def basi_orarie():
    """F5 e F5 con la tendenza al 300% senza stop, ora per ora (motori delle prove 257, 174, 278, 289): per settimana posizioni, spese, funding, rapporti orari."""
    import pickle
    f = CACHE / "basi_orarie.pkl"
    if f.exists():
        return pickle.loads(f.read_bytes())
    from research.programma6 import ottava as ot, sesta as se
    from research.programma7 import centosettantaquattresima as c174, duecentocinquantasettesima as d257, duecentosettantacinquesima as d275, duecentosettantottesima as d278
    cx = d275.contesto()
    pan, ps = cx["pan"], cx["ps"]
    lun = ps["lunedi"] - pan["t0"]
    sig_s = ot.sigma_30(pan, lun)
    T1 = d278.tendenze278(pan, lun)["T1"]
    Wts, _ = d275.pesi_sm(cx["W5"], sig_s, T1, "s")
    out = {}
    for n, W in (("F5", cx["W5"]), ("F5T", Wts)):
        ctx = {**cx["ctx5"], "W5": W}
        X = d257.periodi_F5({**cx, "ctx5": ctx})
        s = d257.simula(X, None, True)
        sn = d257.simula(X, None, False)
        righe = np.flatnonzero(ps["lunedi"] >= se.INIZIO)
        lg = ps["lunedi"][righe]
        GH, _ = c174.rapporti_orari(ctx, righe, lg, pd.to_datetime(lg * 86400, unit="s").year.to_numpy())
        ap = [X["apertura"](k) if k else float(X["sp_n"][0]) for k in range(208)]
        out[n] = {"nz": X["nz"], "C": X["C"], "Lo": [g[2] for g in GH], "Hi": [g[3] for g in GH], "w": X["w"], "sp": np.asarray(X["sp_n"], float), "ap": np.array(ap),
                  "fund": np.asarray(X["fund"], float), "E": s["E"], "E_senza": sn["E"], "eventi": s["eventi"], "costo": np.asarray(X["costo"]), "simboli": list(X["simboli"]) if "simboli" in X else list(pan["simboli"])}
        print(n, "finale", s["E"][-1], "senza stop", sn["E"][-1], s["eventi"], flush=True)
    f.write_bytes(pickle.dumps(out))
    return out


def compagna_oraria(P, G, liste, dal=0):
    """Guadagno cumulato nel giorno (frazione dei 1.000 USDT della compagna, media delle tre varianti) alla chiusura di ogni ora e nel caso peggiore dell'ora
    (monete al minimo, Bitcoin al massimo); una gamba di Bitcoin per posizione. `dal`: solo posizioni entrate da quel giorno del pannello in poi."""
    S = len(P.sim)
    Q = np.zeros((NG, S))
    spi, spo = np.zeros(NG), np.zeros(NG)
    PX = P.O.copy()
    m = ~np.isfinite(PX)
    PX[1:][m[1:]] = P.CF[:-1][m[1:]]
    u = np.zeros(NG)
    for pos in liste:
        for e, z, j, pi, po, v, t in pos:
            if e < dal:
                continue
            q, qb = v / pi / 3000, v / P.O[e, P.b] / 3000
            i, f = e - P.k0, z - P.k0
            Q[i:f, j] += q
            Q[i:f, P.b] -= qb
            spi[i] += P.costo[j] * q * pi + P.costo[P.b] * qb * P.O[e, P.b]
            spo[f - 1] += P.costo[j] * q * po + P.costo[P.b] * qb * P.O[z, P.b]
            u[i:f] += v / 3000
    ch, cl = np.zeros((NG, 24)), np.zeros((NG, 24))
    for j in np.flatnonzero((Q != 0).any(axis=0)):
        gg = np.flatnonzero(Q[:, j] != 0)
        a = PX[P.k0 + gg, j]
        fine = np.where(np.isfinite(PX[P.k0 + gg + 1, j]), PX[P.k0 + gg + 1, j], a)
        X = G.get(j)
        if X is None:
            C = np.repeat(a[:, None], 24, 1)
            Z = C
        else:
            C = X[gg, :, 3].copy()
            C = pd.DataFrame(np.c_[a, C]).ffill(axis=1).to_numpy()[:, 1:]
            Z = X[gg, :, 2] if j != P.b else X[gg, :, 1]
            Z = np.where(np.isfinite(Z), Z, C)
        C[:, 23] = fine
        fu = (P.F[P.k0 + gg, j] * a)[:, None] * (np.arange(1, 25) / 24)[None, :]
        q = Q[gg, j][:, None]
        ch[gg] += q * (C - a[:, None] - fu)
        cl[gg] += q * (Z - a[:, None] - fu)
    ch -= spi[:, None]
    cl -= spi[:, None]
    ch[:, 23] -= spo
    cl[:, 23] -= spo
    return ch, cl, u


def corri_ore(X, K, ver, q=Q_, lev=LEV, stop=True, passo=PAS, soglia=0.65, compagna_dopo=None):
    """Il conto insieme ora per ora. X: base oraria senza stop; K[fam] = (ch, cl, u). Stop del conto intero a -35% dal massimo (chiusure orarie), ripartenza il
    primo lunedi' da tre giorni dopo; alla ripartenza la compagna ha solo posizioni nuove (`compagna_dopo(giorno)`)."""
    E = np.zeros(NG)
    cap, mx, fase, fermo = 1.0, 1.0, 1.0, -1
    prec, eventi, piatto = 1.0, [], False
    minimo_ora, minimo_dd, minimo_marg = 0.0, 0.0, 9.0
    KK = K
    for t in range(NG):
        if t < fermo:
            E[t] = cap
            continue
        if t == fermo:
            fase = mx = cap
            piatto, prec = True, 1.0
            KK = compagna_dopo(t) if compagna_dopo else K
        k, g = divmod(t, 7)
        w = X["w"][k]
        sp = X["ap"][k] if piatto else X["sp"][k]
        if g == 6:
            piatto = False
        V = 1 + (X["C"][k] - 1) @ w - sp - X["fund"][k] * np.arange(1, 169) / 168
        lung = w > 0
        VL = 1 + (np.where(lung, X["Lo"][k], X["Hi"][k]) - 1) @ w - sp - X["fund"][k] * np.arange(1, 169) / 168
        V0 = 1.0 if g == 0 else V[24 * g - 1]
        pb, pl = V[24 * g:24 * g + 24] / V0 - 1, VL[24 * g:24 * g + 24] / V0 - 1
        f = 1 - sum(q * KK[x][2][t] for x in VER[ver]) if ver else 1.0
        ch = sum(q * lev * KK[x][0][t] for x in VER[ver]) if ver else 0.0
        cl = sum(q * lev * KK[x][1][t] for x in VER[ver]) if ver else 0.0
        pas = abs(f - prec) * passo
        prec = f
        a = cap * (1 + f * pb + ch - pas)
        b = cap * (1 + f * pl + cl - pas)
        lorda = 3 * f + (2 * lev * (1 - f) if ver else 0)
        minimo_ora = min(minimo_ora, float((b / cap - 1).min()))
        minimo_dd = min(minimo_dd, float((b / np.maximum.accumulate(np.r_[mx, a])[:-1] - 1).min()))
        minimo_marg = min(minimo_marg, float((b / cap).min() / lorda))
        colpo = None
        if stop:
            for h in range(24):
                mx = max(mx, a[h])
                if a[h] <= soglia * max(mx, fase):
                    colpo = h
                    break
        else:
            mx = max(mx, a.max())
        if colpo is None:
            cap = float(a[23])
            E[t] = cap
        else:
            cap = float(a[colpo] - cap * lorda * 0.0007)
            E[t] = cap
            D = G0 + t
            r = D + 3
            r += (-(r + 3)) % 7
            fermo = r - G0
            eventi.append([data(D), colpo, float(cap), data(r)])
    rg = E / np.r_[1.0, E[:-1]] - 1
    return {"E": E, "r": rg, "stop": eventi, "peggiore_giorno_prudente": minimo_ora, "discesa_prudente_oraria": minimo_dd, "margine_minimo_su_lordo": minimo_marg}


def parte_stop():
    """Lo stop -35% applicato al conto intero (base + compagna) invece che alla base da sola; perdita peggiore ora per ora e margine; partenze e soglie diverse."""
    P = Pan()
    P.marea_segnali()
    fi = filtri_vero(P.sim)
    L = {"sorelle": [P.sorelle_pos(H) for H in (3, 1, 7)], "marea": [P.marea_pos(v, fi) for v in "ABC"]}
    G = griglia_ore(P, {q[2] for x in L.values() for p in x for q in p} | {P.b})
    K = {f: compagna_oraria(P, G, L[f]) for f in L}
    dopo = lambda t: {f: compagna_oraria(P, G, L[f], P.k0 + t) for f in L}
    KG = compagne(P)
    B, BO = basi(), basi_orarie()
    out = {"parita_compagna_oraria": {f: float(np.abs(K[f][0][:, 23] - KG[f]["c"]).max()) for f in L}, "somma_oraria_e_giornaliera": {f: [float(K[f][0][:, 23].sum()), float(KG[f]["c"].sum())] for f in L}}
    for n in ("F5", "F5T"):
        X = BO[n]
        rs = X["E"] / np.r_[1.0, X["E"][:-1]] - 1
        out[f"{n}_base_rifatta_scarto"] = float(np.abs(rs - B[n]).max())
        out[f"{n}_stop_del_motore"] = [[data(e["giorno"]), e["ora"]] for e in X["eventi"]]
        for v in ("", "A", "B", "C"):
            for st in (True, False):
                r = corri_ore(X, K, v, stop=st, compagna_dopo=dopo if v else None)
                w = sett(r["r"])
                out[f"{n}_{v or 'base'}_{'stop sul conto' if st else 'senza stop'}"] = {**mis(w), "stop": r["stop"], "peggiore_giorno_prudente": r["peggiore_giorno_prudente"],
                    "discesa_prudente_oraria": r["discesa_prudente_oraria"], "margine_minimo_su_lordo": r["margine_minimo_su_lordo"], "discesa_giornaliera": dd(r["r"])}
                x = out[f"{n}_{v or 'base'}_{'stop sul conto' if st else 'senza stop'}"]
                print(n, v or "base", "stop" if st else "senza", "annuo %.3f disc %.3f sh %.3f" % (x["annuo"], x["discesa"], x["sharpe"]), {a: round(y, 2) for a, y in x["anni"].items()}, x["stop"],
                      "giorno prudente %.3f disc prud %.3f margine %.3f" % (x["peggiore_giorno_prudente"], x["discesa_prudente_oraria"], x["margine_minimo_su_lordo"]), flush=True)
        for so in (0.60, 0.625, 0.675, 0.70):
            a, b = (sett(corri_ore(X, K, v, soglia=so, compagna_dopo=dopo if v else None)["r"]) for v in ("C", ""))
            out[f"{n}_soglia_{so}"] = {"C": mis(a, False), "base": mis(b, False)}
            print(n, "soglia", so, "C %.3f %.2f base %.3f %.2f" % (ann(a), sh(a), ann(b), sh(b)), flush=True)
    salva("stop", out)


def parte_quantita():
    """Il conto insieme a quantita': la compagna compra in proporzione al conto del giorno d'entrata e non si ribilancia piu'; la base si sposta solo il lunedi' o quando
    cambia il carico (le spese dei passaggi si pagano sullo spostamento vero)."""
    P = Pan()
    P.marea_segnali()
    fi = filtri_vero(P.sim)
    B = basi()
    L = {"sorelle": [P.sorelle_pos(H) for H in (3, 1, 7)], "marea": [P.marea_pos(v, fi) for v in "ABC"]}
    PX = P.O.copy()
    m = ~np.isfinite(PX)
    PX[1:][m[1:]] = P.CF[:-1][m[1:]]
    out = {}
    for ver in "ABC":
        for n in ("F5", "F5T"):
            ent = {}
            for f in VER[ver]:
                for pos in L[f]:
                    for q in pos:
                        ent.setdefault(q[0], []).append(q)
            E = 1.0
            aperte = []
            nb = 1.0                                                  # valore del conto affidato alla base
            r = np.zeros(NG)
            fprec = 1.0
            for i in range(NG):
                t = P.k0 + i
                E0 = E
                g = 0.0
                for q in ent.get(t, []):
                    e, z, j, pi, po, v, _ = q
                    val = E0 * Q_ * LEV * v / 3000
                    aperte.append([z, j, val / pi, val / P.O[t, P.b], po, v])
                    g -= val * (P.costo[j] + P.costo[P.b])
                f = 1 - Q_ * sum(a[5] for a in aperte) / 3000
                if abs(f - fprec) > 1e-12 or i % 7 == 0:
                    g -= abs(f * E0 - nb) * PAS if abs(f - fprec) > 1e-12 else 0.0
                    nb = f * E0
                fprec = f
                g += nb * B[n][i]
                nb *= 1 + B[n][i]
                resta = []
                for a in aperte:
                    z, j, qj, qb, po, v = a
                    p1 = po if z == t + 1 else PX[t + 1, j]
                    g += qj * (p1 - PX[t, j] - P.F[t, j] * PX[t, j]) - qb * (P.O[t + 1, P.b] - P.O[t, P.b] - P.F[t, P.b] * P.O[t, P.b])
                    if z == t + 1:
                        g -= qj * po * P.costo[j] + qb * P.O[t + 1, P.b] * P.costo[P.b]
                    else:
                        resta.append(a)
                aperte = resta
                E = E0 + g
                r[i] = E / E0 - 1
            out[f"{ver}_{n}"] = mis(sett(r))
            print(ver, n, "a quantita'", {k: (round(v, 3) if not isinstance(v, dict) else {a: round(y, 2) for a, y in v.items()}) for k, v in out[f"{ver}_{n}"].items()}, flush=True)
    salva("quantita", out)


def quantita_compagna(P, liste, div):
    """Unita' di ogni moneta (e Bitcoin venduto) per giorno, per 1 USDT di conto, dalle posizioni delle varianti (valore v su 1.000, media di `div` varianti)."""
    S = len(P.sim)
    Q = np.zeros((NG + 1, S))
    u = np.zeros(NG + 1)
    for pos in liste:
        for e, z, j, pi, po, v, t in pos:
            i, f = e - P.k0, z - P.k0
            k = Q_ * LEV * v / (1000 * div)
            Q[i:f, j] += k / pi
            Q[i:f, P.b] -= k / P.O[e, P.b]
            u[i:f] += v / (1000 * div)
    return Q, u


def conto_filtri(P, X, Qc, u, capitale, vmin, passo, qmin, filtri=True, chiusure=True, soglia_f=0.0, base=True, copri_min=None):
    """Conto unico (base + compagne) a capitale fisso, con le posizioni della stessa moneta sommate: ordini alle 00:00, tutti a 0,05% + scarto. Con `filtri`:
    quantita' al passo, ordini sotto il valore o la quantita' minima saltati (le chiusure a zero permesse se `chiusure`)."""
    S = len(P.sim)
    PX = P.O.copy()
    m = ~np.isfinite(PX)
    PX[1:][m[1:]] = P.CF[:-1][m[1:]]
    tiene = np.zeros(S)
    r = np.zeros(NG)
    st = {"ordini": 0, "saltati": 0, "valore": 0.0, "valore_saltato": 0.0, "ordini_compagna_giorni": 0}
    netta, scost, lorda = [], [], []
    fp = 1.0
    qb = np.zeros(S)
    for i in range(NG):
        t = P.k0 + i
        k, g = divmod(i, 7)
        px = PX[t]
        f = 1 - Q_ * u[i]
        if abs(f - fp) < soglia_f and g:
            f = fp
        fp = f
        if g == 0:
            qb = np.zeros(S)
            if base:
                qb[X["nz"][k]] = X["w"][k] / px[X["nz"][k]]
        voglio = capitale * (f * qb + Qc[i])
        voglio[~np.isfinite(voglio)] = 0.0
        d = voglio - tiene
        att = np.flatnonzero(np.abs(d) * np.nan_to_num(px) > 1e-6)
        nuovo = tiene.copy()
        sp = 0.0
        for j in att:
            o = d[j]
            val = abs(o) * px[j]
            st["ordini"] += 1
            st["valore"] += val
            if filtri:
                chiude = abs(voglio[j]) * px[j] < 1e-9
                if chiude and chiusure:
                    q = o
                else:
                    q = math.copysign(math.floor(abs(o) / passo[j] + 1e-9) * passo[j], o) if passo[j] > 0 else o
                    if abs(q) * px[j] < vmin[j] - 1e-9 or abs(q) < qmin[j] - 1e-12:
                        st["saltati"] += 1
                        st["valore_saltato"] += val
                        continue
            else:
                q = o
            nuovo[j] = tiene[j] + q
            sp += abs(q) * px[j] * P.costo[j]
        tiene = nuovo
        q1 = PX[t + 1]
        ok = np.abs(tiene) > 0
        r[i] = ((tiene[ok] * (q1[ok] - px[ok] - P.F[t, ok] * px[ok])).sum() - sp) / capitale
        netta.append((tiene[ok] * px[ok]).sum() / capitale)
        lorda.append(np.abs(tiene[ok] * px[ok]).sum() / capitale)
        scost.append(np.abs((tiene - voglio) * np.nan_to_num(px)).sum() / capitale)
    w = sett(r)
    return w, {**mis(w), "ordini": st["ordini"], "quota_ordini_saltati": st["saltati"] / max(st["ordini"], 1), "quota_valore_saltato": st["valore_saltato"] / max(st["valore"], 1e-9),
               "scostamento_medio_dal_voluto": float(np.mean(scost)), "esposizione_netta_q01_q99": [float(np.quantile(netta, .01)), float(np.quantile(netta, .99))], "lorda_massima": float(np.max(lorda))}


def filtri_pieni(sim):
    f = json.loads((RADICE / "bot/portafoglio/filtri_conto_vero.json").read_text())["filtri"]
    g = lambda k, d: np.array([f[s][k] if s in f else d for s in sim])
    return g("valore_minimo", 5.0), g("passo", 0.0), g("quantita_minima", 0.0)


def parte_minimi():
    """Che cosa si esegue davvero con 1.000, 2.500 e 5.000 USDT (minimi e passi veri, posizioni di base e compagne sommate nello stesso conto), e le versioni semplificate:
    fedelta' (correlazione settimanale del solo guadagno delle compagne con quello delle tre varianti) e conto con i minimi."""
    P = Pan()
    P.marea_segnali()
    fi = filtri_vero(P.sim)
    vmin, passo, qmin = filtri_pieni(P.sim)
    BO = basi_orarie()
    so = {H: P.sorelle_pos(H) for H in (3, 1, 7)}
    ma = {v: P.marea_pos(v, fi) for v in "ABC"}

    def liquide(pos_u, n):
        """stesso calendario di carico, ma le n monete piu' scambiate del giorno d'entrata in parti uguali (una posizione per gruppo di entrate)."""
        gr = {}
        for q in pos_u:
            gr.setdefault((q[0], q[1], q[6]), 0.0)
            gr[(q[0], q[1], q[6])] += q[5]
        out = []
        for (e, z, t), v in gr.items():
            c = P.universo_giorno(t)
            c = [j for j in c if np.isfinite(P.O[e, j])][:n]
            for j in c:
                z2, po = P.prezzo_uscita(j, z)
                out.append((e, z2, j, P.O[e, j], po, v / len(c), t))
        return out
    marea20 = []
    for m, (d, u, r, buone) in P.mseg.items():
        for j in list(u)[:20]:
            if np.isfinite(P.O[d + 1, j]):
                z, po = P.prezzo_uscita(j, min(m + 7, P.kf))
                marea20.append((d + 1, z, j, P.O[d + 1, j], po, 50.0, d))
    vers = {"tre varianti (come la prova)": ([so[3], so[1], so[7]], [ma["A"], ma["B"], ma["C"]]),
            "sorelle 3 giorni + marea 20 piu' scambiate": ([so[3]], [marea20]), "sorelle 7 giorni + marea 20 piu' scambiate": ([so[7]], [marea20]),
            "sorelle 1 giorno + marea B": ([so[1]], [ma["B"]]), "sorelle 7 giorni + marea B": ([so[7]], [ma["B"]]), "sorelle 7 giorni + marea A": ([so[7]], [ma["A"]]),
            "10 piu' scambiate col calendario delle sorelle a 7 giorni + marea 20 piu' scambiate": ([liquide(so[7], 10)], [marea20]),
            "sorelle 7 giorni, senza marea": ([so[7]], []), "sorelle tre varianti, senza marea (A)": ([so[3], so[1], so[7]], [])}
    out = {}
    pieno = None
    for nome, (ls, lm) in vers.items():
        cs = sum(P.conto(x, "gambe")["c"] for x in ls) / max(len(ls), 1)
        cm = sum(P.conto(x, "gambe")["c"] for x in lm) / max(len(lm), 1) if lm else np.zeros(NG)
        c = (cs + cm).reshape(208, 7).sum(1)
        if pieno is None:
            pieno = c
        a = np.polyfit(pieno, c, 1)
        out[nome] = {"correlazione_con_la_prova": float(np.corrcoef(pieno, c)[0, 1]), "pendenza": float(a[0]), "somma_netti": float(c.sum()), "conti": {}}
        Q1, u1 = quantita_compagna(P, ls, len(ls))
        if lm:
            Q2, u2 = quantita_compagna(P, lm, len(lm))
        else:
            Q2, u2 = 0 * Q1, 0 * u1
        Qc, u = Q1 + Q2, u1 + u2
        for n in ("F5", "F5T"):
            X = BO[n]
            wi, ri = conto_filtri(P, X, Qc, u, 1000, vmin, passo, qmin, filtri=False)
            out[nome]["conti"][f"{n} senza minimi"] = ri
            for cap in (1000, 2500, 5000):
                w, r = conto_filtri(P, X, Qc, u, cap, vmin, passo, qmin)
                r["correlazione_con_senza_minimi"] = float(np.corrcoef(wi, w)[0, 1])
                out[nome]["conti"][f"{n} {cap}"] = r
        print(nome, "corr %.3f pend %.2f somma %.2f" % tuple(out[nome][k] for k in ("correlazione_con_la_prova", "pendenza", "somma_netti")), flush=True)
        for k, r in out[nome]["conti"].items():
            print("    %-18s annuo %.3f sh %.2f disc %.3f saltati %.0f%% (valore %.1f%%) scost %.2f netta %s lorda %.2f" % (k, r["annuo"], r["sharpe"], r["discesa"], 100 * r["quota_ordini_saltati"],
                  100 * r["quota_valore_saltato"], r["scostamento_medio_dal_voluto"], [round(x, 2) for x in r["esposizione_netta_q01_q99"]], r["lorda_massima"]), flush=True)
    z, uz = np.zeros((NG + 1, len(P.sim))), np.zeros(NG + 1)
    out["base sola"] = {}
    for n in ("F5", "F5T"):
        X = BO[n]
        for cap in (None, 1000, 2500, 5000):
            w, r = conto_filtri(P, X, z, uz, cap or 1000, vmin, passo, qmin, filtri=cap is not None)
            out["base sola"][f"{n} {cap or 'senza minimi'}"] = r
            print("  base", n, cap, "annuo %.3f sh %.2f disc %.3f saltati %.0f%% scost %.2f" % (r["annuo"], r["sharpe"], r["discesa"], 100 * r["quota_ordini_saltati"], r["scostamento_medio_dal_voluto"]))
    # quante monete ha la base, quanto delle compagne e' comprato su monete che la base ha vendute
    X = BO["F5"]
    Qc, u = quantita_compagna(P, vers["tre varianti (come la prova)"][0], 3)
    nett, tot = 0.0, 0.0
    for i in range(NG):
        k = i // 7
        wb = np.zeros(len(P.sim))
        wb[X["nz"][k]] = X["w"][k]
        val = Qc[i] * np.nan_to_num(P.O[P.k0 + i])
        val[P.b] = 0
        tot += val.sum()
        nett += np.minimum(val, np.maximum(-wb, 0)).sum()
    out["monete_base_per_settimana"] = float(np.mean([len(x) for x in X["nz"]]))
    out["quota_delle_sorelle_su_monete_vendute_da_F5"] = float(nett / tot)
    print("monete base", out["monete_base_per_settimana"], "sorelle su monete vendute da F5", out["quota_delle_sorelle_su_monete_vendute_da_F5"])
    salva("minimi", out)


def parte_buco():
    """Le due compagne con i cinque giorni del 2022 riempiti dall'interfaccia pubblica di Binance (misure_f5/buco_2022.pieno, solo in memoria)."""
    from research.miglioramenti.misure_f5 import buco_2022
    p0 = vault.pannello_sviluppo()
    p1, fatti, no = buco_2022.pieno(p0)
    B = basi()
    out = {"riempiti": len(fatti), "non_trovati": len(no), "monete": len({s for s, _ in fatti})}
    for nome, p in (("com'e'", p0), ("pieno", p1)):
        P = Pan(p)
        P.marea_segnali()
        K = compagne(P)
        out[nome] = {"C": riga(K, "C", B=B), "A": riga(K, "A", B=B), "B": riga(K, "B", B=B),
                     "settimane_marea_per_anno": [sum(pd.Timestamp((m + P.t0) * 86400, unit="s").year == a for m in P.mseg) for a in ANNI],
                     "esplosioni_2022": int(sum(len(v) for t, v in P.seg.items() if pd.Timestamp((t + P.t0) * 86400, unit="s").year == 2022)),
                     **{f"{f}_{x}": {**{str(a): float(K[g][i]["c"][ANNO == a].sum()) for a in ANNI}, "sharpe": sh(K[g][i]["c"].reshape(208, 7).sum(1)), "t": nw_t(K[g][i]["c"].reshape(208, 7).sum(1)),
                                     "anni_composti": {str(a): float(np.prod(1 + K[g][i]["c"].reshape(208, 7).sum(1)[ANNO_W == a]) - 1) for a in ANNI}}
                        for f, g in (("330", "tre_sorelle"), ("329", "tre_marea")) for i, x in enumerate(("A", "B", "C"))}}
        print(nome, {k: [round(out[nome][k][n][x], 3) for n in ("F5", "F5T") for x in ("annuo", "sharpe", "discesa")] for k in "ABC"}, out[nome]["settimane_marea_per_anno"], out[nome]["esplosioni_2022"])
        for k in out[nome]:
            if k[:3] in ("329", "330"):
                print("   ", k, {a: round(v, 3) for a, v in out[nome][k].items() if a != "anni_composti"}, {a: round(v, 3) for a, v in out[nome][k]["anni_composti"].items()})
    salva("buco", out)


def parte_chiuso(giri=20000):
    """Quanto distingue il criterio del periodo chiuso (netto, annuo e Sharpe sopra la base, discesa entro 2 punti, compagna in guadagno sul periodo e nelle settimane di F5 sotto
    -5%): simulato ricampionando a blocchi di 4 settimane le settimane 2021-2024 e 2022-2024 dello sviluppo (99 settimane), con il vantaggio com'e', nullo e a meta'."""
    P = Pan()
    K = compagne(P)
    B = basi()
    out = {}
    f5 = sett(B["F5"])
    rng = np.random.default_rng(11)
    for n in ("F5", "F5T"):
        for per, mk in (("2021_2024", np.ones(208, bool)), ("2022_2024", ANNO_W >= 2022)):
            r, fb, gc, pas = conto_insieme(B[n], [K["sorelle"], K["marea"]])
            w0, w = sett(B[n])[mk], sett(r)[mk]
            g = gc.reshape(208, 7).sum(1)[mk]
            us = (1 - fb).reshape(208, 7).mean(1)[mk]
            ff = f5[mk]
            nn = int(mk.sum())
            for eff, nome in ((1.0, "come lo sviluppo"), (0.5, "meta'"), (0.0, "nullo")):
                # il guadagno medio della compagna, in proporzione al carico, ridotto della quota (1-eff)
                k = (1 - eff) * g.sum() / us.sum()
                gg = g - k * us
                ww = w - k * us
                st = rng.integers(0, nn, (giri, 25))
                ix = ((st[:, :, None] + np.arange(4)) % nn).reshape(giri, -1)[:, :99]
                a, b, c, f = ww[ix], w0[ix], gg[ix], ff[ix]
                S = lambda x: x.mean(1) / x.std(1, ddof=1)

                def D(x):
                    e = np.cumprod(1 + x, axis=1)
                    return (e / np.maximum.accumulate(np.c_[np.ones(len(e)), e], axis=1)[:, 1:] - 1).min(1)
                br = f < -.05
                nb = br.sum(1)
                med = np.where(nb > 0, (c * br).sum(1) / np.maximum(nb, 1), 0)
                ann_ok = np.log1p(a).sum(1) > np.log1p(b).sum(1)
                cr = {"netto positivo": np.log1p(a).sum(1) > 0, "annuo sopra la base": ann_ok, "Sharpe sopra la base": S(a) > S(b), "discesa entro 2 punti": D(a) >= D(b) - .02,
                      "compagna in guadagno": c.sum(1) > 0, "compagna in guadagno quando F5 perde": med > 0}
                tutti = np.logical_and.reduce(list(cr.values()))
                out[f"{n} {per} {nome}"] = {"passa": float(tutti.mean()), **{k_: float(v.mean()) for k_, v in cr.items()}, "settimane_F5_sotto_5_mediana": float(np.median(nb))}
                print(n, per, nome, {k_: round(v, 2) for k_, v in out[f"{n} {per} {nome}"].items()}, flush=True)
    salva("chiuso", out)


def parte_extra():
    """Criterio (e) con 5.000 mescolamenti (tutte le settimane, e solo dentro l'anno); climi di Bitcoin; misure per operazione; funding stimato; anomalie dei prezzi; minimo del
    Bitcoin a 100 USDT; criteri di compagna di 329 e 330 con i giorni pieni; ritardo di un giorno rifatto."""
    from research.programma6 import seconda as sc
    from research.programma7 import trecentocinquesima as d305
    from research.programma7.duecentocinquesima import quota
    from research.miglioramenti.misure_f5 import buco_2022
    P = Pan()
    P.marea_segnali()
    fi = filtri_vero(P.sim)
    K = compagne(P)
    B = basi()
    out = {}
    # ---- criterio (e)
    for v in "AC":
        for n in ("F5", "F5T"):
            r, fb, gc, pas = conto_insieme(B[n], [K[f] for f in VER[v]])
            F, Gc, Ps = (x.reshape(208, 7) for x in (fb, gc, pas))
            g0 = sh(sett(r)) - sh(sett(B[n]))
            c0 = ann(sett(r)) - ann(sett(B[n]))
            for modo in ("tutte", "dentro l'anno"):
                rng = np.random.default_rng(9)
                gs, cr = [], []
                for _ in range(5000):
                    if modo == "tutte":
                        p = rng.permutation(208)
                    else:
                        p = np.arange(208)
                        for a in ANNI:
                            i = np.flatnonzero(ANNO_W == a)
                            p[i] = rng.permutation(i)
                    w = sett(F[p].ravel() * B[n] + Gc[p].ravel() - Ps[p].ravel())
                    gs.append(sh(w) - sh(sett(B[n])))
                    cr.append(ann(w) - ann(sett(B[n])))
                gs, cr = np.array(gs), np.array(cr)
                out[f"e_{v}_{n}_{modo}"] = {"guadagno": g0, "p95": float(np.quantile(gs, .95)), "percentile": float((gs < g0).mean() * 100), "mediana_caso": float(np.median(gs)),
                                           "percentile_annuo": float((cr < c0).mean() * 100), "mediana_annuo_caso": float(np.median(cr)), "annuo": c0}
                print("(e)", v, n, modo, {k: round(x, 3) for k, x in out[f"e_{v}_{n}_{modo}"].items()}, flush=True)
    # ---- climi: trimestre di Bitcoin sopra +10%, sotto -10%, in mezzo; e monete contro Bitcoin
    A, BT = indice_alt(P)
    tri = pd.to_datetime(LUN * 86400, unit="s").to_period("Q").astype(str)
    q = pd.Series(np.log1p(sett(BT))).groupby(np.array(tri)).sum()
    clima = np.array(["rialzo" if q[t] > math.log(1.1) else "ribasso" if q[t] < math.log(.9) else "laterale" for t in tri])
    qa = pd.Series(sett(A)).groupby(np.array(tri)).sum()
    alt = np.array(["monete sopra Bitcoin" if qa[t] > 0 else "monete sotto Bitcoin" for t in tri])
    for n in ("F5", "F5T"):
        w, w0 = versione(K, "C", B[n]), sett(B[n])
        for nome, et in (("clima", clima), ("monete", alt)):
            for c in sorted(set(et)):
                m = et == c
                out[f"{nome}_{n}_{c}"] = {"settimane": int(m.sum()), "annuo_C": ann(w[m]), "annuo_base": ann(w0[m]), "sharpe_C": sh(w[m]), "sharpe_base": sh(w0[m]),
                                          "compagne_punti_somma": float(LEV * Q_ * (K["sorelle"]["c"] + K["marea"]["c"]).reshape(208, 7).sum(1)[m].sum())}
                print(nome, n, c, {k: round(x, 3) for k, x in out[f"{nome}_{n}_{c}"].items()})
    w = versione(K, "C", B["F5"])
    out["sortino_C_F5"] = float(w.mean() / math.sqrt((np.minimum(w, 0) ** 2).mean()) * math.sqrt(52))
    w0 = sett(B["F5"])
    out["sortino_F5"] = float(w0.mean() / math.sqrt((np.minimum(w0, 0) ** 2).mean()) * math.sqrt(52))
    e = np.cumprod(1 + w)
    pic = np.maximum.accumulate(e)
    sotto = np.flatnonzero(e < pic)
    lung = cur = 0
    for i in range(208):
        cur = cur + 1 if e[i] < pic[i] else 0
        lung = max(lung, cur)
    out["durata_discesa_settimane_C_F5"] = int(lung)
    out["quota_5_giorni_migliori_C_F5"] = float(np.sort(np.log1p(conto_insieme(B["F5"], [K["sorelle"], K["marea"]])[0]))[::-1][:5].sum() / np.log1p(w).sum())
    # ---- funding vero nei giorni tenuti
    giorni = {}
    for pos in [P.sorelle_pos(H) for H in (3, 1, 7)] + [P.marea_pos(v, fi) for v in "ABC"]:
        for a, z, j, *_ in pos:
            giorni.setdefault(j, set()).update(range(a, z))
    tot = manca = diversi = 0
    for j, g in giorni.items():
        s = sc.funding_giorni(sc.simbolo_base(P.sim[j])[0], api=False)
        for t in g:
            tot += 1
            d = t + P.t0
            if d not in s.index:
                manca += 1
            elif abs(float(s[d]) - P.F[t, j]) > 1e-12:
                diversi += 1
    out["funding"] = {"giorni_moneta": tot, "senza_regolamento_nell_archivio": manca, "diversi": diversi}
    print("funding", out["funding"], flush=True)
    # ---- minimi con il Bitcoin a ordini da 100 USDT
    vmin, passo, qmin = filtri_pieni(P.sim)
    BO = basi_orarie()
    Q1, u1 = quantita_compagna(P, [P.sorelle_pos(H) for H in (3, 1, 7)], 3)
    Q2, u2 = quantita_compagna(P, [P.marea_pos(v, fi) for v in "ABC"], 3)
    vm = vmin.copy()
    vm[P.b] = 100.0
    for cap in (1000, 2500, 5000):
        _, r = conto_filtri(P, BO["F5"], Q1 + Q2, u1 + u2, cap, vm, passo, qmin)
        _, r0 = conto_filtri(P, BO["F5"], 0 * Q1, 0 * u1, cap, vm, passo, qmin)
        _, r2 = conto_filtri(P, BO["F5"], Q1 + Q2, u1 + u2, cap, vm, passo, qmin, soglia_f=0.05)
        out[f"minimi_btc_100_{cap}"] = {"C": r, "base": r0, "C con la base spostata solo oltre 5 punti": r2}
        print("BTC 100", cap, "C %.3f %.2f base %.3f %.2f | base spostata oltre 5 punti %.3f %.2f, ordini %d contro %d, saltati %.2f %.2f" % (r["annuo"], r["sharpe"], r0["annuo"], r0["sharpe"], r2["annuo"], r2["sharpe"],
              r2["ordini"], r["ordini"], r2["quota_ordini_saltati"], r["quota_ordini_saltati"]), flush=True)
    # ---- 329 e 330 come compagne con i giorni pieni
    p1, *_ = buco_2022.pieno(vault.pannello_sviluppo())
    Pp = Pan(p1)
    Kp = compagne(Pp)
    qq = quota(P.p, pd.Index(LUN), False)
    for fam, chi in (("tre_sorelle", "330"), ("tre_marea", "329")):
        for i, v in enumerate("ABC"):
            c = pd.Series(Kp[fam][i]["c"].reshape(208, 7).sum(1), index=LUN)
            res = {}
            for n in B:
                x = d305.compagna(c, pd.Series(sett(B[n]), index=LUN), qq)
                res[n] = "".join(k[0] for k in ("a_sharpe_piu_0_10", "b_discesa", "c_anni_negativi", "d_meglio_base_piu_btc", "e_contro_il_caso") if x[k])
            out[f"giorni_pieni_{chi}{v}"] = {"criteri_si": res, "t": nw_t(c.to_numpy())}
            print("giorni pieni", chi, v, res, round(nw_t(c.to_numpy()), 2), flush=True)
    salva("extra", out)


def parte_cinque():
    """Entrata e uscita alle 00:05, 00:10, 00:15 e 00:30 con le candele da 5 minuti dell'archivio pubblico (file giornalieri, in CACHE/cinque)."""
    import io
    import zipfile
    from concurrent.futures import ThreadPoolExecutor
    import requests
    from research.programma6 import seconda as sc
    P = Pan()
    P.marea_segnali()
    fi = filtri_vero(P.sim)
    B = basi()
    SO = [P.sorelle_pos(H) for H in (3, 1, 7)]
    MA = [P.marea_pos(v, fi) for v in "ABC"]
    nec = {(q[2], g) for pos in SO + MA for q in pos for g in (q[0], q[1]) if g < P.kf}
    nec |= {(P.b, g) for _, g in list(nec)}
    d5 = CACHE / "cinque"
    d5.mkdir(exist_ok=True)
    s_ = requests.Session()
    ad = requests.adapters.HTTPAdapter(pool_connections=24, pool_maxsize=24)
    s_.mount("https://", ad)

    def prendi(k):
        j, g = k
        s = sc.simbolo_base(P.sim[j])[0]
        f = d5 / f"{s}-{data(g + P.t0)}.npy"
        if f.exists():
            return k, np.load(f)
        x = np.full(6, np.nan)
        for _ in range(3):
            try:
                r = s_.get(f"https://data.binance.vision/data/futures/um/daily/klines/{s}/5m/{s}-5m-{data(g + P.t0)}.zip", timeout=30)
                if r.status_code == 404:
                    break
                z = zipfile.ZipFile(io.BytesIO(r.content))
                righe = [a.split(",") for a in z.read(z.namelist()[0]).decode().splitlines()[:9]]
                righe = [a for a in righe if a[0].isdigit()][:7]
                t0 = (g + P.t0) * 86_400_000
                for a in righe:
                    i = (int(a[0]) - t0) // 300_000
                    if 0 <= i < 6:
                        x[i] = float(a[1])
                    if i == 6:
                        x[4] = float(a[1])                            # 00:30 al posto dello 00:20
                break
            except Exception:
                continue
        np.save(f, x)
        return k, x
    t = time.time()
    with ThreadPoolExecutor(24) as ex:
        PZ = dict(ex.map(prendi, sorted(nec)))
    vuoti = sum(~np.isfinite(v[1]) for v in PZ.values())
    print("prezzi", len(PZ), "senza", int(vuoti), f"{time.time() - t:.0f}s", flush=True)
    out = {"prezzi": len(PZ), "senza_dato": int(vuoti)}
    G = {}
    for (j, g), v in PZ.items():
        if j not in G:
            G[j] = np.full((NG + 1, 24, 1), np.nan)
        G[j][g - P.k0, :6, 0] = v
    a0 = np.array([PZ[k][0] / P.O[k[1], k[0]] - 1 for k in PZ if np.isfinite(PZ[k][0])])
    out["prezzo_delle_00_00_contro_pannello_scarto_massimo"] = float(np.abs(a0).max())
    for nome, h in (("00:00", 0), ("00:05", 1), ("00:10", 2), ("00:15", 3), ("00:30", 4)):
        so, ma = [conto_ore(P, G, x, h, h) for x in SO], [conto_ore(P, G, x, h, h) for x in MA]
        K = {"sorelle": {k: sum(x[k] for x in so) / 3 for k in ("c", "u")}, "marea": {k: sum(x[k] for x in ma) / 3 for k in ("c", "u")}}
        out[nome] = {**{v: riga(K, v, B=B) for v in "AC"}, "netto_sorelle": float(K["sorelle"]["c"].sum()), "netto_marea": float(K["marea"]["c"].sum()),
                     "netto_sorelle_2022_2024": float(K["sorelle"]["c"][ANNO >= 2022].sum()), "mancanti": sum(x["senza"] for x in so + ma)}
        print(nome, "sorelle %.3f (22-24 %.3f) marea %.3f" % (out[nome]["netto_sorelle"], out[nome]["netto_sorelle_2022_2024"], out[nome]["netto_marea"]),
              {v: [round(out[nome][v][n][k], 3) for n in ("F5", "F5T") for k in ("annuo", "sharpe")] for v in "AC"}, "mancanti", out[nome]["mancanti"], flush=True)
    salva("cinque", out)


def parte_extra2():
    """Tutte le monete con lo stesso calendario e le spese; peso massimo per moneta e Bitcoin nel conto unico; giorni con spostamento della base; settimana dell'8 febbraio 2021;
    giorni peggiori; prezzi delle 15 operazioni migliori riletti dalle candele orarie."""
    P = Pan()
    P.marea_segnali()
    fi = filtri_vero(P.sim)
    K = compagne(P)
    B = basi()
    BO = basi_orarie()
    A, BT = indice_alt(P)
    out = {}
    us, um = K["sorelle"]["u"], K["marea"]["u"]

    def idx(u):
        g = np.abs(np.diff(np.r_[0.0, u, 0.0]))
        c = u * A
        c[:] -= g[:NG] * (0.0007 + 0.0006)
        return {"c": c, "u": u}
    KK = {"sorelle": idx(us), "marea": idx(um)}
    out["tutte le 100, stesso calendario, con le spese"] = {v: riga(KK, v, B=B) for v in "ABC"}
    out["somme"] = {"sorelle vere": float(K["sorelle"]["c"].sum()), "sorelle tutte le 100": float(KK["sorelle"]["c"].sum()), "marea vera": float(K["marea"]["c"].sum()), "marea tutte le 100": float(KK["marea"]["c"].sum()),
                    "sorelle vere 2022_2024": float(K["sorelle"]["c"][ANNO >= 2022].sum()), "sorelle tutte 2022_2024": float(KK["sorelle"]["c"][ANNO >= 2022].sum())}
    print({k: {n: [round(x[n][z], 3) for z in ("annuo", "sharpe", "discesa", "annuo_2022_2024")] for n in x} for k, x in out["tutte le 100, stesso calendario, con le spese"].items()}, out["somme"])
    Q1, u1 = quantita_compagna(P, [P.sorelle_pos(H) for H in (3, 1, 7)], 3)
    Q2, u2 = quantita_compagna(P, [P.marea_pos(v, fi) for v in "ABC"], 3)
    PX = np.nan_to_num(P.O)
    for n in ("F5", "F5T"):
        X = BO[n]
        mx, mb, lo, mxb = 0, 0, [], 0
        chi = None
        for i in range(NG):
            k = i // 7
            t = P.k0 + i
            w = np.zeros(len(P.sim))
            w[X["nz"][k]] = X["w"][k]
            mxb = max(mxb, np.abs(w).max())
            tot = (1 - Q_ * (u1[i] + u2[i])) * w + (Q1[i] + Q2[i]) * PX[t]
            j = int(np.abs(tot).argmax())
            if abs(tot[j]) > mx:
                mx, chi = abs(tot[j]), (data(G0 + i), P.sim[j], float(tot[j]))
            mb = min(mb, tot[P.b])
            lo.append(np.abs(tot).sum())
        out[f"pesi_{n}"] = {"massimo_conto_insieme": chi, "massimo_base": float(mxb), "bitcoin_piu_venduto": float(mb), "lorda_media_massima_alle_00": [float(np.mean(lo)), float(np.max(lo))]}
        print(n, out[f"pesi_{n}"])
    f = 1 - Q_ * (u1[:NG] + u2[:NG])
    out["giorni_con_spostamento_della_base"] = int((np.abs(np.diff(np.r_[1.0, f])) > 1e-9).sum())
    out["spostamento_mediano_e_90"] = [float(np.quantile(np.abs(np.diff(np.r_[1.0, f]))[np.abs(np.diff(np.r_[1.0, f])) > 1e-9], q)) for q in (.5, .9)]
    print("giorni con spostamento", out["giorni_con_spostamento_della_base"], out["spostamento_mediano_e_90"])
    r, fb, gc, pas = conto_insieme(B["F5"], [K["sorelle"], K["marea"]])
    s = slice(35, 42)
    out["settimana_8_febbraio_2021"] = [[data(GIORNI[i]), float(B["F5"][i]), float(fb[i]), float(gc[i]), float(r[i])] for i in range(35, 42)]
    for x in out["settimana_8_febbraio_2021"]:
        print(x)
    og = ore_cache()
    top = json.loads((QUI / "prova331_2026-12-30_esito_concentrazione.json").read_text())["migliori_15"]
    ver = []
    for fam, g, m, v in top:
        d = int((np.datetime64(g) - np.datetime64("1970-01-01")).astype(int)) + 1
        o = og[m]
        j = P.sim.index(m)
        h = [float(P.O[d - P.t0 + k, j]) for k in (0, 1, 3)]
        hh = [float(o.open.get((d + k) * 24, np.nan)) for k in (0, 1, 3)]
        ver.append([fam, g, m, [round(a / b - 1, 6) for a, b in zip(h, hh)], [round(x / h[0] - 1, 3) for x in h]])
    out["migliori_15_prezzi"] = ver
    for x in ver:
        print(x)
    salva("extra2", out)


def parte_prudente():
    """Tutto insieme: entrata e uscita all'01:00 (o alle 00:15 no), scarto doppio sulle monete delle compagne e nei passaggi; con e senza il 2021."""
    P = Pan()
    P.marea_segnali()
    fi = filtri_vero(P.sim)
    B = basi()
    SO, MA = [P.sorelle_pos(H) for H in (3, 1, 7)], [P.marea_pos(v, fi) for v in "ABC"]
    G = griglia_ore(P, {q[2] for x in SO + MA for q in x} | {P.b})
    out = {}
    for nome, h, piu, pas in (("00:00, scarto della prova", 0, 0.0, PAS), ("01:00, scarto doppio", 1, 0.0002, 3 * 0.0009), ("04:00, scarto doppio", 4, 0.0002, 3 * 0.0009), ("01:00, scarto 0,10%", 1, 0.0008, 3 * 0.0015)):
        so, ma = [conto_ore(P, G, x, h, h, piu) for x in SO], [conto_ore(P, G, x, h, h, piu) for x in MA]
        K = {"sorelle": {k: sum(x[k] for x in so) / 3 for k in ("c", "u")}, "marea": {k: sum(x[k] for x in ma) / 3 for k in ("c", "u")}}
        out[nome] = {v: riga(K, v, B=B, passo=pas) for v in "AC"}
        print(nome, {v: {n: [round(out[nome][v][n][k], 3) for k in ("annuo", "annuo_meno_base", "guadagno_sharpe", "annuo_2022_2024", "sharpe_2022_2024")] for n in ("F5", "F5T")} for v in "AC"})
    salva("prudente", out)


PARTI = {k[6:]: v for k, v in list(globals().items()) if k.startswith("parte_")}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("parti", nargs="+")
    ap.add_argument("--cache", required=True)
    a = ap.parse_args()
    CACHE = Path(a.cache)
    CACHE.mkdir(parents=True, exist_ok=True)
    PARTI = {k[6:]: v for k, v in list(globals().items()) if k.startswith("parte_")}
    for p in a.parti:
        t = time.time()
        PARTI[p]()
        print(f"[{p}] {time.time() - t:.0f}s", flush=True)
