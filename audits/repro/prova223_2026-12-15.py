"""Audit della prova 223 (F5 neutra al 300% con lo stop del conto vero, N3 contro R = F5 al 300%), 15 dicembre 2026, backtest-auditor.

Solo periodo di sviluppo (fino al 31 dicembre 2024): il contesto e' `duecentoquattordicesima.prepara()` (vault.pannello_sviluppo e
vault.ore_sviluppo), come la prova. Nessun dato dal 1° gennaio 2025 letto ne' stampato (le candele da 1 minuto scaricate per il controllo
dello stop sono solo di settimane del 2021-2024).

Uso (dalla radice del repository):
  python3 -I audits/repro/prova223_2026-12-15.py <parte> [--cache <cartella>]
Parti (anche piu' d'una, separate da virgole): rifai base margine minuti2 costi sensi partenze misure esame dati conto tempi vault soglie
taglio anni senzastop. Ordine: `rifai` (il `main` della prova con le uscite dirottate nella cache e il registro spento), poi `base` (cache
dei conti e dei rapporti orari); `minuti2` e `soglie` scaricano le candele da 1 minuto (solo 2021-2024) nella cache; `esame` legge le
serie di `minuti2` e `costi` dalla cache se ci sono.
Ogni parte scrive solo `audits/repro/prova223_2026-12-15_esito_<parte>.json`; le cache vanno nella cartella --cache (mai `research/data/`).
"""
from __future__ import annotations

import argparse
import json
import math
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
sys.path.insert(0, str(RADICE))
ARG = argparse.ArgumentParser()
ARG.add_argument("parte")
ARG.add_argument("--cache", default="/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/cache_prova223")
A = ARG.parse_args()
CACHE = Path(A.cache)
CACHE.mkdir(parents=True, exist_ok=True)
assert "research/data" not in str(CACHE.resolve())

from research.programma6 import cinquantaseiesima as cs  # noqa: E402
from research.programma6 import seconda as sc  # noqa: E402
from research.programma6 import terza as te  # noqa: E402
from research.programma6.motore import MAKER  # noqa: E402
from research.programma7 import centosettantaquattresima as b  # noqa: E402
from research.programma7 import duecentoventitreesima as d223  # noqa: E402
from research.programma7 import ventiquattresima as v86  # noqa: E402
from research.programma7.duecentoquattordicesima import anni_di, prepara  # noqa: E402
from research.src import vault  # noqa: E402

H = 168
M = 1.5
RIS223 = RADICE / "research/programma7/risultati_duecentoventitreesima"
FILTRI = RADICE / "bot/portafoglio/filtri_conto_vero.json"
PARTI = {}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def salva(parte: str, out: dict) -> None:
    f = QUI / f"prova223_2026-12-15_esito_{parte}.json"
    f.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=b.conv), encoding="utf-8")
    log("scritto", f.name)


# ---------------------------------------------------------------------------------------------------------------------------------
# rifai: il main della prova, con RIS nella cache e il registro delle prove spento
# ---------------------------------------------------------------------------------------------------------------------------------
def parte_rifai():
    from research.src import prove
    righe_reg = []
    prove.registra = lambda *a, **k: righe_reg.append((a[1] if len(a) > 1 else k.get("id_variante"), a[6] if len(a) > 6 else k.get("esito")))
    out_dir = CACHE / "rifai"
    out_dir.mkdir(exist_ok=True)
    d223.RIS = out_dir
    t0 = time.time()
    rc = d223.main("prova")
    rif = json.loads((RIS223 / "risultati.json").read_text())
    mio = json.loads((out_dir / "risultati.json").read_text())
    ex_r = json.loads((RIS223 / "esame.json").read_text())
    ex_m = json.loads((out_dir / "esame.json").read_text())
    conf = {}
    for v in ("N3_12dic", "R_12dic", "N3_174", "R_174"):
        a, m_ = rif["risultati"][v], mio["risultati"][v]
        conf[v] = {k: [a[k], m_[k], abs(a[k] - m_[k])] for k in ("rendimento_composto", "annuo_composto", "discesa_fine_settimana",
                                                                    "discesa_dentro_chiusure_orarie", "discesa_dentro_caso_peggiore", "stop_scatti",
                                                                    "liquidazioni_1pc", "peso_massimo_moneta_lunedi")}
        conf[v]["sharpe"] = [a["settimanale_da_equity"]["sharpe"], m_["settimanale_da_equity"]["sharpe"]]
    for n in ("223 N3", "223 R"):
        conf[n] = [ex_r["candidate"][n]["in_vigore"]["probabilita"], ex_m["candidate"][n]["in_vigore"]["probabilita"],
                   ex_r["candidate"][n]["in_vigore"]["t"], ex_m["candidate"][n]["in_vigore"]["t"]]
    sett = {}
    for f in ("settimane_A.csv.gz", "settimane_riferimento.csv.gz", "settimane_A_regola174.csv.gz", "settimane_riferimento_regola174.csv.gz"):
        x = pd.read_csv(RIS223 / f, index_col=0)["netto"]
        y = pd.read_csv(out_dir / f, index_col=0)["netto"]
        sett[f] = {"righe": [len(x), len(y)], "differenza_massima": float((x - y).abs().max()), "ultimo_lunedi": sc.data(int(x.index.max()))}
    salva("rifai", {"rc": rc, "secondi": time.time() - t0, "condizioni_uguali": rif["condizioni"] == mio["condizioni"], "esito": [rif["esito"], mio["esito"]],
                    "confronto": conf, "settimane": sett, "registro_spento": righe_reg})


PARTI["rifai"] = parte_rifai


# ---------------------------------------------------------------------------------------------------------------------------------
# base: contesto di sviluppo, pesi di N3 e di R, conti e rapporti orari (in cache)
# ---------------------------------------------------------------------------------------------------------------------------------
_B = {}


def base(gb=d223.v86.GIORNI_BETA, mb=d223.v86.MIN_BETA, limiti=d223.v86.LIMITI):
    """Il contesto della prova (solo sviluppo) e i pesi; cache del contesto in memoria, dei conti e dei rapporti orari su disco."""
    if "ctx" not in _B:
        pan, ps, ctx, sig, S7, lun, se, sc_, te_ = prepara()
        lun_all = ps["lunedi"]
        righe = np.flatnonzero((lun_all >= se.INIZIO) & (lun_all + 6 <= vault.GIORNO_FINE))
        assert len(righe) == 208
        _B.update(pan=pan, ps=ps, ctx=ctx, lun=lun, righe=righe, lg=lun_all[righe], anno=anni_di(lun_all[righe]).to_numpy(), nrow=int(righe[-1]) + 1)
    key = (gb, mb, tuple(limiti))
    if key not in _B:
        old = (v86.GIORNI_BETA, v86.MIN_BETA, v86.LIMITI)
        v86.GIORNI_BETA, v86.MIN_BETA, v86.LIMITI = gb, mb, tuple(limiti)
        try:
            beta = v86.beta_delle_monete(_B["pan"], _B["ps"]["U"], _B["lun"])
            WN, a_, b_, bl_, bs_ = v86.scala_neutra(_B["ctx"]["W5"], beta)
        finally:
            v86.GIORNI_BETA, v86.MIN_BETA, v86.LIMITI = old
        _B[key] = {"WN": WN, "a": a_, "b": b_, "bl": bl_, "bs": bs_, "beta": beta}
    return _B, _B[key]


def ctx_di(nome, chiave=None):
    B, P = base(*(chiave or (d223.v86.GIORNI_BETA, d223.v86.MIN_BETA, d223.v86.LIMITI)))
    return B["ctx"] if nome == "R" else dict(B["ctx"], W5=P["WN"])


def conti(nome, m=M, chiave=None):
    tag = f"conti_{nome}_{m}_{chiave}".replace(" ", "")
    f = CACHE / f"{tag}.pkl"
    if f.exists():
        return pd.read_pickle(f)
    B, _ = base(*(chiave or (d223.v86.GIORNI_BETA, d223.v86.MIN_BETA, d223.v86.LIMITI)))
    d = b.conta(ctx_di(nome, chiave), m, B["nrow"]).loc[B["lg"]]
    pd.to_pickle(d, f)
    return d


def orari(nome, chiave=None):
    tag = f"orari_{nome}_{chiave}".replace(" ", "")
    f = CACHE / f"{tag}.pkl"
    if f.exists():
        with open(f, "rb") as h:
            return pickle.load(h)
    B, _ = base(*(chiave or (d223.v86.GIORNI_BETA, d223.v86.MIN_BETA, d223.v86.LIMITI)))
    G, st = b.rapporti_orari(ctx_di(nome, chiave), B["righe"], B["lg"], B["anno"])
    with open(f, "wb") as h:
        pickle.dump((G, st), h)
    return G, st


def aperture(nome, m=M, chiave=None):
    B, _ = base(*(chiave or (d223.v86.GIORNI_BETA, d223.v86.MIN_BETA, d223.v86.LIMITI)))
    cx = ctx_di(nome, chiave)
    f = CACHE / f"aperture_{nome}_{m}_{chiave}.pkl".replace(" ", "")
    cache = pd.read_pickle(f) if f.exists() else {}

    def g(k):
        if k not in cache:
            W2 = np.vstack([np.zeros(cx["W5"].shape[1]), cx["W5"][B["righe"][k]] * m])
            s, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([B["lg"][k], B["lg"][k]]), cx["simboli"], cx["costo"], ore_di=cx["ore"])
            cache[k] = float(s[1])
            pd.to_pickle(cache, f)
        return cache[k]
    return g


def simula(nome, m=M, d=None, soglia=None, regola="12dic", chiave=None, G=None, stop=True, attesa="lunedi"):
    B, _ = base(*(chiave or (d223.v86.GIORNI_BETA, d223.v86.MIN_BETA, d223.v86.LIMITI)))
    cx = ctx_di(nome, chiave)
    G = orari(nome, chiave)[0] if G is None else G
    d = conti(nome, m, chiave) if d is None else d
    vecchia = b.SOGLIA_STOP
    if soglia is not None:
        b.SOGLIA_STOP = soglia
    try:
        with d223.regola(regola):
            s = b.simula(cx, B["righe"], B["lg"], G, d, m, stop, attesa, aperture(nome, m, chiave))
    finally:
        b.SOGLIA_STOP = vecchia
    mt, ws = b.metriche(s, B["lg"], B["anno"], d["netto"].to_numpy())
    return s, mt, ws


def corti(mt):
    return {"composto": mt["rendimento_composto"], "annuo": mt["annuo_composto"], "sharpe": mt["settimanale_da_equity"]["sharpe"],
            "discesa_fine_settimana": mt["discesa_fine_settimana"], "discesa_chiusure_orarie": mt["discesa_dentro_chiusure_orarie"],
            "discesa_caso_peggiore": mt["discesa_dentro_caso_peggiore"], "stop": mt["stop_scatti"],
            "stop_quando": [(e["data"], e["ora"]) for e in mt["stop_eventi"]], "liquidazioni_1pc": mt["liquidazioni_1pc"],
            "per_anno": mt["per_anno_composto"]}


def parte_base():
    out = {}
    for nome in ("N3", "R"):
        s, mt, ws = simula(nome)
        out[nome] = corti(mt)
    rif = json.loads((RIS223 / "risultati.json").read_text())["risultati"]
    out["uguale_alla_prova"] = {n: [rif[f"{n}_12dic"]["rendimento_composto"], out[n]["composto"]] for n in ("N3", "R")}
    salva("base", out)


PARTI["base"] = parte_base


# ---------------------------------------------------------------------------------------------------------------------------------
# margine: quanto vicino allo stop arriva N3 (e R), ora per ora sulle chiusure; settimane dove il caso peggiore dell'ora passa il livello
# ---------------------------------------------------------------------------------------------------------------------------------
def percorso(nome, m=M, soglia=0.65, regola="12dic"):
    """Il percorso della prova (stop sulle chiusure orarie), con il rapporto valore/livello per ogni ora e le settimane candidate."""
    B, _ = base()
    cx = ctx_di(nome)
    G, _ = orari(nome)
    d = conti(nome, m)
    W5, costo, righe, lg = cx["W5"], cx["costo"], B["righe"], B["lg"]
    lordo, fund, sp_n = d["lordo"].to_numpy(), d["funding"].to_numpy(), d["spese"].to_numpy()
    ap = aperture(nome, m)
    lunok = d223.lun_12dic if regola == "12dic" else d223.LUN_ORIG
    cap, massimo, cap_fase, fuori_fino, nuova = 1.0, 1.0, 1.0, -1, False
    rap, cand, minimi = [], [], []
    for k in range(len(righe)):
        if k < fuori_fino:
            continue
        if k == fuori_fino:
            cap_fase, massimo, nuova = cap, cap, True
        nz, C, Lo, Hi = G[k]
        w = W5[righe[k], nz] * m
        sp = ap(k) if (nuova and k > 0) else sp_n[k]
        nuova = False
        Vc = 1 + (C - 1) @ w - sp
        peg = np.where(w > 0, Lo, Hi)
        Vw = 1 + (peg - 1) @ w - sp
        run, liv, h_stop = massimo, [], None
        for h in range(H):
            run = max(run, cap * Vc[h])
            liv.append(max(soglia * run, soglia * cap_fase))
            if cap * Vc[h] <= liv[-1]:
                h_stop = h
                break
        ultimo = H - 1 if h_stop is None else h_stop
        r_ = np.array([cap * Vc[h] / liv[h] for h in range(ultimo + 1)])
        rp_ = np.array([cap * Vw[h] / liv[h] for h in range(ultimo + 1)])
        minimi.append({"lunedi": sc.data(int(lg[k])), "k": k, "min_chiusure_su_livello": float(r_.min()), "ora": int(np.argmin(r_)),
                       "min_peggiore_su_livello": float(rp_.min())})
        ore_sotto = [h for h in range(ultimo + 1) if cap * Vw[h] <= liv[h]]
        if ore_sotto and (h_stop is None or ore_sotto[0] < h_stop):
            cand.append({"k": k, "lunedi": int(lg[k]), "ore": ore_sotto, "cap": cap, "massimo": massimo, "cap_fase": cap_fase, "sp": float(sp),
                         "nz": nz, "w": w, "h_stop_chiusure": h_stop})
        if h_stop is None:
            cap *= 1 + lordo[k] - sp - fund[k]
            massimo = max(run, cap)
        else:
            chius = float((np.abs(w) * C[h_stop] * costo[nz]).sum())
            cap *= 1 + (Vc[h_stop] - 1) - fund[k] * (h_stop + 1) / H - chius
            D = int(lg[k]) + h_stop // 24
            fuori_fino = int(np.searchsorted(lg, b.lun_ok(D + 3) if regola == "174" else lunok(D + 3), side="left"))
    return minimi, cand, cap


def parte_margine():
    out = {}
    for nome in ("N3", "R"):
        minimi, cand, cap = percorso(nome)
        mm = sorted(minimi, key=lambda x: x["min_chiusure_su_livello"])[:8]
        out[nome] = {"composto_controllo": cap - 1, "settimane_piu_vicine_allo_stop_chiusure": mm,
                     "settimane_con_il_caso_peggiore_sotto_il_livello": [sc.data(x["lunedi"]) for x in cand],
                     "n_candidate": len(cand)}
        for s_ in (0.62, 0.65, 0.6825, 0.70, 0.72):
            _, mt, _ = simula(nome, soglia=s_)
            out[nome][f"soglia_{s_}"] = {"stop": mt["stop_scatti"], "quando": [(e["data"], e["ora"]) for e in mt["stop_eventi"]],
                                          "composto": mt["rendimento_composto"], "discesa_fine_settimana": mt["discesa_fine_settimana"]}
    out["nota"] = ("rapporto valore/livello dello stop (livello = 65% del massimo corrente o del capitale della fase); 1 = stop. Soglie: 0,65 = "
                   "stop a -35% (regola); 0,6825 = -31,5% (stop piu' stretto del 10%); 0,72 = -28% (del 20%); 0,62 = -38% (+~10%); 0,70 = -30%")
    salva("margine", out)


PARTI["margine"] = parte_margine


# ---------------------------------------------------------------------------------------------------------------------------------
# minuti2: lo stop controllato ogni minuto (come il bot) nelle settimane dove il caso peggiore dell'ora passa il livello
# ---------------------------------------------------------------------------------------------------------------------------------
def _scarica_minuti(simbolo: str, giorno: str, tipo: str = "markPriceKlines"):
    import io
    import urllib.request
    import zipfile
    assert giorno <= "2024-12-31", giorno                      # mai il periodo chiuso
    cart = CACHE / "minuti" / tipo / simbolo
    cart.mkdir(parents=True, exist_ok=True)
    f = cart / f"{giorno}.csv"
    if f.exists():
        return pd.read_csv(f) if f.stat().st_size > 0 else None
    url = f"https://data.binance.vision/data/futures/um/daily/{tipo}/{simbolo}/1m/{simbolo}-1m-{giorno}.zip"
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            dati = r.read()
    except Exception:  # noqa: BLE001
        f.write_text("")
        return None
    with zipfile.ZipFile(io.BytesIO(dati)) as z:
        testo = z.read(z.namelist()[0]).decode()
    righe = [x.split(",") for x in testo.strip().splitlines()]
    if righe and not righe[0][0].strip().lstrip("-").isdigit():
        righe = righe[1:]
    df = pd.DataFrame([[int(x[0]), float(x[1]), float(x[2]), float(x[3]), float(x[4])] for x in righe], columns=["t", "open", "high", "low", "close"])
    df["t"] = np.where(df["t"] > 10 ** 14, df["t"] // 1000, df["t"])
    df.to_csv(f, index=False)
    return df


def _percorso_minuti(g, giorni_fino, nz, w, simboli, Cora):
    t0 = g * 86400000
    t1 = (giorni_fino + 1) * 86400000
    minuti = np.arange(t0, t1, 60000)
    P = np.full((len(minuti), len(nz)), np.nan)
    fonti = {"markPriceKlines": 0, "klines": 0, "nessuna": 0}
    peso_senza = 0.0
    from concurrent.futures import ThreadPoolExecutor
    basi = [sc.simbolo_base(simboli[j])[0] for j in nz]
    with ThreadPoolExecutor(16) as ex:                      # scarico in parallelo (stessa cache, stesso risultato)
        list(ex.map(lambda a: _scarica_minuti(*a), [(x, sc.data(gg), "markPriceKlines") for x in basi for gg in range(g, giorni_fino + 1)]))
        manca = [x for x in basi if not all((CACHE / "minuti" / "markPriceKlines" / x / f"{sc.data(gg)}.csv").stat().st_size > 0
                                            for gg in range(g, giorni_fino + 1))]
        list(ex.map(lambda a: _scarica_minuti(*a), [(x, sc.data(gg), "klines") for x in manca for gg in range(g, giorni_fino + 1)]))
    for q, j in enumerate(nz):
        base_ = sc.simbolo_base(simboli[j])[0]
        fatto = False
        for tipo in ("markPriceKlines", "klines"):
            parti = [_scarica_minuti(base_, sc.data(gg), tipo) for gg in range(g, giorni_fino + 1)]
            if all(p_ is not None and len(p_) for p_ in parti):
                df = pd.concat(parti).drop_duplicates("t").set_index("t").sort_index().reindex(minuti).ffill()
                P[:, q] = df["close"].to_numpy() / float(df["open"].iloc[0])
                fonti[tipo] += 1
                fatto = True
                break
        if not fatto:
            fonti["nessuna"] += 1
            peso_senza += abs(float(w[q]))
    ore_min = ((minuti - t0) // 3600000).astype(int)
    for q in np.flatnonzero(~np.isfinite(P[0])):
        P[:, q] = Cora[np.minimum(ore_min, H - 1), q]
    return minuti, P, fonti, peso_senza


def stop_al_minuto(nome, m=M, soglia=0.65, regola="12dic"):
    """Il percorso della prova con lo stop controllato ogni minuto nelle settimane dove il caso peggiore dell'ora passa il livello."""
    B, _ = base()
    cx = ctx_di(nome)
    G, _ = orari(nome)
    d = conti(nome, m)
    W5, costo, righe, lg, simboli = cx["W5"], cx["costo"], B["righe"], B["lg"], cx["simboli"]
    lordo, fund, sp_n = d["lordo"].to_numpy(), d["funding"].to_numpy(), d["spese"].to_numpy()
    ap = aperture(nome, m)
    cap, massimo, cap_fase, fuori_fino, nuova = 1.0, 1.0, 1.0, -1, False
    rit = np.zeros(len(righe))
    eventi, controllate = [], []
    for k in range(len(righe)):
        if k < fuori_fino:
            continue
        if k == fuori_fino:
            cap_fase, massimo, nuova = cap, cap, True
        g = int(lg[k])
        nz, C, Lo, Hi = G[k]
        w = W5[righe[k], nz] * m
        sp = ap(k) if (nuova and k > 0) else sp_n[k]
        nuova = False
        Vc = 1 + (C - 1) @ w - sp
        peg = np.where(w > 0, Lo, Hi)
        Vw = 1 + (peg - 1) @ w - sp
        run, liv = massimo, []
        for h in range(H):
            run = max(run, cap * Vc[h])
            liv.append(max(soglia * run, soglia * cap_fase))
        ore_sotto = [h for h in range(H) if cap * Vw[h] <= liv[h]]
        stop_t = stop_val = stop_P = None
        h_fin, run = -1, massimo
        if ore_sotto:
            h_fin = max(ore_sotto) // 24 * 24 + 23
            minuti, P, fonti, peso_senza = _percorso_minuti(g, g + max(ore_sotto) // 24, nz, w, simboli, C)
            V = cap * (1 + (P - 1) @ w - sp)
            runm = np.maximum.accumulate(np.maximum(V, massimo))
            livm = np.maximum(soglia * runm, soglia * cap_fase)
            sotto = np.flatnonzero(V <= livm)
            i_min = int(np.argmin(V / livm))
            controllate.append({"lunedi": sc.data(g), "minimo_su_livello": float((V / livm).min()),
                                "minuto_del_minimo": pd.to_datetime(int(minuti[i_min]), unit="ms").strftime("%Y-%m-%d %H:%M"),
                                "stop": bool(len(sotto)), "fonti": fonti, "peso_senza_minuti": peso_senza, "monete": len(nz)})
            if len(sotto):
                i = int(sotto[0])
                stop_t, stop_val, stop_P = int((minuti[i] - g * 86400000) // 60000), float(V[i]), P[i]
            else:
                run = float(runm[-1])
        h_stop = None
        if stop_t is None:
            for h in range(h_fin + 1, H):
                run = max(run, cap * Vc[h])
                if cap * Vc[h] <= max(soglia * run, soglia * cap_fase):
                    h_stop = h
                    break
        if stop_t is None and h_stop is None:
            r = lordo[k] - sp - fund[k]
            rit[k] = r
            cap *= 1 + r
            massimo = max(run, cap)
            continue
        if stop_t is not None:
            chius = float((np.abs(w) * stop_P * costo[nz]).sum())
            r = stop_val / cap - 1 - fund[k] * (stop_t / 60 + 1) / H - chius
            D = g + stop_t // 1440
            quando = pd.to_datetime((g * 86400 + stop_t * 60) * 1000, unit="ms").strftime("%Y-%m-%d %H:%M")
            tipo = "minuto"
        else:
            chius = float((np.abs(w) * C[h_stop] * costo[nz]).sum())
            r = (Vc[h_stop] - 1) - fund[k] * (h_stop + 1) / H - chius
            D = g + h_stop // 24
            quando = pd.to_datetime((g * 86400 + h_stop * 3600) * 1000, unit="ms").strftime("%Y-%m-%d %H:00")
            tipo = "ora"
        rit[k] = r
        prima = cap
        cap *= 1 + r
        eventi.append({"quando": quando, "tipo": tipo, "prima": prima, "dopo": cap})
        fuori_fino = int(np.searchsorted(lg, (d223.lun_12dic if regola == "12dic" else d223.LUN_ORIG)(D + 3), side="left"))
        log(nome, quando, tipo, round(prima, 3), round(cap, 3))
    x = pd.Series(rit, index=lg)
    return x, eventi, controllate, cap


def parte_minuti2():
    out = {}
    for nome in ("N3", "R"):
        x, ev, contr, cap = stop_al_minuto(nome)
        z = te.numeri_settimana(x)
        eq = np.cumprod(1 + x.to_numpy())
        out[nome] = {"stop": ev, "n_stop": len(ev), "composto": float(cap - 1), "sharpe": z["sharpe"],
                     "discesa_fine_settimana": float((eq / np.maximum.accumulate(np.maximum(eq, 1)) - 1).min()),
                     "per_anno": {int(a): float(np.prod(1 + x.to_numpy()[anni_di(x.index) == a]) - 1) for a in sorted(set(anni_di(x.index)))},
                     "settimane_controllate_al_minuto": contr}
        x.rename("netto").to_csv(CACHE / f"{nome}_stop_al_minuto.csv")
    out["nota"] = ("percorso della prova (ripartenza del 12 dicembre) con lo stop controllato ogni minuto nelle settimane dove il caso peggiore "
                   "dell'ora (lunghi al minimo, corti al massimo) scende sotto il livello: valore minuto per minuto col prezzo mark da 1 minuto "
                   "dell'archivio giornaliero di Binance (prima di aprile 2021 o se manca: prezzo scambiato da 1 minuto; senza: chiusura oraria)")
    salva("minuti2", out)


PARTI["minuti2"] = parte_minuti2

# ---------------------------------------------------------------------------------------------------------------------------------
# costi: tutto a mercato e limite che deve andare oltre lo 0,05% / 0,10% (l'ordine del bot: LIMIT GTC al prezzo mark verso le 00:05)
# ---------------------------------------------------------------------------------------------------------------------------------
def spese_oltre(W, R, lun, simboli, costo, ore_di, oltre, sposta=0):
    D = cs.cu.variazioni(W, R)
    spese = np.zeros(W.shape[0])
    n_tot = n_lim = n_senza = 0
    for j in np.flatnonzero(np.abs(D).sum(axis=0) > 0):
        bb = ore_di(simboli[j])
        for w in np.flatnonzero(np.abs(D[:, j]) > 1e-9):
            dw = float(D[w, j])
            ora = int(lun[w]) * 24 + sposta
            n_tot += 1
            if bb.empty or ora not in bb.index or ora + 1 not in bb.index or not np.isfinite(bb.loc[[ora, ora + 1]].to_numpy()).all():
                spese[w] += abs(dw) * costo[j]
                n_senza += 1
                continue
            o, h, l, p1 = (float(bb.loc[ora, "open"]), float(bb.loc[ora, "high"]), float(bb.loc[ora, "low"]), float(bb.loc[ora + 1, "open"]))
            compra = dw > 0
            if (l < o * (1 - oltre)) if compra else (h > o * (1 + oltre)):
                c = MAKER
                n_lim += 1
            else:
                c = costo[j] + ((p1 / o - 1) if compra else (1 - p1 / o))
            spese[w] += abs(dw) * c
    return spese, n_tot, n_lim, n_senza


def conti_costi(nome, modo, m=M, chiave=None):
    """d (conto senza stop) e la funzione delle spese d'apertura per il modo: 'limite' (la prova), 'mercato', 'oltre5' (0,05%), 'oltre10'."""
    B, _ = base(*(chiave or (d223.v86.GIORNI_BETA, d223.v86.MIN_BETA, d223.v86.LIMITI)))
    cx = ctx_di(nome, chiave)
    d = conti(nome, m, chiave).copy()
    if modo == "limite":
        return d, aperture(nome, m, chiave)
    if modo == "mercato":
        d["spese"], d["netto"] = d["spese_mercato"], d["netto_mercato"]
        return d, (lambda k: float((np.abs(cx["W5"][B["righe"][k]] * m) * cx["costo"]).sum()))
    oltre = {"oltre5": 0.0005, "oltre10": 0.001}[modo]
    f = CACHE / f"spese_{nome}_{modo}_{m}_{chiave}.pkl".replace(" ", "")
    if f.exists():
        sp, cont = pd.read_pickle(f)
    else:
        sl = slice(None, B["nrow"])
        W = cx["W5"][sl] * m
        sp_all, *cont = spese_oltre(W, cx["R"][sl], cx["lunedi"][sl], cx["simboli"], cx["costo"], cx["ore"], oltre)
        sp = pd.Series(sp_all, index=cx["lunedi"][sl]).loc[B["lg"]].to_numpy()
        pd.to_pickle((sp, cont), f)
    d["spese"] = sp
    d["netto"] = d["lordo"] - d["spese"] - d["funding"]
    cache = {}

    def ap(k):
        if k not in cache:
            W2 = np.vstack([np.zeros(cx["W5"].shape[1]), cx["W5"][B["righe"][k]] * m])
            s_, *_ = spese_oltre(W2, np.zeros_like(W2), np.array([B["lg"][k], B["lg"][k]]), cx["simboli"], cx["costo"], cx["ore"], oltre)
            cache[k] = float(s_[1])
        return cache[k]
    return d, ap


def simula_ap(nome, d, ap, m=M, soglia=None, regola="12dic", chiave=None, G=None, righe_da=0):
    B, _ = base(*(chiave or (d223.v86.GIORNI_BETA, d223.v86.MIN_BETA, d223.v86.LIMITI)))
    cx = ctx_di(nome, chiave)
    G = orari("R")[0] if G is None else G            # i rapporti orari dipendono solo dalle monete tenute: uguali per N3 e R
    vecchia = b.SOGLIA_STOP
    if soglia is not None:
        b.SOGLIA_STOP = soglia
    s0 = righe_da
    try:
        with d223.regola(regola):
            s = b.simula(cx, B["righe"][s0:], B["lg"][s0:], G[s0:], d.iloc[s0:], m, True, "lunedi", (lambda k: ap(k + s0)))
    finally:
        b.SOGLIA_STOP = vecchia
    mt, ws = b.metriche(s, B["lg"][s0:], B["anno"][s0:], d["netto"].to_numpy()[s0:])
    return s, mt, ws


def parte_costi():
    out = {}
    for modo in ("limite", "mercato", "oltre5", "oltre10"):
        out[modo] = {}
        for nome in ("N3", "R"):
            d, ap = conti_costi(nome, modo)
            s, mt, ws = simula_ap(nome, d, ap)
            out[modo][nome] = corti(mt)
            out[modo][nome]["senza_stop_composto"] = float(np.prod(1 + d["netto"].to_numpy()) - 1)
            out[modo][nome]["spese_annue_senza_stop"] = float(d["spese"].mean() * 52)
            ws.rename("netto").to_csv(CACHE / f"sett_{nome}_{modo}.csv")
            log(modo, nome, round(mt["rendimento_composto"], 2), mt["stop_scatti"])
    salva("costi", out)


PARTI["costi"] = parte_costi


# ---------------------------------------------------------------------------------------------------------------------------------
# sensi: parametri a +-10% e +-20% (beta, minimo di giorni, limiti, leva), probabilita' con V e N fermi (quelli della prova)
# ---------------------------------------------------------------------------------------------------------------------------------
def prob_ferma(x: pd.Series) -> dict:
    from research.programma6 import asticella as ast
    e = json.loads((RIS223 / "esame.json").read_text())
    V, N = e["in_vigore"]["v"], e["in_vigore"]["famiglie"]
    z = te.numeri_settimana(x)
    r = ast.rapporto_robusto(x, ast.RITARDI)
    w = max(3, int(round(z["settimane"] * r)))
    return {"probabilita": float(te.sharpe_corretto(z["sharpe"], w, z["asimmetria"], z["curtosi"], V, 52, n_prove=N)),
            "t_robusto": float(z["sharpe"] * math.sqrt(z["settimane"] * r / 52)), "settimane_efficaci": w}


def parte_sensi():
    out = {"N3": {}, "R": {}}
    G = orari("R")[0]
    std = (d223.v86.GIORNI_BETA, d223.v86.MIN_BETA, tuple(d223.v86.LIMITI))
    varianti = [("beta_giorni", (72, 45, std[2])), ("beta_giorni", (81, 45, std[2])), ("beta_giorni", (99, 45, std[2])), ("beta_giorni", (108, 45, std[2])),
                ("minimo_giorni", (90, 36, std[2])), ("minimo_giorni", (90, 40, std[2])), ("minimo_giorni", (90, 50, std[2])), ("minimo_giorni", (90, 54, std[2])),
                ("limiti", (90, 45, (0.4, 1.6))), ("limiti", (90, 45, (0.45, 1.55))), ("limiti", (90, 45, (0.55, 1.45))), ("limiti", (90, 45, (0.6, 1.4))),
                ("regola", std)]
    for tipo, ch in varianti:
        chiave = None if ch == std else ch
        d, ap = conti_costi("N3", "limite", chiave=chiave)
        s, mt, ws = simula_ap("N3", d, ap, chiave=chiave, G=G)
        r = corti(mt)
        r.update(prob_ferma(ws))
        r["senza_stop_composto"] = float(np.prod(1 + d["netto"].to_numpy()) - 1)
        out["N3"][f"{tipo} {ch}"] = r
        log(tipo, ch, round(r["composto"], 2), r["stop"], round(r["probabilita"], 3))
    for m in (1.2, 1.35, 1.5, 1.65, 1.8):
        for nome in ("N3", "R"):
            d, ap = conti_costi(nome, "limite", m=m)
            s, mt, ws = simula_ap(nome, d, ap, m=m, G=G)
            r = corti(mt)
            r.update(prob_ferma(ws))
            out[nome][f"leva m={m}"] = r
            log(nome, m, round(r["composto"], 2), r["stop"], round(r["probabilita"], 3))
    salva("sensi", out)


PARTI["sensi"] = parte_sensi


# ---------------------------------------------------------------------------------------------------------------------------------
# partenze: la prova cominciata da altri lunedi' (lo stop dipende dal percorso; il punto piu' vicino allo stop di N3 e' la prima settimana)
# ---------------------------------------------------------------------------------------------------------------------------------
def parte_partenze():
    out = {}
    G = orari("R")[0]
    B, _ = base()
    for nome in ("N3", "R"):
        d0, ap = conti_costi(nome, "limite")
        out[nome] = {}
        for s0 in list(range(0, 13)) + [26, 39, 52, 78, 104, 130, 156]:
            d = d0.copy()
            d.iloc[s0, d.columns.get_loc("spese")] = ap(s0)          # partenza dal vuoto
            d["netto"] = d["lordo"] - d["spese"] - d["funding"]
            s, mt, ws = simula_ap(nome, d, ap, G=G, righe_da=s0)
            out[nome][sc.data(int(B["lg"][s0]))] = {"stop": mt["stop_scatti"], "quando": [(e["data"], e["ora"]) for e in mt["stop_eventi"]],
                                                    "composto": mt["rendimento_composto"], "annuo": mt["annuo_composto"],
                                                    "discesa_fine_settimana": mt["discesa_fine_settimana"],
                                                    "discesa_chiusure_orarie": mt["discesa_dentro_chiusure_orarie"]}
        log(nome, {k: v["stop"] for k, v in out[nome].items()})
    salva("partenze", out)


PARTI["partenze"] = parte_partenze

# ---------------------------------------------------------------------------------------------------------------------------------
# misure: concentrazione, climi, esposizione netta, beta a posteriori, Sortino, durata della discesa, costo contro guadagno
# ---------------------------------------------------------------------------------------------------------------------------------
def _durata(eq):
    picco, inizio, lunga, cur = eq[0], 0, 0, 0
    for i, v in enumerate(eq):
        if v >= picco:
            picco, cur = v, 0
        else:
            cur += 1
            lunga = max(lunga, cur)
    return lunga


def parte_misure():
    B, P = base()
    ps, righe, lg = B["ps"], B["righe"], B["lg"]
    R0 = np.nan_to_num(ps["R"])
    U = ps["U"]
    btc = R0[righe, ps["simboli"].index("BTCUSDT")]
    with np.errstate(all="ignore"):
        mercato = np.array([np.nanmean(np.where(U[k], ps["R"][k], np.nan)) for k in righe])
    out = {}
    serie = {n: pd.read_csv(RIS223 / f, index_col=0)["netto"] for n, f in (("N3", "settimane_A.csv.gz"), ("R", "settimane_riferimento.csv.gz"))}
    for nome, x in serie.items():
        v = x.to_numpy()
        eq = np.cumprod(1 + v)
        lg_ = np.log1p(v)
        top5 = np.argsort(v)[-5:]
        mesi = pd.Series(v, index=pd.to_datetime(x.index.to_numpy() * 86400, unit="s")).groupby(lambda t: t.strftime("%Y-%m")).apply(lambda z: np.prod(1 + z) - 1)
        top3m = mesi.sort_values().index[-3:]
        neg = v[v < 0]
        W = (P["WN"] if nome == "N3" else B["ctx"]["W5"])[righe] * M
        netta = W.sum(axis=1)
        lorda = np.abs(W).sum(axis=1)
        cb = np.cov(v, btc)[0, 1] / np.var(btc, ddof=1)
        cm = np.cov(v, mercato)[0, 1] / np.var(mercato, ddof=1)
        # clima: trimestre solare di Bitcoin (dichiarato qui): rialzo > +15%, ribasso < -15%, laterale altrimenti
        q = pd.Series(btc, index=pd.to_datetime(lg * 86400, unit="s")).groupby(lambda t: f"{t.year}Q{(t.month - 1) // 3 + 1}").apply(lambda z: np.prod(1 + z) - 1)
        tri = [f"{t.year}Q{(t.month - 1) // 3 + 1}" for t in pd.to_datetime(lg * 86400, unit="s")]
        clima = np.array(["rialzo" if q[t] > 0.15 else "ribasso" if q[t] < -0.15 else "laterale" for t in tri])
        per_clima = {c: {"settimane": int((clima == c).sum()), "media_settimana": float(v[clima == c].mean()),
                         "composto": float(np.prod(1 + v[clima == c]) - 1), "sharpe": float(v[clima == c].mean() / v[clima == c].std(ddof=1) * math.sqrt(52))}
                     for c in ("rialzo", "laterale", "ribasso")}
        d = conti(nome)
        out[nome] = {"settimane": len(v), "positive": int((v > 0).sum()), "composto": float(eq[-1] - 1),
                     "quota_log_5_settimane_migliori": float(lg_[top5].sum() / lg_.sum()),
                     "5_settimane_migliori": [(sc.data(int(x.index[i])), float(v[i])) for i in top5],
                     "composto_senza_5_migliori": float(np.prod(1 + np.delete(v, top5)) - 1),
                     "quota_log_3_mesi_migliori": float(np.log1p(mesi[top3m]).sum() / np.log1p(mesi).sum()), "3_mesi_migliori": {k: float(mesi[k]) for k in top3m},
                     "sortino": float(v.mean() / math.sqrt((np.minimum(v, 0) ** 2).mean()) * math.sqrt(52)),
                     "discesa_durata_settimane_max": _durata(eq), "settimana_peggiore": float(v.min()),
                     "esposizione_netta_media": float(netta.mean()), "esposizione_netta_min_max": [float(netta.min()), float(netta.max())],
                     "esposizione_lorda_max": float(lorda.max()),
                     "beta_a_posteriori_su_bitcoin": float(cb), "beta_a_posteriori_sul_mercato_dell_universo": float(cm),
                     "correlazione_bitcoin": float(np.corrcoef(v, btc)[0, 1]), "correlazione_mercato": float(np.corrcoef(v, mercato)[0, 1]),
                     "per_clima_trimestre_bitcoin": per_clima,
                     "rendimento_medio_settimana": float(v.mean()), "spese_medie_settimana_senza_stop": float(d["spese"].mean()),
                     "funding_medio_settimana_senza_stop": float(d["funding"].mean()), "lordo_medio_settimana_senza_stop": float(d["lordo"].mean()),
                     "giro_medio_settimana": float(d["giro"].mean())}
    a_ = P["a"][righe]
    out["scalatura"] = {"a_min_max": [float(a_.min()), float(a_.max())], "quantili_a": [float(np.quantile(a_, qq)) for qq in (0.05, 0.25, 0.5, 0.75, 0.95)]}
    # differenza N3 - R settimana per settimana
    dlt = serie["N3"] - serie["R"]
    out["N3_meno_R"] = {"media": float(dlt.mean()), "t_semplice": float(dlt.mean() / dlt.std(ddof=1) * math.sqrt(len(dlt))),
                        "senza_le_2_settimane_degli_stop_di_R": float(dlt.drop([sc.giorno(2021, 2, 8), sc.giorno(2024, 1, 8)]).mean()),
                        "t_senza_quelle_2": float(dlt.drop([sc.giorno(2021, 2, 8), sc.giorno(2024, 1, 8)]).mean() /
                                                  dlt.drop([sc.giorno(2021, 2, 8), sc.giorno(2024, 1, 8)]).std(ddof=1) * math.sqrt(len(dlt) - 2))}
    dN, dR = conti("N3"), conti("R")
    dd = dN["netto"] - dR["netto"]
    out["N3_meno_R_senza_stop"] = {"media": float(dd.mean()), "t": float(dd.mean() / dd.std(ddof=1) * math.sqrt(len(dd))),
                                   "composti_senza_stop_limite": [float(np.prod(1 + dN["netto"]) - 1), float(np.prod(1 + dR["netto"]) - 1)],
                                   "composti_senza_stop_mercato": [float(np.prod(1 + dN["netto_mercato"]) - 1), float(np.prod(1 + dR["netto_mercato"]) - 1)],
                                   "sharpe_senza_stop_limite": [te.numeri_settimana(dN["netto"])["sharpe"], te.numeri_settimana(dR["netto"])["sharpe"]]}
    salva("misure", out)


PARTI["misure"] = parte_misure


# ---------------------------------------------------------------------------------------------------------------------------------
# esame: come la prova, con la famiglia in V (voce 50), senza i doppioni «223 A»/«223 R», con lo stop al minuto e a mercato
# ---------------------------------------------------------------------------------------------------------------------------------
def esame_con(nuove, base_mazzo, togli=()):
    from research.programma6 import asticella as ast
    serie, soli = dict(base_mazzo[0]), list(base_mazzo[1])
    for n in togli:
        serie.pop(n, None)
    cand = {}
    for n, x in nuove.items():
        z = te.numeri_settimana(x)
        v = x.to_numpy()
        cand[n] = {**z, "annuo": float(np.prod(1 + v) ** (1 / (len(v) * 7 / 365.25)) - 1),
                   "per_anno": {int(a): float(np.prod(1 + v[anni_di(x.index) == a]) - 1) for a in sorted(set(anni_di(x.index)))}, "serie": n}
    e = ast.esame(nuove, cand, base=(serie, soli))
    out = {}
    gr_b = ast._senza(e["gruppi"], {**serie, **{n: ast.periodo(s) for n, s in nuove.items()}}, ast.BOCCIATE_DAL_REVISORE)
    N = e["in_vigore"]["famiglie"]
    for n in nuove:
        c = e["candidate"][n]
        fam = next(g for g in gr_b if n in g["membri"])
        v = [g["sharpe"] for g in gr_b if g is not fam and abs(g["sharpe"] * math.sqrt(g["settimane"] / 52)) <= 3] + [fam["sharpe"]]
        v += [float(x) for x in soli if abs(float(x) * math.sqrt(getattr(x, "settimane", 300) / 52)) <= 3]
        m = c["misure"]
        out[n] = {"probabilita": c["in_vigore"]["probabilita"], "t_robusto": c["in_vigore"]["t"], "esito": c["in_vigore"]["esito"],
                  "sharpe": m["sharpe"], "settimane_efficaci": c["in_vigore"]["settimane_efficaci"],
                  "probabilita_famiglia_in_v": float(te.sharpe_corretto(m["sharpe"], c["in_vigore"]["settimane_efficaci"], m["asimmetria"], m["curtosi"], v, 52, n_prove=N)),
                  "famiglia": {"membri": len(fam["membri"]), "sharpe": fam["sharpe"]},
                  "regola_fino_al_27_novembre": c["non_ufficiali"]["regola_fino_al_27_novembre"]["probabilita"],
                  "controllo_13_ritardi": (c["non_ufficiali"]["controllo_13_ritardi"] or {}).get("probabilita")}
    out["_mazzo"] = {"famiglie": N, "in_v": e["in_vigore"]["in_v"], "dev_v": e["in_vigore"]["deviazione_v"], "serie": e["in_vigore"]["serie"]}
    return out


def parte_esame():
    from research.programma6 import asticella as ast
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: x[x.index <= vault.GIORNO_FINE - 6] for n, x in serie_m.items()}
    bm = (serie_m, soli)
    sN = pd.read_csv(RIS223 / "settimane_A.csv.gz", index_col=0)["netto"]
    sR = pd.read_csv(RIS223 / "settimane_riferimento.csv.gz", index_col=0)["netto"]
    out = {"come_la_prova": esame_con({"223 N3": sN, "223 R": sR}, bm),
           "senza_223_A_nel_mazzo": esame_con({"223 N3": sN, "223 R": sR}, bm, togli=("223 A",)),
           "solo_N3_senza_223_A_e_R": esame_con({"223 N3": sN}, bm, togli=("223 A",))}
    f = CACHE / "N3_stop_al_minuto.csv"
    if f.exists():
        out["stop_al_minuto"] = esame_con({"223 N3": pd.read_csv(f, index_col=0)["netto"], "223 R": pd.read_csv(CACHE / "R_stop_al_minuto.csv", index_col=0)["netto"]}, bm)
    for modo in ("mercato", "oltre5"):
        f = CACHE / f"sett_N3_{modo}.csv"
        if f.exists():
            out[modo] = esame_con({"223 N3": pd.read_csv(f, index_col=0)["netto"], "223 R": pd.read_csv(CACHE / f"sett_R_{modo}.csv", index_col=0)["netto"]}, bm)
    salva("esame", out)


PARTI["esame"] = parte_esame


# ---------------------------------------------------------------------------------------------------------------------------------
# dati: buchi, zombi, funding vero contro pannello, candele orarie (ordine, doppioni), valori anomali, nelle monete-settimana tenute da N3
# ---------------------------------------------------------------------------------------------------------------------------------
def parte_dati():
    B, P = base()
    pan, ps, righe, lg = B["pan"], B["ps"], B["righe"], B["lg"]
    t0 = int(pan["t0"])
    WN = P["WN"]
    simboli = ps["simboli"]
    C, O, V = pan["close"], pan["open"], pan["quote_volume"]
    tenute = [(k, j) for k in righe for j in np.flatnonzero(WN[k])]
    out = {"monete_settimana_tenute": len(tenute), "monete": len({j for _, j in tenute}), "ultimo_giorno_pannello": sc.data(t0 + C.shape[0] - 1)}
    buchi, zombi, anomali = [], [], []
    for k, j in tenute:
        g = int(ps["lunedi"][k]) - t0
        blocco_c, blocco_o, blocco_v = C[g:g + 8, j], O[g:g + 8, j], V[g:g + 7, j]
        if not np.isfinite(blocco_o[:7]).all() or not np.isfinite(blocco_c[:7]).all():
            buchi.append((sc.data(int(ps["lunedi"][k])), simboli[j], float(abs(WN[k, j]) * M), int((~np.isfinite(blocco_c[:7])).sum())))
        if np.nanmin(np.nan_to_num(blocco_v, nan=0.0)) == 0 and np.any(np.diff(blocco_c[:7]) == 0):
            zombi.append((sc.data(int(ps["lunedi"][k])), simboli[j], float(WN[k, j] * M)))
        r = ps["R"][k, j]
        if np.isfinite(r) and (r > 1.0 or r < -0.6):
            anomali.append((sc.data(int(ps["lunedi"][k])), simboli[j], float(r), float(WN[k, j] * M)))
    out["buchi_nel_pannello"] = {"n": len(buchi), "peso_totale": float(sum(x[2] for x in buchi)), "primi": buchi[:15]}
    out["zombi"] = {"n": len(zombi), "primi": zombi[:15]}
    out["settimane_anomale_|R|"] = {"n": len(anomali), "elenco": anomali[:30]}
    # funding: pannello contro i regolamenti veri (solo archivio, tagliato al 31 dicembre 2024 appena letto)
    Fp = pan["funding"]
    diverse, senza_vero, giorni_tot, somma_dif = 0, 0, 0, 0.0
    per_moneta = {}
    for j in sorted({j for _, j in tenute}):
        fv = sc.funding_giorni(simboli[j], api=False) if "_prima_del_" not in simboli[j] else sc.funding_giorni(sc.simbolo_base(simboli[j])[0], api=False)
        if len(fv):
            idx = np.asarray(fv.index)
            if not np.issubdtype(idx.dtype, np.integer):
                idx = ((pd.to_datetime(idx) - pd.Timestamp("1970-01-01")).days).to_numpy()
            fv = pd.Series(fv.to_numpy(), index=idx)
            fv = fv[fv.index <= vault.GIORNO_FINE]
        giorni = sorted({int(ps["lunedi"][k]) + dd for k, jj in tenute if jj == j for dd in range(7)})
        _, dal, al = sc.simbolo_base(simboli[j])
        for gg in giorni:
            if (dal is not None and gg < dal) or (al is not None and gg >= al):
                continue
            giorni_tot += 1
            fp = Fp[gg - t0, j]
            if gg not in fv.index:
                senza_vero += 1
                if abs(fp) > 1e-12:
                    per_moneta.setdefault(simboli[j], [0, 0])[0] += 1
                continue
            if abs(fp - fv[gg]) > 1e-9:
                diverse += 1
                somma_dif += abs(fp - fv[gg])
                per_moneta.setdefault(simboli[j], [0, 0])[1] += 1
    out["funding"] = {"giorni_moneta_tenuti": giorni_tot, "senza_dato_vero": senza_vero, "diversi_dal_vero": diverse, "somma_differenze_assolute": somma_dif,
                      "monete_con_stimati_o_diversi": dict(sorted(per_moneta.items(), key=lambda z: -sum(z[1]))[:15])}
    # candele orarie: ordine, doppioni, ore oltre il periodo, buchi dentro le settimane tenute
    ordine, dopp, oltre = [], [], []
    for j in sorted({j for _, j in tenute}):
        bb = B["ctx"]["ore"](simboli[j])
        if bb.empty:
            continue
        if not bb.index.is_monotonic_increasing:
            ordine.append(simboli[j])
        if bb.index.has_duplicates:
            dopp.append(simboli[j])
        if bb.index.max() >= vault.ORA_FINE:
            oltre.append(simboli[j])
    out["ore"] = {"fuori_ordine": ordine, "doppioni": dopp, "oltre_il_periodo": oltre, "statistiche_della_prova": orari("N3")[1]}
    # la settimana con la differenza massima fra la chiusura dell'ora 167 e R
    G, _ = orari("N3")
    peggio = []
    R0 = np.nan_to_num(ps["R"])
    for q_, k in enumerate(righe):
        nz, Cc, Lo, Hi = G[q_]
        for q, j in enumerate(nz):
            dlt = abs(Cc[H - 1, q] - (1 + R0[k, j]))
            if dlt > 0.02:
                peggio.append((sc.data(int(lg[q_])), simboli[j], float(dlt), float(WN[k, j] * M)))
    peggio.sort(key=lambda z: -z[2])
    out["chiusura_ora167_contro_R_oltre_2pc"] = {"n": len(peggio), "primi": peggio[:15]}
    # parita' con le tabelle della 86: le monete delle settimane diverse
    F86 = pd.read_csv(RADICE / "research/programma7/risultati_ventiquattresima/settimane_F5.csv.gz", index_col=0)
    d1 = b.conta(B["ctx"], 1.0, B["nrow"]).loc[lg]
    dif = (F86.reindex(lg)["netto"] - d1["netto_mercato"]).abs()
    out["parita_86"] = {"settimane_oltre_5e-7": [(sc.data(int(i)), float(v)) for i, v in dif[dif > 5e-7].items()],
                        "monete_diverse_in_quelle_settimane": [(sc.data(int(i)), int(F86.loc[i, "monete"]), int(d1.loc[i, "monete"])) for i in dif[dif > 5e-7].index[:20]],
                        "simboli_rilanciati_nel_pannello": [s_ for s_ in simboli if "_prima_del_" in s_]}
    salva("dati", out)


PARTI["dati"] = parte_dati


# ---------------------------------------------------------------------------------------------------------------------------------
# conto: il conto vero con i filtri veri (passo, quantita' e valore minimi), capitale dichiarato, N3 e R, stop sulle chiusure orarie
# ---------------------------------------------------------------------------------------------------------------------------------
def carica_filtri(simboli):
    f = json.loads(FILTRI.read_text(encoding="utf-8"))["filtri"]
    base_ = [sc.simbolo_base(s_)[0] for s_ in simboli]
    vmin = np.array([float(f[x]["valore_minimo"]) if x in f else 5.0 for x in base_])
    passo = np.array([float(f[x]["passo"]) if x in f else 0.0 for x in base_])
    qmin = np.array([float(f[x]["quantita_minima"]) if x in f else 0.0 for x in base_])
    return vmin, passo, qmin, np.array([x in f for x in base_])


def simula_conto(nome, capitale=1000.0, m=M, costi="limite", oltre=0.0, minimi=True, soglia=0.65):
    """Come `audits/repro/f5_300_conto_vero_2026-12-08.simula_conto` sul solo sviluppo e con la ripartenza del 12 dicembre."""
    B, _ = base()
    cx = ctx_di(nome)
    pan, W5, simboli, costo = B["pan"], cx["W5"], cx["simboli"], cx["costo"]
    lun = cx["lunedi"]
    R = np.nan_to_num(cx["R"])
    F = np.nan_to_num(cx["F"])
    t0 = pan["t0"]
    S = W5.shape[1]
    vmin, passo, qmin, _ = carica_filtri(simboli)
    righe = B["righe"]
    prezzo = pan["open"][lun - t0]
    q = np.zeros(S)
    E = float(capitale)
    massimo, cap_fase, fuori_fino = E, E, -1
    out_r, eventi = [], []
    voluti = saltati = 0
    OH = {}
    for j in np.flatnonzero(np.abs(W5[righe]).sum(axis=0) > 0):
        bb = cx["ore"](simboli[j])
        if not bb.empty:
            OH[j] = bb[["open", "high", "low", "close"]]
    for i, w in enumerate(righe):
        g = int(lun[w])
        if i < fuori_fino:
            out_r.append({"lunedi": g, "netto": 0.0, "valore": E, "fuori": True})
            continue
        if i == fuori_fino:
            massimo, cap_fase = E, E
        p = prezzo[w]
        vivo = np.isfinite(p) & (p > 0)
        q[(q != 0) & ~vivo] = 0.0
        obi = np.where(vivo, W5[w] * m * E / np.where(vivo, p, 1.0), 0.0)
        delta = obi - q
        da_fare = vivo & (np.abs(delta * np.nan_to_num(p)) > 1e-9)
        if minimi:
            qa_ = np.abs(delta)
            qr = np.where(passo > 0, np.floor(qa_ / np.where(passo > 0, passo, 1.0) + 1e-9) * passo, qa_)
            val = qr * np.nan_to_num(p)
            chiude = obi == 0
            ok = (qr > 0) & (qr >= qmin - 1e-12) & ((val >= vmin - 1e-9) | chiude)
            dq = np.where(da_fare & ok, np.sign(delta) * qr, 0.0)
            dq = np.where(da_fare & ok & chiude, -q, dq)
            voluti += int(da_fare.sum())
            saltati += int((da_fare & (dq == 0)).sum())
        else:
            dq = np.where(da_fare, delta, 0.0)
        dv = dq * np.nan_to_num(p)
        tasso = np.array(costo, dtype=float).copy()
        if costi == "limite":
            for j in np.flatnonzero(dv != 0):
                a = OH.get(j)
                if a is None or (g * 24) not in a.index or (g * 24 + 1) not in a.index:
                    continue
                o0, h0, l0 = a.loc[g * 24, ["open", "high", "low"]]
                o1 = a.loc[g * 24 + 1, "open"]
                if not np.isfinite([o0, h0, l0, o1]).all() or o0 <= 0:
                    continue
                compra = dv[j] > 0
                preso = (l0 < o0 * (1 - oltre)) if compra else (h0 > o0 * (1 + oltre))
                tasso[j] = MAKER if preso else costo[j] + ((o1 / o0 - 1) if compra else (1 - o1 / o0))
        spese = float((np.abs(dv) * tasso).sum())
        q = q + dq
        q = np.where(passo > 0, np.round(q / np.where(passo > 0, passo, 1.0)) * passo, q)
        q = np.where(np.abs(q * np.nan_to_num(p)) < 1e-9, 0.0, q)
        valore = np.where(vivo, q * np.nan_to_num(p), 0.0)
        ten = np.flatnonzero(valore != 0)
        Cm = np.ones((H, len(ten)))
        for qq, j in enumerate(ten):
            a = OH.get(j)
            ok_ = False
            if a is not None:
                blocco = a.reindex(np.arange(g * 24, g * 24 + H)).to_numpy(float)
                o0 = blocco[0, 0]
                if np.isfinite(o0) and np.isfinite(blocco[:, 3]).any():
                    Cm[:, qq] = pd.Series(blocco[:, 3]).ffill().fillna(o0).to_numpy() / o0
                    ok_ = True
            if not ok_:
                Cm[H - 1, qq] = 1 + R[w, j]
        Vh = E - spese + (Cm - 1) @ valore[ten]
        fund = float((valore * F[w]).sum())
        h_stop, run_max = None, massimo
        for h in range(H):
            run_max = max(run_max, Vh[h])
            if Vh[h] <= max(soglia * run_max, soglia * cap_fase):
                h_stop = h
                break
        if h_stop is None:
            netto = float((valore * R[w]).sum()) - spese - fund
            Enew = E + netto
            massimo = max(run_max, Enew)
            out_r.append({"lunedi": g, "netto": netto / E, "valore": Enew, "lorda": float(np.abs(valore).sum() / E),
                          "netta": float(valore.sum() / E), "fuori": False})
            E = Enew
        else:
            chius = float((np.abs(valore[ten]) * Cm[h_stop] * costo[ten]).sum())
            Enew = Vh[h_stop] - fund * (h_stop + 1) / H - chius
            out_r.append({"lunedi": g, "netto": Enew / E - 1, "valore": Enew, "lorda": float(np.abs(valore).sum() / E),
                          "netta": float(valore.sum() / E), "fuori": False})
            eventi.append({"lunedi": sc.data(g), "ora": int(h_stop), "prima": E, "dopo": Enew})
            E = Enew
            q = np.zeros(S)
            D = g + h_stop // 24
            fuori_fino = int(np.searchsorted(lun[righe], d223.lun_12dic(D + 3), side="left"))
        if E <= 0:
            break
    df = pd.DataFrame(out_r).set_index("lunedi")
    df.attrs = {"voluti": voluti, "saltati": saltati, "eventi": eventi}
    return df


def parte_conto():
    out = {}
    for cap in (1000.0, 3000.0):
        for nome in ("N3", "R"):
            for minimi in (True, False):
                df = simula_conto(nome, capitale=cap, minimi=minimi)
                x = df["netto"]
                eq = df["valore"].to_numpy()
                out[f"{nome} {int(cap)} {'filtri veri' if minimi else 'senza filtri'}"] = {
                    "finale": float(eq[-1]), "volte": float(eq[-1] / cap), "sharpe": te.numeri_settimana(x)["sharpe"],
                    "discesa_fine_settimana": float((eq / np.maximum.accumulate(np.maximum(eq, cap)) - 1).min()),
                    "stop": df.attrs["eventi"], "ordini_voluti": df.attrs["voluti"], "saltati": df.attrs["saltati"],
                    "quota_saltati": df.attrs["saltati"] / max(1, df.attrs["voluti"]),
                    "netta_min_max": [float(df["netta"].min()), float(df["netta"].max())] if "netta" in df else None,
                    "per_anno": {int(a): float(np.prod(1 + x.to_numpy()[anni_di(x.index) == a]) - 1) for a in sorted(set(anni_di(x.index)))}}
                log(cap, nome, minimi, round(eq[-1] / cap, 2), len(df.attrs["eventi"]))
    salva("conto", out)


PARTI["conto"] = parte_conto


# ---------------------------------------------------------------------------------------------------------------------------------
# tempi: entrata un'ora dopo (01:00 del lunedi'), senza stop, a mercato e a limite: il vantaggio di N3 su R cambia?
# ---------------------------------------------------------------------------------------------------------------------------------
def parte_tempi():
    B, P = base()
    out = {}
    ps, righe, lg = B["ps"], B["righe"], B["lg"]
    simboli = ps["simboli"]
    W5 = B["ctx"]["W5"]
    usate = np.flatnonzero(np.abs(W5[righe]).sum(axis=0) > 0)
    R1 = np.nan_to_num(ps["R"]).copy()
    sost = 0
    for j in usate:
        bb = B["ctx"]["ore"](simboli[j])
        if bb.empty:
            continue
        o = bb["open"]
        for k in righe:
            g = int(ps["lunedi"][k])
            a, z = g * 24 + 1, (g + 7) * 24 + 1
            if a in o.index and z in o.index and np.isfinite(o[a]) and np.isfinite(o[z]) and o[a] > 0:
                R1[k, j] = o[z] / o[a] - 1
                sost += 1
    for nome in ("N3", "R"):
        W = (P["WN"] if nome == "N3" else W5)[: B["nrow"]] * M
        d0 = te.conto(W, ps["R"][: B["nrow"]], ps["F"][: B["nrow"]], B["ctx"]["costo"])
        d1 = te.conto(W, R1[: B["nrow"]], ps["F"][: B["nrow"]], B["ctx"]["costo"])
        d0.index = d1.index = ps["lunedi"][: B["nrow"]]
        x0, x1 = d0.loc[lg, "netto"], d1.loc[lg, "netto"]
        out[nome] = {"mercato_00": {"composto": float(np.prod(1 + x0) - 1), "sharpe": te.numeri_settimana(x0)["sharpe"]},
                     "mercato_01": {"composto": float(np.prod(1 + x1) - 1), "sharpe": te.numeri_settimana(x1)["sharpe"]}}
    out["monete_settimana_con_ore"] = sost
    salva("tempi", out)


PARTI["tempi"] = parte_tempi


# ---------------------------------------------------------------------------------------------------------------------------------
# vault: il codice della prova puo' girare sul periodo chiuso senza cambiamenti? (nessun dato letto: l'apertura non e' scritta)
# ---------------------------------------------------------------------------------------------------------------------------------
def parte_vault():
    import inspect
    from research.programma7 import duecentoquattordicesima as d214
    out = {"aperture_scritte": list(vault.aperture())}
    try:
        vault.pannello_aperto(223)
        out["pannello_aperto_223"] = "LETTO (non doveva)"
    except vault.PeriodoChiuso as e:
        out["pannello_aperto_223"] = f"rifiutato: {e}"
    src = inspect.getsource(d223)
    src214 = inspect.getsource(d214.prepara)
    out["nel_codice"] = {k: (k in src) or (k in src214) for k in ("pannello_sviluppo", "ore_sviluppo", "pannello_aperto", "ore_aperte", "GIORNO_FINE",
                                                                  "controlla_serie", "len(righe) == 208", "vault_")}
    salva("vault", out)


PARTI["vault"] = parte_vault

# ---------------------------------------------------------------------------------------------------------------------------------
# soglie: lo stop a -35% +-10% e +-20% (-28%, -31,5%, -38,5%, -42%), sulle chiusure orarie e al minuto, N3 e R
# ---------------------------------------------------------------------------------------------------------------------------------
def parte_soglie():
    out = {}
    for soglia in (0.58, 0.615, 0.65, 0.685, 0.72):
        out[str(soglia)] = {}
        for nome in ("N3", "R"):
            _, mt, _ = simula(nome, soglia=soglia)
            x, ev, contr, cap = stop_al_minuto(nome, soglia=soglia)
            out[str(soglia)][nome] = {"ore": {"stop": mt["stop_scatti"], "quando": [(e["data"], e["ora"]) for e in mt["stop_eventi"]],
                                              "composto": mt["rendimento_composto"], "annuo": mt["annuo_composto"]},
                                      "minuto": {"stop": len(ev), "quando": [e["quando"] for e in ev], "composto": float(cap - 1),
                                                 "annuo": float(cap ** (1 / (208 * 7 / 365.25)) - 1),
                                                 "minimo_su_livello_nelle_controllate": min([c["minimo_su_livello"] for c in contr], default=None)}}
            log(soglia, nome, mt["stop_scatti"], len(ev), round(mt["rendimento_composto"], 2), round(cap - 1, 2))
    salva("soglie", out)


PARTI["soglie"] = parte_soglie

# ---------------------------------------------------------------------------------------------------------------------------------
# taglio: i pesi di N3 di un lunedi' rifatti con un pannello che si ferma alla domenica (piu' l'apertura del lunedi' e 7 giorni vuoti)
# ---------------------------------------------------------------------------------------------------------------------------------
def _tagliato(pan, m):
    T = pan["close"].shape[0]
    T2 = m + 8
    out = {}
    for k, v in pan.items():
        if isinstance(v, np.ndarray) and v.ndim >= 1 and v.shape[0] == T:
            a = np.full((T2,) + v.shape[1:], 0.0 if k == "funding" else np.nan, dtype=float) if v.dtype.kind == "f" else np.zeros((T2,) + v.shape[1:], dtype=v.dtype)
            a[:m] = v[:m]
            if k == "open":
                a[m] = v[m]
            out[k] = a
        else:
            out[k] = v
    return out


def parte_taglio():
    from research.programma6 import ottava as ot, sesta as se, ventiquattresima as vq
    B, P = base()
    pan, ps = B["pan"], B["ps"]
    out = {"chiavi_del_pannello": sorted(k for k, v in pan.items() if isinstance(v, np.ndarray))}
    for d in ((2021, 1, 4), (2021, 2, 8), (2021, 5, 17), (2022, 5, 9), (2022, 11, 7), (2023, 12, 18), (2024, 1, 8), (2024, 6, 17), (2024, 12, 23)):
        g = sc.giorno(*d)
        m = g - int(pan["t0"])
        p2 = _tagliato(pan, m)
        ps2 = te.pannello_settimane(p2, log=lambda x: None, indicatori_si=False)
        lun2 = ps2["lunedi"] - p2["t0"]
        sig2 = ot.sigma_30(p2, lun2)
        S72 = se.funding_7(p2, lun2)
        W52 = vq.pesi_banda(np.where(np.isfinite(sig2), -S72, np.nan), ps2["U"], sig2)
        beta2 = v86.beta_delle_monete(p2, ps2["U"], lun2)
        WN2, *_ = v86.scala_neutra(W52, beta2)
        w2 = int(np.flatnonzero(ps2["lunedi"] == g)[0])
        w1 = int(np.flatnonzero(ps["lunedi"] == g)[0])
        out[sc.data(g)] = {"F5": float(np.abs(W52[w2] - B["ctx"]["W5"][w1]).max()), "N3": float(np.abs(WN2[w2] - P["WN"][w1]).max()),
                           "beta": float(np.nanmax(np.abs(beta2[w2] - P["beta"][w1]))), "universo_uguale": bool((ps2["U"][w2] == ps["U"][w1]).all())}
        log(sc.data(g), out[sc.data(g)])
    salva("taglio", out)


PARTI["taglio"] = parte_taglio

# ---------------------------------------------------------------------------------------------------------------------------------
# anni: tutte le partenze di 52 settimane nello sviluppo (stop sulle chiusure orarie): quante toccano lo stop? e la moneta piu' pesante
# ---------------------------------------------------------------------------------------------------------------------------------
def parte_anni():
    B, P = base()
    G = orari("R")[0]
    out = {}
    for nome in ("N3", "R"):
        d0, ap = conti_costi(nome, "limite")
        cx = ctx_di(nome)
        con_stop, fin, peggio = 0, [], []
        for s0 in range(0, len(B["righe"]) - 52 + 1):
            d = d0.copy()
            d.iloc[s0, d.columns.get_loc("spese")] = ap(s0)
            d["netto"] = d["lordo"] - d["spese"] - d["funding"]
            idx = slice(s0, s0 + 52)
            with d223.regola("12dic"):
                s = b.simula(cx, B["righe"][idx], B["lg"][idx], G[idx], d.iloc[idx], M, True, "lunedi", (lambda k, s0=s0: ap(k + s0)))
            con_stop += int(len(s["eventi"]) > 0)
            fin.append(float(s["capitale"][-1]))
            if s["eventi"]:
                peggio.append((sc.data(int(B["lg"][s0])), [e["data"] for e in s["eventi"]], float(s["capitale"][-1])))
        out[nome] = {"partenze": len(fin), "con_almeno_uno_stop": con_stop, "quota": con_stop / len(fin),
                     "capitale_dopo_un_anno_quantili_5_25_50": [float(np.quantile(fin, q)) for q in (0.05, 0.25, 0.5)],
                     "sotto_1_dopo_un_anno": int(sum(x < 1 for x in fin)), "primi_con_stop": peggio[:12]}
        W = cx["W5"][B["righe"]] * M
        k, j = np.unravel_index(int(np.argmax(np.abs(W))), W.shape)
        out[nome]["peso_massimo"] = {"lunedi": sc.data(int(B["lg"][k])), "moneta": cx["simboli"][j], "peso": float(W[k, j]),
                                     "monete_nel_lato": int(((W[k] > 0) if W[k, j] > 0 else (W[k] < 0)).sum())}
        log(nome, out[nome]["con_almeno_uno_stop"], out[nome]["partenze"], out[nome]["peso_massimo"])
    salva("anni", out)


PARTI["anni"] = parte_anni

def parte_senzastop():
    out = {}
    for nome in ("N3", "R"):
        s, mt, ws = simula(nome, stop=False)
        out[nome] = corti(mt)
        out[nome]["volatilita_annua"] = mt["settimanale_da_equity"]["volatilita"]
        out[nome]["liquidazioni_2_5pc"] = mt["liquidazioni_2_5pc"]
        out[nome]["settimana_peggiore"] = [mt["settimana_peggiore"], mt["settimana_peggiore_data"]]
    salva("senzastop", out)


PARTI["senzastop"] = parte_senzastop

# ---------------------------------------------------------------------------------------------------------------------------------
# pronte: `duecentoventitreesima_chiuso.righe_pronte` provata sul SOLO sviluppo (mai sul periodo chiuso): dove si ferma e perche'
# ---------------------------------------------------------------------------------------------------------------------------------
def parte_pronte():
    from research.programma6 import sesta as se
    from research.programma7 import duecentoventitreesima_chiuso as dc
    pan, ps, ctx, lun = dc.costruisci(vault.pannello_sviluppo(), vault.ore_sviluppo)
    stim = pan["funding_stimato"]
    out = {"funding_stimato_tipo": str(stim.dtype), "funding_stimato_nan": int(np.isnan(stim).sum()) if stim.dtype.kind == "f" else 0}
    W5, lunedi, t0 = ctx["W5"], ctx["lunedi"], int(pan["t0"])
    fall = []
    for k in range(int(np.flatnonzero(lunedi >= se.INIZIO)[0]), len(lunedi)):
        nz = np.flatnonzero(W5[k])
        g = int(lunedi[k]) - t0
        motivi = []
        if g + 7 > stim.shape[0]:
            motivi.append("fine del pannello")
        else:
            fs = [ps["simboli"][j] for j in nz if stim[g:g + 7, j].any()]
            if fs:
                motivi.append("funding stimato: " + ",".join(fs[:4]))
        ultima = (int(lunedi[k]) + 7) * 24 - 1
        senza = [ps["simboli"][j] for j in nz if ctx["ore"](ps["simboli"][j]).empty]
        corte = [(ps["simboli"][j], int(ctx["ore"](ps["simboli"][j]).index.max()) - ultima) for j in nz
                 if not ctx["ore"](ps["simboli"][j]).empty and int(ctx["ore"](ps["simboli"][j]).index.max()) < ultima]
        if senza:
            motivi.append("senza candele orarie: " + ",".join(senza[:4]))
        if corte:
            motivi.append("candele orarie finite prima: " + ",".join(f"{a}({b_}h)" for a, b_ in corte[:4]))
        if motivi:
            fall.append((sc.data(int(lunedi[k])), motivi))
    out["settimane_dello_sviluppo_che_non_passano"] = len(fall)
    out["elenco"] = fall[:40]
    for d_ in ((2021, 1, 4), (2022, 1, 3), (2023, 1, 2), (2024, 1, 1)):
        r0 = int(np.flatnonzero(lunedi == sc.giorno(*d_))[0])
        restano = int((lunedi + 6 <= vault.GIORNO_FINE).sum()) - r0
        out[f"righe_pronte dal {sc.data(sc.giorno(*d_))}"] = {"pronte": dc.righe_pronte(ctx, pan, r0), "settimane_fino_alla_fine": restano}
        log(d_, out[f"righe_pronte dal {sc.data(sc.giorno(*d_))}"])
    salva("pronte", out)


PARTI["pronte"] = parte_pronte

# ---------------------------------------------------------------------------------------------------------------------------------
# secco_chiuso: la prova a secco del programma del periodo chiuso (`7bf3cc6`), SOLO sviluppo, uscite dirottate e registro spento
# ---------------------------------------------------------------------------------------------------------------------------------
def parte_secco_chiuso():
    from research.programma7 import duecentoventitreesima_chiuso as dc
    from research.src import prove
    righe_reg = []
    prove.registra = lambda *a, **k: righe_reg.append(a[1] if len(a) > 1 else k.get("id_variante"))
    out_dir = CACHE / "secco_chiuso"
    out_dir.mkdir(exist_ok=True)
    for f in ("settimane_A.csv.gz", "settimane_riferimento.csv.gz"):
        (out_dir / f).write_bytes((RIS223 / f).read_bytes())
    dc.RIS = out_dir
    rc = dc.main("secco")
    mio = json.loads((out_dir / "vault_secco.json").read_text())
    rif = json.loads((RIS223 / "vault_secco.json").read_text())
    salva("secco_chiuso", {"rc": rc, "uguale_al_committato": mio == rif, "mio": mio, "registro_spento": righe_reg,
                           "settimane_chiuso_attese": int(len(range(dc.PARTENZA, dc.FINE_CHIUSO - 6 + 1, 7)))})


PARTI["secco_chiuso"] = parte_secco_chiuso


if __name__ == "__main__":
    for parte in A.parte.split(","):
        log("parte", parte)
        PARTI[parte]()
