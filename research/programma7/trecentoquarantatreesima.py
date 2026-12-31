"""Prova 343 (TRECENTOQUARANTATREESIMA.md): ordine in attesa appena sotto il minimo di 20 giorni (A, B) e, in C, anche lo specchio sopra
il massimo. Dati solo con research/src/vault.py (fino al 31 dicembre 2024). Le scelte di lettura sono scritte accanto al codice come «L:»;
valgono solo dopo la chiusura scritta nel file di regole (per questo `calcolo` si rifiuta se la sezione «Chiuso prima del calcolo» manca).

Uso (dalla radice del repo):  python3 -m research.programma7.trecentoquarantatreesima <prove|cancello|calcolo>
"""
from __future__ import annotations

import contextlib
import io
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

from research.programma6 import seconda as sc
from research.programma6.trentesima import STABILI
from research.programma5.strumenti import motore5 as m5
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentoquarantatreesima"
REGOLE = QUI / "TRECENTOQUARANTATREESIMA.md"
FILTRI = QUI / "risultati_ottantaseiesima" / "filtri_binance_2026-11-06.json"
ID, SEME, SCALA = "trecentoquarantatreesima", 343, "ordini limite giornalieri, riempimento su candele a 1 ora"
MAKER, TAKER, SEVERO = 0.0002, 0.0005, 0.002
CAPITALE, POSTI, TENUTA, N_UNI = 1000.0, 20, 24, 40
PRIMO, ULTIMO = sc.giorno(2021, 1, 1), vault.GIORNO_FINE
SETT_DA, SETT_A = sc.giorno(2021, 1, 4), sc.giorno(2024, 12, 29)          # L: 208 settimane intere
FUORI = {s + "USDT" for s in STABILI} | {"USTUSDT", "BTCDOMUSDT", "DEFIUSDT"}
VARIANTI = ("A", "B", "C")
SENZA_FILTRO = {"passo": 0.0, "quantita_minima": 0.0, "valore_minimo": 5.0}   # L: moneta non piu' nel file dei filtri


def anno(g):
    return pd.to_datetime(np.asarray(g) * 86400, unit="s").year.to_numpy()


# ---------------------------------------------------------------- segnale (solo giorni prima di t)
def segnale(pan: dict) -> dict:
    """Matrici (giorni, monete): universo, M, X, ordine d'acquisto e di vendita valido, volume medio di 30 giorni."""
    O, H, L, V = (np.asarray(pan[k], float) for k in ("open", "high", "low", "quote_volume"))
    T, N = O.shape
    fuori = np.array([str(s).split(sc.SUFFISSO_VECCHIO)[0] in FUORI for s in pan["simboli"]])
    vm, M, X = (np.full((T, N), np.nan) for _ in range(3))
    vec_m, vec_x = np.zeros((T, N), bool), np.zeros((T, N), bool)
    if T > 30:
        w = sliding_window_view(V, 30, axis=0)[:-1]                       # riga i = giorni i..i+29, serve al giorno i+30
        with np.errstate(invalid="ignore"):
            vm[30:] = np.where((w > 0).all(-1), w.mean(-1), np.nan)
        lw = sliding_window_view(L, 20, axis=0)[:-1]                      # riga i = giorni i..i+19, serve al giorno i+20
        hw = sliding_window_view(H, 20, axis=0)[:-1]
        M[20:], X[20:] = lw.min(-1), hw.max(-1)                           # NaN se manca un giorno
        vec_m[20:] = lw[..., -3:].min(-1) > M[20:]                        # L: ultimo tocco a t-4 o prima (uguaglianza esatta)
        vec_x[20:] = hw[..., -3:].max(-1) < X[20:]
    ok = np.isfinite(vm) & np.isfinite(M) & np.isfinite(X) & ~fuori[None, :]
    U = np.zeros((T, N), bool)
    for t in range(T):
        j = np.flatnonzero(ok[t])
        U[t, j[np.argsort(-vm[t, j], kind="stable")[:N_UNI]]] = True      # L: prime 40 DOPO le esclusioni
    pc, pv = M * 0.99, X * 1.01
    with np.errstate(invalid="ignore"):
        compra = U & vec_m & (O > pc)
        vende = U & vec_x & (O < pv)
    return {"U": U, "vm": vm, "M": M, "X": X, "pc": pc, "pv": pv, "compra": compra, "vende": vende}


def conta_giornaliera(pan: dict, S: dict) -> dict:
    """Cancello: ordini riempiti secondo il pannello giornaliero, prima del limite di 20 posti (nessun rendimento)."""
    g = int(pan["t0"]) + np.arange(len(pan["open"]))
    out = {}
    with np.errstate(invalid="ignore"):
        lati = {"acquisti": S["compra"] & (pan["low"] < S["pc"]), "vendite": S["vende"] & (pan["high"] > S["pv"])}
    for nome, R in lati.items():
        out[nome] = {}
        for a in (2021, 2022, 2023, 2024):
            m = (anno(g) == a)
            x = R[m]
            out[nome][a] = {"riempiti": int(x.sum()), "giorni": int((x.sum(1) > 0).sum()), "monete": int(x.any(0).sum()),
                            "giorni_con_20": int((x.sum(1) >= 20).sum())}
    return out


# ---------------------------------------------------------------- candele a 1 ora e funding
def carica_ore(pan: dict, colonne) -> dict:
    out = {}
    h0, h1 = (PRIMO - 1) * 24, (ULTIMO + 1) * 24
    idx = np.arange(h0, h1)
    for j in colonne:
        s = pan["simboli"][j]
        o = vault.ore_sviluppo(s)
        a = o[["open", "high", "low", "close"]].reindex(idx).to_numpy(float) if len(o) else np.full((len(idx), 4), np.nan)
        base, dal, al = sc.simbolo_base(s, pan.get("rilanci"))
        if dal is not None:
            a[idx < dal * 24] = np.nan                                    # niente ore di prima del rilancio
        out[int(j)] = prepara_ore(a, h0, regolamenti(base, dal, al))
    return out


def prepara_ore(a: np.ndarray, h0: int, reg: dict) -> dict:
    return {"h0": h0, "O": a[:, 0], "H": a[:, 1], "L": a[:, 2], "C": a[:, 3], "CF": pd.Series(a[:, 3]).ffill().to_numpy(), "reg": reg}


def regolamenti(base: str, dal, al) -> dict:
    """{ora dall'epoca: somma dei tassi} dei regolamenti veri (archivio piu' interfaccia pubblica), fino al 31 dicembre 2024."""
    arch, nuovi, _, _ = sc._regolamenti(base, True)
    f = pd.concat([arch, nuovi], ignore_index=True) if len(nuovi) else arch
    out: dict = {}
    for ts, x in zip(f["ts"].to_numpy(np.int64), f["tasso"].to_numpy(float)):
        ora = int((ts + 30_000) // 3_600_000)
        if ora < (ULTIMO + 1) * 24 and (dal is None or ora >= dal * 24) and (al is None or ora < al * 24):
            out[ora] = out.get(ora, 0.0) + float(x)
    return out


# ---------------------------------------------------------------- il conto
def simula(pan: dict, S: dict, ore: dict, filtri: dict, variante: str, severo: bool = False,
           primo: int = PRIMO, ultimo: int = ULTIMO) -> dict:
    """Ora per ora. Ordine dentro l'ora t: funding dell'istante t, uscite a tempo all'apertura, riempimenti, vendita al livello (B)."""
    t0 = int(pan["t0"])
    nomi = pan["simboli"]
    stim = pan.get("funding_stimato")
    stim = np.zeros(np.shape(pan["open"]), bool) if stim is None else stim
    cassa, E00 = CAPITALE, CAPITALE
    aperte: dict = {}
    ops, giorni, E_ore = [], [], []
    st = {k: 0 for k in ("sotto_minimo", "tetto_lordo", "cancellati_20", "gia_in_posizione", "senza_ore", "due_lati_stessa_ora",
                         "ore_funding_stimato", "uscite_senza_candela",
                         "apertura_gia_oltre_acquisti", "apertura_gia_oltre_vendite")}
    lordo_max = 0.0

    def prezzo(j, t):
        d = ore[j]
        k = t - d["h0"]
        return d["O"][k] if np.isfinite(d["O"][k]) else d["CF"][k - 1]

    def chiudi(j, t, px, tipo, giorno_cont):
        nonlocal cassa
        p = aperte.pop(j)
        tasso = MAKER if tipo == "livello" else TAKER + m5.scarto(str(nomi[j]).split(sc.SUFFISSO_VECCHIO)[0])
        costo = p["q"] * px * tasso
        g = p["lato"] * p["q"] * (px - p["px"])
        cassa += g - costo
        giorno_cont["realizzato"] += g
        giorno_cont["spese"] += costo
        n = p["q"] * p["px"]
        ops.append({"moneta": str(nomi[j]), "lato": p["lato"], "ora_entrata": p["h"], "ora_uscita": t, "entrata": p["px"], "uscita": px,
                    "nozionale": n, "lordo": g / n, "spese": (p["c_in"] + costo) / n, "funding": p["fund"] / n,
                    "netto": (g - p["c_in"] - costo - p["fund"]) / n, "tipo": tipo})

    for g in range(primo, ultimo + 1):
        i = g - t0
        cont = {"realizzato": 0.0, "spese": 0.0, "funding": 0.0}
        valore0 = sum(p["lato"] * p["q"] * (p["ultimo"] - p["px"]) for p in aperte.values())
        # gli ordini del giorno: prima ora di riempimento di ognuno
        pend: dict = {}
        cand = []
        for lato, chiave, pk in ((1, "compra", "pc"), (-1, "vende", "pv")):
            if lato < 0 and variante != "C":
                continue
            for j in np.flatnonzero(S[chiave][i]):
                cand.append((int(j), lato, float(S[pk][i, j])))
        t_giorno = g * 24
        bloccate = {j for j, p in aperte.items() if p["fine"] > t_giorno}  # L: in posizione alle 00:00 (dopo le uscite delle 00:00)
        st["gia_in_posizione"] += sum(1 for j, _, _ in cand if j in bloccate)
        per_ora: dict = {}
        for j, lato, lim in cand:
            if j in bloccate:
                continue
            d = ore[j]
            k = t_giorno - d["h0"]
            if not np.isfinite(d["O"][k:k + 24]).any():
                st["senza_ore"] += 1
                continue
            soglia = lim * (1 - lato * SEVERO) if severo else lim
            with np.errstate(invalid="ignore"):
                hit = np.flatnonzero(d["L"][k:k + 24] < soglia if lato > 0 else d["H"][k:k + 24] > soglia)
            if len(hit):
                per_ora.setdefault(int(hit[0]), []).append((-float(S["vm"][i, j]), -lato, j, lato, lim))
                pend[(j, lato)] = True
        cancellati = False
        for h in range(24):
            t = t_giorno + h
            # funding dell'istante t (posizioni entrate in un'ora precedente)
            for j, p in aperte.items():
                d = ore[j]
                dd = (t - 1) // 24                                        # l'ora che finisce in t appartiene a quel giorno
                if stim[dd - t0, j]:
                    amm = p["lato"] * p["q"] * prezzo(j, t) * float(pan["funding"][dd - t0, j]) / 24
                    st["ore_funding_stimato"] += 1
                elif t in d["reg"]:
                    amm = p["lato"] * p["q"] * prezzo(j, t) * d["reg"][t]
                else:
                    continue
                if severo:
                    amm = max(amm, 0.0)
                cassa -= amm
                p["fund"] += amm
                cont["funding"] += amm
            for j in [j for j, p in aperte.items() if p["fine"] <= t]:
                d = ore[j]
                if np.isfinite(d["O"][t - d["h0"]]):
                    chiudi(j, t, float(d["O"][t - d["h0"]]), "tempo", cont)
                else:                                                     # L: senza candela, ultima chiusura disponibile
                    st["uscite_senza_candela"] += 1
                    chiudi(j, t, float(d["CF"][t - d["h0"]]), "ultima_chiusura", cont)
            for _, _, j, lato, lim in sorted(per_ora.get(h, [])):
                if cancellati or len(aperte) >= POSTI:
                    cancellati = True
                    st["cancellati_20"] += 1
                    continue
                if j in aperte:                                           # L: una entrata per moneta; stessa ora: vince l'acquisto
                    st["due_lati_stessa_ora"] += int(aperte[j]["h"] == t)
                    continue
                d = ore[j]
                o = d["O"][t - d["h0"]]
                px = lim                                                   # chiuso: sempre il prezzo dell'ordine
                oltre = bool(o < lim if lato > 0 else o > lim)             # si conta soltanto
                f = filtri.get(str(nomi[j]).split(sc.SUFFISSO_VECCHIO)[0], SENZA_FILTRO)
                q = E00 / POSTI / lim                                     # L: quantita' fissata alle 00:00 al prezzo dell'ordine
                if f["passo"] > 0:
                    q = math.floor(q / f["passo"] + 1e-9) * f["passo"]
                if q <= 0 or q < f["quantita_minima"] or q * lim < f["valore_minimo"] - 1e-9:
                    st["sotto_minimo"] += 1
                    continue
                if sum(p["q"] * p["px"] for p in aperte.values()) + q * px > E00 * (1 + 1e-9):
                    st["tetto_lordo"] += 1
                    continue
                if oltre:
                    st["apertura_gia_oltre_" + ("acquisti" if lato > 0 else "vendite")] += 1
                c_in = q * px * MAKER
                cassa -= c_in
                cont["spese"] += c_in
                aperte[j] = {"lato": lato, "q": q, "px": px, "h": t, "fine": t + TENUTA, "c_in": c_in, "fund": 0.0,
                             "M": float(S["M"][i, j]), "ultimo": px}
                if len(aperte) >= POSTI:
                    cancellati = True
            if variante == "B":
                for j in [j for j, p in aperte.items() if p["h"] < t]:
                    d = ore[j]
                    if d["H"][t - d["h0"]] > aperte[j]["M"]:              # L: al livello anche se l'ora apre gia' sopra
                        chiudi(j, t, aperte[j]["M"], "livello", cont)
            if g == ultimo and h == 23:                                   # L: chiusura forzata a fine sviluppo
                for j in list(aperte):
                    chiudi(j, t, float(ore[j]["CF"][t - ore[j]["h0"]]), "fine_periodo", cont)
            val = 0.0
            for j, p in aperte.items():
                c = ore[j]["CF"][t - ore[j]["h0"]]
                p["ultimo"] = float(c) if np.isfinite(c) else p["px"]
                val += p["lato"] * p["q"] * (p["ultimo"] - p["px"])
            E = cassa + val
            E_ore.append(E)
            if aperte:
                lordo_max = max(lordo_max, sum(p["q"] * p["ultimo"] for p in aperte.values()) / E)
        lordo = cont["realizzato"] + val - valore0
        giorni.append({"giorno": g, "netto": E / E00 - 1, "lordo": lordo / E00, "spese": cont["spese"] / E00,
                       "funding": cont["funding"] / E00, "capitale": E, "posizioni": len(aperte)})
        E00 = E
    st["lordo_massimo_sul_conto"] = lordo_max
    return {"giorni": pd.DataFrame(giorni).set_index("giorno"), "operazioni": pd.DataFrame(ops), "conti": st, "E_ore": np.array(E_ore)}


# ---------------------------------------------------------------- misure
def settimanale(giorni: pd.DataFrame) -> pd.Series:
    x = giorni["netto"]
    x = x[(x.index >= SETT_DA) & (x.index <= SETT_A)]
    return (1 + x).groupby(((x.index.to_numpy() + 3) // 7) * 7 - 3).prod() - 1


def discesa(e: np.ndarray) -> float:
    e = np.concatenate([[CAPITALE], e])
    return float((e / np.maximum.accumulate(e) - 1).min())


def misure(r: dict) -> dict:
    d, o = r["giorni"], r["operazioni"]
    a = anno(d.index)

    def blocco(x, y):
        out = {"netto_somma": float(x["netto"].sum()), "netto_composto": float(np.prod(1 + x["netto"]) - 1),
               **{k: float(x[k].sum()) for k in ("lordo", "spese", "funding")}, "entrate": int(len(y))}
        if len(y):
            v, p = y["netto"][y["netto"] > 0], y["netto"][y["netto"] <= 0]
            out |= {"durata_media_ore": float((y["ora_uscita"] - y["ora_entrata"]).mean()), "quota_vinte": float(len(v) / len(y)),
                    "vincita_media": float(v.mean()) if len(v) else 0.0, "perdita_media": float(p.mean()) if len(p) else 0.0,
                    "uscite": {k: int(n) for k, n in y["tipo"].value_counts().items()},
                    "acquisti": int((y["lato"] > 0).sum()), "vendite": int((y["lato"] < 0).sum()),
                    "costo_medio": float(y["spese"].mean()), "peggiori": y.nsmallest(5, "netto")[["moneta", "ora_entrata", "netto"]].to_dict("records")}
        return out

    ao = anno(o["ora_entrata"] // 24) if len(o) else np.array([])
    tot = float(d["netto"].sum())
    e = d["capitale"].to_numpy()
    s = d["netto"].std(ddof=1)
    return {"totale": blocco(d, o) | {"sharpe_365": float(d["netto"].mean() / s * math.sqrt(365)) if s > 0 else 0.0,
                                      "discesa_giornaliera": discesa(e), "discesa_oraria": discesa(r["E_ore"]),
                                      "capitale_finale": float(e[-1]),
                                      "quota_primi_10_giorni": float(d["netto"].nlargest(10).sum() / tot) if tot > 0 else None},
            "per_anno": {int(y): blocco(d[a == y], o[ao == y] if len(o) else o) for y in np.unique(a)}, "conti": r["conti"]}


# ---------------------------------------------------------------- dati inventati
def inventati(seme: int = SEME):
    rng = np.random.default_rng(seme)
    T, N = 200, 50
    t0, primo, ultimo = PRIMO - 60, PRIMO, PRIMO + 120
    h0 = t0 * 24
    pan = {"t0": t0, "simboli": [f"M{j:02d}USDT" for j in range(N)], "funding": np.zeros((T, N)), "funding_stimato": np.zeros((T, N), bool)}
    P = {k: np.full((T, N), np.nan) for k in ("open", "high", "low", "close", "quote_volume")}
    ore = {}
    for j in range(N):
        c = 10 * np.exp(np.cumsum(rng.normal(0, 0.012, T * 24)))
        o = np.concatenate([[10.0], c[:-1]])
        hi, lo = np.maximum(o, c) * (1 + abs(rng.normal(0, 0.004, T * 24))), np.minimum(o, c) * (1 - abs(rng.normal(0, 0.004, T * 24)))
        a = np.column_stack([o, hi, lo, c])
        P["open"][:, j], P["high"][:, j] = o[::24], hi.reshape(T, 24).max(1)
        P["low"][:, j], P["close"][:, j] = lo.reshape(T, 24).min(1), c[23::24]
        P["quote_volume"][:, j] = 1e6 * (N - j)
        ore[j] = prepara_ore(a, h0, {h: 0.0001 for h in range(h0, h0 + T * 24, 8)})
    return pan | P, ore, primo, ultimo


def prova_inventata() -> None:
    pan, ore, primo, ultimo = inventati()
    S = segnale(pan)
    # niente sguardo in avanti: cambiare i giorni da t in poi non cambia M, X e l'universo di t
    t = 100
    p2 = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in pan.items()}
    for k in ("high", "low", "quote_volume"):
        p2[k][t:] *= 3
    S2 = segnale(p2)
    for k in ("M", "X", "U"):
        assert np.array_equal(S[k][t], S2[k][t], equal_nan=True), k
    j = int(np.flatnonzero(S["compra"][t] | S["U"][t])[0])
    assert S["M"][t, j] == pan["low"][t - 20:t, j].min()
    for v in VARIANTI:
        r = simula(pan, S, ore, {}, v, primo=primo, ultimo=ultimo)
        d, o, m = r["giorni"], r["operazioni"], misure(r)
        assert len(o) > 20 and np.allclose(d["netto"], d["lordo"] - d["spese"] - d["funding"], atol=1e-12), v
        assert int((o["ora_uscita"] - o["ora_entrata"]).max()) <= TENUTA and (o["ora_uscita"] > o["ora_entrata"])[o["tipo"] != "fine_periodo"].all()
        assert not o.duplicated(["moneta", "ora_entrata"]).any()
        assert (o["lato"] > 0).all() == (v != "C")
        assert ("livello" in set(o["tipo"])) == (v == "B")
        assert r["conti"]["apertura_gia_oltre_acquisti"] == 0 or len(acq)
        aperte = max(int(((o["ora_entrata"] <= h) & (o["ora_uscita"] > h)).sum()) for h in o["ora_entrata"])
        assert aperte <= POSTI
        acq = o[o["lato"] > 0]
        lim = S["pc"][acq["ora_entrata"].to_numpy() // 24 - pan["t0"], [pan["simboli"].index(s) for s in acq["moneta"]]]
        assert np.array_equal(acq["entrata"].to_numpy(), lim)
        ven = o[o["lato"] < 0]
        assert np.array_equal(ven["entrata"].to_numpy(), S["pv"][ven["ora_entrata"].to_numpy() // 24 - pan["t0"], [pan["simboli"].index(s) for s in ven["moneta"]]])
        sev = simula(pan, S, ore, {}, v, severo=True, primo=primo, ultimo=ultimo)
        assert (sev["operazioni"]["funding"] >= 0).all() and settimanale(d).size > 10 and m["totale"]["entrate"] == len(o)
    buco = {j: dict(d) for j, d in ore.items()}
    r = simula(pan, S, ore, {}, "A", primo=primo, ultimo=ultimo)
    x = r["operazioni"].iloc[0]
    j, k = pan["simboli"].index(x["moneta"]), int(x["ora_entrata"]) - ore[0]["h0"]
    buco[j]["O"] = ore[j]["O"].copy()
    buco[j]["O"][k] = x["entrata"] * 0.9
    r2 = simula(pan, S, buco, {}, "A", primo=primo, ultimo=ultimo)
    assert r2["operazioni"].iloc[0]["entrata"] == x["entrata"] and r2["conti"]["apertura_gia_oltre_acquisti"] == r["conti"]["apertura_gia_oltre_acquisti"] + 1
    print("prove su dati inventati: tutte superate")


# ---------------------------------------------------------------- cancello e calcolo
def commit() -> str:
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()


def dati_veri():
    pan = vault.pannello_sviluppo()
    S = segnale(pan)
    g = int(pan["t0"]) + np.arange(len(pan["open"]))
    assert g.max() <= ULTIMO
    cols = np.flatnonzero((S["compra"] | S["vende"])[g >= PRIMO].any(0))
    return pan, S, carica_ore(pan, cols)


def cancello() -> None:
    """Solo conteggi: dal pannello giornaliero (come nelle regole) e la prima ora di riempimento. Nessun prezzo di uscita."""
    pan, S, ore = dati_veri()
    c = conta_giornaliera(pan, S)
    t0 = int(pan["t0"])
    orari = {}
    for a in (2021, 2022, 2023, 2024):
        giorni = [g for g in range(PRIMO, ULTIMO + 1) if anno([g])[0] == a]
        x = {"acquisti": 0, "vendite": 0, "discordi_acquisti": 0, "senza_ore": 0, "A_con_posti": 0, "sotto_minimo_btc": 0}
        for g in giorni:
            i = g - t0
            for lato, chiave, pk, campo in ((1, "compra", "pc", "low"), (-1, "vende", "pv", "high")):
                for j in np.flatnonzero(S[chiave][i]):
                    d = ore[int(j)]
                    k = g * 24 - d["h0"]
                    with np.errstate(invalid="ignore"):
                        si = bool((d["L"][k:k + 24] < S[pk][i, j]).any() if lato > 0 else (d["H"][k:k + 24] > S[pk][i, j]).any())
                        gio = bool(pan[campo][i, j] < S[pk][i, j] if lato > 0 else pan[campo][i, j] > S[pk][i, j])
                    x["acquisti" if lato > 0 else "vendite"] += si
                    if lato > 0:
                        x["discordi_acquisti"] += si != gio
                        x["senza_ore"] += not np.isfinite(d["O"][k:k + 24]).any()
        orari[a] = x
    # entrate di A con posti, moneta gia' in posizione e tenuta di 24 ore: solo orari, nessun prezzo di uscita
    fine: dict = {}
    for g in range(PRIMO, ULTIMO + 1):
        i, a, t = g - t0, int(anno([g])[0]), g * 24
        per = {}
        for j in np.flatnonzero(S["compra"][i]):
            j = int(j)
            if fine.get(j, 0) > t:
                continue
            d = ore[j]
            with np.errstate(invalid="ignore"):
                hit = np.flatnonzero(d["L"][t - d["h0"]:t - d["h0"] + 24] < S["pc"][i, j])
            if len(hit):
                per.setdefault(int(hit[0]), []).append((-S["vm"][i, j], j))
        stop = False
        for h in range(24):
            for _, j in sorted(per.get(h, [])):
                if stop or sum(1 for f in fine.values() if f > t + h) >= POSTI:
                    stop = True
                    continue
                fine[j] = t + h + TENUTA
                orari[a]["A_con_posti"] += 1
                orari[a]["sotto_minimo_btc"] += str(pan["simboli"][j]) == "BTCUSDT"
    RIS.mkdir(exist_ok=True)
    (RIS / "cancello.json").write_text(json.dumps({"commit": commit(), "giornaliero": c, "orario": orari}, indent=1))
    for lato in c:
        for k in ("riempiti", "giorni", "monete", "giorni_con_20"):
            print(lato, k, [c[lato][a][k] for a in c[lato]])
    for k in orari[2021]:
        print("orario", k, [orari[a][k] for a in orari])


def calcolo(completa: bool = False) -> None:
    """``completa``: dopo l'interruzione del primo giro (limite di tempo durante C): A e B, gia' registrate, si rifanno identiche solo per le
    misure (controllo contro i file salvati, niente esame ne' registro); C si calcola e si registra."""
    from research.programma6 import asticella as ast
    if "Chiuso prima del calcolo" not in REGOLE.read_text():
        raise SystemExit("le ambiguita' non sono chiuse nel file di regole: nessun rendimento")
    assert not subprocess.run(["git", "status", "--short", "--", str(REGOLE)], capture_output=True, text=True, cwd=QUI).stdout.strip(), "regole non salvate"
    cm = commit()
    filtri = json.loads(FILTRI.read_text())["vero"]
    pan, S, ore = dati_veri()
    RIS.mkdir(exist_ok=True)
    tutto = {}
    for v in VARIANTI:
        par = {"variante": v, "scarto_oltre_livello": 0.01, "giorni_livello": 20, "eta_minima": 4, "tenuta_ore": TENUTA, "posti": POSTI,
               "universo": N_UNI}
        try:
            r = simula(pan, S, ore, filtri, v)
            sev = simula(pan, S, ore, filtri, v, severo=True)
            if completa and v != "C":
                prima = pd.read_csv(RIS / f"giorni_{v}.csv.gz", index_col=0)
                assert np.allclose(prima["netto"], r["giorni"]["netto"], atol=1e-12, rtol=0), "A e B non identiche al primo giro"
                reg = pd.read_csv(prove.CARTELLA / f"{ID}.csv")
                m1 = json.loads(reg[reg["id_variante"] == v].iloc[-1]["misure"])
                tutto[v] = {"esame": {k: m1[k] for k in ("t", "probabilita")}, "misure": misure(r), "severo": misure(sev)}
                continue
            vault.controlla_serie(r["giorni"]["netto"], "giorni")
            w = settimanale(r["giorni"])
            vault.controlla_serie(w, "settimane")
            r["giorni"].to_csv(RIS / f"giorni_{v}.csv.gz")
            r["operazioni"].assign(giorno_uscita=r["operazioni"]["ora_uscita"] // 24).set_index("giorno_uscita").to_csv(RIS / f"operazioni_{v}.csv.gz")     # il giorno davanti: `tests/test_vault.py` controlla che non si vada oltre il 2024
            w.rename("netto").to_csv(RIS / f"settimane_{v}.csv.gz")
            with contextlib.redirect_stdout(io.StringIO()):                                       # niente di altre serie a schermo
                e = ast.esame({f"343 {v}": w}, [f"343 {v}"])["candidate"][f"343 {v}"]["in_vigore"]   # solo «in_vigore»
            ms = misure(r)
            tutto[v] = {"esame": e, "misure": ms, "severo": misure(sev)}
            prove.registra(ID, v, par, SCALA, len(r["operazioni"]), {**ms["totale"], "t": e["t"], "probabilita": e["probabilita"]},
                           e["esito"], seme=SEME, commit=cm)
            print(v, e["esito"], "t", round(e["t"], 2), "p", round(e["probabilita"], 3), {a: round(x, 3) for a, x in e["per_anno"].items()},
                  "entrate", len(r["operazioni"]))
        except Exception as ex:
            prove.registra(ID, v, par, SCALA, 0, {}, "errore", note=repr(ex)[:200], seme=SEME, commit=cm)
            raise
    (RIS / "risultati.json").write_text(json.dumps(tutto, indent=1, default=float))


if __name__ == "__main__":
    {"prove": prova_inventata, "cancello": cancello, "calcolo": calcolo, "completa": lambda: calcolo(True)}[sys.argv[1]]()
