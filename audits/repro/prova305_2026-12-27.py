#!/usr/bin/env python3
"""Audit della prova 305 (ordini d'acquisto in attesa molto sotto il prezzo; OA-B: 8 scarti e 4 ore, OA-C: 5 scarti e 24 ore), 27 dicembre
2026. Regole `research/programma7/TRECENTOCINQUESIMA.md` bf26fd2 e 707a7e9, codice e risultati cfe9e37. Solo il periodo di sviluppo: niente
si legge dopo il 31 dicembre 2024.

Uso (dalla radice del repository):
    python3 -I audits/repro/prova305_scarica_2026-12-27.py CACHE/min B,C,A        i minuti pubblici in una cartella temporanea
    python3 -I audits/repro/prova305_2026-12-27.py PARTI --cache CACHE
Parti (`rifai` e `prepara` prima di tutto):
  `rifai`     il `main` della prova con i risultati dirottati in CACHE/ris e il registro spento; confronto con i file della prova.
  `prepara`   le griglie orarie dell'auditor (dai soli `vault.ore_sviluppo` e `vault.pannello_sviluppo`) in CACHE/ore.pkl.
  `base`      motore dell'auditor scritto da zero (scarto tipo, livelli, eseguiti, conto) contro la prova.
  `taglio`    livelli e universo rifatti con i dati tagliati all'ora prima e alla domenica prima.
  `dati`      buchi, candele strane, ore contro minuti, funding.
  `estrai`    dai file al minuto le finestre che servono (ora dell'ordine e ora dell'uscita) in CACHE/fin_<v>.pkl.
  `minuto`    domanda 1: eseguiti ritrovati, uscita H ore dopo l'esecuzione vera, ordine in ritardo di 1, 5, 10 minuti, polso dei primi minuti.
  `riempie`   domanda 2: passaggi piu' severi, eseguiti persi, esecuzione in parte secondo gli scambi, per capitale.
  `casi`      domanda 3: casi indipendenti, blocchi, senza le ore migliori.
  `esame`     domanda 4: esame rifatto, famiglia in V, N con le celle del programma 5.
  `pesi`      domanda 5: anni, monete, monete poi rimosse, code, 2021.
  `margine`   domanda 6: minimi, passi, ordini, margine, distanza dei livelli.
  `compagna`  domanda 7: F5, F5 + 20% Bitcoin, F5 con la tendenza; ricampionamento accoppiato, partenze, versioni banali.
  `sensi`     distanza, tenuta, finestra dello scarto tipo, quota per ordine a +-10% e +-20%; tetto all'esposizione.
  `extra` `extra2` `extra3`  probabilita' con le esecuzioni alternative, filtro di prezzo, criteri della compagna con esecuzioni severe, capitale piccolo, N massimo.
  `discesa` `stop` `archivio` `caso`  conto minuto per minuto con tutte le posizioni, stop del conto a -35%, doppioni, ore a caso rifatte.
  `misure`    Sortino, profit factor, concentrazione, climi, durata della discesa, discesa al minuto.
Esiti in `audits/repro/prova305_2026-12-27_esito_<parte>.json`. Non scrive fuori da `audits/` e dalla cartella di cache. Mai il registro.
"""
from __future__ import annotations

import argparse
import json
import math
import pickle
import sys
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
sys.path.insert(0, str(RADICE))
ARG = argparse.ArgumentParser()
ARG.add_argument("parti")
ARG.add_argument("--cache", required=True)
A_ = ARG.parse_args()
CACHE = Path(A_.cache)
P7 = RADICE / "research" / "programma7"
RIS = P7 / "risultati_trecentocinquesima"

from research.src import prove, vault  # noqa: E402

prove.registra = lambda *a, **k: None          # l'auditor non scrive mai nel registro delle varianti
from research.programma6 import asticella as ast, seconda as sc, terza as te  # noqa: E402

T0 = time.time()
MAKER, TAKER = 0.0002, 0.0005
PRIMO, ULTIMO = 18631, 20086                     # 4 gennaio 2021, 29 dicembre 2024 (giorni dall'epoca)
H0 = 18567 * 24                                  # 1 novembre 2020
N = 20089 * 24 - H0                              # fino al 31 dicembre 2024 compreso
A0, B0 = PRIMO * 24 - H0, (ULTIMO + 1) * 24 - H0
ORE = np.arange(H0, H0 + N)
ANNO = pd.to_datetime(ORE * 3600, unit="s").year.to_numpy()
ANNI = (2021, 2022, 2023, 2024)
VAR = {"B": (8.0, 4), "C": (5.0, 24), "A": (5.0, 4)}
LUN = np.arange(PRIMO, ULTIMO, 7)
assert pd.Timestamp(PRIMO * 86400, unit="s") == pd.Timestamp("2021-01-04") and pd.Timestamp(ULTIMO * 86400, unit="s") == pd.Timestamp("2024-12-29")


def salva(parte, d):
    conv = lambda o: o.item() if hasattr(o, "item") else (o.tolist() if hasattr(o, "tolist") else str(o))
    f = QUI / f"prova305_2026-12-27_esito_{parte}.json"
    f.write_text(json.dumps(d, indent=1, default=conv, ensure_ascii=False))
    print(f"[{parte}] {time.time() - T0:.0f}s -> {f.name}", flush=True)


# ------------------------------------------------------------------------------------------------ le griglie e il motore dell'auditor

class G:
    """Griglie orarie: O, L, C (nan dove manca), V dollari dell'ora se c'e', CF = ultima chiusura; U universo; S1 scarto tipo fino a t-1."""


def carica() -> G:
    g = G()
    g.__dict__.update(pickle.load(open(CACHE / "ore.pkl", "rb")))
    return g


def scarto_tipo(C, finestra=720, minimo=500):
    lr = np.full_like(C, np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        lr[1:] = np.log(C[1:] / C[:-1])
    ok = np.isfinite(lr)
    x = np.where(ok, lr, 0.0)
    z = np.zeros((1, C.shape[1]))
    c0, c1, c2 = (np.vstack([z, np.cumsum(a, axis=0)]) for a in (ok.astype(float), x, x * x))
    i = np.arange(1, len(C) + 1)
    a = np.maximum(i - finestra, 0)
    n, s, q = c0[i] - c0[a], c1[i] - c1[a], c2[i] - c2[a]
    with np.errstate(invalid="ignore", divide="ignore"):
        v = (q - s * s / n) / (n - 1)
    return np.where(n >= minimo, np.sqrt(np.maximum(v, 0)), np.nan)


def parte_prepara():
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun, U = ps["lunedi"], ps["U"]
    sim = pan["simboli"]
    righe = {int(m): U[i] for i, m in enumerate(lun)}
    Ud = np.array([righe[int(m)] for m in LUN])
    col = np.flatnonzero(Ud.any(axis=0))
    nomi = [sim[j] for j in col]
    M = len(nomi)
    O, L, C = (np.full((N, M), np.nan) for _ in range(3))
    F = []
    for k, s in enumerate(nomi):
        o = vault.ore_sviluppo(s)
        base, dal, al = sc.simbolo_base(s, pan.get("rilanci"))
        o = o[(o.index >= H0) & (o.index < H0 + N)]
        if dal is not None:
            o = o[o.index >= dal * 24]
        i = o.index.to_numpy() - H0
        O[i, k], L[i, k], C[i, k] = o["open"], o["low"], o["close"]
        f = sc._regolamenti(base, False)[0]
        ts = f["ts"].to_numpy(np.int64)
        ora = np.round(ts / 3.6e6).astype(np.int64)
        ok = (ora >= H0) & (ora < H0 + N)
        if dal is not None:
            ok &= ora >= dal * 24
        if al is not None:
            ok &= ora < al * 24
        F.append((ora[ok] - H0, f["tasso"].to_numpy(float)[ok], ts[ok]))
    Uh = np.zeros((N, M), bool)
    for i, m in enumerate(LUN):
        a = m * 24 - H0
        Uh[a:a + 168] = Ud[i, col]
    CF = pd.DataFrame(C).ffill().to_numpy()
    S1 = np.vstack([np.full((1, M), np.nan), scarto_tipo(C)[:-1]])
    CP = np.vstack([np.full((1, M), np.nan), C[:-1]])
    sco = np.array([0.0001 if s in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002 for s in nomi])
    FU = np.zeros((N + 1, M))                       # somma del funding in dollari per moneta, fino all'ora compresa (regolamento a inizio ora)
    for k, (h, r, _) in enumerate(F):
        p = np.where(np.isfinite(O[h, k]), O[h, k], CF[np.maximum(h - 1, 0), k])
        np.add.at(FU[:, k], h, np.nan_to_num(r * p))
    FU = np.cumsum(FU, axis=0)
    # le monete poi rimosse: l'ultima candela del pannello di sviluppo prima della fine
    fine = np.array([np.flatnonzero(np.isfinite(CF[:, k]) & np.isfinite(C[:, k])).max() for k in range(M)])
    pickle.dump({"nomi": nomi, "O": O, "L": L, "C": C, "CF": CF, "S1": S1, "CP": CP, "U": Uh, "sco": sco, "FU": FU, "F": F, "fine": fine},
                open(CACHE / "ore.pkl", "wb"), protocol=4)
    print("prepara", M, "monete", f"{time.time() - T0:.0f}s")


def livelli(g, k, S1=None):
    return g.CP * np.exp(-k * (g.S1 if S1 is None else S1))


def ordini(g, k, H, passa=0.999, S1=None, U=None, L=None):
    """Matrice booleana delle ore in cui il minimo passa sotto il livello (prima dei blocchi) e i livelli."""
    L = livelli(g, k, S1) if L is None else L
    with np.errstate(invalid="ignore"):
        x = (g.U if U is None else U) & (g.L <= L * passa)
    x[:A0] = False
    x[B0 - H:] = False
    return x, L


def blocchi(x, H):
    t, j = np.nonzero(x)
    lib = np.full(x.shape[1], -1)
    tieni = np.zeros(len(t), bool)
    for n in range(len(t)):
        if t[n] > lib[j[n]]:
            tieni[n] = True
            lib[j[n]] = t[n] + H
    return t[tieni], j[tieni]


def eseguiti(g, k, H, passa=0.999, **kw) -> pd.DataFrame:
    x, L = ordini(g, k, H, passa, **kw)
    t, j = blocchi(x, H)
    return pd.DataFrame({"t": t, "j": j, "pin": L[t, j], "H": H})


def completa(g, d, pout=None, c_out=None, c_in=MAKER, quota=1.0) -> pd.DataFrame:
    d = d.copy()
    t, j, H = d.t.to_numpy(), d.j.to_numpy(), d.H.to_numpy()
    d["pout"] = g.CF[t + H, j] if pout is None else pout
    co = TAKER + g.sco[j] if c_out is None else c_out
    d["fund"] = (g.FU[t + H + 1, j] - g.FU[t, j]) / d.pin
    d["lordo"] = d.pout / d.pin - 1
    d["cin"] = c_in
    d["cout"] = co * (1 + d.lordo)
    d["netto"] = d.lordo - d.cin - d.cout - d.fund
    d["phi"] = quota
    d["anno"] = ANNO[t]
    d["gruppo"] = d.groupby("t")["t"].transform("size")
    return d


def conto(g, d, q=0.02, tetto=None, intero=False) -> dict:
    """Conto composto: cassa + posizioni valutate alla chiusura di ogni ora. Ogni ordine vale q x conto(t-1) x phi. ``tetto``: se la somma dei
    valori d'acquisto aperti supera tetto x conto, gli ordini di quell'ora si riducono in proporzione."""
    per = {}
    a = d[["t", "j", "pin", "H", "netto", "cin", "phi"]].to_numpy()
    for r in a:
        per.setdefault(int(r[0]), []).append(r)
    eq = np.ones(N)
    cassa, prima = 1.0, 1.0
    ap = []                                           # [j, pin, valore d'acquisto, ora d'uscita, netto, cin, t]
    esp = np.zeros(N)
    for t in range(A0, B0):
        n = per.get(t)
        if n:
            x = [q * prima * r[6] for r in n]
            if tetto is not None:
                liberi = max(0.0, tetto * prima - sum(p[2] for p in ap))
                f = min(1.0, liberi / sum(x)) if sum(x) > 0 else 1.0
                x = [v * f for v in x]
            for r, v in zip(n, x):
                ap.append([int(r[1]), r[2], v, t + int(r[3]), r[4], r[5], t])
        if ap:
            esp[t] = sum(p[2] for p in ap) / prima
            resto, val = [], 0.0
            for p in ap:
                if p[3] == t:
                    cassa += p[2] * p[4]
                else:
                    fu = (g.FU[t + 1, p[0]] - g.FU[p[6], p[0]]) / p[1]
                    val += p[2] * (g.CF[t, p[0]] / p[1] - 1 - p[5] - fu)
                    resto.append(p)
            ap = resto
            eq[t] = cassa + val
        else:
            eq[t] = cassa
        prima = eq[t]
    e = eq[A0:B0]
    ev = np.r_[1.0, e]
    dd = float((ev / np.maximum.accumulate(ev) - 1).min())
    dom = e[167::168]
    w = pd.Series(dom / np.r_[1.0, dom[:-1]] - 1, index=LUN)
    r = {"composto": float(e[-1] - 1), "discesa_oraria": dd, "sharpe": sh(w), "per_anno": ast.per_anno_composto(w), "esposizione_max": float(esp.max()),
         "esposizione_media": float(esp[A0:B0].mean())}
    return (r, w, e, esp[A0:B0]) if intero else r


def sh(w):
    w = np.asarray(w, float)
    return float(w.mean() / w.std(ddof=1) * math.sqrt(52)) if w.std() > 0 else 0.0


def disc(w):
    e = np.r_[1.0, np.cumprod(1 + np.asarray(w, float))]
    return float((e / np.maximum.accumulate(e) - 1).min())


def comp(w):
    return float(np.prod(1 + np.asarray(w, float)) - 1)


def breve(g, d, **kw):
    r = conto(g, d, **kw)
    return {"n": len(d), "netta": float(d.netto.mean()), "mediana": float(d.netto.median()), "guadagno": float((d.netto > 0).mean()),
            "per_anno_netta": {a: float(d[d.anno == a].netto.mean()) for a in ANNI}, **r}


def base_di(nome):
    x = pd.read_csv(P7 / nome)
    s = pd.Series(x["rendimento"].to_numpy(float), index=x["giorno"].to_numpy(np.int64))
    vault.controlla_serie(s)
    s = s[(s.index >= PRIMO) & (s.index <= ULTIMO)]
    w = (1 + s).groupby((s.index - PRIMO) // 7).prod() - 1
    return pd.Series(w.to_numpy(), index=LUN), s


# ------------------------------------------------------------------------------------------------------------------------- le parti

def parte_rifai():
    from research.programma7 import trecentocinquesima as p
    p.RIS = CACHE / "ris"
    p.main()


def parte_base():
    g = carica()
    out = {}
    for v, (k, H) in VAR.items():
        d = completa(g, eseguiti(g, k, H))
        r, w, e, esp = conto(g, d, intero=True)
        p = pd.read_csv(RIS / f"elenco_eseguiti_OA-{v}.csv.gz")
        mie = set(zip(ORE[d.t], np.array(g.nomi)[d.j]))
        loro = set(zip((pd.to_datetime(p.ora).astype("int64") // 10 ** 9 // 3600), p.moneta)) if str(pd.to_datetime(p.ora).dtype) == "datetime64[ns]" \
            else set(zip(((pd.to_datetime(p.ora) - pd.Timestamp("1970-01-01")).dt.total_seconds() // 3600).astype(int), p.moneta))
        pw = pd.read_csv(RIS / f"settimane_OA-{v}.csv.gz", index_col=0).iloc[:, 0]
        out[v] = {"eseguiti": len(d), "della_prova": len(p), "comuni": len(mie & loro), "netta": float(d.netto.mean()), "netta_prova": float(p.netto.mean()),
                  "differenza_massima_settimana": float(np.abs(pw.to_numpy() - w.to_numpy()).max()), **r}
        d.to_pickle(CACHE / f"op_{v}.pkl")
        w.to_pickle(CACHE / f"w_{v}.pkl")
        np.save(CACHE / f"eq_{v}.npy", e)
        print(v, out[v])
    salva("base", out)


def parte_taglio():
    """Sguardo nel futuro: livelli con la serie tagliata all'ora t-1; universo con il pannello tagliato alla domenica."""
    g = carica()
    rng = np.random.default_rng(3051)
    out = {}
    for v in ("B", "C"):
        d = pd.read_pickle(CACHE / f"op_{v}.pkl")
        s = d.sample(400, random_state=1)
        dif = []
        for r in s.itertuples():
            c = g.C[:r.t, r.j]                          # solo fino a t-1 compresa
            lr = np.diff(np.log(c[-721:]))
            lr = lr[np.isfinite(lr)]
            L = c[-1] * math.exp(-VAR[v][0] * lr.std(ddof=1))
            dif.append(abs(L / r.pin - 1))
        out[v] = {"campione": len(dif), "differenza_massima_livello": float(max(dif))}
    pan = vault.pannello_sviluppo()
    t0 = int(pan["t0"])
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    diversi = 0
    scelti = sorted(rng.choice(LUN, 12, replace=False))
    for m in scelti:
        p2 = {}
        T = pan["close"].shape[0]
        n = int(m) - t0
        for k, x in pan.items():
            if isinstance(x, np.ndarray) and x.ndim >= 1 and x.shape[0] == T:
                y = x.copy()
                y[n + (k == "open"):] = np.nan if y.dtype.kind == "f" else 0          # l'apertura del lunedi' e' nota alla decisione
                p2[k] = y
            else:
                p2[k] = x
        U, _ = te.universo_lunedi(p2, n, 0, te.N_UNIVERSO)
        diversi += int((U != ps["U"][list(ps["lunedi"]).index(m)]).sum())
    out["universo_tagliato"] = {"lunedi": [str(pd.Timestamp(int(m) * 86400, unit="s").date()) for m in scelti], "monete_diverse": diversi}
    print(out)
    salva("taglio", out)


def parte_dati():
    g = carica()
    U = g.U.copy()
    U[:A0] = False
    U[B0:] = False
    ore = int(U.sum())
    out = {"ore_moneta_universo": ore, "ore_senza_candela": int((U & ~np.isfinite(g.C)).sum()), "ore_senza_livello": int((U & ~np.isfinite(livelli(g, 5.0))).sum()),
           "minimo_oltre_apertura_o_chiusura": int((U & ((g.L > g.O * 1.0000001) | (g.L > g.C * 1.0000001))).sum())}
    r = np.abs(np.log(g.C / g.CP))
    out["movimenti_orari_oltre_40"] = int((U & (r > math.log(1.4))).sum())
    # l'apertura dell'ora contro la chiusura dell'ora prima
    salto = np.abs(g.O / g.CP - 1)
    out["salto_chiusura_apertura_p999"] = float(np.nanquantile(salto[U], 0.999))
    # funding: regolamenti per moneta e distanza dall'ora intera
    dist = np.concatenate([np.abs(f[2] / 3.6e6 - np.round(f[2] / 3.6e6)) for f in g.F]) * 60
    passi = {}
    for h, _, _ in g.F:
        for a, b in zip(*np.unique(np.diff(h), return_counts=True)):
            passi[int(a)] = passi.get(int(a), 0) + int(b)
    out["funding"] = {"regolamenti": int(sum(len(f[0]) for f in g.F)), "minuti_dall_ora_max": float(dist.max()), "distanza_fra_regolamenti_ore": dict(sorted(passi.items(), key=lambda x: -x[1])[:8])}
    for v in ("B", "C"):
        d = pd.read_pickle(CACHE / f"op_{v}.pkl")
        att = 0
        manc = 0
        for r_ in d.itertuples():
            h = g.F[r_.j][0]
            n = int(((h >= r_.t + 1) & (h <= r_.t + r_.H + 1)).sum())
            att += n
            manc += int(r_.H == 24 and n == 0)
        out[f"regolamenti_attraversati_{v}"] = att
        out[f"operazioni_di_24_ore_senza_funding_{v}"] = manc
        out[f"uscite_senza_candela_{v}"] = int((~np.isfinite(g.C[d.t + d.H, d.j])).sum())
    print(out)
    salva("dati", out)


# ----------------------------------------------------------------------------------------------------------------- i minuti (domande 1 e 2)

def _leggi(f):
    with zipfile.ZipFile(f) as z:
        b = z.read(z.namelist()[0])
    righe = b.decode().strip().split("\n")
    if righe[0][0].isalpha():
        righe = righe[1:]
    a = np.array([[float(y) for y in (r.split(",")[i] for i in (0, 1, 2, 3, 4, 7, 8, 10))] for r in righe])
    ot = np.where(a[:, 0] > 1e14, a[:, 0] // 1000, a[:, 0])
    m = ((ot // 60000) % 1440).astype(int)
    out = np.full((1440, 7), np.nan)
    out[m] = a[:, 1:]                                  # o, h, l, c, dollari, scambi, dollari comprati a mercato
    return out


def _gruppo(x):
    f, richieste = x
    if not Path(f).exists():
        return []
    d = _leggi(f)
    return [(i, q, d[h * 60:(h + 1) * 60].astype(np.float64)) for i, q, h in richieste]


def parte_estrai():
    from multiprocessing import Pool
    g = carica()
    for v in ("B", "C"):
        k, H = VAR[v]
        x, L = ordini(g, k, H)
        t, j = np.nonzero(x)
        ric = {}
        for i, (a, b) in enumerate(zip(t, j)):
            s = g.nomi[b]                              # i file scaricati portano il nome della colonna (anche «_prima_del_»)
            for q, ora in ((0, ORE[a]), (1, ORE[a] + H)):
                gg = str(pd.Timestamp(int(ora // 24) * 86400, unit="s").date())
                ric.setdefault(str(CACHE / "min" / f"{s}-1m-{gg}.zip"), []).append((i, q, int(ora % 24)))
        W = np.full((2, len(t), 60, 7), np.nan)
        with Pool(4) as p:
            for r in p.imap_unordered(_gruppo, list(ric.items()), chunksize=50):
                for i, q, d in r:
                    W[q, i] = d
        manca = [Path(f).name for f in ric if not Path(f).exists()]
        pickle.dump({"t": t, "j": j, "L": L[t, j], "W": W, "manca": manca}, open(CACHE / f"fin_{v}.pkl", "wb"), protocol=4)
        print(v, "ore con il minimo sotto il livello", len(t), "con i minuti", int(np.isfinite(W[0]).any(axis=(1, 2)).sum()), "file mancanti", len(manca), f"{time.time() - T0:.0f}s", flush=True)


def al_minuto(g, v, ritardo=0, incrocia="taker", passa=0.999, uscita="esatta", stretto=True):
    """Rifa' tutta la variante con i minuti. L'ordine arriva all'inizio del minuto ``ritardo``. Se in quell'istante il prezzo e' gia' sotto L:
    ``taker`` = compra subito all'apertura del minuto con costi a mercato, ``solo_libro`` = ordine rifiutato (non eseguito). Uscita: ``esatta`` = H ore dopo
    il minuto dell'esecuzione (chiusura di quel minuto), ``ora`` = chiusura dell'ora t+H. Senza minuti: come l'orario."""
    k, H = VAR[v]
    f = FIN[v]
    lib = {}
    righe = []
    for i in range(len(f["t"])):
        t, j, L = int(f["t"][i]), int(f["j"][i]), float(f["L"][i])
        if t <= lib.get(j, -1):
            continue
        w, u = f["W"][0, i], f["W"][1, i]
        ha = np.isfinite(w[:, 2]).any()
        ha_u = np.isfinite(u[:, 3]).any()
        if not ha:
            m, p, cin, tipo = 59, L, MAKER, "senza minuti"
        else:
            o = w[ritardo:, 0]
            o0 = next((x for x in o if np.isfinite(x)), np.nan)
            if ritardo > 0 and o0 <= L:
                if incrocia == "solo_libro":
                    continue
                m, p, cin, tipo = ritardo, float(o0) * (1 + g.sco[j]), TAKER, "subito a mercato"
            else:
                sotto = w[ritardo:, 2] <= L * passa
                if not sotto.any():
                    continue
                m, p, cin, tipo = ritardo + int(np.argmax(sotto)), L, MAKER, "limite"
        if uscita == "esatta" and ha_u and ha:
            c = u[:m + 1, 3]
            c = c[np.isfinite(c)]
            pout = float(c[-1]) if len(c) else float(u[np.isfinite(u[:, 0]), 0][0])
        else:
            pout = float(g.CF[t + H, j])
        righe.append((t, j, p, H, pout, cin, m, tipo, i))
        lib[j] = t + H
    d = pd.DataFrame(righe, columns=["t", "j", "pin", "H", "pout", "cin", "minuto", "tipo", "i"])
    e = completa(g, d, pout=d.pout, c_in=d.cin)
    # funding: chi esce al minuto m dell'ora t+H non paga il regolamento all'inizio di t+H+1
    if uscita == "esatta":
        t, j = d.t.to_numpy(), d.j.to_numpy()
        fu = (g.FU[t + H, j] - g.FU[t, j]) / d.pin
        e["netto"] += e["fund"] - fu
        e["fund"] = fu
    return e


FIN = {}


def _carica_fin(v):
    if v not in FIN:
        FIN[v] = pickle.load(open(CACHE / f"fin_{v}.pkl", "rb"))
    return FIN[v]


def parte_minuto():
    g = carica()
    out = {}
    for v in ("B", "C"):
        k, H = VAR[v]
        f = _carica_fin(v)
        d = pd.read_pickle(CACHE / f"op_{v}.pkl")
        chiave = {(int(a), int(b)): i for i, (a, b) in enumerate(zip(f["t"], f["j"]))}
        idx = np.array([chiave[(int(a), int(b))] for a, b in zip(d.t, d.j)])
        w, u = f["W"][0][idx], f["W"][1][idx]
        ha = np.isfinite(w[:, :, 2]).any(axis=1)
        hu = np.isfinite(u[:, :, 3]).any(axis=1)
        L = d.pin.to_numpy()
        lm = np.nanmin(np.where(np.isfinite(w[:, :, 2]), w[:, :, 2], np.inf), axis=1)
        o = {"eseguiti": len(d), "con_i_minuti_dell_acquisto": int(ha.sum()), "con_i_minuti_dell_uscita": int(hu.sum()),
             "monete": int(d.j.nunique()), "monete_con_minuti": int(d.j[ha].nunique()), "per_anno_quota": {a: float(ha[(d.anno == a).to_numpy()].mean()) for a in ANNI},
             "file_mancanti": f["manca"][:20], "n_file_mancanti": len(f["manca"]),
             "ritrovati": int((lm[ha] <= L[ha] * 0.999).sum()),
             "minimo_orario_uguale_al_minuto": float((np.abs(lm[ha] / g.L[d.t, d.j][ha] - 1) < 1e-9).mean())}
        # il gruppo coperto rappresenta gli altri?
        o["netta_coperti"], o["netta_non_coperti"] = float(d.netto[ha & hu].mean()), (float(d.netto[~(ha & hu)].mean()) if (~(ha & hu)).any() else None)
        sotto = w[:, :, 2] <= L[:, None] * 0.999
        m0 = np.where(sotto.any(axis=1), sotto.argmax(axis=1), -1)
        r = np.arange(len(d))
        x = ha & (m0 >= 0)
        o["minuto_dell_esecuzione"] = {"media": float(m0[x].mean()), "quantili_10_25_50_75_90": [float(q) for q in np.quantile(m0[x], (.1, .25, .5, .75, .9))],
                                       "nei_primi_1_5_10": [float((m0[x] < q).mean()) for q in (1, 5, 10)]}
        ap = w[:, 0, 0]
        o["apertura_gia_sotto_il_livello"] = int((ap[x] <= L[x]).sum())
        c0 = w[r, np.maximum(m0, 0), 3]
        o["polso"] = {"chiusura_del_minuto_su_L": float(np.nanmean(c0[x] / L[x] - 1)), "minimo_del_minuto_su_L": float(np.nanmean(w[r, np.maximum(m0, 0), 2][x] / L[x] - 1)),
                      "minimo_dopo_nell_ora_su_L": float(np.nanmean(np.array([np.nanmin(w[i, m0[i]:, 2]) for i in np.flatnonzero(x)]) / L[x] - 1))}
        for dm in (1, 5, 15, 30):
            y = x & (m0 + dm < 60)
            o["polso"][f"apertura_dopo_{dm}_minuti_su_L"] = float(np.nanmean(w[r, np.minimum(m0 + dm, 59), 0][y] / L[y] - 1))
        q = np.array([np.nansum(np.where(w[i, m0[i]:, 2] <= L[i] * 0.999, w[i, m0[i]:, 4], 0)) if x[i] else np.nan for i in range(len(d))])
        o["dollari_scambiati_nei_minuti_sotto_L"] = {"quantili_1_5_10_25_50": [float(z) for z in np.nanquantile(q, (.01, .05, .1, .25, .5))]}
        o["prova_com_e"] = breve(g, d)
        varianti = {"uscita_esatta": dict(), "uscita_dell_ora_1min": dict(ritardo=1, uscita="ora"),
                    "ritardo_1_taker": dict(ritardo=1), "ritardo_5_taker": dict(ritardo=5), "ritardo_10_taker": dict(ritardo=10),
                    "ritardo_1_solo_libro": dict(ritardo=1, incrocia="solo_libro"), "ritardo_5_solo_libro": dict(ritardo=5, incrocia="solo_libro"),
                    "ritardo_10_solo_libro": dict(ritardo=10, incrocia="solo_libro")}
        ser = {}
        for n, kw in varianti.items():
            e = al_minuto(g, v, **kw)
            z = conto(g, e, intero=True)
            ser[n] = z[1]
            o[n] = {"n": len(e), "netta": float(e.netto.mean()), "mediana": float(e.netto.median()), "tipi": e.tipo.value_counts().to_dict(),
                    "per_anno_netta": {a: float(e[e.anno == a].netto.mean()) for a in ANNI}, **z[0]}
            if n in ("uscita_esatta", "ritardo_1_taker", "ritardo_5_taker"):
                e.to_pickle(CACHE / f"opm_{v}_{n}.pkl")
            print(v, n, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in o[n].items() if a in ("n", "netta", "composto", "sharpe", "discesa_oraria", "per_anno")}, flush=True)
        pickle.dump(ser, open(CACHE / f"wm_{v}.pkl", "wb"))
        out[v] = o
    salva("minuto", out)


# ------------------------------------------------------------------------------------------------------------------- le altre domande

def parte_riempie():
    g = carica()
    out = {}
    for v in ("B", "C"):
        k, H = VAR[v]
        o = {}
        for p in (0.999, 0.995, 0.99, 0.98, 0.97, 0.95):
            o[f"passaggio_{100 * (1 - p):.1f}%"] = breve(g, completa(g, eseguiti(g, k, H, p)))
        d = pd.read_pickle(CACHE / f"op_{v}.pkl")
        fol = (d.gruppo > 20).to_numpy()
        rng = np.random.default_rng(3052)
        for perso in (0.3, 0.5, 0.7):
            z = []
            for _ in range(60):
                tieni = ~fol | (rng.random(len(d)) > perso)
                e = d[tieni]
                c = conto(g, e)
                z.append((e.netto.mean(), c["composto"], c["sharpe"], c["discesa_oraria"]))
            z = np.array(z)
            o[f"perso_{perso:.0%}_nelle_ore_affollate"] = {n: [float(x) for x in np.quantile(z[:, i], (.05, .5, .95))] for i, n in enumerate(("netta", "composto", "sharpe", "discesa_oraria"))}
        for perso in (0.1, 0.2, 0.3, 0.5):                                  # la perdita peggiore possibile: spariscono i migliori di ogni ora affollata
            pos = d.groupby("t")["netto"].rank(pct=True)
            e = d[~fol | (pos <= 1 - perso).to_numpy()]
            o[f"persi_i_migliori_{perso:.0%}_di_ogni_ora_affollata"] = breve(g, e)
        # tutta l'ora affollata va persa (il programma o la borsa non rispondono)
        ore = d.t[fol].unique()
        for perso in (0.3, 0.5):
            z = []
            for _ in range(200):
                via = rng.choice(ore, int(round(perso * len(ore))), replace=False)
                e = d[~d.t.isin(via)]
                c = conto(g, e)
                z.append((e.netto.mean(), c["composto"], c["sharpe"], c["discesa_oraria"]))
            z = np.array(z)
            o[f"perse_{perso:.0%}_delle_ore_affollate_intere"] = {n: [float(x) for x in np.quantile(z[:, i], (.05, .5, .95))] for i, n in enumerate(("netta", "composto", "sharpe", "discesa_oraria"))}
        # in parte, secondo gli scambi: al massimo una quota dei dollari scambiati nei minuti (dall'esecuzione alla fine dell'ora) passati sotto L
        f = _carica_fin(v)
        e0 = pd.read_pickle(CACHE / f"opm_{v}_uscita_esatta.pkl")
        L, ii, mm = e0.pin.to_numpy(), e0.i.to_numpy(), e0.minuto.to_numpy()
        w = f["W"][0][ii]
        sotto = (w[:, :, 2] <= L[:, None] * 0.999) & (np.arange(60)[None, :] >= mm[:, None])
        Q = np.nansum(np.where(sotto, w[:, :, 4], 0), axis=1)
        Q1 = np.nan_to_num(w[np.arange(len(e0)), mm, 4])
        o["dollari_sotto_il_livello"] = {"ora_quantili_1_5_25_50": [float(x) for x in np.quantile(Q, (.01, .05, .25, .5))], "primo_minuto_quantili_1_5_25_50": [float(x) for x in np.quantile(Q1, (.01, .05, .25, .5))]}
        senza = ~np.isfinite(w[:, :, 2]).any(axis=1)
        for cap in (1e3, 1e4, 1e5, 1e6, 1e7):
            for quota, qq, nome in ((0.1, Q, "10%_dell_ora"), (0.02, Q1, "2%_del_primo_minuto")):
                e = e0.copy()
                ph = np.minimum(1.0, quota * qq / (0.02 * cap))
                ph[senza] = 1.0
                e["phi"] = ph
                c = conto(g, e)
                o[f"capitale_{int(cap)}_{nome}"] = {"riempito_medio": float(ph.mean()), "netta_pesata": float((e.netto * ph).sum() / ph.sum()), "composto": c["composto"], "sharpe": c["sharpe"]}
        for a, b in o.items():
            print(v, a, {x: (round(y, 4) if isinstance(y, float) else y) for x, y in b.items() if x not in ("per_anno_netta", "esposizione_max", "esposizione_media", "mediana", "guadagno")}, flush=True)
        out[v] = o
    salva("riempie", out)


def t_gruppi(x, gruppi):
    """Media e t con errori raggruppati (somma per gruppo)."""
    x = np.asarray(x, float)
    m = x.mean()
    u = pd.Series(x - m).groupby(np.asarray(gruppi)).sum().to_numpy()
    n = len(u)
    se = math.sqrt((u ** 2).sum() * n / (n - 1)) / len(x)
    return {"media": float(m), "t": float(m / se), "gruppi": int(n)}


def t_nw(w, r):
    w = np.asarray(w, float)
    return float(w.mean() / math.sqrt(ast.varianza_lunga(w, r) / len(w)))


def blocchi_boot(n, b, rng, giri):
    k = int(np.ceil(n / b))
    s = rng.integers(0, n, (giri, k))
    return ((s[:, :, None] + np.arange(b)) % n).reshape(giri, -1)[:, :n]


V_N = {}


def prob(w, N=None):
    """Probabilita' dell'esame in vigore per una serie settimanale, con V e N fermi a quelli della prova."""
    if not V_N:
        e = json.loads((RIS / "esame.json").read_text())["in_vigore"]
        V_N.update(v=e["v"], N=e["famiglie"])
    x = pd.Series(np.asarray(w, float), index=LUN)
    m = te.numeri_settimana(x)
    r = ast._robusto(x, len(x), m["sharpe"], 4)
    return {"t": r["t"], "probabilita": te.sharpe_corretto(m["sharpe"], r["settimane_efficaci"], m["asimmetria"], m["curtosi"], V_N["v"], 52, n_prove=N or V_N["N"]),
            "sharpe": m["sharpe"], "anni_negativi": [a for a, y in ast.per_anno(x).items() if y <= 0]}


def parte_casi():
    g = carica()
    out = {}
    for v in ("B", "C"):
        d = pd.read_pickle(CACHE / f"op_{v}.pkl")
        w = pd.read_pickle(CACHE / f"w_{v}.pkl")
        o = {"ore": int(d.t.nunique()), "giorni": int((d.t // 24).nunique()), "settimane_con_eseguiti": int(((ORE[d.t] // 24 - PRIMO) // 7).nunique() if hasattr((ORE[d.t] // 24 - PRIMO) // 7, "nunique") else len(np.unique((ORE[d.t] // 24 - PRIMO) // 7)))}
        eo = d.groupby("t")["netto"].agg(["sum", "size", "mean"])
        # episodi: ore con eseguiti separate da meno di 24 ore
        tt = np.sort(d.t.unique())
        ep = np.r_[0, np.cumsum(np.diff(tt) > 24)]
        o["episodi_separati_da_24_ore"] = int(ep.max() + 1)
        ep_di = d.t.map(dict(zip(tt, ep)))
        tot = d.netto.sum()
        so = eo["sum"].sort_values(ascending=False)
        o["quota_della_somma_dalle_migliori_ore"] = {n: float(so.head(n).sum() / tot) for n in (5, 10, 20)}
        o["eseguiti_nelle_migliori_ore"] = {n: int(eo.loc[so.head(n).index, "size"].sum()) for n in (5, 10, 20)}
        o["migliori_10_ore"] = [(str(pd.Timestamp(int(ORE[i]) * 3600, unit="s")), round(float(x), 2), int(eo.loc[i, "size"])) for i, x in so.head(10).items()]
        o["peggiori_10_ore"] = [(str(pd.Timestamp(int(ORE[i]) * 3600, unit="s")), round(float(x), 2), int(eo.loc[i, "size"])) for i, x in so.tail(10).items()]
        o["ore_affollate"] = {"ore": int((eo["size"] > 20).sum()), "positive": int(((eo["size"] > 20) & (eo["sum"] > 0)).sum()),
                              "media_delle_medie": float(eo.loc[eo["size"] > 20, "mean"].mean()), "t_una_osservazione_per_ora": float(eo.loc[eo["size"] > 20, "mean"].mean() / (eo.loc[eo["size"] > 20, "mean"].std(ddof=1) / math.sqrt((eo["size"] > 20).sum())))}
        po = eo[eo["size"] <= 20]["mean"]
        o["ore_non_affollate"] = {"ore": len(po), "positive": int((po > 0).sum()), "media_delle_medie": float(po.mean()), "t_una_osservazione_per_ora": float(po.mean() / (po.std(ddof=1) / math.sqrt(len(po))))}
        gg = ORE[d.t] // 24
        o["t_per_operazione"] = {"indipendenti": t_gruppi(d.netto, np.arange(len(d))), "per_ora": t_gruppi(d.netto, d.t), "per_giorno": t_gruppi(d.netto, gg),
                                 "per_settimana": t_gruppi(d.netto, (gg - PRIMO) // 7), "per_episodio": t_gruppi(d.netto, ep_di), "per_mese": t_gruppi(d.netto, (gg - PRIMO) // 30)}
        o["t_per_operazione_per_anno_a_giorni"] = {a: t_gruppi(d.netto[d.anno == a], gg[(d.anno == a).to_numpy()]) for a in ANNI}
        o["t_settimane"] = {r: t_nw(w, r) for r in (0, 4, 8, 13, 26, 52)}
        rng = np.random.default_rng(3053)
        o["blocchi"] = {}
        for b in (1, 4, 13, 26, 52):
            x = w.to_numpy()[blocchi_boot(208, b, rng, 10000)]
            m = x.mean(axis=1)
            sr = m / x.std(axis=1, ddof=1) * math.sqrt(52)
            o["blocchi"][b] = {"media_sotto_zero": float((m <= 0).mean()), "sharpe_5_50_95": [float(q) for q in np.quantile(sr, (.05, .5, .95))]}
        o["intero"] = {**prob(w), "composto": comp(w)}
        for n in (5, 10, 20):
            e = d[~d.t.isin(so.head(n).index)]
            c = conto(g, e, intero=True)
            o[f"senza_le_{n}_ore_migliori"] = {"netta": float(e.netto.mean()), "t_per_giorno": t_gruppi(e.netto, ORE[e.t] // 24)["t"], **{x: c[0][x] for x in ("composto", "discesa_oraria", "per_anno")}, **prob(c[1])}
            c[1].to_pickle(CACHE / f"w_{v}_senza{n}.pkl")
            e = d[~d.t.isin(so.head(n).index) & ~d.t.isin(so.tail(n).index)]
            c = conto(g, e, intero=True)
            o[f"senza_le_{n}_migliori_e_le_{n}_peggiori"] = {"netta": float(e.netto.mean()), "composto": c[0]["composto"], **prob(c[1])}
        for a, b in o.items():
            print(v, a, b, flush=True)
        out[v] = o
    salva("casi", out)


def parte_esame():
    d = {f"305 OA-{v}": pd.read_pickle(CACHE / f"w_{v}.pkl") for v in "ABC"}
    serie, soli = ast.mazzo(d)
    ex = ast.esame(d, list(d), base=(serie, soli))
    iv = ex["in_vigore"]
    out = {"famiglie": iv["famiglie"], "serie": iv["serie"], "in_v": iv["in_v"], "deviazione_v": iv["deviazione_v"],
           "nel_mazzo_dal_programma_5": [n for n in serie if not ast._numero_prova(n)][:20]}
    fam_v = {}
    gr = ex["gruppi"]
    for nome in d:
        x = d[nome]
        m = te.numeri_settimana(x)
        r = ast._robusto(x, len(x), m["sharpe"], 4)
        c = ex["candidate"][nome]
        p = lambda N, V=iv["v"], ne=r["settimane_efficaci"]: te.sharpe_corretto(m["sharpe"], ne, m["asimmetria"], m["curtosi"], V, 52, n_prove=N)
        tutte = [g["sharpe"] for g in gr]
        o = {"in_vigore": c["in_vigore"]["probabilita"], "t": c["in_vigore"]["t"], "esito": c["in_vigore"]["esito"], "gruppo": c["gruppo"],
             "famiglia_in_V": p(iv["famiglie"], iv["v"] + [m["sharpe"]]), "V_con_tutte_le_famiglie_di_oggi": p(iv["famiglie"], tutte + [float(z) for z in soli]),
             "N": {n: p(n) for n in (254, 254 + 40, 254 + 200, 254 + 1000, 254 + 3000, 10000, 100000)},
             "tutte_le_serie_come_prove": p(iv["serie"] + iv["senza_serie"]),
             "ritardi_13_26_52": [ (lambda q: [q["t"], p(iv["famiglie"], ne=q["settimane_efficaci"])])(ast._robusto(x, len(x), m["sharpe"], rr)) for rr in (13, 26, 52)]}
        # settimane solo con eseguiti; senza code grasse dell'ultima settimana migliore
        so = np.sort(x.to_numpy())[::-1]
        for n in (1, 3, 5):
            y = x.where(x < so[n - 1] - 1e-15, 0.0)
            o[f"senza_le_{n}_settimane_migliori"] = prob(y)
        out[nome] = o
        print(nome, o, flush=True)
    out["correlazione_massima_nel_mazzo"] = {}
    for nome in ("305 OA-B", "305 OA-C"):
        cc = {n: float(np.corrcoef(*pd.concat([d[nome], s], axis=1).dropna().to_numpy().T)[0, 1]) for n, s in serie.items() if n not in d and pd.concat([d[nome], s], axis=1).dropna().shape[0] > 100}
        out["correlazione_massima_nel_mazzo"][nome] = sorted(cc.items(), key=lambda z: -abs(z[1]) if np.isfinite(z[1]) else 0)[:6]
    print(out["famiglie"], out["nel_mazzo_dal_programma_5"], out["correlazione_massima_nel_mazzo"])
    salva("esame", out)


def parte_pesi():
    g = carica()
    vive = set(json.loads((RADICE / "bot/portafoglio/filtri_conto_vero.json").read_text())["filtri"])
    nomi = np.array(g.nomi)
    fase1 = {x + "USDT" for x in "ADA AVAX BNB BTC DOGE DOT ETH LINK LTC SOL TRX XRP".split()}
    from research.programma5.strumenti.fase2 import MONETE_F2
    fase2 = set(MONETE_F2)
    out = {}
    for v in ("B", "C"):
        k, H = VAR[v]
        d = pd.read_pickle(CACHE / f"op_{v}.pkl")
        d["moneta"] = nomi[d.j]
        d["rimossa_dopo"] = ~d.moneta.isin(vive)
        d["rimossa_nel_periodo"] = g.fine[d.j] < B0 - 1
        O, C, L = g.O[d.t, d.j], g.C[d.t, d.j], g.L[d.t, d.j]
        d["coda"] = 1 - L / np.fmin(O, C)
        d["caduta"] = 1 - L / g.CP[d.t, d.j]
        o = {"monete": int(d.moneta.nunique())}
        m = d.groupby("moneta")["netto"].agg(["sum", "size"]).sort_values("sum", ascending=False)
        o["monete_in_guadagno"] = float((m["sum"] > 0).mean())
        o["quota_della_somma_dalle_prime_monete"] = {n: float(m["sum"].head(n).sum() / m["sum"].sum()) for n in (5, 10, 20)}
        o["prime_10"] = [(a, round(float(b["sum"]), 2), int(b["size"])) for a, b in m.head(10).iterrows()]
        o["ultime_5"] = [(a, round(float(b["sum"]), 2), int(b["size"])) for a, b in m.tail(5).iterrows()]
        tagli = {"tutte": d.index == d.index, "rimosse_dopo": d.rimossa_dopo, "ancora_in_vendita": ~d.rimossa_dopo, "rimosse_nel_periodo": d.rimossa_nel_periodo,
                 "senza_20_monete_migliori": ~d.moneta.isin(m.index[:20]), "12_monete_del_programma_5_fase_1": d.moneta.isin(fase1),
                 "24_monete_fase_2": d.moneta.isin(fase2), "mai_viste_dall_esplorazione": ~d.moneta.isin(fase1 | fase2),
                 "senza_coda_oltre_40": d.coda <= 0.4, "senza_coda_oltre_20": d.coda <= 0.2, "senza_caduta_oltre_40": d.caduta <= 0.4,
                 "dal_2022": d.anno >= 2022, "solo_2021": d.anno == 2021, "senza_19_maggio_2021": ORE[d.t] // 24 != 18766}
        for a in ANNI:
            tagli[f"senza_{a}"] = d.anno != a
        for n, x in tagli.items():
            e = d[np.asarray(x)]
            c = conto(g, e, intero=True)
            q = {"n": len(e), "quota_eseguiti": len(e) / len(d), "quota_della_somma": float(e.netto.sum() / d.netto.sum()), "netta": float(e.netto.mean()),
                 "t_per_giorno": t_gruppi(e.netto, ORE[e.t] // 24)["t"], "composto": c[0]["composto"], "sharpe": c[0]["sharpe"], "discesa_oraria": c[0]["discesa_oraria"]}
            if n in ("dal_2022", "senza_2021"):
                y = c[1][c[1].index >= 18995]
                q["dal_2022_sharpe"], q["dal_2022_t"] = sh(y), t_nw(y, 4)
            o[n] = q
            print(v, n, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in q.items()}, flush=True)
        o["code"] = {"oltre_20": int((d.coda > .2).sum()), "oltre_40": int((d.coda > .4).sum()), "elenco_oltre_40": [(r.moneta, str(pd.Timestamp(int(ORE[r.t]) * 3600, unit="s")), round(float(r.coda), 3), round(float(r.netto), 3)) for r in d[d.coda > .4].itertuples()]}
        o["19_maggio_2021"] = {"n": int((ORE[d.t] // 24 == 18766).sum()), "netta": float(d.netto[ORE[d.t] // 24 == 18766].mean())}
        print(v, {a: b for a, b in o.items() if not isinstance(b, dict) or a in ("code", "quota_della_somma_dalle_prime_monete", "19_maggio_2021")})
        out[v] = o
    salva("pesi", out)


def parte_margine():
    g = carica()
    fil = json.loads((RADICE / "bot/portafoglio/filtri_conto_vero.json").read_text())["filtri"]
    nomi = np.array(g.nomi)
    out = {}
    for v in ("B", "C"):
        k, H = VAR[v]
        d = pd.read_pickle(CACHE / f"op_{v}.pkl")
        e = np.load(CACHE / f"eq_{v}.npy")
        o = {}
        mn = np.array([fil.get(s, {}).get("valore_minimo", 5.0) for s in nomi])[d.j]
        ps = np.array([fil.get(s, {}).get("passo", np.nan) for s in nomi])[d.j]
        for nome, cap, comporre in (("1000 fissi", 1000.0, False), ("200 fissi (20% di 1000)", 200.0, False), ("250 fissi", 250.0, False), ("1000 composti", 1000.0, True), ("200 composti", 200.0, True)):
            ordine = 0.02 * cap * (np.r_[1.0, e][d.t - A0] if comporre else 1.0)
            quant = np.where(np.isfinite(ps), np.floor(ordine / d.pin / np.where(np.isfinite(ps), ps, 1)) * np.where(np.isfinite(ps), ps, 1), ordine / d.pin)
            val = quant * d.pin
            ok = val >= mn
            o[nome] = {"ordine_medio_USDT": float(np.mean(ordine)), "eseguiti_ammessi": float(ok.mean()), "valore_arrotondato_su_voluto_ammessi": float((val[ok] / (np.ones(len(d)) * ordine)[ok]).mean()) if ok.any() else None}
            if ok.any():
                x = d[ok].copy()
                x["phi"] = (val / ordine)[ok]
                c = conto(g, x)
                o[nome]["rifatto_solo_con_gli_ammessi"] = {a: c[a] for a in ("composto", "sharpe", "discesa_oraria")}
        # quanto sono lontani i livelli e quanti ordini
        L = livelli(g, k)
        x = g.U & np.isfinite(L)
        x[:A0] = False
        x[B0:] = False
        dist = 1 - (L / g.CP)[x]
        o["distanza_del_livello"] = {"quantili_1_10_50_90_99": [float(q) for q in np.quantile(dist, (.01, .1, .5, .9, .99))]}
        dd = 1 - d.pin / g.CP[d.t, d.j]
        o["distanza_degli_eseguiti"] = {"quantili_1_10_50_90_99": [float(q) for q in np.quantile(dd, (.01, .1, .5, .9, .99))]}
        o["ordini_al_giorno"] = float(x[A0:B0].sum() / (ULTIMO - PRIMO + 1))
        o["eseguiti_su_ordini"] = float(len(d) / x.sum())
        r, w, eq, esp = conto(g, d, intero=True)
        # valore d'acquisto impegnabile: posizioni aperte + ordini fermi (2% per ogni moneta senza posizione)
        o["impegno_sul_conto_max"] = float(esp.max())
        o["ore_con_acquisti_oltre_il_conto"] = int((esp > 1).sum())
        out[v] = o
        print(v, json.dumps(o, indent=0, default=float)[:3000], flush=True)
    salva("margine", out)

def misure_coppia(b, c, q, peso=0.2):
    from research.programma7.duecentoventiquattresima import riferimento_g1
    m = (1 - peso) * b + peso * c
    r = riferimento_g1(b, q)
    return m, r


def cinque(b, c, q, giri=20000, seme=3054, peso=0.2):
    m, r = misure_coppia(b, c, q, peso)
    rng = np.random.default_rng(seme)
    bb, cc = b.to_numpy(), c.to_numpy()
    P = np.array([rng.permutation(208) for _ in range(giri)])
    X = (1 - peso) * bb[None, :] + peso * cc[P]
    gu = X.mean(axis=1) / X.std(axis=1, ddof=1) * math.sqrt(52) - sh(b)
    S = (np.arange(208)[None, :] + np.arange(1, 208)[:, None]) % 208
    Y = (1 - peso) * bb[None, :] + peso * cc[S]
    gs = Y.mean(axis=1) / Y.std(axis=1, ddof=1) * math.sqrt(52) - sh(b)
    gg = sh(m) - sh(b)
    neg = lambda x: sum(v < 0 for v in ast.per_anno_composto(x).values())
    a = {"a": gg >= 0.10, "b": disc(m) >= disc(b), "c": neg(m) <= neg(b), "d_sharpe": sh(m) > sh(r), "d_discesa": disc(m) >= disc(r), "e": gg > np.percentile(gu, 95)}
    return {"sharpe_base": sh(b), "sharpe_base_btc": sh(r), "sharpe_miscela": sh(m), "guadagno": gg, "discesa": [disc(b), disc(r), disc(m)], "composto": [comp(b), comp(r), comp(m)],
            "correlazione": float(np.corrcoef(b, c)[0, 1]), "percentile_e": float((gu < gg).mean()), "p95_e": float(np.percentile(gu, 95)), "percentile_spostata": float((gs < gg).mean()),
            "criteri": {k: bool(v) for k, v in a.items()}, "tutti": bool(all(a.values()))}


def accoppiato(b, m, r, giri=10000, seme=3055):
    """Ricampionamento a blocchi accoppiato: differenza di Sharpe e di rendimento (logaritmo l'anno) della miscela da F5 e da F5 + 20% Bitcoin."""
    out = {}
    for bl in (4, 13):
        i = blocchi_boot(208, bl, np.random.default_rng(seme), giri)
        z = {n: x.to_numpy()[i] for n, x in (("b", b), ("m", m), ("r", r))}
        S = {n: x.mean(axis=1) / x.std(axis=1, ddof=1) * math.sqrt(52) for n, x in z.items()}
        Lg = {n: np.log1p(x).mean(axis=1) * 52 for n, x in z.items()}
        q = lambda x: [float(y) for y in np.quantile(x, (.05, .5, .95))]
        out[bl] = {"sharpe_m_meno_F5": q(S["m"] - S["b"]), "sotto_0": float((S["m"] <= S["b"]).mean()), "sotto_0_10": float((S["m"] - S["b"] < .1).mean()),
                   "sharpe_m_meno_F5BTC": q(S["m"] - S["r"]), "sotto_0_contro_F5BTC": float((S["m"] <= S["r"]).mean()),
                   "crescita_m_meno_F5": q(Lg["m"] - Lg["b"]), "crescita_sotto_0": float((Lg["m"] <= Lg["b"]).mean())}
    return out


def parte_compagna():
    from research.programma7.duecentocinquesima import quota
    g = carica()
    f5, f5g = base_di("risultati_duecentocinquantasettesima/base_F5.csv.gz")
    f5t, f5tg = base_di("risultati_duecentottantanovesima/confronto_T1s_F5.csv.gz")
    q = quota(vault.pannello_sviluppo(), pd.Index(LUN), False)
    W = {v: pd.read_pickle(CACHE / f"w_{v}.pkl") for v in ("B", "C")}
    out = {}
    btc = g.nomi.index("BTCUSDT")
    for v in ("B", "C"):
        k, H = VAR[v]
        d = pd.read_pickle(CACHE / f"op_{v}.pkl")
        r, w, e, esp = conto(g, d, intero=True)
        o = {}
        cand = {"prova": w}
        wm = pickle.load(open(CACHE / f"wm_{v}.pkl", "rb"))
        for n in ("uscita_esatta", "ritardo_5_taker", "ritardo_10_solo_libro"):
            cand[n] = wm[n]
        for n in (5, 10, 20):
            cand[f"senza_{n}_ore_migliori"] = pd.read_pickle(CACHE / f"w_{v}_senza{n}.pkl")
        # versioni banali con la stessa esposizione ora per ora: Bitcoin comprato, tutte le 100 monete comprate, stesso acquisto a mercato alla chiusura
        ex = np.zeros(N)
        ex[A0:B0] = esp
        rb = np.nan_to_num(g.C[:, btc] / g.CP[:, btc] - 1)
        rt = np.where(g.U, g.C / g.CP - 1, np.nan)
        rm = np.nan_to_num(np.nanmean(rt, axis=1))
        for n, rr in (("bitcoin_con_la_stessa_esposizione_dall_ora_dopo", rb), ("cento_monete_con_la_stessa_esposizione_dall_ora_dopo", rm)):
            x = np.r_[0.0, ex[:-1]] * rr                    # esposizione della chiusura prima: chi compra dopo il crollo, a mercato, senza spese
            eq = np.cumprod(1 + x[A0:B0])
            dom = eq[167::168]
            cand[n] = pd.Series(dom / np.r_[1.0, dom[:-1]] - 1, index=LUN)
        dm = d.copy()
        dm["pin"] = g.C[dm.t, dm.j]
        dm = completa(g, dm[["t", "j", "pin", "H"]], c_in=TAKER + g.sco[dm.j])
        cand["comprata_a_mercato_alla_chiusura"] = conto(g, dm, intero=True)[1]
        for n, c in cand.items():
            o[n] = {nb: cinque(b, c, q) for nb, b in (("F5", f5), ("F5T", f5t))}
            y = o[n]["F5"]
            z = o[n]["F5T"]
            print(v, n, f"F5 {y['sharpe_base']:.3f}/{y['sharpe_base_btc']:.3f}/{y['sharpe_miscela']:.3f} disc {[round(i, 3) for i in y['discesa']]} e {y['percentile_e']:.3f}/{y['percentile_spostata']:.3f} {y['criteri']} | "
                  f"F5T {z['sharpe_base']:.3f}/{z['sharpe_base_btc']:.3f}/{z['sharpe_miscela']:.3f} disc {[round(i, 3) for i in z['discesa']]} e {z['percentile_e']:.3f} tutti {z['tutti']}", flush=True)
        for nb, b in (("F5", f5), ("F5T", f5t)):
            m, rr = misure_coppia(b, w, q)
            o[f"accoppiato_{nb}"] = accoppiato(b, m, rr)
            o[f"per_anno_{nb}"] = {"base": ast.per_anno_composto(b), "base_btc": ast.per_anno_composto(rr), "miscela": ast.per_anno_composto(m)}
            o[f"sharpe_per_anno_{nb}"] = {n: {a: sh(x[(pd.to_datetime(x.index * 86400, unit="s").year == a)]) for a in ANNI} for n, x in (("base", b), ("base_btc", rr), ("miscela", m))}
            pa = []
            for i in range(0, 105, 4):
                pa.append((sh(m.iloc[i:]) - sh(b.iloc[i:]), sh(m.iloc[i:]) - sh(rr.iloc[i:])))
            o[f"partenze_{nb}"] = {"n": len(pa), "sopra_base": sum(x[0] > 0 for x in pa), "sopra_base_btc": sum(x[1] > 0 for x in pa), "guadagno_minimo": min(x[0] for x in pa)}
            o[f"pesi_{nb}"] = {p: {"sharpe": sh((1 - p) * b + p * w), "discesa": disc((1 - p) * b + p * w), "composto": comp((1 - p) * b + p * w)} for p in (0.1, 0.16, 0.18, 0.2, 0.22, 0.24, 0.3, 0.4)}
            for x in ("accoppiato", "per_anno", "sharpe_per_anno", "partenze", "pesi"):
                print(v, x, nb, o[f"{x}_{nb}"], flush=True)
        # F5 intera e variante intera sopra
        wg = np.r_[1.0, e[23::24]]
        gv = wg[1:] / wg[:-1] - 1
        for nb, bg in (("F5", f5g), ("F5T", f5tg)):
            for sc_ in (1.0, 0.5, 0.25):
                s = bg.to_numpy() + sc_ * gv
                ws = pd.Series((1 + pd.Series(s)).groupby(np.arange(len(s)) // 7).prod().to_numpy() - 1, index=LUN)
                o[f"{nb}_intera_piu_{sc_}"] = {"composto": comp(s), "discesa_giornaliera": disc(s), "sharpe": sh(ws), "per_anno": ast.per_anno_composto(ws)}
                print(v, nb, "intera +", sc_, o[f"{nb}_intera_piu_{sc_}"])
            o[f"{nb}_sola"] = {"composto": comp(bg), "discesa_giornaliera": disc(bg)}
        # giorni in comune fra la perdita peggiore di F5 e quella della variante
        o["settimane_peggiori_F5_e_variante"] = [(str(pd.Timestamp(int(i) * 86400, unit="s").date()), round(float(f5[i]), 3), round(float(w[i]), 3)) for i in f5.sort_values().index[:8]]
        o["settimane_peggiori_variante_e_F5"] = [(str(pd.Timestamp(int(i) * 86400, unit="s").date()), round(float(w[i]), 3), round(float(f5[i]), 3)) for i in w.sort_values().index[:8]]
        print(o["settimane_peggiori_F5_e_variante"], o["settimane_peggiori_variante_e_F5"])
        out[v] = o
    salva("compagna", out)


def parte_sensi():
    from research.programma7.duecentocinquesima import quota
    g = carica()
    f5, _ = base_di("risultati_duecentocinquantasettesima/base_F5.csv.gz")
    qb = quota(vault.pannello_sviluppo(), pd.Index(LUN), False)
    out = {}
    casi = {"B": [("k", x, 4) for x in (6.4, 7.2, 8.0, 8.8, 9.6, 10.0, 12.0)] + [("H", 8.0, x) for x in (1, 2, 3, 5, 6, 8, 12, 24)],
            "C": [("k", x, 24) for x in (3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 7.0, 8.0)] + [("H", 5.0, x) for x in (12, 19, 22, 26, 29, 36, 48)]}
    for v, l in casi.items():
        o = {}
        k0, H0_ = VAR[v]

        def riga(nome, d, **kw):
            c, w, e, esp = conto(g, d, intero=True, **kw)
            y = cinque(f5, w, qb, giri=2000)
            o[nome] = {"n": len(d), "netta": float(d.netto.mean()), **{a: c[a] for a in ("composto", "discesa_oraria", "per_anno")}, **prob(w), "compagna_guadagno": y["guadagno"],
                       "compagna_criteri": y["criteri"], "compagna_tutti": y["tutti"]}
            x = o[nome]
            print(v, nome, x["n"], f"netta {100 * x['netta']:+.2f}% comp {100 * x['composto']:+.0f}% disc {100 * x['discesa_oraria']:.0f}% sh {x['sharpe']:.2f} t {x['t']:.2f} p {x['probabilita']:.2f} neg {x['anni_negativi']} comp {x['compagna_guadagno']:+.3f} {x['compagna_tutti']}", flush=True)
        for t, k, H in l:
            riga(f"{t}={k if t == 'k' else H}", completa(g, eseguiti(g, k, H)))
        for fin in (576, 648, 792, 864):
            S1 = np.vstack([np.full((1, g.C.shape[1]), np.nan), scarto_tipo(g.C, fin, min(500, int(fin * 0.7)))[:-1]])
            riga(f"finestra={fin}", completa(g, eseguiti(g, k0, H0_, S1=S1)))
        d = pd.read_pickle(CACHE / f"op_{v}.pkl")
        for q in (0.005, 0.01, 0.016, 0.018, 0.022, 0.024, 0.03):
            riga(f"quota={q}", d, q=q)
        for tt in (0.4, 1.0, 1.5):
            riga(f"tetto={tt}", d, tetto=tt)
        for sco in (0.0015, 0.005, 0.01):
            riga(f"scarto_uscita={sco}", completa(g, d[["t", "j", "pin", "H"]], c_out=TAKER + sco))
        out[v] = o
    salva("sensi", out)


def parte_misure():
    g = carica()
    btc = g.nomi.index("BTCUSDT")
    cb = pd.Series(g.CF[:, btc])
    tend = (cb / cb.shift(24 * 30) - 1).shift(1).to_numpy()              # Bitcoin sugli ultimi 30 giorni, noto all'ora prima
    clima = np.where(tend > 0.10, "rialzo", np.where(tend < -0.10, "ribasso", "laterale"))
    out = {}
    for v in ("B", "C"):
        k, H = VAR[v]
        d = pd.read_pickle(CACHE / f"op_{v}.pkl")
        r, w, e, esp = conto(g, d, intero=True)
        ev = np.r_[1.0, e]
        sott = ev < np.maximum.accumulate(ev) - 1e-12
        lung, mx = 0, 0
        for x in sott:
            lung = lung + 1 if x else 0
            mx = max(mx, lung)
        neg = w[w < 0]
        so = d.netto.sort_values(ascending=False)
        gio = d.groupby(ORE[d.t] // 24)["netto"].sum().sort_values(ascending=False)
        mes = d.groupby(pd.to_datetime(ORE[d.t] * 3600, unit="s").strftime("%Y-%m"))["netto"].sum().sort_values(ascending=False)
        lw = np.log1p(w)
        o = {"sharpe": r["sharpe"], "sortino": float(w.mean() / math.sqrt((np.minimum(w, 0) ** 2).mean()) * math.sqrt(52)), "discesa_oraria": r["discesa_oraria"], "durata_discesa_giorni": mx / 24,
             "profit_factor": float(d.netto[d.netto > 0].sum() / -d.netto[d.netto < 0].sum()), "media_su_costo": float(d.netto.mean() / (d.cin + d.cout).mean()),
             "quota_5_operazioni_migliori": float(so.head(5).sum() / so.sum()), "quota_5_giorni_migliori": float(gio.head(5).sum() / gio.sum()), "quota_3_mesi_migliori": float(mes.head(3).sum() / mes.sum()),
             "tre_mesi_migliori": mes.head(3).round(2).to_dict(), "mesi_in_guadagno": float((mes > 0).mean()), "quota_del_logaritmo_dalle_5_settimane_migliori": float(lw.sort_values(ascending=False).head(5).sum() / lw.sum()),
             "tempo_dentro": float((esp > 0).mean()), "esposizione_media": float(esp.mean())}
        cl = clima[d.t]
        o["climi_30_giorni_btc_10%"] = {c: {"n": int((cl == c).sum()), "netta": float(d.netto[cl == c].mean()), "t_per_giorno": t_gruppi(d.netto[cl == c], (ORE[d.t] // 24)[cl == c])["t"],
                                            "quota_del_tempo": float((clima[A0:B0] == c).mean())} for c in ("rialzo", "laterale", "ribasso")}
        # discesa al minuto dentro l'ora dell'acquisto
        em = pd.read_pickle(CACHE / f"opm_{v}_uscita_esatta.pkl")
        f = _carica_fin(v)
        eq = np.r_[1.0, e]
        peggio, quando = [], []
        picco = np.maximum.accumulate(eq)
        for t, x in em.groupby("t"):
            pr = eq[t - A0]
            val = np.zeros(60)
            for y in x.itertuples():
                c = pd.Series(f["W"][0, y.i, :, 3]).ffill().bfill().to_numpy()
                if not np.isfinite(c).all():
                    continue
                q = np.where(np.arange(60) >= y.minuto, c / y.pin - 1 - y.cin, 0.0)
                val += 0.02 * pr * q
            peggio.append(((pr + val.min()) / picco[t - A0] - 1))
            quando.append(t)
        i = np.argsort(peggio)[:5]
        o["discesa_al_minuto_nelle_ore_d_acquisto"] = [(str(pd.Timestamp(int(ORE[quando[a]]) * 3600, unit="s")), round(float(peggio[a]), 4)) for a in i]
        # posizioni aperte in quell'istante e perdita massima in un'ora
        rh = e / np.r_[1.0, e[:-1]] - 1
        o["ora_peggiore"] = [(str(pd.Timestamp(int(ORE[A0 + a]) * 3600, unit="s")), round(float(rh[a]), 4)) for a in np.argsort(rh)[:3]]
        rg = e[23::24] / np.r_[1.0, e[23::24][:-1]] - 1
        o["giorni_sotto_meno_5%"] = int((rg < -0.05).sum())
        o["giorno_peggiore"] = float(rg.min())
        out[v] = o
        for a, b in o.items():
            print(v, a, b, flush=True)
    salva("misure", out)


def parte_extra():
    """Probabilita' dell'esame con le esecuzioni alternative; filtro di prezzo di Binance se valesse anche per gli acquisti; margine a leva 5."""
    g = carica()
    out = {}
    ex = CACHE / "ex.json"                                   # /fapi/v1/exchangeInfo pubblico del 27 dicembre 2026: solo i filtri, nessun prezzo
    giu = {}
    if ex.exists():
        for x in json.loads(ex.read_text())["symbols"]:
            giu[x["symbol"]] = next((float(f["multiplierDown"]) for f in x["filters"] if f["filterType"] == "PERCENT_PRICE"), np.nan)
    md = np.array([giu.get(s, np.nan) for s in g.nomi])
    for v in ("B", "C"):
        k, H = VAR[v]
        d = pd.read_pickle(CACHE / f"op_{v}.pkl")
        o = {"minuto": {n: {**prob(w), "composto": comp(w)} for n, w in pickle.load(open(CACHE / f"wm_{v}.pkl", "rb")).items()}}
        for p in (0.999, 0.995, 0.99, 0.98):
            c = conto(g, completa(g, eseguiti(g, k, H, p)), intero=True)
            o[f"passaggio_{100 * (1 - p):.1f}%"] = prob(c[1])
        m = np.where(np.isfinite(md[d.j]), md[d.j], 0.85)
        ok = (d.pin / g.CP[d.t, d.j] >= m).to_numpy()
        c = conto(g, d[ok], intero=True)
        o["se_il_filtro_di_prezzo_valesse_per_gli_acquisti"] = {"eseguiti_ammessi": float(ok.mean()), "netta": float(d.netto[ok].mean()), "netta_degli_esclusi": float(d.netto[~ok].mean()), "composto": c[0]["composto"], "discesa_oraria": c[0]["discesa_oraria"], **prob(c[1])}
        L = livelli(g, k)
        x = g.U & np.isfinite(L)
        x[:A0] = False
        x[B0:] = False
        mm = np.where(np.isfinite(md), md, 0.85)
        o["ordini_oltre_il_filtro"] = float(((L / g.CP)[x] < np.broadcast_to(mm, L.shape)[x]).mean())
        # conto ai minimi dell'ora contro il valore delle posizioni (tutti i minimi insieme): distanza dalla liquidazione
        r, w, e, esp = conto(g, d, intero=True)
        out[v] = o
        for a, b in o.items():
            print(v, a, b, flush=True)
    salva("extra", out)


def parte_extra2():
    """I cinque criteri della compagna con le esecuzioni piu' severe (domanda 2 + 7) e i periodi: dove nasce il vantaggio."""
    from research.programma7.duecentocinquesima import quota
    g = carica()
    f5, _ = base_di("risultati_duecentocinquantasettesima/base_F5.csv.gz")
    q = quota(vault.pannello_sviluppo(), pd.Index(LUN), False)
    out = {}
    rng = np.random.default_rng(3056)
    for v in ("B", "C"):
        k, H = VAR[v]
        d = pd.read_pickle(CACHE / f"op_{v}.pkl")
        o = {}
        for p in (0.999, 0.995, 0.99, 0.98):
            c = conto(g, completa(g, eseguiti(g, k, H, p)), intero=True)
            y = cinque(f5, c[1], q, giri=5000)
            o[f"passaggio_{100 * (1 - p):.1f}%"] = {a: y[a] for a in ("sharpe_miscela", "guadagno", "discesa", "percentile_e", "criteri", "tutti")}
        fol = (d.gruppo > 20).to_numpy()
        ore = d.t[fol].unique()
        for perso in (0.3, 0.5):
            z = []
            for _ in range(100):
                via = rng.choice(ore, int(round(perso * len(ore))), replace=False)
                c = conto(g, d[~d.t.isin(via)], intero=True)
                y = cinque(f5, c[1], q, giri=500)
                z.append((y["guadagno"], y["tutti"], y["criteri"]["d_sharpe"] and y["criteri"]["d_discesa"], y["criteri"]["e"]))
            z = np.array(z, float)
            o[f"perse_{perso:.0%}_delle_ore_affollate"] = {"guadagno_5_50_95": [float(x) for x in np.quantile(z[:, 0], (.05, .5, .95))], "passa_tutti": float(z[:, 1].mean()), "passa_d": float(z[:, 2].mean()), "passa_e": float(z[:, 3].mean())}
        # senza un anno alla volta (settimane tolte), miscela contro F5 e F5 + 20% Bitcoin
        w = pd.read_pickle(CACHE / f"w_{v}.pkl")
        an = pd.to_datetime(LUN * 86400, unit="s").year.to_numpy()
        for a in ANNI:
            s = an != a
            m, r = misure_coppia(f5, w, q)
            o[f"senza_{a}"] = {"F5": sh(f5[s]), "F5_btc": sh(r[s]), "miscela": sh(m[s])}
        # la variante nella miscela conta per il suo guadagno o perche' va al contrario di F5?
        w0 = w - w.mean()
        m0 = 0.8 * f5 + 0.2 * w0
        o["variante_senza_il_suo_guadagno_medio"] = {"miscela": sh(m0), "solo_contanti": sh(0.8 * f5), "beta_su_bitcoin": float(np.polyfit(np.array([q[i] for i in LUN]), w.to_numpy(), 1)[0])}
        out[v] = o
        for a, b in o.items():
            print(v, a, b, flush=True)
    salva("extra2", out)


def _file_giorno(x):
    f = CACHE / "min" / x
    return x, (_leggi(f)[:, [2, 3]] if f.exists() else None)


def parte_discesa():
    """Conto minuto per minuto con tutte le posizioni aperte, nei giorni con almeno 10 acquisti (e il giorno dopo per OA-C): discesa vera, distanza dalla liquidazione."""
    from multiprocessing import Pool
    g = carica()
    out = {}
    for v in ("B", "C"):
        k, H = VAR[v]
        em = pd.read_pickle(CACHE / f"opm_{v}_uscita_esatta.pkl")
        d = pd.read_pickle(CACHE / f"op_{v}.pkl")
        mi = {(int(a), int(b)): int(c) for a, b, c in zip(em.t, em.j, em.minuto)}
        e = np.load(CACHE / f"eq_{v}.npy")
        eq = np.ones(N)
        eq[A0:B0] = e
        eq[B0:] = e[-1]
        gg = (d.t // 24).value_counts()
        giorni = set(int(x) for x in gg[gg >= 10].index)
        if H == 24:
            giorni |= {x + 1 for x in giorni}
        giorni = sorted(x for x in giorni if x * 24 < B0)
        a = d[["t", "j", "pin", "cin"]].to_numpy()
        serve = {}
        for x in giorni:
            q = a[(a[:, 0] < (x + 1) * 24) & (a[:, 0] + H >= x * 24)]
            serve[x] = q
        nomi = lambda x, q: {f"{g.nomi[int(j)]}-1m-{pd.Timestamp((x * 24 + H0) * 3600, unit='s').date()}.zip" for j in q[:, 1]}
        tutti = sorted(set().union(*[nomi(x, q) for x, q in serve.items()]))
        with Pool(3) as p:
            D = dict(p.imap_unordered(_file_giorno, tutti, chunksize=40))
        picco = np.maximum.accumulate(np.r_[np.ones(A0 + 1), eq[A0:B0]])          # massimo fino all'ora prima
        ris = []
        manc = 0
        for x, q in serve.items():
            gio = pd.Timestamp((x * 24 + H0) * 3600, unit="s").date()
            for h in range(x * 24, (x + 1) * 24):
                op = q[(q[:, 0] <= h) & (q[:, 0] + H >= h)]
                if not len(op):
                    continue
                pr = eq[h - 1]
                val, bas, noz = np.zeros(60), np.zeros(60), 0.0
                for t, j, pin, cin in op:
                    t, j = int(t), int(j)
                    m = D.get(f"{g.nomi[j]}-1m-{gio}.zip")
                    y = 0.02 * eq[t - 1]
                    noz += y
                    if m is None or not np.isfinite(m[(h % 24) * 60:(h % 24 + 1) * 60, 1]).any():
                        manc += 1
                        c = l = np.full(60, g.CF[h, j])
                    else:
                        z = m[(h % 24) * 60:(h % 24 + 1) * 60]
                        c = pd.Series(z[:, 1]).ffill().bfill().to_numpy()
                        l = np.where(np.isfinite(z[:, 0]), z[:, 0], c)
                    if t == h:
                        dentro = np.arange(60) >= mi.get((t, j), 0)
                        val += np.where(dentro, y * (c / pin - 1 - cin), 0)
                        bas += np.where(dentro, y * (l / pin - 1 - cin), 0)
                    else:
                        val += y * (c - g.CF[h - 1, j]) / pin
                        bas += y * (l - g.CF[h - 1, j]) / pin
                pk = picco[h]
                ris.append((h, (pr + val.min()) / pk - 1, (pr + bas.min()) / pk - 1, (pr + bas.min()) / noz if noz else np.inf, int(val.argmin()), len(op)))
        r = np.array(ris)
        pickle.dump({int(x[0]): float((1 + x[1]) * picco[int(x[0])] / eq[int(x[0]) - 1]) for x in ris}, open(CACHE / f"rapporti_{v}.pkl", "wb"))
        o = {"giorni_letti": len(giorni), "ore_moneta_senza_minuti": manc, "discesa_al_minuto": float(r[:, 1].min()), "discesa_sui_minimi_dei_minuti": float(r[:, 2].min()),
             "conto_su_valore_delle_posizioni_minimo": float(r[:, 3].min()),
             "peggiori": [(str(pd.Timestamp((int(x[0]) + H0) * 3600, unit="s")), round(float(x[1]), 3), round(float(x[2]), 3), int(x[4]), int(x[5])) for x in r[np.argsort(r[:, 1])[:5]]]}
        out[v] = o
        print(v, o, flush=True)
    salva("discesa", out)


def parte_extra3():
    """Capitale piccolo accanto a F5 (minimi di Binance), esecuzione prudente tutta insieme, N massimo che lascia 0,80."""
    from research.programma7.duecentocinquesima import quota
    g = carica()
    fil = json.loads((RADICE / "bot/portafoglio/filtri_conto_vero.json").read_text())["filtri"]
    mn_ = np.array([fil.get(s, {}).get("valore_minimo", 5.0) for s in g.nomi])
    ps_ = np.array([fil.get(s, {}).get("passo", 0.0) for s in g.nomi])
    f5, _ = base_di("risultati_duecentocinquantasettesima/base_F5.csv.gz")
    q = quota(vault.pannello_sviluppo(), pd.Index(LUN), False)
    out = {}
    for v in ("B", "C"):
        d = pd.read_pickle(CACHE / f"op_{v}.pkl")
        w = pd.read_pickle(CACHE / f"w_{v}.pkl")
        o = {}
        sett = (d.t.to_numpy() - A0) // 168
        for K in (1000, 1500, 2000, 3000, 5000, 10000):
            for modo in ("fisso", "composto"):
                m = np.r_[1.0, np.cumprod(1 + (0.8 * f5 + 0.2 * w).to_numpy())][:-1] if modo == "composto" else np.ones(208)
                ordine = 0.02 * 0.2 * K * m[sett]
                pas = ps_[d.j]
                val = np.where(pas > 0, np.floor(ordine / d.pin / np.where(pas > 0, pas, 1)) * pas * d.pin, ordine)
                ok = val >= mn_[d.j]
                r = {"eseguiti_ammessi": float(ok.mean()), "per_anno": {a: float(ok[(d.anno == a).to_numpy()].mean()) for a in ANNI}}
                if ok.any():
                    e = d[ok].copy()
                    e["phi"] = (val / ordine)[ok]
                    c = conto(g, e, intero=True)
                    y = cinque(f5, c[1], q, giri=5000)
                    r |= {x: y[x] for x in ("sharpe_miscela", "guadagno", "discesa", "criteri", "tutti")}
                o[f"{K}_{modo}"] = r
        # esecuzione prudente tutta insieme: ordine nel libro dopo 1 minuto, passaggio di 0,5%, uscita esatta con scarto 0,15%
        _carica_fin(v)
        for n, kw in {"prudente": dict(ritardo=1, incrocia="solo_libro", passa=0.995), "prudente_5_minuti": dict(ritardo=5, incrocia="solo_libro", passa=0.995)}.items():
            e = al_minuto(g, v, **kw)
            e = completa(g, e[["t", "j", "pin", "H"]], pout=e.pout, c_in=e.cin, c_out=TAKER + 0.0015)
            c = conto(g, e, intero=True)
            y = cinque(f5, c[1], q, giri=5000)
            o[n] = {"n": len(e), "netta": float(e.netto.mean()), "per_anno_netta": {a: float(e.netto[e.anno == a].mean()) for a in ANNI}, **c[0], **prob(c[1]), "compagna": {x: y[x] for x in ("sharpe_miscela", "guadagno", "discesa", "percentile_e", "criteri", "tutti")}}
        o["N_massimo_per_0_80"] = next((n for n in range(254, 20000, 10) if prob(w, n)["probabilita"] < 0.80), None)
        y = cinque(f5, w, q, giri=50000, seme=305)
        o["criterio_e_50000"] = {x: y[x] for x in ("guadagno", "p95_e", "percentile_e", "percentile_spostata")}
        out[v] = o
        for a, b in o.items():
            print(v, a, b, flush=True)
    salva("extra3", out)


def parte_stop():
    """Se il conto avesse lo stop del conto vero (-35% dal massimo, letto al minuto; tutto chiuso, si riparte il lunedi' dopo). Le regole della 305 non lo hanno."""
    g = carica()
    out = {}
    for v in ("B", "C"):
        d = pd.read_pickle(CACHE / f"op_{v}.pkl")
        rap = pickle.load(open(CACHE / f"rapporti_{v}.pkl", "rb"))
        for soglia in (0.35, 0.30, 0.40, 0.50):
            inizio, tot, stop = A0, 1.0, []
            while True:
                c = conto(g, d[d.t >= inizio], intero=True)
                e = np.r_[1.0, c[2]]
                pk = np.maximum.accumulate(e)
                hh = next((h for h in sorted(rap) if h >= inizio and rap[h] * e[h - A0] / pk[h - A0] - 1 <= -soglia), None)
                if hh is None:
                    tot *= e[-1]
                    break
                tot *= (1 - soglia) * pk[hh - A0]
                stop.append(str(pd.Timestamp((hh + H0) * 3600, unit="s")))
                inizio = A0 + ((hh - A0) // 168 + 1) * 168
            out[f"{v}_{soglia:.0%}"] = {"stop": stop, "composto": tot - 1}
            print(v, soglia, out[f"{v}_{soglia:.0%}"], flush=True)
    salva("stop", out)


def parte_archivio():
    """Doppioni e ordine delle candele orarie lette dalla prova; quante ore cambiano fra barre e file mensili."""
    g = carica()
    dop, fuori, orari = 0, 0, 0
    for s in g.nomi:
        i = vault.ore_sviluppo(s).index.to_numpy()
        dop += int(len(i) - len(np.unique(i)))
        fuori += int((np.diff(i) <= 0).sum())
        orari += int((i != np.floor(i)).sum())
        assert i.max() < vault.ORA_FINE
    out = {"monete": len(g.nomi), "doppioni": dop, "fuori_ordine": fuori, "ore_non_intere": orari}
    print(out)
    salva("archivio", out)


def parte_caso():
    """Le ore a caso rifatte dall'auditor (seme diverso): stesso anno, stesse monete dell'ora, acquisto a mercato all'apertura, uscita alla chiusura di t'+H."""
    g = carica()
    out = {}
    rng = np.random.default_rng(3057)
    for v in ("B", "C"):
        k, H = VAR[v]
        d = pd.read_pickle(CACHE / f"op_{v}.pkl")
        co = TAKER + g.sco
        amm = {a: np.flatnonzero((ANNO == a) & (np.arange(N) >= A0) & (np.arange(N) < B0 - H)) for a in ANNI}
        som, con = np.zeros(400), np.zeros(400)
        for t, x in d.groupby("t"):
            tt = rng.choice(amm[ANNO[t]], 400)
            j = x.j.to_numpy()
            p0, p1 = g.O[tt][:, j], g.CF[tt + H][:, j]
            fu = (g.FU[tt + H + 1][:, j] - g.FU[tt][:, j]) / p0
            z = p1 / p0 - 1 - co[j] * (1 + p1 / p0) - fu
            som += np.nansum(z, axis=1)
            con += np.isfinite(z).sum(axis=1)
        m = som / con
        out[v] = {"vero": float(d.netto.mean()), "caso_media": float(m.mean()), "caso_p95": float(np.quantile(m, .95)), "caso_massimo": float(m.max()), "sopra_il_vero": int((m >= d.netto.mean()).sum())}
        print(v, out[v], flush=True)
    salva("caso", out)


if __name__ == "__main__":
    for parte in A_.parti.split(","):
        globals()[f"parte_{parte}"]()
