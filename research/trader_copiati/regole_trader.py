"""Prova 176 (CENTOSETTANTASEIESIMA.md, regole b3d54acc + correzione db2fa22f): le regole dei trader di Hyperliquid dalle loro operazioni.

Uso (dalla radice del repo):
  python3 -m research.trader_copiati.regole_trader scarica     # scarico lento delle operazioni dal 1 settembre 2026, un file per conto
  python3 -m research.trader_copiati.regole_trader cancello    # entrate, controlli, modello sulla meta' dei conti, area sui conti nascosti
Scrive in research/trader_copiati/operazioni_hl/ (un file compresso per conto) e in research/trader_copiati/regole_trader_risultati/.
"""
from __future__ import annotations

import gzip
import json
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np

QUI = Path(__file__).resolve().parent
ARCH = QUI / "hyperliquid"
OPER = QUI / "operazioni_hl"
RIS = QUI / "regole_trader_risultati"
INFO = "https://api.hyperliquid.xyz/info"
INIZIO_MS = 1788220800000          # 2026-09-01 00:00 UTC
MAX_OPERAZIONI = 100_000
SEME = 176
PAUSA = 0.35


def post(corpo: dict, prove: int = 6):
    for t in range(prove):
        try:
            req = urllib.request.Request(INFO, json.dumps(corpo).encode(), {"Content-Type": "application/json", "User-Agent": "ricerca/1.0"})
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.load(r)
        except Exception as e:                                   # 429 o rete: aspetta e riprende
            time.sleep(min(60, 3 * 2 ** t))
            ultimo = e
    raise RuntimeError(f"richiesta fallita: {ultimo!r}")


def conti() -> list:
    """I conti delle regole: i 'conti' dei file liquidazioni_conti_*.json e scelti_*.json (anche balene), senza doppioni, in ordine."""
    out = {}
    for f in sorted(ARCH.glob("liquidazioni_conti_*.json")) + sorted(ARCH.glob("scelti_*.json")):
        for c in json.loads(f.read_text())["conti"]:
            out.setdefault(c["indirizzo"].lower(), None)
    return list(out)


def scarica_conto(u: str) -> dict:
    """Tutte le operazioni dal 1 settembre 2026; si ferma oltre 100.000 (conto 'troppo veloce')."""
    visti, ops, s = set(), [], INIZIO_MS
    while True:
        f = post({"type": "userFillsByTime", "user": u, "startTime": s})
        for x in f:
            if x["tid"] not in visti:
                visti.add(x["tid"])
                ops.append(x)
        if len(ops) > MAX_OPERAZIONI:
            return {"conto": u, "troppo_veloce": True, "n": len(ops)}
        if len(f) < 2000:
            break
        nuovo = f[-1]["time"]
        if nuovo == s:                                           # 2000 operazioni nello stesso millisecondo: non succede, ma non si blocca
            nuovo += 1
        s = nuovo
        time.sleep(PAUSA)
    return {"conto": u, "troppo_veloce": False, "n": len(ops), "ops": ops}


def compatta(r: dict) -> dict:
    """Un ordine (oid) per riga: moneta, ora del primo e dell'ultimo pezzo, quantita' con il segno, posizione di partenza del primo pezzo."""
    if r["troppo_veloce"]:
        return {"conto": r["conto"], "troppo_veloce": True, "n": r["n"]}
    ops = sorted(r["ops"], key=lambda x: (x["time"], x["tid"]))
    ordini, pnl, prima, ultima = {}, 0.0, None, None
    for x in ops:
        pnl += float(x["closedPnl"]) - float(x["fee"])
        prima = x["time"] if prima is None else prima
        ultima = x["time"]
        k = (x["coin"], x["oid"])
        q = float(x["sz"]) * (1 if x["side"] == "B" else -1)
        if k not in ordini:
            ordini[k] = [x["coin"], x["time"], x["time"], q, float(x["startPosition"]), float(x["px"]) * abs(q), abs(q)]
        else:
            o = ordini[k]
            o[2] = x["time"]
            o[3] += q
            o[5] += float(x["px"]) * abs(q)
            o[6] += abs(q)
    righe = [[o[0], o[1], o[2], round(o[3], 10), o[4], o[5] / o[6] if o[6] else 0.0] for o in ordini.values()]
    righe.sort(key=lambda o: o[1])
    return {"conto": r["conto"], "troppo_veloce": False, "n": r["n"], "pnl_netto": pnl, "prima": prima, "ultima": ultima, "ordini": righe}


def scarica():
    OPER.mkdir(exist_ok=True)
    lista = conti()
    print(f"conti {len(lista)}", flush=True)
    t0 = time.time()
    for i, u in enumerate(lista):
        f = OPER / f"{u}.json.gz"
        if f.exists():
            continue
        try:
            c = compatta(scarica_conto(u))
        except Exception as e:                                   # non si salta in silenzio: si scrive come errore e si riprende al giro dopo
            print("errore", u, repr(e), flush=True)
            continue
        c["scaricato_il"] = int(time.time() * 1000)
        with gzip.open(f, "wt") as g:
            json.dump(c, g)
        time.sleep(PAUSA)
        if i % 25 == 0:
            print(f"{i}/{len(lista)} {time.time() - t0:.0f}s", flush=True)
    print("SCARICO FINITO", flush=True)


# ---------------------------------------------------------------------------------------------------------------------------------
# le caratteristiche (solo candele chiuse prima del giorno), uguali per il ricavo e per la prova su Binance
# ---------------------------------------------------------------------------------------------------------------------------------
NOMI = ("ret1", "ret3", "ret7", "ret30", "dist_max30", "dist_min30", "volume7su30", "vol14", "funding7", "rango")


def caratteristiche(pan: dict) -> np.ndarray:
    """(giorni, monete, 10): per il giorno i, solo i dati dei giorni fino a i-1 compreso (chiusura, massimo, minimo, volume, funding).
    ret_k = chiusura / chiusura di k giorni prima - 1; dist_max30 e dist_min30 = chiusura / massimo (minimo) dei 30 giorni - 1;
    volume7su30 = media del volume in dollari dei 7 giorni / dei 30; vol14 = deviazione standard dei rendimenti giornalieri a 14 giorni;
    funding7 = media del funding giornaliero dei 7 giorni; rango = logaritmo della posizione per volume medio dei 30 giorni (1 = il piu' scambiato)."""
    import pandas as pd
    C, H, L, V, F = (pd.DataFrame(pan[k]) for k in ("close", "high", "low", "quote_volume", "funding"))
    F = F.fillna(0.0)
    out = []
    for k in (1, 3, 7, 30):
        out.append(C / C.shift(k) - 1)
    out.append(C / H.rolling(30, min_periods=30).max() - 1)
    out.append(C / L.rolling(30, min_periods=30).min() - 1)
    v30 = V.rolling(30, min_periods=30).mean()
    out.append(V.rolling(7, min_periods=7).mean() / v30)
    out.append((C / C.shift(1) - 1).rolling(14, min_periods=14).std())
    out.append(F.rolling(7, min_periods=7).mean())
    out.append(np.log(v30.rank(axis=1, ascending=False)))
    a = np.stack([x.to_numpy(float) for x in out], axis=2)
    a[~np.isfinite(a)] = np.nan
    ritardato = np.full_like(a, np.nan)
    ritardato[1:] = a[:-1]                                       # il giorno i vede solo fino a i-1
    return ritardato


def simbolo(moneta: str, simboli: set):
    if moneta.startswith("@") or ":" in moneta:
        return None
    from research.trader_copiati.conto_hyperliquid import simbolo_binance
    return simbolo_binance(moneta, simboli)


# ---------------------------------------------------------------------------------------------------------------------------------
# le entrate (regola 2 della correzione) e i controlli (regola 3)
# ---------------------------------------------------------------------------------------------------------------------------------
ORA = 3_600_000
GIORNO = 86_400_000


def entrate_conto(c: dict, simboli: set) -> list:
    """[(simbolo, giorno_epoca, lato +1/-1)] delle entrate con durata di almeno 1 ora; la posizione si ricostruisce per moneta."""
    per = {}
    for o in c["ordini"]:
        s = simbolo(o[0], simboli)
        if s is not None:
            per.setdefault(s, []).append(o)
    fine_scarico = c["scaricato_il"]
    out = []
    for s, lista in per.items():
        lista.sort(key=lambda o: o[1])
        for i, o in enumerate(lista):
            _, t1, t2, q, start, _px = o
            after = start + q
            eps = 1e-6 * abs(q) + 1e-12
            if abs(after) < eps:
                continue
            lato = 1 if after > 0 else -1
            if abs(start) < eps:
                entra = True
            elif np.sign(start) != np.sign(after):
                entra = True
            else:
                entra = abs(after) > 1.5 * abs(start)
            if not entra:
                continue
            fine = fine_scarico
            for p in lista[i + 1:]:
                a2 = p[4] + p[3]
                e2 = 1e-6 * abs(p[3]) + 1e-12
                if abs(a2) < e2:
                    fine = p[2]                                  # torna a zero: l'ultimo pezzo dell'ordine che chiude
                    break
                if np.sign(a2) != lato:
                    fine = p[1]                                  # gira: il primo pezzo dell'ordine che gira
                    break
            if fine - t1 >= ORA:
                out.append((s, int(t1 // GIORNO), lato))
    return out


def carica_conti() -> dict:
    out = {}
    for f in sorted(OPER.glob("*.json.gz")):
        with gzip.open(f, "rt") as g:
            out[f.name[:-8]] = json.load(g)
    return out


def costruisci(pan: dict, giorno0: int, ultimo: int, log=print):
    """Conti tenuti e scartati, entrate e controlli con le caratteristiche. Restituisce (tabella, scartati)."""
    simboli = set(pan["simboli"])
    col = {s: j for j, s in enumerate(pan["simboli"])}
    X = caratteristiche(pan)
    t0 = pan["t0"]
    rng = np.random.default_rng(SEME)
    righe, scartati = [], {}
    for u, c in sorted(carica_conti().items()):
        if c.get("troppo_veloce"):
            scartati[u] = f"troppo veloce (oltre {MAX_OPERAZIONI} operazioni)"
            continue
        if c["n"] == 0:
            scartati[u] = "nessuna operazione dal 1 settembre"
            continue
        giorni_attivi = (c["ultima"] - c["prima"]) / GIORNO
        if giorni_attivi < 30:
            scartati[u] = f"meno di 30 giorni di operazioni ({giorni_attivi:.1f})"
            continue
        ent = [e for e in entrate_conto(c, simboli) if giorno0 <= e[1] <= ultimo]
        if len(ent) < 40:
            scartati[u] = f"meno di 40 entrate valide ({len(ent)})"
            continue
        con_entrata = {(s, d) for s, d, _ in ent}
        for s, d, lato in sorted(ent):
            cand = [x for x in range(max(giorno0, d - 14), min(ultimo, d + 13) + 1) if (s, x) not in con_entrata]
            if not cand:
                continue
            scelti = rng.choice(cand, size=min(5, len(cand)), replace=False)
            for x, y in [(d, 1)] + [(int(z), 0) for z in scelti]:
                f = X[x - t0, col[s]]
                if np.isfinite(f).all():
                    righe.append((u, s, x, lato, y, f))
        righe.append((u, None, None, None, None, None)) if False else None
    log(f"conti tenuti {len({r[0] for r in righe})}, scartati {len(scartati)}")
    return righe, scartati, {u: c for u, c in carica_conti().items()}


def adatta(F, y, lato_mask):
    from sklearn.linear_model import LogisticRegression
    mu, sd = F.mean(axis=0), F.std(axis=0)
    sd = np.where(sd > 0, sd, 1.0)
    m = LogisticRegression(penalty="l2", C=1.0, solver="lbfgs", max_iter=1000).fit((F - mu) / sd, y)
    return {"media": mu.tolist(), "dev": sd.tolist(), "coef": m.coef_[0].tolist(), "intercetta": float(m.intercept_[0])}


def logit(w, F):
    z = (F - np.array(w["media"])) / np.array(w["dev"])
    return z @ np.array(w["coef"]) + w["intercetta"]


def punteggio(modello, F):
    """logit(comprato) - logit(venduto): piu' alto = 'qui un trader compra'."""
    return logit(modello["comprato"], F) - logit(modello["venduto"], F)


def adatta_due(F, y, lato):
    return {"comprato": adatta(F[lato == 1], y[lato == 1], None), "venduto": adatta(F[lato == -1], y[lato == -1], None)}


def area(s, y):
    from scipy.stats import rankdata
    r = rankdata(s)
    n1, n0 = int(y.sum()), int((1 - y).sum())
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)) if n1 and n0 else float("nan")


def cancello():
    from research.programma6 import seconda as sc
    pan = sc.pannello()
    t0 = pan["t0"]
    ultimo = t0 + pan["close"].shape[0] - 1
    giorno0 = INIZIO_MS // GIORNO
    righe, scartati, cc = costruisci(pan, giorno0, ultimo)
    RIS.mkdir(exist_ok=True)
    conti_t = sorted({r[0] for r in righe})
    U = np.array([r[0] for r in righe])
    F = np.array([r[5] for r in righe])
    y = np.array([r[4] for r in righe])
    lato = np.array([r[3] for r in righe])
    rng = np.random.default_rng(SEME)
    perm = rng.permutation(len(conti_t))
    meta = len(conti_t) // 2
    vis = {conti_t[i] for i in perm[:meta]}
    nasc = {conti_t[i] for i in perm[meta:]}
    mv = np.isin(U, list(vis))
    mod = adatta_due(F[mv], y[mv], lato[mv])
    mn = ~mv
    s = punteggio(mod, F[mn]) * lato[mn]
    yn, un = y[mn], U[mn]
    a = area(s, yn)
    idx_conto = {u: np.flatnonzero(un == u) for u in nasc}
    lista = sorted(nasc)
    rb = np.random.default_rng(SEME)
    aree = []
    for _ in range(1000):
        sc_ = rb.choice(len(lista), size=len(lista), replace=True)
        ii = np.concatenate([idx_conto[lista[k]] for k in sc_])
        aree.append(area(s[ii], yn[ii]))
    lo, hi = np.nanpercentile(aree, [2.5, 97.5])
    passa = bool(a > 0.55 and lo > 0.50)
    entrate_per_conto = {u: int(((U == u) & (y == 1)).sum()) for u in conti_t}
    out = {"conti_scaricati": len(cc), "conti_tenuti": len(conti_t), "conti_scartati": len(scartati), "motivi_scarto": {},
           "conti_ricavo": len(vis), "conti_nascosti": len(nasc), "entrate_totali": int((y == 1).sum()), "controlli_totali": int((y == 0).sum()),
           "entrate_nascoste": int((yn == 1).sum()), "area_nascosta": a, "intervallo_2_5_97_5": [float(lo), float(hi)], "passa": passa,
           "entrate_per_conto": entrate_per_conto, "ultimo_giorno_dati": sc.data(int(ultimo)),
           "area_sui_conti_di_ricavo": area(punteggio(mod, F[mv]) * lato[mv], y[mv]),
           "pesi_meta": mod}
    for m_ in scartati.values():
        k = m_.split(" (")[0]
        out["motivi_scarto"][k] = out["motivi_scarto"].get(k, 0) + 1
    (RIS / "cancello.json").write_text(json.dumps(out, indent=1))
    (RIS / "scartati.json").write_text(json.dumps(scartati, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k not in ("entrate_per_conto", "pesi_meta")}, default=str)[:1800])
    if passa:
        bravi = {u for u in conti_t if cc[u]["pnl_netto"] > 0}
        mb = np.isin(U, list(bravi))
        reg = {"scritto_il": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), "seme": SEME, "caratteristiche": list(NOMI),
               "tutti": adatta_due(F, y, lato), "bravi": adatta_due(F[mb], y[mb], lato[mb]),
               "conti_tutti": len(conti_t), "conti_bravi": len(bravi), "cancello": {k: out[k] for k in ("area_nascosta", "intervallo_2_5_97_5")}}
        (QUI / "regole_ricavate.json").write_text(json.dumps(reg, indent=1))
        print("pesi congelati in regole_ricavate.json")


if __name__ == "__main__":
    {"scarica": scarica, "cancello": cancello}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
