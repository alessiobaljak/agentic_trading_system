"""Prova 338 (TRECENTOTRENTOTTESIMA.md, commit delle regole + «Chiuso prima del calcolo»): in F5 con la tendenza il peso delle vendute che salgono passa a Bitcoin ed Ether venduti (A: solo
quando le vendute in discesa sono meno di 5; B: sempre; C: prima altre monete in discesa). Motore orario delle 302/296/257 importato e non modificato. Solo il periodo di sviluppo.

Uso (dalla radice del repo):  python3 -W ignore -m research.programma7.trecentotrentottesima
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentonovantaseiesima as d296
from research.programma7 import duecentosettantacinquesima as d275
from research.programma7 import duecentosettantottesima as d278
from research.programma7 import duecentottantaduesima as d282
from research.programma7 import pannello_pieno
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentotrentottesima"
ID = "trecentotrentottesima"
SEME = 338
MM = 1.5
GIRI = 100
SCADENZA = None  # impostata in main: oltre si fermano le estrazioni (minimo 60)
SCALA = "settimanale con candele a 1 ora, stop orario"
PERIODO = "2021-01-04..2024-12-29"
VAR = ("A", "B", "C")
ORIG = ("F5TB", "F5TL")
ANNI = (2021, 2022, 2023, 2024)
CLASSI = ("sotto -5%", "da -5% a 0", "da 0 a +5%", "sopra +5%")
FILTRI = QUI / "risultati_ottantaseiesima" / "filtri_binance_2026-11-06.json"

T0 = time.time()


def log(*a):
    print(f"[{time.time() - T0:6.0f}s]", *a, flush=True)


def settimane(E):
    e = np.concatenate([[1.0], E])
    return e[7::7] / e[:-7:7] - 1


# ---------------------------------------------------------------- i segnali e i pesi
def segnali(cx, ritardo: int = 0):
    """F5 (W), volatilita', funding dei 7 giorni, universo, tendenza. ritardo=1: tutto letto con un giorno in meno (fino al sabato)."""
    from research.programma6 import ottava as ot, sesta as se, terza as te, ventiquattresima as vq
    pan, ps = cx["pan"], cx["ps"]
    lun = ps["lunedi"] - pan["t0"]
    idx = np.maximum(lun - ritardo, 0)              # le righe prima del 2021 contano solo per lo stato della banda, come nel motore originale
    assert idx[cx["r0"] - 1] >= 30
    if ritardo:
        U = np.zeros_like(ps["U"])
        for k, m in enumerate(idx):
            U[k] = te.universo_lunedi(pan, int(m), 0, te.N_UNIVERSO)[0]
    else:
        U = ps["U"]
    sig = ot.sigma_30(pan, idx)
    S = se.funding_7(pan, idx)
    W = vq.pesi_banda(np.where(np.isfinite(sig), -S, np.nan), U, sig)
    if not ritardo:
        assert np.array_equal(W, cx["W5"])
    T = d278.tendenze278(pan, idx)["T1"]
    return {"W": W, "sig": sig, "S": S, "U": U, "T": T, "nomi": list(pan["simboli"])}


def originali(g):
    WT = d275.pesi_sm(g["W"], g["sig"], g["T"], "s")[0]
    pre = {"F5TB": WT, "F5TL": np.where(g["W"] > 0, WT, g["W"])}
    return {"F5": g["W"]} | {k: d282.tetto(v, 0.5)[0] for k, v in pre.items()}, pre


def candidati(g, k):
    u = g["U"][k] & np.isfinite(g["sig"][k]) & (g["sig"][k] > 0) & np.isfinite(g["S"][k])
    if not u.any():
        return []
    med = np.median(g["S"][k][u])
    c = np.flatnonzero(u & (g["W"][k] == 0) & (g["T"][k] < 0) & (g["S"][k] > med))
    return sorted(c.tolist(), key=lambda j: (-g["S"][k, j], g["nomi"][j]))


def tetto_riga(x, hedge, n_tetti):
    """x = pesi di capitale di una settimana. 50% per moneta (eccesso ridato allo stesso lato), 90% per Bitcoin ed Ether (eccesso in contanti)."""
    out = x.copy()
    cont = 0.0
    c = np.full(len(x), 0.5)
    c[list(hedge)] = 0.9
    for j in hedge:
        if abs(out[j]) > 0.9 + 1e-12:
            cont += abs(out[j]) - 0.9
            out[j] = math.copysign(0.9, out[j])
            n_tetti["scatti_90"] += 1
    for sel in (out > 0, out < 0):
        i = np.flatnonzero(sel)
        if not len(i):
            continue
        s = np.sign(out[i[0]])
        a = np.abs(out[i])
        tot = a.sum()
        fermo = np.zeros(len(i), bool)
        for _ in range(len(i) + 1):
            sopra = (a > c[i] + 1e-12) & ~fermo
            if not sopra.any():
                break
            ecc = float((a[sopra] - c[i][sopra]).sum())
            a[sopra] = c[i][sopra]
            fermo |= sopra
            libere = ~fermo
            if not libere.any() or a[libere].sum() <= 0:
                break
            a[libere] += ecc * a[libere] / a[libere].sum()
        out[i] = s * a
        cont += float(tot - a.sum())
    n_tetti["contanti"] += cont
    return out


def muovi(g, fin_tb, pre_tb, k, spostate, rimpiazzo=False, contanti=False):
    """La riga k (scala W5) con il peso delle vendute `spostate` portato su Bitcoin ed Ether (o in contanti). Restituisce (riga, pre-tetto senza
    netto, info)."""
    W = g["W"][k]
    nomi = g["nomi"]
    btc, eth = nomi.index("BTCUSDT"), nomi.index("ETHUSDT")
    comprato = np.where(pre_tb[k] > 0, pre_tb[k], 0.0)
    venduto = np.where(W < 0, W, 0.0)
    q = float(-venduto[spostate].sum())
    venduto[spostate] = 0.0
    n, m = len(spostate), 0
    if rimpiazzo:
        c = candidati(g, k)[:n]
        m = len(c)
        if m:
            inv = 1.0 / g["sig"][k, c]
            venduto[c] -= q * m / n * inv / inv.sum()
    hedge = np.zeros(len(W))
    resto = q * (n - m) / n if n else 0.0
    if not contanti:
        hedge[btc] -= resto / 2
        hedge[eth] -= resto / 2
    somma = float(-(venduto + hedge).sum())
    netto = comprato + venduto + hedge
    return netto, somma, {"q": q, "n": n, "m": m, "hedge": hedge}


def variante(g, fin, pre, v, contanti=False, scelte=None):
    """I pesi (scala W5, dopo il tetto) della variante v. scelte: {k: indici delle vendute da spostare} per i riferimenti a caso."""
    W, T = g["W"], g["T"]
    out = fin["F5TB"].copy()
    info = {"tocco": np.zeros(len(W), bool), "hedge": np.zeros_like(W), "rimpiazzate": np.zeros(len(W)), "q": np.zeros(len(W)), "somma": np.full(len(W), np.nan)}
    tetti = {"scatti_90": 0, "contanti": 0.0}
    btc, eth = g["nomi"].index("BTCUSDT"), g["nomi"].index("ETHUSDT")
    for k in range(len(W)):
        if scelte is None:
            contro = np.flatnonzero((W[k] < 0) & (T[k] > 0))
            accordo = int(((W[k] < 0) & (T[k] <= 0)).sum())
            if not len(contro) or (v == "A" and accordo >= 5):
                continue
        else:
            contro = scelte.get(k)
            if contro is None or not len(contro):
                continue
        netto, somma, i = muovi(g, fin["F5TB"], pre["F5TB"], k, contro, rimpiazzo=(v == "C" and scelte is None), contanti=contanti)
        x = tetto_riga(netto * MM, (btc, eth), tetti)
        out[k] = x / MM
        info["tocco"][k] = True
        info["hedge"][k] = i["hedge"]
        info["rimpiazzate"][k] = i["m"]
        info["q"][k] = i["q"]
        info["somma"][k] = somma if not contanti else somma + i["q"] * (i["n"] - i["m"]) / i["n"]
    info["tetti"] = tetti
    return out, info


# ---------------------------------------------------------------- il conto
def corri(cx, W):
    s, m, rg = d296.corsa(cx, "lunedi", W)
    wk = settimane(s["E"])
    lun = cx["ps"]["lunedi"][cx["r0"]:cx["r0"] + 208].astype(np.int64)
    vault.controlla_serie(pd.Series(wk, index=lun), "settimane")
    m["cagr"] = float(s["E"][-1] ** 0.25 - 1)
    m["giorni_sotto_-4,5%"] = int((rg <= -0.045).sum())
    return {"s": s, "m": m, "rg": rg, "wk": wk, "W": W}


def arrotonda(cx, W, run, filtri, mancanti):
    """I pesi del lunedi' con i minimi veri, per un conto che parte da 1.000 USDT e segue il capitale di `run`."""
    pan, ps, r0 = cx["pan"], cx["ps"], cx["r0"]
    nomi = list(pan["simboli"])
    O = np.asarray(pan["open"], float)
    lun = ps["lunedi"] - pan["t0"]
    lung = ps["lunedi"][r0:r0 + 208]
    R = np.nan_to_num(ps["R"])
    E, wk = run["s"]["E"], run["wk"]
    out = W.copy()
    out[:r0] = 0.0
    fermo, azzera = set(), set()
    for e in run["s"]["eventi"]:
        k = int(np.searchsorted(lung, e["giorno"], side="right") - 1)
        azzera.add(k)
        fermo |= set(range(k + 1, min(int(e["riparte_periodo"]), 208)))
    held = np.zeros(W.shape[1])
    st = {"posizioni_volute": 0, "posizioni_non_aperte": 0, "ordini_voluti": 0, "ordini_saltati": 0, "valore_voluto": 0.0, "valore_saltato": 0.0}
    for k in range(208):
        r = r0 + k
        if k in fermo:
            held[:] = 0.0
            continue
        cap = 1000.0 * (E[7 * k - 1] if k else 1.0)
        x = W[r] * MM
        w = x.copy()
        for j in np.flatnonzero((np.abs(x) > 0) | (np.abs(held) > 0)):
            if x[j] == 0:
                continue
            dv = (x[j] - held[j]) * cap
            prezzo = O[lun[r], j]
            if abs(dv) < 1e-9 or not np.isfinite(prezzo):
                continue
            f = filtri.get(nomi[j])
            if f is None:
                mancanti.add(nomi[j])
                f = {"passo": 0.0, "quantita_minima": 0.0, "valore_minimo": 5.0}
            q = abs(dv) / prezzo
            if f["passo"] > 0:
                q = math.floor(q / f["passo"] + 1e-9) * f["passo"]
            st["ordini_voluti"] += 1
            st["valore_voluto"] += abs(dv)
            if q < f["quantita_minima"] or q * prezzo < f["valore_minimo"] or q <= 0:
                w[j] = held[j]
                st["ordini_saltati"] += 1
                st["valore_saltato"] += abs(dv)
                if held[j] == 0:
                    st["posizioni_non_aperte"] += 1
            else:
                w[j] = held[j] + math.copysign(q * prezzo / cap, dv)
        st["posizioni_volute"] += int((x != 0).sum())
        out[r] = w / MM
        held = np.zeros_like(held) if k in azzera else w * (1 + R[r]) / (1 + wk[k])
    return out, st


def mille(cx, W, base, filtri, mancanti):
    run = base
    for it in range(1, 9):
        Wa, st = arrotonda(cx, W, run, filtri, mancanti)
        nuovo = corri(cx, Wa)
        scarto = float(np.abs(nuovo["s"]["E"] / run["s"]["E"] - 1).max()) if it > 1 else 1.0
        run = nuovo
        if scarto < 1e-3:
            break
    run["ordini"] = st | {"giri_di_calcolo": it, "scarto_ultimo_giro": scarto}
    return run


def leva_uguale(cx, W, bersaglio, piena):
    """Bisezione (12 passi, 0,3-1) sulla leva dell'originale fino alla discesa `bersaglio` (entro 0,2 punti)."""
    lo, hi = 0.3, 1.0
    buoni = []
    for _ in range(12):
        f = (lo + hi) / 2
        r = corri(cx, W * f)
        dd = r["m"]["discesa_con_chiusure_orarie"]
        if dd >= bersaglio - 1e-12:
            buoni.append((f, r))
            lo = f
        else:
            hi = f
        if abs(dd - bersaglio) <= 0.002:
            buoni.append((f, r))
            break
    if not buoni:
        return None
    f, r = max(buoni, key=lambda a: a[0])
    return {"leva_rispetto_al_300%": f, "composto": r["m"]["rendimento_composto"], "sharpe": r["m"]["sharpe_365"], "discesa": r["m"]["discesa_con_chiusure_orarie"]}


# ---------------------------------------------------------------- i punti
def brutte(v, o):
    s = o["wk"] < -0.05
    return float(v["wk"][s].mean() - o["wk"][s].mean()), int(s.sum())


def p1(v, o):
    return brutte(v, o)[0] >= 0.01


def p2(v, o):
    a, b = v["m"], o["m"]
    return bool(a["cagr"] >= 0.9 * b["cagr"] and (a["rendimento_composto"] > b["rendimento_composto"] or
                                                  a["discesa_con_chiusure_orarie"] >= b["discesa_con_chiusure_orarie"] + 0.03))


def p3(v, o):
    a, b = v["m"], o["m"]
    return bool(a["sharpe_365"] >= b["sharpe_365"] and a["discesa_con_chiusure_orarie"] >= b["discesa_con_chiusure_orarie"])


def p4(v, o):
    a, b = v["m"]["per_anno_composto"], o["m"]["per_anno_composto"]
    bene = sum((a[y] >= 0.9 * b[y]) if b[y] > 0 else (a[y] >= b[y]) for y in ANNI)
    return bool(bene >= 3 and all(a[y] >= 0 for y in ANNI))


def data(g):
    return str(pd.Timestamp(int(g) * 86400, unit="s").date())


def scrivi_serie(cx, n, r, btc_eth=None):
    r0, giorni = cx["r0"], cx["giorni"]
    ps = cx["ps"]
    lun = ps["lunedi"][r0:r0 + 208].astype(np.int64)
    pd.DataFrame({"lunedi": lun, "netto": r["wk"]}).to_csv(RIS / f"settimane_{n}.csv.gz", index=False)
    pd.DataFrame({"giorno": giorni, "rendimento": r["rg"]}).to_csv(RIS / f"giorni_{n}.csv.gz", index=False)
    stop, fermi = {}, set()
    for e in r["s"]["eventi"]:
        k = int(np.searchsorted(lun, e["giorno"], side="right") - 1)
        stop[k] = int(e["giorno"])
        fermi |= set(range(k + 1, min(int(e["riparte_periodo"]), 208)))
    righe = []
    R, F = np.nan_to_num(ps["R"]), np.nan_to_num(ps["F"])
    for k in range(208):
        if k in fermi:
            continue
        for j in np.flatnonzero(r["W"][r0 + k]):
            w = float(r["W"][r0 + k, j] * MM)
            # per le settimane con lo stop il prezzo di uscita non e' salvato: rendimento e funding restano vuoti
            pieno = k not in stop
            righe.append((stop.get(k, int(lun[k]) + 7), int(lun[k]), cx["pan"]["simboli"][j], w, float(R[r0 + k, j]) if pieno else np.nan,
                          float(F[r0 + k, j]) if pieno else np.nan, bool(k in stop)))
    pd.DataFrame(righe, columns=["giorno_uscita", "giorno_entrata", "simbolo", "peso_sul_capitale", "rendimento_prezzo", "funding", "chiusa_da_stop"]).to_csv(
        RIS / f"operazioni_{n}.csv.gz", index=False)


def per_anno_conto(cx, W, hedge=None):
    """Conto senza stop, spese a mercato (terza.conto, come la 302): netto, lordo, spese, funding e lati per anno; parte di Bitcoin ed Ether."""
    from research.programma6 import terza as te
    r0 = cx["r0"]
    d = te.conto(W[:r0 + 208] * MM, cx["ctx5"]["R"][:r0 + 208], cx["ctx5"]["F"][:r0 + 208], cx["costo"]).iloc[r0:].reset_index(drop=True)
    anno = pd.to_datetime(cx["ps"]["lunedi"][r0:r0 + 208] * 86400, unit="s").year.to_numpy()
    out = {}
    for y in ANNI:
        s = anno == y
        o = {c: float(d[c].to_numpy()[s].sum()) for c in ("netto", "lordo", "spese", "funding", "long", "short")}
        if hedge is not None:
            h = hedge[r0:r0 + 208] * MM
            R, F = np.nan_to_num(cx["ps"]["R"][r0:r0 + 208]), np.nan_to_num(cx["ps"]["F"][r0:r0 + 208])
            o["bitcoin_ether_aggiunti_lordo_meno_funding"] = float((h[s] * (R[s] - F[s])).sum())
        out[int(y)] = o
    return out


def main() -> int:
    from research.programma6 import asticella as ast, terza as te
    RIS.mkdir(parents=True, exist_ok=True)
    cm = d275.commit()
    limite = pd.Timestamp("2026-12-30 23:05:00", tz="UTC").timestamp()
    filtri = json.loads(FILTRI.read_text())["vero"]
    mancanti: set = set()

    def registra(idv, par, n, mis, esito, note=""):
        prove.registra(ID, idv, par, SCALA, n, mis, esito, note=note, seme=SEME, commit=cm)

    # ------------------------------------------------ 1. parita' sul pannello NON riempito
    cx = d296.contesto()
    g = segnali(cx)
    fin, pre = originali(g)
    par_serie = {}
    for n, f in (("F5TB", "F5TB"), ("F5TL", "SQ-C")):
        r = corri(cx, fin[n])
        sal = pd.read_csv(QUI / "risultati_trecentoduesima" / f"giorni_{f}.csv.gz")
        assert (sal["giorno"].to_numpy() == cx["giorni"]).all()
        par_serie[n] = float(abs(r["s"]["E"][-1] / sal["capitale_fine_giorno"].to_numpy()[-1] - 1))
    log("parita' serie 302 (capitale finale)", par_serie)

    # ------------------------------------------------ 2. pannello riempito, pesi, parita' dei pesi, conto dei pesi, cancello 0
    originale = vault.pannello_sviluppo
    vault.pannello_sviluppo = lambda: pannello_pieno.riempi(originale())
    try:
        cx = d296.contesto()
    finally:
        vault.pannello_sviluppo = originale
    r0 = cx["r0"]
    R = slice(r0, r0 + 208)
    g = segnali(cx)
    fin, pre = originali(g)
    from bot.portafoglio import f5
    nomi = g["nomi"]
    scarto = 0.0
    for k in range(r0, r0 + 208):
        nz = np.flatnonzero(g["W"][k])
        p0 = {nomi[i]: float(g["W"][k, i]) for i in nz}
        s = {nomi[i]: float(g["sig"][k, i]) for i in nz}
        t = {nomi[i]: int(g["T"][k, i]) for i in nz}
        for n, td in (("F5TB", t), ("F5TL", {a: b for a, b in t.items() if p0[a] > 0})):
            p = f5.tetto_per_moneta(f5.filtro_tendenza(p0, s, td, "s")[0], 0.5, MM)[0]
            v = np.zeros(len(nomi))
            for a, b in p.items():
                v[nomi.index(a)] = b
            scarto = max(scarto, float(np.abs(v - fin[n][k]).max()))
    var = {v: variante(g, fin, pre, v) for v in VAR}
    contro = ((g["W"] < 0) & (g["T"] > 0))
    anno = pd.to_datetime(cx["ps"]["lunedi"][R] * 86400, unit="s").year.to_numpy()
    canc, conto_pesi = {}, {}
    for v in VAR:
        W, i = var[v]
        t = i["tocco"][R]
        per = {int(y): int(t[anno == y].sum()) for y in ANNI}
        canc[v] = {"lunedi": int(t.sum()), "per_anno": per, "monete_settimana_contro_spostate": int(contro[R][t].sum()),
                   "monete_settimana_rimpiazzate": int(i["rimpiazzate"][R].sum()), "scatti_tetto_90": int(i["tetti"]["scatti_90"]),
                   "contanti_da_tetti_somma": round(i["tetti"]["contanti"], 3),
                   "passa": bool(t.sum() >= 40 and min(per.values()) >= 8) if v == "A" else bool(t.sum() >= 100)}
        conto_pesi[v] = float(np.nanmax(np.abs(i["somma"][R][t] - 1))) if t.any() else 0.0
    uguali_a = float(np.abs(var["A"][0][R] - fin["F5TB"][R])[~var["A"][1]["tocco"][R]].max())
    par = {"pesi_contro_bot": scarto, "conto_pesi_lato_venduto": conto_pesi, "A_lunedi_non_toccati_contro_F5TB": uguali_a, "serie_302_capitale_finale": par_serie}
    ok = scarto <= 1e-12 and max(conto_pesi.values()) <= 1e-9 and uguali_a == 0 and max(par_serie.values()) <= 1e-3
    (RIS / "parita_cancello0.json").write_text(json.dumps({"parita": par, "cancello0": canc, "regge": bool(ok)}, indent=1))
    registra("controllo_parita", {"controllo": "pesi contro bot, conto dei pesi, A non toccati, serie 302", "soglie": [1e-12, 1e-9, 0, 0.001]}, 208, par,
             "regge" if ok else "NON regge", "controllo, non variante")
    log("parita'", par, "regge", ok)
    log("cancello 0", {v: (c["lunedi"], c["per_anno"], c["passa"]) for v, c in canc.items()})
    if not ok:
        return 1
    attive = [v for v in VAR if canc[v]["passa"]]

    # ------------------------------------------------ 3. originali e varianti
    run = {n: corri(cx, fin[n]) for n in ("F5", *ORIG)}
    for v in attive:
        run[v] = corri(cx, var[v][0])
    for n, r in run.items():
        scrivi_serie(cx, n, r)
        r["anni_conto"] = per_anno_conto(cx, r["W"], var[n][1]["hedge"] if n in var else None)
        r["peso_max"] = float(np.abs(r["W"][R] * MM).max())
    log("originali e varianti", {n: (round(r["m"]["rendimento_composto"], 2), round(r["m"]["sharpe_365"], 3), round(r["m"]["discesa_con_chiusure_orarie"], 3)) for n, r in run.items()})

    # ------------------------------------------------ 4. un giorno di ritardo
    gd = segnali(cx, 1)
    find, pred = originali(gd)
    rd = {n: corri(cx, find[n]) for n in ORIG}
    for v in attive:
        rd[v] = corri(cx, variante(gd, find, pred, v)[0])
    log("ritardo", {n: (round(r["m"]["rendimento_composto"], 2), round(r["m"]["sharpe_365"], 3), round(r["m"]["discesa_con_chiusure_orarie"], 3)) for n, r in rd.items()})

    # ------------------------------------------------ 5. conto da 1.000 USDT
    rm = {n: mille(cx, run[n]["W"], run[n], filtri, mancanti) for n in (*ORIG, *attive)}
    for n, r in rm.items():
        pd.DataFrame({"giorno": cx["giorni"], "rendimento": r["rg"], "usdt": 1000 * r["s"]["E"]}).to_csv(RIS / f"mille_{n}.csv.gz", index=False)
    log("mille", {n: (round(1000 * float(r["s"]["E"][-1])), round(r["m"]["sharpe_365"], 3), round(r["m"]["discesa_con_chiusure_orarie"], 3), r["ordini"]["ordini_saltati"]) for n, r in rm.items()})

    # ------------------------------------------------ 6. contanti e R-leva
    cont = {v: corri(cx, variante(g, fin, pre, v, contanti=True)[0]) for v in attive}
    leva = {}
    for v in attive:
        for o in ORIG if v != "A" else ("F5TB",):
            dv, do = run[v]["m"]["discesa_con_chiusure_orarie"], run[o]["m"]["discesa_con_chiusure_orarie"]
            leva[f"{v}_vs_{o}"] = leva_uguale(cx, fin[o], dv, run[o]) if dv >= do else "non serve: la variante scende piu' dell'originale"
    log("contanti", {v: (round(r["m"]["rendimento_composto"], 2), round(r["m"]["sharpe_365"], 3), round(r["m"]["discesa_con_chiusure_orarie"], 3)) for v, r in cont.items()})
    log("leva", leva)

    # ------------------------------------------------ 7. estrazioni a caso (R-settimane e R-monete alternate)
    rng_s, rng_m = np.random.default_rng([SEME, 1]), np.random.default_rng([SEME, 2])
    W, T = g["W"], g["T"]
    n_contro = contro.sum(axis=1)
    attivi_a = var["A"][1]["tocco"]
    ks = np.arange(r0, r0 + 208)
    caso = {"R-settimane": [], "R-monete": []}
    for it in range(GIRI):
        scelte = {}
        for y in ANNI:
            pool = ks[(anno == y) & (n_contro[R] > 0)]
            for k in rng_s.choice(pool, int(attivi_a[R][anno == y].sum()), replace=False):
                scelte[int(k)] = np.flatnonzero(contro[k])
        r = corri(cx, variante(g, fin, pre, "A", scelte=scelte)[0])
        caso["R-settimane"].append({"sharpe": r["m"]["sharpe_365"], "composto": r["m"]["rendimento_composto"], "discesa": r["m"]["discesa_con_chiusure_orarie"]})
        scelte = {k: np.sort(rng_m.choice(np.flatnonzero(W[k] < 0), int(n_contro[k]), replace=False)) for k in range(len(W)) if n_contro[k]}
        r = corri(cx, variante(g, fin, pre, "B", scelte=scelte)[0])
        caso["R-monete"].append({"sharpe": r["m"]["sharpe_365"], "composto": r["m"]["rendimento_composto"], "discesa": r["m"]["discesa_con_chiusure_orarie"]})
        if it % 20 == 19:
            log("estrazioni", it + 1)
        if it >= 59 and time.time() > limite:
            break
    caso_r = {k: {"estrazioni": len(x)} | {f"{c}_{p}": float(np.percentile([a[c] for a in x], p)) for c in ("sharpe", "composto", "discesa") for p in (50, 90)} for k, x in caso.items()}
    pd.concat({k: pd.DataFrame(x) for k, x in caso.items()}).to_csv(RIS / "estrazioni.csv")

    # ------------------------------------------------ 8. esame, punti, tabelle
    lun = cx["ps"]["lunedi"][R].astype(np.int64)
    nuove = {f"{v}_338": pd.Series(run[v]["wk"], index=lun) for v in attive}
    cand = {f"{v}_338": {**te.numeri_settimana(nuove[f"{v}_338"]), "annuo": run[v]["m"]["rendimento_composto"], "per_anno": run[v]["m"]["per_anno_composto"]} for v in attive}
    ex = ast.esame(nuove, cand)
    punti = {}
    for v in attive:
        rif = "R-settimane" if v == "A" else "R-monete"
        sh = [a["sharpe"] for a in caso[rif]]
        e = ex["candidate"][f"{v}_338"]["in_vigore"]
        for o in ORIG if v != "A" else ("F5TB",):
            lv = leva[f"{v}_vs_{o}"]
            sopra_leva = bool(run[v]["m"]["rendimento_composto"] > lv["composto"]) if isinstance(lv, dict) else None     # None: il riferimento non serve (la variante scende di piu')
            p = {"p1": p1(run[v], run[o]), "p2": p2(run[v], run[o]), "p3": p3(run[v], run[o]), "p4": p4(run[v], run[o]),
                 "p5": bool(run[v]["m"]["sharpe_365"] > np.percentile(sh, 90) and sopra_leva is not False), "p6": bool(p1(rd[v], rd[o]) and p3(rd[v], rd[o])),
                 "p7": bool(p2(rm[v], rm[o]) and p3(rm[v], rm[o])), "p8": bool(e["esito"] == "PROMETTENTE")}
            punti[f"{v}_vs_{o}"] = p | {"passa": all(p.values()), "brutte_differenza_media": brutte(run[v], run[o])[0], "settimane_brutte": brutte(run[v], run[o])[1],
                                        "brutte_con_ritardo": brutte(rd[v], rd[o])[0], "percentile_sharpe_nel_caso": float(np.mean(np.array(sh) < run[v]["m"]["sharpe_365"]) * 100),
                                        "sopra_R_leva": sopra_leva, "esame": e}
    classi = {}
    btc = nomi.index("BTCUSDT")
    rb = cx["ps"]["R"][R, btc]
    for o in ORIG:
        for base, x in (("originale", run[o]["wk"]), ("bitcoin", rb)):
            sel = [x < -0.05, (x >= -0.05) & (x < 0), (x >= 0) & (x <= 0.05), x > 0.05]
            classi[f"{o}_classi_{base}"] = {c: {"settimane": int(s.sum()), **{f"{n}_{q}": float(fun(run[n]["wk"][s])) for n in (o, *attive) for q, fun in (("media", np.mean), ("mediana", np.median))}}
                                            for c, s in zip(CLASSI, sel)}
    dieci = {}
    for v in attive:
        d = run[v]["wk"] - run["F5TB"]["wk"]
        dieci[v] = [{"lunedi": data(lun[k]), "btc": float(rb[k]), v: float(run[v]["wk"][k]), "F5TB": float(run["F5TB"]["wk"][k]), "differenza": float(d[k])}
                    for k in np.argsort(-np.abs(d))[:10]]

    def riass(r):
        return r["m"] | {k: r[k] for k in ("anni_conto", "peso_max", "ordini") if k in r} | {"stop": [(data(e["giorno"]), e["ora"]) for e in r["s"]["eventi"]]}

    out = {"commit": cm, "parita": par, "cancello0": canc, "misure": {n: riass(r) for n, r in run.items()}, "ritardo": {n: riass(r) for n, r in rd.items()},
           "mille": {n: riass(r) for n, r in rm.items()}, "contanti": {n: riass(r) for n, r in cont.items()}, "leva_uguale": leva, "caso": caso_r, "punti": punti,
           "classi": classi, "dieci_settimane": dieci, "simboli_senza_filtri": sorted(mancanti), "secondi": round(time.time() - T0)}
    (RIS / "riepilogo.json").write_text(json.dumps(out, indent=1, default=d275.conv))
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=d275.conv))
    for n in ORIG:
        registra(n, {"strategia": n, "m": MM, "periodo": PERIODO}, len(cx["giorni"]), run[n]["m"], "riferimento", "riferimento, non variante")
    for v in VAR:
        par_v = {"variante": v, "m": MM, "stop": 0.35, "periodo": PERIODO, "tetto": 0.5, "tetto_btc_eth": 0.9, "min_lato": 5}
        if v not in attive:
            registra(v, par_v, 0, canc[v], "ferma al cancello 0")
            continue
        mie = {k: x for k, x in punti.items() if k.startswith(v + "_")}
        registra(v, par_v, len(cx["giorni"]), run[v]["m"] | {"punti": mie}, "promettente" if mie[f"{v}_vs_F5TB"]["passa"] or any(x["passa"] for x in mie.values()) else "non promettente")
    for k, x in caso_r.items():
        registra(f"riferimento_{k}", {"riferimento": k, "estrazioni": x["estrazioni"]}, 208, x, "riferimento", "riferimento, non variante")

    for n, r in run.items():
        m = r["m"]
        log(f"{n:5s} comp {m['rendimento_composto']:+9.2f} anni " + " ".join(f"{m['per_anno_composto'][a]:+.2f}" for a in ANNI) +
            f" sh {m['sharpe_365']:.3f} dd {m['discesa_con_chiusure_orarie']:.3f} stop {m['stop_scatti']} g45 {m['giorni_sotto_-4,5%']} pmax {r['peso_max']:.2f}")
    for k, p in punti.items():
        e = p["esame"]
        log(k, "".join(str(int(p[f'p{i}'])) for i in range(1, 9)), f"brutte {p['brutte_differenza_media'] * 100:+.2f} rit {p['brutte_con_ritardo'] * 100:+.2f} perc {p['percentile_sharpe_nel_caso']:.0f}",
            e["esito"], {a: round(e[a], 3) for a in ("probabilita", "probabilita_da_sola", "t", "t_robusto") if a in e})
    log("caso", caso_r)
    log("senza filtri", sorted(mancanti))
    return 0


if __name__ == "__main__":
    sys.exit(main())
