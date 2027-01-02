"""Prova 381 (TRECENTOTTANTUNESIMA.md): un freno alla leva che cresce dentro la settimana. Solo 2021-2024, nessuno scaricamento.

Uso:  python3 -m research.programma7.trecentottantunesima F5|F5TB      (una base: 300% e 200%; le due basi possono girare insieme)
      python3 -m research.programma7.trecentottantunesima giudizio    (esame, punti di «Quando passa», registro)

Motore orario: si parte dai periodi di `duecentottantasettesima.periodi` (stessi prezzi, stessi lunedì). Due letture:
* «originale»: spese del lunedì del motore, funding lineare, stop orario sul conto senza funding, ripartenza della 275: serve al cancello zero contro
  `duecentocinquantasettesima.simula`;
* «regole»: spese del lunedì a limite (come il motore) sulle quantità vere, funding a ogni regolamento sulle quantità del momento, stop con ripartenza il
  lunedì dopo e pavimento al 65%, rilettura al minuto. I minuti in casa sono del prezzo scambiato (`lettori.minuti`), non del mark.
"""
from __future__ import annotations

import datetime as dt
import json
import sys
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentottantunesima"
ID = "trecentottantunesima"
H = 168
CAPITALE = 1000.0
PAVIMENTO = 0.65 * CAPITALE
LIVELLO = 0.65                       # stop: 65% del massimo
VICINO = 0.67                        # ore da rileggere al minuto: -33% dal massimo
BASI, LEVE, VERSIONI = ("F5", "F5TB"), (300, 200), ("orig", "A", "B", "C")
SCALA = "settimanale, ore; rilettura al minuto (prezzo scambiato) nelle ore vicine allo stop o sopra il limite"
PRIMO = 18631
T0 = time.time()


def log(*a):
    print(f"[{time.time() - T0:5.0f}s]", *a, flush=True)


def data(g):
    return (dt.date(1970, 1, 1) + dt.timedelta(days=int(g))).isoformat()


# ------------------------------------------------------------------ preparazione
def prepara(base: str):
    from research.insieme import prova_323 as m3
    from research.programma6 import seconda as sc
    from research.programma7 import duecentottantasettesima as d287
    cx, sett, _ = m3.carica()
    cx["ore"] = lru_cache(maxsize=None)(cx["ore"])
    if "ctx5" in cx:
        cx["ctx5"]["ore"] = lru_cache(maxsize=None)(cx["ctx5"]["ore"])
    W = sett[base]
    P = {300: d287.periodi(cx, W), 200: d287.periodi(cx, W / 1.5)}
    sim = list(P[300]["simboli"])
    g0 = int(P[300]["day0"][0])
    assert g0 == PRIMO and len(P[300]["day0"]) == 208
    oraidx = np.arange(g0 * 24, (int(P[300]["day0"][-1]) + 7) * 24, dtype=np.int64)
    usate = sorted({int(j) for L in LEVE for nz in P[L]["nz"] for j in nz})
    ohlc, fnd = {}, {}
    for j in usate:
        b = cx["ore"](sim[j])
        ohlc[j] = None if b.empty else b[["open", "high", "low", "close"]].reindex(oraidx).to_numpy(float)
        a = sc._regolamenti(sc.simbolo_base(sim[j], cx["pan"].get("rilanci"))[0], api=False)[0]
        h = np.rint(a["ts"].to_numpy(np.int64) / 3_600_000).astype(np.int64) - g0 * 24
        k = (h >= 1) & (h <= len(oraidx))
        v = np.zeros(len(oraidx) + 1)
        np.add.at(v, h[k], a["tasso"].to_numpy(float)[k])
        fnd[j] = v                                               # v[i]: regolamento all'inizio dell'ora i
    R = np.nan_to_num(cx["ctx5"]["R"] if "ctx5" in cx else cx["R"])
    from research.programma6 import sesta as se
    righe = np.flatnonzero(cx["ps"]["lunedi"] >= se.INIZIO)
    R = R[righe]
    filtri = json.loads((QUI.parents[0] / "src" / "minimi_binance.json").read_text())["filtri"]
    passo, minimo = {}, {}
    for j in usate:
        f = filtri.get(sim[j].split("_prima_del_")[0], {})
        passo[j], minimo[j] = float(f.get("passo", 0.0)), float(f.get("valore_minimo", 5.0))
    # settimane: prezzi relativi all'apertura del lunedi'
    sett_ = {}
    for L in LEVE:
        p = P[L]
        righe_p = []
        for k in range(208):
            nz = p["nz"][k]
            C = p["C"][k]
            O, Hi, Lo = C.copy(), C.copy(), C.copy()
            o0 = np.full(len(nz), np.nan)
            a0 = k * H
            for q, j in enumerate(nz):
                x = ohlc[int(j)]
                if x is None or not np.isfinite(x[a0, 0]):
                    continue
                b = x[a0:a0 + H]
                o0[q] = b[0, 0]
                for M, c in ((O, 0), (Hi, 1), (Lo, 2)):
                    v = b[:, c] / o0[q]
                    M[:, q] = np.where(np.isfinite(v), v, C[:, q])
            fm = np.array([fnd[int(j)][k * H + 1:(k + 1) * H + 1] for j in nz]).T if len(nz) else np.zeros((H, 0))
            righe_p.append({"nz": [int(j) for j in nz], "w": np.asarray(p["w"][k], float), "C": C, "O": O, "H": Hi, "L": Lo, "vera": p["vera"][k], "o0": o0,
                            "fm": fm, "gR": 1 + R[k, nz], "x": [ohlc[int(j)] for j in nz]})
        sett_[L] = righe_p
    return cx, P, sett_, sim, passo, minimo


# ------------------------------------------------------------------ i minuti
_MIN = {}
MANCANTI = {"moneta_ore_chieste": 0, "moneta_ore_mancanti": 0}


def minuti_ora(simbolo: str, ora_epoca: int):
    """(60, 4) prezzi scambiati a 1 minuto dell'ora, o None."""
    from research.src import lettori
    giorno, h = ora_epoca // 24, ora_epoca % 24
    mese = data(giorno)[:7]
    if (simbolo, mese) not in _MIN:
        try:
            _MIN[(simbolo, mese)] = lettori.minuti(simbolo, mese)
        except (lettori.DatoMancante, FileNotFoundError, KeyError):
            _MIN[(simbolo, mese)] = None
    r = _MIN[(simbolo, mese)]
    if r is None:
        return None
    g, x = r
    i = np.flatnonzero(g == giorno)
    if not len(i):
        return None
    a = x[i[0], h * 60:(h + 1) * 60]
    return a if np.isfinite(a[:, 3]).any() else None


# ------------------------------------------------------------------ il motore
def riduzioni(val: np.ndarray, eq: float, nom: float, versione: str) -> np.ndarray:
    """La quota di ogni posizione da chiudere (0-1), dai valori alla decisione."""
    ass = np.abs(val)
    tot = ass.sum()
    voluto = nom * eq
    if tot <= voluto or tot <= 0:
        return np.zeros(len(val))
    if versione in ("A", "C"):
        return np.full(len(val), 1 - voluto / tot)
    lati = (val > 0, val < 0)
    s = [ass[m].sum() for m in lati]
    big = int(s[1] > s[0])
    ecc, diff = tot - voluto, s[big] - s[1 - big]
    f = np.zeros(len(val))
    if ecc <= diff:
        f[lati[big]] = ecc / s[big]
    else:
        for i in (0, 1):
            if s[i] > 0:
                f[lati[i]] = max(0.0, 1 - voluto / 2 / s[i])
    return f


def corri(ctx, L: int, versione: str, lettura="regole", minuto=True, ritardo=1, volte=1.0, riparte="demo"):
    from research.programma6 import cinquantaseiesima as cs
    from research.programma7.duecentocinquantasettesima import lun_ok
    cx, P, sett_, sim, passo, minimo = ctx
    p, W = P[L], sett_[L]
    costo = p["costo"]
    day0 = p["day0"]
    nom = L / 100.0
    lim = nom * 4 / 3
    regole = lettura == "regole"
    minuto = minuto and regole
    cap, massimo, cap_fase, fuori_fino, piatto = CAPITALE, CAPITALE, CAPITALE, -1, False
    E = np.zeros(208 * 7)
    stop_ev, ritocchi = [], []
    st = {"lordo_max": 0.0, "lordo_max_quando": None, "lordo_max_minuto": 0.0, "ore_oltre_4": 0, "ore_oltre_5": 0, "saltati_minimo": 0, "saltati_senza_candela": 0,
          "ordini_ritocco": 0, "valore_saltato": 0.0, "ore_al_minuto": 0, "moneta_ore_minuto": 0, "moneta_ore_minuto_mancanti": 0, "fermo_per_sempre": None}
    spese_q = np.zeros(208)
    spese_rit_q = np.zeros(208)
    fund_q = np.zeros(208)
    dd_ora = dd_min = 0.0
    picco_ora = picco_min = CAPITALE
    dd22_o = dd22_m = 0.0
    p22o = p22m = None
    rit_sett = set()
    prec = {}                                                    # moneta -> valore firmato all'apertura del lunedi' dopo

    def segna(v, giorno, al_minuto_solo=False):
        nonlocal picco_ora, picco_min, dd_ora, dd_min, dd22_o, dd22_m, p22o, p22m
        anno22 = giorno >= 18993
        picco_min = max(picco_min, v)
        dd_min = min(dd_min, v / picco_min - 1)
        if anno22:
            p22m = v if p22m is None else max(p22m, v)
            dd22_m = min(dd22_m, v / p22m - 1)
        if not al_minuto_solo:
            picco_ora = max(picco_ora, v)
            dd_ora = min(dd_ora, v / picco_ora - 1)
            if anno22:
                p22o = v if p22o is None else max(p22o, v)
                dd22_o = min(dd22_o, v / p22o - 1)

    for k in range(208):
        s = W[k]
        nz, w, C = s["nz"], s["w"], s["C"]
        g_lun = int(day0[k])
        if k < fuori_fino or st["fermo_per_sempre"]:
            E[k * 7:(k + 1) * 7] = cap
            prec = {}
            continue
        if k == fuori_fino:
            if regole and cap <= PAVIMENTO:
                st["fermo_per_sempre"] = data(g_lun)
                E[k * 7:(k + 1) * 7] = cap
                continue
            cap_fase, massimo, piatto = cap, cap, True
        capS = cap
        cst = costo[nz]
        target = w * capS
        if regole:
            tutte = dict(prec)
            spesa = 0.0
            for q, j in enumerate(nz):
                prima = tutte.pop(j, 0.0)
                d = target[q] - prima
                if abs(d) < 1e-9 * capS:
                    continue
                x = s["x"][q]
                a0 = k * H
                if x is None or not np.isfinite(x[a0:a0 + 2]).all():
                    spesa += abs(d) * costo[j]
                else:
                    c, _ = cs.costo_limite(x[a0, 0], x[a0, 1], x[a0, 2], x[a0 + 1, 0], d > 0, costo[j])
                    spesa += abs(d) * c
            for j, prima in tutte.items():                       # monete che escono
                b = cx["ore"](sim[j])
                o = g_lun * 24
                if b.empty or o not in b.index or o + 1 not in b.index or not np.isfinite(b.loc[[o, o + 1]].to_numpy()).all():
                    spesa += abs(prima) * costo[j]
                else:
                    c, _ = cs.costo_limite(b.loc[o, "open"], b.loc[o, "high"], b.loc[o, "low"], b.loc[o + 1, "open"], -prima > 0, costo[j])
                    spesa += abs(prima) * c
        else:
            spesa = (p["apertura"](k) if (piatto and k > 0) else float(p["sp_n"][k])) * capS
        piatto = False
        prec = {}
        spese_q[k] = spesa / capS
        n = target.copy()
        cassa = capS - spesa - n.sum()
        pendente = None                                          # (ora di esecuzione, quote da chiudere)
        fermato = False
        for t in range(H):
            giorno = g_lun + t // 24
            if pendente is not None and t == pendente[0]:
                f = pendente[1]
                pendente = None
                pr = s["O"][t]
                for q in np.flatnonzero(f > 0):
                    j = nz[q]
                    if not s["vera"][t, q]:
                        st["saltati_senza_candela"] += 1
                        continue
                    dn = n[q] * f[q]
                    val = abs(dn) * pr[q]
                    px = s["o0"][q] * pr[q]
                    if np.isfinite(px) and px > 0:
                        monete = val / px
                        if passo[j] > 0:
                            monete = np.floor(round(monete / passo[j], 9)) * passo[j]
                        vv = monete * px
                        if vv < minimo[j]:
                            st["saltati_minimo"] += 1
                            st["valore_saltato"] += float(val / capS)
                            continue
                        dn *= vv / val
                        val = vv
                    c = val * costo[j] * volte
                    cassa += dn * pr[q] - c
                    n[q] -= dn
                    spese_q[k] += c / capS
                    spese_rit_q[k] += c / capS
                    st["ordini_ritocco"] += 1
                    rit_sett.add(k)
            livello = max(LIVELLO * massimo, LIVELLO * cap_fase) if not regole else max(LIVELLO * massimo, PAVIMENTO)
            colpo = None
            if minuto and np.any(n):
                peggio = np.where(n > 0, s["L"][t], s["H"][t])
                ep = cassa + float(n @ peggio)
                if ep <= VICINO * massimo or ep <= 0 or float(np.abs(n) @ peggio) / ep > lim:
                    st["ore_al_minuto"] += 1
                    M = np.tile(C[t], (60, 1))
                    for q in np.flatnonzero(n):
                        st["moneta_ore_minuto"] += 1
                        a = minuti_ora(sim[nz[q]], g_lun * 24 + t) if np.isfinite(s["o0"][q]) else None
                        if a is None:
                            st["moneta_ore_minuto_mancanti"] += 1
                            continue
                        M[:, q] = pd.Series(a[:, 3]).ffill().bfill().to_numpy() / s["o0"][q]
                    em = cassa + M @ n
                    for m_ in range(60):
                        v = float(em[m_])
                        massimo = max(massimo, v)
                        segna(v, giorno, al_minuto_solo=True)
                        if v > 0:
                            st["lordo_max_minuto"] = max(st["lordo_max_minuto"], float(np.abs(n) @ M[m_]) / v)
                        if v <= max(LIVELLO * massimo, PAVIMENTO):
                            colpo = (M[m_], m_)
                            break
            pr = C[t] if colpo is None else colpo[0]
            if regole and colpo is None:
                f_ = float((n * C[t]) @ s["fm"][t])              # regolamento all'inizio dell'ora dopo (long paga se positivo)
                cassa -= f_
                fund_q[k] += f_ / capS
            val = n * pr
            eq = cassa + float(val.sum())
            massimo = max(massimo, eq)
            segna(eq, giorno)
            lordo = float(np.abs(val).sum()) / eq if eq > 0 else np.inf
            if lordo > st["lordo_max"]:
                st["lordo_max"], st["lordo_max_quando"] = lordo, f"{data(giorno)} {t % 24:02d}"
            st["ore_oltre_4"] += int(lordo > 4)
            st["ore_oltre_5"] += int(lordo > 5)
            if colpo is not None or eq <= (max(LIVELLO * massimo, LIVELLO * cap_fase) if not regole else max(LIVELLO * massimo, PAVIMENTO)):
                chius = float((np.abs(val) * cst).sum())
                if not regole:
                    lin = float(p["fund"][k]) * capS * (t + 1) / H
                    fund_q[k] += lin / capS
                    eq -= lin
                fine = eq - chius
                spese_q[k] += chius / capS
                E[k * 7 + t // 24:(k + 1) * 7] = fine
                stop_ev.append({"giorno": data(giorno), "ora": t % 24, "minuto": None if colpo is None else colpo[1], "conto_dopo": fine,
                                "discesa": fine / picco_min - 1})
                segna(fine, giorno)
                cap = fine
                if riparte == "demo" and regole:
                    fuori_fino = k + 1
                else:
                    fuori_fino = int(np.searchsorted(day0, lun_ok(giorno + 3), side="left"))
                fermato = True
                break
            if t % 24 == 23 and t // 24 < 6:
                E[k * 7 + t // 24] = eq if regole else eq - float(p["fund"][k]) * capS * (t + 1) / H
            if versione != "orig" and pendente is None and t < H - 1:
                scatta = (lordo > lim) if versione in ("A", "B") else (t % 24 == 23 and lordo > nom)
                if scatta:
                    f = riduzioni(val, eq, nom, versione)
                    te = t + ritardo
                    if te < H and f.any():
                        pendente = (te, f)
        if fermato:
            continue
        fine = cassa + float(n @ s["gR"])
        if not regole:
            lin = float(p["fund"][k]) * capS
            fine -= lin
            fund_q[k] += lin / capS
        cap = fine
        E[k * 7 + 6] = fine
        massimo = max(massimo, fine)
        prec = {j: float(n[q] * s["gR"][q]) for q, j in enumerate(nz) if n[q] != 0}
        if cap <= 0:
            st["fermo_per_sempre"] = data(g_lun + 6)
    st["ritocchi_settimane"] = len(rit_sett)
    return {"E": E, "stop": stop_ev, "stat": st, "spese": spese_q, "spese_rit": spese_rit_q, "fund": fund_q, "rit_sett": sorted(rit_sett),
            "dd_ora": dd_ora, "dd_min": dd_min, "dd22_ora": dd22_o, "dd22_min": dd22_m}


# ------------------------------------------------------------------ misure
def misure(r) -> dict:
    from research.src import vault
    E = r["E"]
    giorni = PRIMO + np.arange(208 * 7)
    rg = E / np.concatenate([[CAPITALE], E[:-1]]) - 1
    vault.controlla_serie(pd.Series(rg, index=giorni), "giorni")
    d = pd.to_datetime(giorni * 86400, unit="s")
    anni = d.year.to_numpy()
    per_anno = {int(a): float(np.prod(1 + rg[anni == a]) - 1) for a in (2021, 2022, 2023, 2024)}
    mesi = pd.Series(1 + rg, index=d).groupby([d.year, d.month]).prod() - 1
    m22 = anni >= 2022
    sett = (1 + rg).reshape(208, 7).prod(axis=1) - 1
    return {"finale": float(E[-1]), "annuo": float((E[-1] / CAPITALE) ** (365 / len(E)) - 1), "annuo_2022": float(np.prod(1 + rg[m22]) ** (365 / m22.sum()) - 1),
            "per_anno": per_anno, "anni_positivi": sum(v > 0 for v in per_anno.values()), "mesi_positivi": int((mesi > 0).sum()), "mesi": len(mesi),
            "discesa_ora": r["dd_ora"], "discesa": r["dd_min"], "discesa_2022": r["dd22_min"], "discesa_2022_ora": r["dd22_ora"],
            "stop": [f"{s['giorno']} {s['ora']:02d}:{'--' if s['minuto'] is None else '%02d' % s['minuto']}" for s in r["stop"]],
            "spese_anno": float(r["spese"].sum() / 4), "spese_ritocchi_anno": float(r["spese_rit"].sum() / 4), "funding_anno": float(r["fund"].sum() / 4),
            "spese_per_anno": {a: float(r["spese"][(pd.to_datetime((PRIMO + 7 * np.arange(208)) * 86400, unit="s").year == a)].sum()) for a in per_anno},
            "funding_per_anno": {a: float(r["fund"][(pd.to_datetime((PRIMO + 7 * np.arange(208)) * 86400, unit="s").year == a)].sum()) for a in per_anno},
            "manca_al_mantenimento_ora_peggiore": float(1 / r["stat"]["lordo_max"] - 0.025) if r["stat"]["lordo_max"] > 0 else None,
            **r["stat"], "_sett": sett, "_rg": rg}


def pulito(m):
    return {k: v for k, v in m.items() if not k.startswith("_")}


def base_(base: str):
    from research.programma7 import duecentocinquantasettesima as d257
    RIS.mkdir(exist_ok=True)
    ctx = prepara(base)
    log("pronto")
    cz = {}
    for L in LEVE:                                               # cancello zero
        mio = corri(ctx, L, "orig", lettura="originale", minuto=False)
        suo = d257.simula({**ctx[1][L]}, None, True, "giusto")
        diff = float(mio["E"][-1] / CAPITALE / suo["E"][-1] - 1)
        cz[str(L)] = {"mio": float(mio["E"][-1] / CAPITALE), "motore": float(suo["E"][-1]), "differenza": diff, "stop_miei": [s["giorno"] for s in mio["stop"]],
                      "stop_motore": [data(e["giorno"]) for e in suo["eventi"]], "passa": abs(diff) <= 0.001}
        log("cancello zero", base, L, cz[str(L)])
    (RIS / f"cancello_zero_{base}.json").write_text(json.dumps(cz, indent=1))
    if not all(x["passa"] for x in cz.values()):
        log("CANCELLO ZERO NON PASSA: ci si ferma")
        return 1
    for L in LEVE:
        out = {}
        for v in VERSIONI:
            casi = {"principale": {}, "solo_ore": {"minuto": False}, "ripartenza_275": {"riparte": "275"}}
            if v != "orig":
                casi |= {"ritardo_un_ora": {"ritardo": 2}, "spese_ritocchi_triple": {"volte": 3.0}}
            out[v] = {}
            for nome, kw in casi.items():
                r = corri(ctx, L, v, **kw)
                m = misure(r)
                out[v][nome] = pulito(m)
                if nome == "principale":
                    lun = PRIMO + 7 * np.arange(208)
                    pd.DataFrame({"settimana": lun, "netto": m["_sett"]}).to_csv(RIS / f"settimane_{v}_{base}_{L}.csv", index=False)
                    pd.DataFrame({"giorno": PRIMO + np.arange(1456), "netto": m["_rg"], "conto": r["E"]}).to_csv(RIS / f"giorni_{v}_{base}_{L}.csv.gz", index=False)
                    pd.DataFrame({"settimana": lun, "ritocco": np.isin(np.arange(208), r["rit_sett"]), "spese": r["spese"], "spese_ritocchi": r["spese_rit"],
                                  "funding": r["fund"]}).to_csv(RIS / f"settimane_dettaglio_{v}_{base}_{L}.csv.gz", index=False)
                log(base, L, v, nome, f"annuo {m['annuo']:.3f} dd {m['discesa']:.3f} stop {len(m['stop'])} lordo {m['lordo_max']:.2f} ore5 {m['ore_oltre_5']}")
            (RIS / f"tabella_{base}_{L}.json").write_text(json.dumps(out, indent=1, default=str))
    return 0


def giudizio():
    from research.programma6 import asticella as ast
    from research.src import prove
    T = {(b, L): json.loads((RIS / f"tabella_{b}_{L}.json").read_text()) for b in BASI for L in LEVE}
    serie = {}
    for b in BASI:
        for L in LEVE:
            for v in VERSIONI:
                d = pd.read_csv(RIS / f"settimane_{v}_{b}_{L}.csv")
                serie[f"{v}_{b}_{L}"] = pd.Series(d["netto"].to_numpy(), index=d["settimana"].to_numpy())
    es = ast.esame(serie, list(serie), base=({}, []))["candidate"]
    es = {k: es[k]["in_vigore"] for k in serie}
    (RIS / "esame.json").write_text(json.dumps(es, indent=1, default=str))
    punti, ep = {}, {}
    for b in BASI:
        for v in ("A", "B", "C"):
            m = {L: T[(b, L)][v]["principale"] for L in LEVE}
            o = {L: T[(b, L)]["orig"]["principale"] for L in LEVE}
            ok = lambda L: str(es[f"{v}_{b}_{L}"].get("esito", es[f"{v}_{b}_{L}"])).upper().startswith("PROMETTENTE")
            c = {"1_esame": all(ok(L) for L in LEVE),
                 "2_rendimento_95": all(m[L]["annuo"] >= 0.95 * o[L]["annuo"] for L in LEVE),
                 "3_discesa_e_stop": all(m[L]["discesa"] >= o[L]["discesa"] - 0.005 and len(m[L]["stop"]) <= len(o[L]["stop"]) for L in LEVE),
                 "4_mesi_e_anni": all(m[L]["mesi_positivi"] >= o[L]["mesi_positivi"] and m[L]["anni_positivi"] == 4 for L in LEVE),
                 "5_lordo_300": bool(m[300]["lordo_max"] <= 0.75 * o[300]["lordo_max"] and m[300]["ore_oltre_5"] == 0),
                 "6_senza_2021_300": bool(m[300]["annuo_2022"] >= 0.95 * o[300]["annuo_2022"] and m[300]["discesa_2022"] >= o[300]["discesa_2022"] - 0.005)}
            c["passa"] = all(c.values())
            punti[f"{v}_{b}"] = c
            for L in LEVE:
                a = pd.read_csv(RIS / f"settimane_{v}_{b}_{L}.csv")["netto"].to_numpy()
                z = pd.read_csv(RIS / f"settimane_orig_{b}_{L}.csv")["netto"].to_numpy()
                rit = pd.read_csv(RIS / f"settimane_dettaglio_{v}_{b}_{L}.csv.gz")["ritocco"].to_numpy(bool)
                d = np.log1p(a) - np.log1p(z)
                i = int(np.argmax(np.abs(d)))
                ep[f"{v}_{b}_{L}"] = {"settimane_con_ritocco": int(rit.sum()), "differenza_logaritmica_totale": float(d.sum()),
                                      "settimana_che_pesa_di_piu": data(PRIMO + 7 * i), "sua_differenza": float(d[i]),
                                      "differenza_senza_quella": float(d.sum() - d[i])}
    (RIS / "punti.json").write_text(json.dumps(punti, indent=1))
    (RIS / "episodi.json").write_text(json.dumps(ep, indent=1))
    n = 0
    for (b, L), t in T.items():
        for v, casi in t.items():
            for nome, m in casi.items():
                esito = "riferimento" if v == "orig" else ("controllo" if nome != "principale" else ("passa" if punti[f"{v}_{b}"]["passa"] else "non passa"))
                n += 1
                prove.registra(ID, f"{v}_{b}_{L}_{nome}", {"versione": v, "base": b, "leva": L, "caso": nome}, SCALA, 208, m, esito)
        cz = json.loads((RIS / f"cancello_zero_{b}.json").read_text())[str(L)]
        prove.registra(ID, f"cancello_zero_{b}_{L}", {"base": b, "leva": L}, SCALA, 208, cz, "passa" if cz["passa"] else "non passa")
    righe = ["serie | annuo | annuo 2022-24 | discesa min (ore) | discesa 22-24 | stop | mesi+ | anni+ | lordo max | ore>4 | ore>5 | ritocchi (sett) | spese ritocchi/anno | esame"]
    for (b, L), t in T.items():
        for v in VERSIONI:
            m = t[v]["principale"]
            righe.append(f"{v}_{b}_{L} | {m['annuo']:.1%} | {m['annuo_2022']:.1%} | {m['discesa']:.1%} ({m['discesa_ora']:.1%}) | {m['discesa_2022']:.1%} | {len(m['stop'])} | "
                         f"{m['mesi_positivi']} | {m['anni_positivi']} | {m['lordo_max']:.2f} | {m['ore_oltre_4']} | {m['ore_oltre_5']} | {m['ordini_ritocco']} ({m['ritocchi_settimane']}) | "
                         f"{m['spese_ritocchi_anno']:.2%} | {es[f'{v}_{b}_{L}'].get('esito')}")
    (RIS / "tabella.txt").write_text("\n".join(righe) + "\n")
    print("\n".join(righe))
    for k, c in punti.items():
        print(k, " ".join(f"{a}={'si' if x else 'NO'}" for a, x in c.items()))
    print("righe nel registro:", n)
    return 0


if __name__ == "__main__":
    sys.exit(giudizio() if sys.argv[1] == "giudizio" else base_(sys.argv[1]))
