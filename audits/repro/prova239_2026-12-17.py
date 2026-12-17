#!/usr/bin/env python3
"""Audit della prova 239 (50% F5 + 50% G11 ribilanciata ogni lunedi', regole `research/programma7/DUECENTOTRENTANOVESIMA.md`, 1cb27ca),
17 dicembre 2026.

Uso (dalla radice del repository):
    python3 -I audits/repro/prova239_2026-12-17.py <parte> --cache DIR
Parti: `rifai` (il `main` della prova con RIS e registro dirottati nella cache, confronto con `risultati.json`), `serie` (controlli sui
due file), `base` (pesi e conti di F5 e G11 ricalcolati in memoria dal pannello di oggi, nella cache), poi `confronto`, `esecuzione`,
`caso`, `esame`, `sensi`, `misure`, `trecento`, `rischio`, `ore_rischio`, `conto` (conto unico F5 + G11 con i minimi veri), `taglio`,
`dati`, `ritardo` (G11 un'ora dopo), `f5_registro` (lo «0,58» della riga 239). `esame`, `sensi` e `f5_registro` durano 1 minuto a candidata.
Esiti in `audits/repro/prova239_2026-12-17_esito_<parte>.json`. Non scrive fuori da `audits/` e dalla cartella di cache; non chiama
mai `prove.registra` (dirottato) ne' il `main` della 13esima.
Funzioni `carica_ore`, `tasso`, `conto` ricopiate da `audits/repro/prova168_2026-11-27.py` (stesse regole di `cinquantaseiesima`).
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
ARG.add_argument("--cache", required=True)
A = ARG.parse_args()
CACHE = Path(A.cache)
CACHE.mkdir(parents=True, exist_ok=True)

from research.programma6 import asticella as ast  # noqa: E402
from research.programma6 import cinquantunesima as cu  # noqa: E402
from research.programma6 import esecuzione as es  # noqa: E402
from research.programma6 import ottava as ot  # noqa: E402
from research.programma6 import seconda as sc  # noqa: E402
from research.programma6 import sesta as se  # noqa: E402
from research.programma6 import terza as te  # noqa: E402
from research.programma6 import ventiquattresima as vq  # noqa: E402
from research.programma6.motore import MAKER  # noqa: E402
from research.programma7 import prima as pr  # noqa: E402
from research.programma7 import tredicesima as t13  # noqa: E402
from research.src import vault  # noqa: E402

P7 = RADICE / "research" / "programma7"
P6 = RADICE / "research" / "programma6"
F_F5 = P6 / "risultati_controllo_parita" / "settimane_F5.csv.gz"
F_G11 = P7 / "risultati_tredicesima" / "settimane_G11.csv.gz"
F_G1 = P7 / "risultati_prima" / "settimane_G1.csv.gz"
FILTRI = RADICE / "bot" / "portafoglio" / "filtri_conto_vero.json"
PRIMO = sc.giorno(2021, 1, 4)
ULTIMO = vault.GIORNO_FINE - 6              # 20080, lunedi' 23 dicembre 2024
LUNEDI = np.arange(PRIMO, ULTIMO + 1, 7)
CONF0, CONF1 = sc.giorno(2025, 1, 6), sc.giorno(2026, 9, 28)
SEME, GIRI = 239, 200


def log(*a):
    print(*a, flush=True)


def salva(parte: str, out: dict) -> None:
    f = QUI / f"prova239_2026-12-17_esito_{parte}.json"
    f.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    log(f"scritto {f.name}")


def leggi(f, col="netto") -> pd.Series:
    return pd.read_csv(f, index_col=0)[col].astype(float)


# ----------------------------------------------------------------------------------------------------------------------------- misure
def sharpe(x) -> float:
    x = np.asarray(x, float)
    return float(x.mean() / x.std(ddof=1) * math.sqrt(52)) if x.std(ddof=1) > 0 else 0.0


def eq(x):
    return np.concatenate([[1.0], np.cumprod(1 + np.asarray(x, float))])


def disc(x) -> float:
    e = eq(x)
    return float((e / np.maximum.accumulate(e) - 1).min())


def comp(x) -> float:
    return float(eq(x)[-1] - 1)


def anni_comp(x: pd.Series) -> dict:
    a = pd.to_datetime(x.index.to_numpy() * 86400, unit="s").year
    return {int(k): float(v) for k, v in ((1 + x).groupby(a).prod() - 1).items()}


def numeri(x: pd.Series) -> dict:
    return {"sharpe": sharpe(x), "composto": comp(x), "discesa": disc(x), "anni": anni_comp(x), "settimane": int(len(x))}


def riferimento(f5: pd.Series, q: pd.Series, peso=0.8, costo=0.0005) -> pd.Series:
    b, x = f5.to_numpy(float), q.to_numpy(float)
    r = peso * b + (1 - peso) * x
    wq = (1 - peso) * (1 + x) / (peso * (1 + b) + (1 - peso) * (1 + x))
    sp = np.abs(wq - (1 - peso))
    sp[-1] = 0.0
    return pd.Series(r - costo * sp, index=f5.index)


def criteri(m: pd.Series, f5: pd.Series, rif: pd.Series, compagna: pd.Series, w: float, giri=GIRI, seme=SEME) -> dict:
    sb, sm = sharpe(f5), sharpe(m)
    rng = np.random.default_rng(seme)
    gv = compagna.to_numpy()
    gains = np.array([sharpe(w * f5.to_numpy() + (1 - w) * rng.permutation(gv)) - sb for _ in range(giri)])
    nb = sum(v < 0 for v in anni_comp(f5).values())
    nm = sum(v < 0 for v in anni_comp(m).values())
    return {"sharpe": sm, "guadagno": sm - sb, "p95": float(np.percentile(gains, 95)), "c1": bool(sm - sb >= 0.10),
            "c2": bool(disc(m) >= disc(f5)), "c3": bool(nm <= nb), "c4": bool(sm > sharpe(rif) and disc(m) >= disc(rif)),
            "c5": bool(sm - sb > np.percentile(gains, 95)), "discesa": disc(m), "composto": comp(m)}


# ------------------------------------------------------------------------------------------------- candele orarie e costi a limite
def carica_ore(pan, giorni, usati) -> dict:
    f = CACHE / "ore_239.pkl"
    if f.exists():
        with open(f, "rb") as h:
            H = pickle.load(h)
        if set(usati) <= set(H["fatti"]):
            return H
    else:
        H = {k: np.full((len(giorni), len(pan["simboli"])), np.nan) for k in ("O0", "H0", "L0", "O1")}
        H["ok"] = np.zeros((len(giorni), len(pan["simboli"])), bool)
        H["fatti"] = []
    ore0, ore1 = giorni * 24, giorni * 24 + 1
    for n, j in enumerate(usati):
        if j in H["fatti"]:
            continue
        b = es.ore_di(pan["simboli"][j])
        H["fatti"].append(j)
        if b.empty:
            continue
        b = b[~b.index.duplicated(keep="last")]
        x0, x1 = b.reindex(ore0), b.reindex(ore1)
        H["O0"][:, j], H["H0"][:, j], H["L0"][:, j] = x0["open"].to_numpy(), x0["high"].to_numpy(), x0["low"].to_numpy()
        H["O1"][:, j] = x1["open"].to_numpy()
        H["ok"][:, j] = np.isfinite(x0[["open", "high", "low", "close"]].to_numpy()).all(axis=1) & \
            np.isfinite(x1[["open", "high", "low", "close"]].to_numpy()).all(axis=1)
        if n % 50 == 0:
            log(f"ore {n}/{len(usati)}")
    with open(f, "wb") as h:
        pickle.dump(H, h)
    return H


def tasso(D, H, costo, oltre=0.0, modo="limite"):
    if modo == "mercato":
        return np.broadcast_to(costo[None, :], D.shape), np.zeros(D.shape, bool)
    if modo.startswith("misto"):
        q = float(modo[5:])
        t0_, preso0 = tasso(D, H, costo, 0.0, "limite")
        return (1 - q) * t0_ + q * costo[None, :], preso0
    O0, H0, L0, O1, ok = H["O0"], H["H0"], H["L0"], H["O1"], H["ok"]
    compra = D > 0
    with np.errstate(invalid="ignore", divide="ignore"):
        preso = np.where(compra, L0 < O0 * (1 - oltre), H0 > O0 * (1 + oltre))
        contro = np.where(compra, O1 / O0 - 1, 1 - O1 / O0)
    t = np.where(ok & preso, MAKER, np.where(ok, costo[None, :] + np.nan_to_num(contro), costo[None, :]))
    return t, ok & preso


def conto_giorni(W, R, F, costo, giorni, H, oltre=0.0, modo="limite"):
    g = te.conto(W, R, F, costo)
    D = cu.variazioni(W, R)
    t, preso = tasso(D, H, costo, oltre, modo)
    nz = np.abs(D) > 1e-9
    g["spese"] = (np.abs(D) * t * nz).sum(axis=1)
    g["netto"] = g["lordo"] - g["spese"] - g["funding"]
    return g, int(nz.sum()), int((nz & preso).sum())


def settimana_somma(g: pd.DataFrame, giorni) -> pd.Series:
    return g["netto"].groupby(pr.lunedi_del_giorno(giorni)).sum()


def settimana_composta(g: pd.DataFrame, giorni) -> pd.Series:
    return (1 + g["netto"]).groupby(pr.lunedi_del_giorno(giorni)).prod() - 1


# ------------------------------------------------------------------------------------------------------------------- calcolo base
def base() -> dict:
    f = CACHE / "base_239.pkl"
    if f.exists():
        with open(f, "rb") as h:
            return pickle.load(h)
    t = time.time()
    pan = sc.pannello()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    costo = sc.costi_moneta(pan["simboli"])
    Wt = vq.pesi_banda(np.where(np.isfinite(sig), -se.funding_7(pan, lun), np.nan), ps["U"], sig)
    giorni = np.arange(se.INIZIO, pr.FINE, dtype=np.int64)
    idx = giorni - pan["t0"]
    Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
    sigd = ot.sigma_30(pan, idx)
    W11 = vq.pesi_banda(np.where(np.isfinite(sigd), t13.segnale_fresco(pan, idx, Ud), np.nan), Ud, sigd)
    W1 = vq.pesi_banda(np.where(np.isfinite(sigd), -se.funding_7(pan, idx), np.nan), Ud, sigd)
    R, F = sc.rendimenti(pan)[idx], np.nan_to_num(pan["funding"][idx])
    usati = sorted(set(np.flatnonzero(np.abs(W11).sum(axis=0) > 0).tolist()))
    H = carica_ore(pan, giorni, usati)
    out = {"Wt": Wt, "lunedi": ps["lunedi"], "Rw": ps["R"], "Fw": ps["F"], "W11": W11, "W1": W1, "giorni": giorni, "R": R, "F": F,
           "costo": costo, "simboli": list(pan["simboli"]), "conti": {}}
    f5 = te.conto(Wt, ps["R"], ps["F"], costo)
    f5.index = ps["lunedi"]
    out["conti"]["F5"] = f5
    for nome, (oltre, modo) in {"G11_tocco": (0.0, "limite"), "G11_mercato": (0.0, "mercato"), "G11_misto0.27": (0.0, "misto0.27"),
                                "G11_oltre5": (0.0005, "limite"), "G11_oltre10": (0.001, "limite")}.items():
        g, n, p = conto_giorni(W11, R, F, costo, giorni, H, oltre, modo)
        out["conti"][nome] = {"giorni": g, "variazioni": n, "a_limite": p}
        log(nome, n, p, round(time.time() - t))
    g, n, p = conto_giorni(W1, R, F, costo, giorni, H, 0.0, "limite")
    out["conti"]["G1_tocco"] = {"giorni": g, "variazioni": n, "a_limite": p}
    with open(f, "wb") as h:
        pickle.dump(out, h)
    log("base", round(time.time() - t), "s")
    return out


def serie_g11(b, nome="G11_tocco", composta=False) -> pd.Series:
    g = b["conti"][nome]["giorni"]
    return (settimana_composta if composta else settimana_somma)(g, b["giorni"])


def quota_btc() -> pd.Series:
    from research.programma7.duecentocinquesima import quota
    return quota(vault.pannello_sviluppo(), pd.Index(LUNEDI), False)


# ----------------------------------------------------------------------------------------------------------------------------- parti
def parte_rifai():
    import research.programma7.duecentotrentanovesima as m
    from research.src import prove
    m.RIS = CACHE / "rifai_239"
    prove.registra = lambda *a, **k: None
    m.prove.registra = prove.registra
    m.main()
    nuovo = json.loads((m.RIS / "risultati.json").read_text())
    vecchio = json.loads((P7 / "risultati_duecentotrentanovesima" / "risultati.json").read_text())

    def piatto(d, p=""):
        o = {}
        for k, v in d.items():
            if isinstance(v, dict):
                o.update(piatto(v, p + k + "."))
            elif isinstance(v, (int, float)) and not isinstance(v, bool):
                o[p + k] = float(v)
        return o
    a, b_ = piatto(nuovo), piatto(vecchio)
    diff = {k: (a[k], b_.get(k)) for k in a if k in b_ and abs(a[k] - b_[k]) > 1e-9 and "commit" not in k}
    fs = sorted(m.RIS.glob("miscela_*.csv.gz"))
    serie_uguali = {f.name: float(np.abs(leggi(f) - leggi(P7 / "risultati_duecentotrentanovesima" / f.name)).max()) for f in fs}
    salva("rifai", {"numeri_diversi": diff, "numeri_confrontati": len(set(a) & set(b_)), "serie_max_diff": serie_uguali,
                    "esame_accanto": nuovo.get("esame_accanto")})


def parte_serie():
    out = {}
    for nome, f in {"F5": F_F5, "G11": F_G11, "G1": F_G1}.items():
        df = pd.read_csv(f, index_col=0)
        ix = df.index.to_numpy()
        d = {"colonne": list(df.columns), "primo": sc.data(int(ix.min())), "ultimo": sc.data(int(ix.max())), "righe": len(df),
             "unico": bool(df.index.is_unique), "ordinato": bool(df.index.is_monotonic_increasing),
             "tutti_lunedi": bool(((ix + 3) % 7 == 0).all()), "passi_diversi_da_7": int((np.diff(ix) != 7).sum()),
             "nan_netto": int(df["netto"].isna().sum())}
        if {"lordo", "spese", "funding"} <= set(df.columns):
            d["netto_meno_conto_max"] = float(np.abs(df["netto"] - (df["lordo"] - df["spese"] - df["funding"])).max())
        x = df["netto"]
        s = x[(x.index >= PRIMO) & (x.index <= ULTIMO)]
        d["sviluppo"] = {"settimane": len(s), "min": float(s.min()), "max": float(s.max()), "zeri": int((s == 0).sum()),
                         "spese_annue": float(df.loc[s.index, "spese"].mean() * 52) if "spese" in df else None,
                         "funding_annuo": float(df.loc[s.index, "funding"].mean() * 52) if "funding" in df else None,
                         "lordo_annuo": float(df.loc[s.index, "lordo"].mean() * 52) if "lordo" in df else None}
        out[nome] = d
    f5, g11 = leggi(F_F5), leggi(F_G11)
    c = f5.index.intersection(g11.index)
    out["comuni"] = {"settimane": len(c), "primo": sc.data(int(c.min())), "ultimo": sc.data(int(c.max()))}
    out["lunedi_regole"] = {"n": len(LUNEDI), "primo": sc.data(int(LUNEDI[0])), "ultimo": sc.data(int(LUNEDI[-1])),
                            "fine_settimana_ultima": sc.data(int(LUNEDI[-1]) + 6)}
    salva("serie", out)


def parte_base():
    b = base()
    out = {k: {"variazioni": v["variazioni"], "a_limite": v["a_limite"], "quota_a_limite": v["a_limite"] / max(1, v["variazioni"])}
           for k, v in b["conti"].items() if isinstance(v, dict)}
    salva("base", out)


def parte_confronto():
    b = base()
    f5r = b["conti"]["F5"]["netto"]
    g11r = serie_g11(b)
    out = {}
    for nome, rif, nuovo in (("F5", leggi(F_F5), f5r), ("G11", leggi(F_G11), g11r)):
        for per, a, z in (("sviluppo", PRIMO, ULTIMO), ("conferma", CONF0, CONF1)):
            ix = np.arange(a, z + 1, 7)
            x, y = rif.reindex(ix), nuovo.reindex(ix)
            out[f"{nome}_{per}"] = {"settimane_diverse_1e-9": int((np.abs(x - y) > 1e-9).sum()), "max_diff": float(np.abs(x - y).max()),
                                    "corr": float(np.corrcoef(x, y)[0, 1]), "sharpe_file": sharpe(x), "sharpe_rifatto": sharpe(y),
                                    "composto_file": comp(x), "composto_rifatto": comp(y)}
    salva("confronto", out)


def mix(f5, g, w=0.5):
    return w * f5 + (1 - w) * g


def parte_esecuzione():
    b = base()
    f5 = leggi(F_F5).reindex(LUNEDI)
    rif = riferimento(f5, quota_btc())
    out = {"F5": numeri(f5), "riferimento": numeri(rif)}
    for nome in ("G11_tocco", "G11_misto0.27", "G11_oltre5", "G11_oltre10", "G11_mercato"):
        for composta in (False, True):
            g = serie_g11(b, nome, composta).reindex(LUNEDI)
            m = mix(f5, g)
            k = nome + ("_composta" if composta else "")
            out[k] = {"G11": numeri(g), "miscela": numeri(m), "criteri": criteri(m, f5, rif, g, 0.5),
                      "spese_annue_G11": float(b["conti"][nome]["giorni"]["spese"].groupby(pr.lunedi_del_giorno(b["giorni"])).sum()
                                               .reindex(LUNEDI).mean() * 52)}
    g = serie_g11(b, "G1_tocco").reindex(LUNEDI)
    out["G1_tocco_al_posto_di_G11"] = {"G1": numeri(g), "miscela": numeri(mix(f5, g)), "criteri": criteri(mix(f5, g), f5, rif, g, 0.5)}
    g1f = leggi(F_G1).reindex(LUNEDI)
    out["G1_file_al_posto_di_G11"] = {"miscela": numeri(mix(f5, g1f)), "criteri": criteri(mix(f5, g1f), f5, rif, g1f, 0.5)}
    salva("esecuzione", out)


def parte_caso():
    f5 = leggi(F_F5).reindex(LUNEDI)
    g11 = leggi(F_G11).reindex(LUNEDI)
    m = mix(f5, g11)
    sb, sm = sharpe(f5), sharpe(m)
    rng = np.random.default_rng(SEME)
    cors, gains = [], []
    for _ in range(GIRI):
        p = rng.permutation(g11.to_numpy())
        cors.append(np.corrcoef(f5, p)[0, 1])
        gains.append(sharpe(0.5 * f5.to_numpy() + 0.5 * p) - sb)
    rho = float(np.corrcoef(f5, g11)[0, 1])
    s5, s11 = f5.std(), g11.std()
    teorico = {}
    for r in (rho, 0.5, 0.25, 0.0):
        mu = 0.5 * f5.mean() + 0.5 * g11.mean()
        sd = math.sqrt(0.25 * s5 ** 2 + 0.25 * s11 ** 2 + 0.5 * r * s5 * s11)
        teorico[f"{r:.2f}"] = mu / sd * math.sqrt(52) - sb
    # bootstrap a blocchi accoppiato (stessi blocchi per F5 e G11: conserva la correlazione)
    boot = {}
    x5, x11 = f5.to_numpy(), g11.to_numpy()
    n = len(x5)
    for bl in (4, 8, 13, 26):
        rng2 = np.random.default_rng(2026)
        d = []
        for _ in range(5000):
            st = rng2.integers(0, n, size=n // bl + 1)
            ii = np.concatenate([(np.arange(s, s + bl) % n) for s in st])[:n]
            a, c = x5[ii], x11[ii]
            d.append(sharpe(0.5 * a + 0.5 * c) - sharpe(a))
        d = np.array(d)
        boot[str(bl)] = {"media": float(d.mean()), "quota_sotto_0": float((d <= 0).mean()), "quota_sotto_0_10": float((d < 0.10).mean()),
                         "p5": float(np.percentile(d, 5)), "p95": float(np.percentile(d, 95))}
    # la stessa regola 5 per compagne con Sharpe e correlazione note: G1 (file), F5 stessa sfasata di 26 settimane
    g1 = leggi(F_G1).reindex(LUNEDI)
    altri = {}
    for nome, c in {"G1": g1, "F5_sfasata_26": pd.Series(np.roll(x5, 26), index=f5.index)}.items():
        mm = mix(f5, c)
        rr = np.random.default_rng(SEME)
        gg = [sharpe(0.5 * x5 + 0.5 * rr.permutation(c.to_numpy())) - sb for _ in range(GIRI)]
        altri[nome] = {"corr": float(np.corrcoef(f5, c)[0, 1]), "sharpe": sharpe(c), "guadagno": sharpe(mm) - sb, "p95": float(np.percentile(gg, 95))}
    # per anno: guadagno di Sharpe della miscela su F5
    anni = pd.to_datetime(f5.index.to_numpy() * 86400, unit="s").year
    per_anno = {int(a): {"F5": sharpe(f5[anni == a]), "G11": sharpe(g11[anni == a]), "miscela": sharpe(m[anni == a]),
                         "corr": float(np.corrcoef(f5[anni == a], g11[anni == a])[0, 1])} for a in sorted(set(anni))}
    senza21 = anni >= 2022
    salva("caso", {"rho": rho, "corr_mescolate_media": float(np.mean(cors)), "corr_mescolate_p5_p95": [float(np.percentile(cors, 5)), float(np.percentile(cors, 95))],
                   "guadagno_vero": sm - sb, "guadagni_mescolati_media": float(np.mean(gains)), "p95": float(np.percentile(gains, 95)),
                   "quota_giri_sotto_vero": float((np.array(gains) < sm - sb).mean()), "teorico_guadagno_per_correlazione": teorico,
                   "bootstrap_accoppiato": boot, "regola5_su_altre_compagne": altri, "per_anno": per_anno,
                   "dal_2022": {"F5": sharpe(f5[senza21]), "G11": sharpe(g11[senza21]), "miscela": sharpe(m[senza21])}})


def esame_di(serie: dict, base_mazzo, famiglia_in_v=True) -> dict:
    e = ast.esame(nuove=serie, candidate=list(serie), base=base_mazzo)
    out = {"_mazzo": {"famiglie": e["in_vigore"]["famiglie"], "in_v": e["in_vigore"]["in_v"], "dev_v": e["in_vigore"]["deviazione_v"],
                      "serie": e["in_vigore"]["serie"]}}
    sr_all, soli = dict(base_mazzo[0]), list(base_mazzo[1])
    sr_all.update({n: ast.periodo(s) for n, s in serie.items()})
    gr_b = ast._senza(e["gruppi"], sr_all, ast.BOCCIATE_DAL_REVISORE)
    N = e["in_vigore"]["famiglie"]
    for n, c in e["candidate"].items():
        fam = next((g for g in gr_b if n in g["membri"]), None)
        r = {"probabilita": c["in_vigore"]["probabilita"], "t_robusto": c["in_vigore"]["t"], "sett_efficaci": c["in_vigore"]["settimane_efficaci"],
             "esito": c["in_vigore"]["esito"], "sharpe": c["misure"]["sharpe"], "settimane": c["misure"]["settimane"],
             "regola_prima": c["non_ufficiali"]["regola_fino_al_27_novembre"]["probabilita"],
             "controllo_13": (c["non_ufficiali"]["controllo_13_ritardi"] or {}).get("probabilita"),
             "gruppo_n": len(c["gruppo"]), "gruppo_esempi": sorted(c["gruppo"])[:12]}
        if famiglia_in_v and fam is not None:
            tv = [(g["sharpe"], g["settimane"]) for g in gr_b if g is not fam]
            v = [sr for sr, w in tv if abs(sr * math.sqrt(w / 52)) <= 3] + [fam["sharpe"]]
            v += [float(x) for x in soli if abs(float(x) * math.sqrt(getattr(x, "settimane", 300) / 52)) <= 3]
            m = c["misure"]
            r["probabilita_famiglia_in_v"] = te.sharpe_corretto(m["sharpe"], c["in_vigore"]["settimane_efficaci"], m["asimmetria"], m["curtosi"],
                                                                v, 52, n_prove=N)
            r["famiglia"] = {"membri": len(fam["membri"]), "sharpe": fam["sharpe"], "settimane": fam["settimane"]}
        out[n] = r
    return out


def parte_esame():
    b = base()
    bm = ast.mazzo()
    f5 = leggi(F_F5).reindex(LUNEDI)
    g11 = leggi(F_G11).reindex(LUNEDI)
    serie = {"239 50_50": mix(f5, g11), "239x F5_sola": f5, "239x G11_sola": g11}
    for nome in ("G11_misto0.27", "G11_oltre5", "G11_mercato"):
        serie[f"239x 50_50 {nome}"] = mix(f5, serie_g11(b, nome).reindex(LUNEDI))
    serie["239x 50_50 composta"] = mix(f5, serie_g11(b, "G11_tocco", True).reindex(LUNEDI))
    serie["239x 50_50 G1"] = mix(f5, leggi(F_G1).reindex(LUNEDI))
    out = {}                         # una alla volta: ogni candidata entra nel mazzo da sola
    for n, s in serie.items():
        r = esame_di({n: s}, bm)
        out[n] = r[n] | {"mazzo": r["_mazzo"]}
        log(n, round(out[n]["probabilita"], 3), round(out[n].get("probabilita_famiglia_in_v", float("nan")), 3))
    salva("esame", out)


def parte_sensi():
    bm = ast.mazzo()
    f5 = leggi(F_F5).reindex(LUNEDI)
    g11 = leggi(F_G11).reindex(LUNEDI)
    rif = riferimento(f5, quota_btc())
    out = {}
    for w in (0.40, 0.45, 0.50, 0.55, 0.60, 0.70, 0.30):
        m = mix(f5, g11, w)
        r = esame_di({f"239x peso {w:.2f}": m}, bm, famiglia_in_v=False)[f"239x peso {w:.2f}"]
        out[f"{w:.2f}"] = {"criteri": criteri(m, f5, rif, g11, w), "probabilita": r["probabilita"], "t": r["t_robusto"]}
        log(w, out[f"{w:.2f}"]["criteri"]["sharpe"], round(r["probabilita"], 3))
    # inizio spostato: senza il 2021, senza il primo semestre
    for nome, a in (("dal_2021-07", sc.giorno(2021, 7, 5)), ("dal_2022", sc.giorno(2022, 1, 3))):
        ix = LUNEDI[LUNEDI >= a]
        out[nome] = {"F5": sharpe(f5.reindex(ix)), "miscela": sharpe(mix(f5, g11).reindex(ix)), "rif": sharpe(rif.reindex(ix)),
                     "disc_F5": disc(f5.reindex(ix)), "disc_mis": disc(mix(f5, g11).reindex(ix)), "disc_rif": disc(rif.reindex(ix))}
    salva("sensi", out)


def parte_misure():
    f5 = leggi(F_F5).reindex(LUNEDI)
    g11 = leggi(F_G11).reindex(LUNEDI)
    m = mix(f5, g11)
    q = quota_btc()
    out = {}
    for nome, x in (("miscela", m), ("F5", f5), ("G11", g11)):
        e = eq(x)
        dd = e / np.maximum.accumulate(e) - 1
        # durata della discesa piu' lunga (settimane sotto il massimo)
        lung, cur = 0, 0
        for v in dd[1:]:
            cur = cur + 1 if v < 0 else 0
            lung = max(lung, cur)
        neg = x[x < 0]
        sortino = float(x.mean() / math.sqrt((np.minimum(x, 0) ** 2).mean()) * math.sqrt(52))
        guad = float(np.log1p(x).sum())
        top5 = float(np.log1p(x.sort_values(ascending=False).iloc[:5]).sum() / guad)
        mesi = pd.to_datetime(x.index.to_numpy() * 86400, unit="s").to_period("M")
        lm = np.log1p(x).groupby(mesi).sum()
        top3m = float(lm.sort_values(ascending=False).iloc[:3].sum() / guad)
        out[nome] = {"sharpe": sharpe(x), "sortino": sortino, "composto": comp(x), "annuo_composto": float(eq(x)[-1] ** (52 / len(x)) - 1),
                     "discesa": disc(x), "durata_discesa_settimane": lung, "settimane_negative": int(len(neg)),
                     "quota_top5_settimane": top5, "quota_top3_mesi": top3m, "peggiore_settimana": float(x.min()),
                     "anni": anni_comp(x)}
    # clima: Bitcoin nelle 13 settimane (trimestre solare) > +15% rialzo, < -15% ribasso, altrimenti laterale (definizione dell'audit)
    trim = pd.to_datetime(LUNEDI * 86400, unit="s").to_period("Q")
    qb = (1 + q).groupby(trim).prod() - 1
    clima = {t: ("rialzo" if v > 0.15 else "ribasso" if v < -0.15 else "laterale") for t, v in qb.items()}
    cl = np.array([clima[t] for t in trim])
    out["clima"] = {c: {"trimestri": int(sum(1 for v in clima.values() if v == c)), "settimane": int((cl == c).sum()),
                        "F5_annuo": float(f5[cl == c].mean() * 52), "G11_annuo": float(g11[cl == c].mean() * 52),
                        "miscela_annuo": float(m[cl == c].mean() * 52), "F5_sharpe": sharpe(f5[cl == c]), "miscela_sharpe": sharpe(m[cl == c])}
                    for c in ("rialzo", "laterale", "ribasso")}
    out["corr_btc"] = {"F5": float(np.corrcoef(f5, q)[0, 1]), "G11": float(np.corrcoef(g11, q)[0, 1]), "miscela": float(np.corrcoef(m, q)[0, 1])}
    salva("misure", out)


def parte_trecento():
    b = base()
    f5w = te.conto(1.5 * b["Wt"], b["Rw"], b["Fw"], b["costo"])
    f5w.index = b["lunedi"]
    f5_3 = f5w["netto"].reindex(LUNEDI)
    H = None
    with open(CACHE / "ore_239.pkl", "rb") as h:
        H = pickle.load(h)
    out = {}
    for nome, (oltre, modo) in {"tocco": (0.0, "limite"), "misto0.27": (0.0, "misto0.27")}.items():
        g, _, _ = conto_giorni(1.5 * b["W11"], b["R"], b["F"], b["costo"], b["giorni"], H, oltre, modo)
        g11_3 = settimana_somma(g, b["giorni"]).reindex(LUNEDI)
        m3 = mix(f5_3, g11_3)
        rif3 = riferimento(f5_3, quota_btc())
        out[nome] = {"F5": numeri(f5_3), "G11": numeri(g11_3), "miscela": numeri(m3), "criteri": criteri(m3, f5_3, rif3, g11_3, 0.5),
                     "rif_80_20": numeri(rif3)}
        if nome == "tocco":
            bm = ast.mazzo()
            out["esame_miscela_300"] = esame_di({"239x 50_50 al 300": m3}, bm, famiglia_in_v=True)["239x 50_50 al 300"]
            # stop del conto a -35% sul conto composto settimanale (le settimane intere: misura per difetto)
            for nn, x in (("miscela", m3), ("F5", f5_3)):
                e = eq(x)
                out[f"stop35_settimanale_{nn}"] = int(((e / np.maximum.accumulate(e) - 1) <= -0.35).sum())
    salva("trecento", out)


def pesi_giornalieri_f5(b) -> np.ndarray:
    """I pesi di F5 per giorno come frazione del suo capitale all'inizio del giorno: quelli del lunedi', che derivano col prezzo."""
    giorni, R = b["giorni"], np.nan_to_num(b["R"])
    lun = pr.lunedi_del_giorno(giorni)
    pos = np.searchsorted(b["lunedi"], lun)
    W = np.zeros_like(b["W11"])
    for k in range(len(giorni)):
        if k == 0 or lun[k] != lun[k - 1]:
            x = b["Wt"][pos[k]].copy()
        W[k] = x
        rr = float((x * R[k]).sum())
        x = x * (1 + R[k]) / (1 + rr) if 1 + rr > 0 else np.zeros_like(x)
    return W


def parte_rischio():
    b = base()
    pan = sc.pannello()
    idx = b["giorni"] - pan["t0"]
    O, Hh, L, C = (pan[k][idx] for k in ("open", "high", "low", "close"))
    W5 = pesi_giornalieri_f5(b)
    Wm = 1.5 * (0.5 * W5 + 0.5 * b["W11"])           # al 300%: meta' e meta' del capitale del giorno
    with np.errstate(invalid="ignore", divide="ignore"):
        su, giu = np.nan_to_num(Hh / O - 1), np.nan_to_num(L / O - 1)
    peggio = np.where(Wm > 0, Wm * giu, Wm * su).sum(axis=1)             # tutti i lunghi al minimo e i corti al massimo del giorno
    giorno = (Wm * np.nan_to_num(b["R"])).sum(axis=1)
    sv = (b["giorni"] >= PRIMO) & (b["giorni"] <= ULTIMO + 6)
    lorda = np.abs(Wm).sum(axis=1)
    netta = Wm.sum(axis=1)
    per_moneta = np.abs(Wm).max(axis=1)
    k = int(np.argmin(np.where(sv, peggio, 0)))
    k2 = int(np.argmin(np.where(sv, giorno, 0)))
    # quanto si compensano le due meta' (al 200% per lato 1): lorda della somma contro somma delle lorde
    sep = 0.5 * np.abs(W5).sum(axis=1) + 0.5 * np.abs(b["W11"]).sum(axis=1)
    ins = np.abs(0.5 * W5 + 0.5 * b["W11"]).sum(axis=1)
    opposti = ((np.sign(W5) * np.sign(b["W11"])) < 0).sum(axis=1)
    entrambi = ((W5 != 0) & (b["W11"] != 0)).sum(axis=1)
    salva("rischio", {"sviluppo": {
        "peggiore_limite_giorno": float(peggio[sv].min()), "data_peggiore_limite": sc.data(int(b["giorni"][k])),
        "peggiore_giorno_chiusure": float(giorno[sv].min()), "data_peggiore_giorno": sc.data(int(b["giorni"][k2])),
        "lorda_media": float(lorda[sv].mean()), "lorda_max": float(lorda[sv].max()), "netta_min": float(netta[sv].min()),
        "netta_max": float(netta[sv].max()), "peso_moneta_max": float(per_moneta[sv].max()), "peso_moneta_p99": float(np.percentile(per_moneta[sv], 99)),
        "compensazione_lorda_insieme_su_separate": float(ins[sv].mean() / sep[sv].mean()),
        "monete_in_lati_opposti_media": float(opposti[sv].mean()), "monete_in_entrambe_media": float(entrambi[sv].mean())},
        "liquidazione_soglie": "margine di mantenimento 1-5% del valore: con lorda 3 la liquidazione arriva fra -85% e -97% del conto"})


def carica_filtri(simboli):
    f = json.loads(FILTRI.read_text(encoding="utf-8"))["filtri"]
    nomi = [sc.simbolo_base(s)[0] for s in simboli]
    vmin = np.array([float(f[s]["valore_minimo"]) if s in f else 5.0 for s in nomi])
    passo = np.array([float(f[s]["passo"]) if s in f else 0.0 for s in nomi])
    qmin = np.array([float(f[s]["quantita_minima"]) if s in f else 0.0 for s in nomi])
    return vmin, passo, qmin


def simula(b, pan, capitale, peso5, minimi=True, leva=1.5, dal=PRIMO, al=ULTIMO + 7):
    """Il conto vero simulato a partire vuoto: la parte F5 (peso5) fissa le quantita' il lunedi' (e le tiene la settimana), la parte G11
    (1-peso5) le rifa' ogni giorno; sullo stesso conto si manda solo la differenza netta per moneta. Minimi veri (`filtri_conto_vero.json`),
    variazioni arrotondate al passo, saltate sotto il valore o la quantita' minima (anche le chiusure, come il bot). Costi a mercato
    (commissione + scarto) su tutto, funding sul valore tenuto."""
    giorni = b["giorni"]
    sel = (giorni >= dal) & (giorni < al)
    gg = giorni[sel]
    idx = gg - pan["t0"]
    P = pan["open"][idx]
    R = np.nan_to_num(b["R"][sel])
    F = np.nan_to_num(b["F"][sel])
    W11 = b["W11"][sel]
    lun = pr.lunedi_del_giorno(gg)
    pos = np.searchsorted(b["lunedi"], lun)
    vmin, passo, qmin = carica_filtri(b["simboli"])
    S = W11.shape[1]
    q = np.zeros(S)
    q5 = np.zeros(S)
    E = float(capitale)
    righe, voluti, saltati, val_voluto, val_saltato = [], 0, 0, 0.0, 0.0
    costo = b["costo"]
    for k in range(len(gg)):
        p = P[k]
        vivo = np.isfinite(p) & (p > 0)
        pz = np.where(vivo, p, 1.0)
        if k == 0 or lun[k] != lun[k - 1]:
            q5 = np.where(vivo, leva * peso5 * b["Wt"][pos[k]] * E / pz, 0.0)
        q5 = np.where(vivo, q5, 0.0)
        obi = q5 + np.where(vivo, leva * (1 - peso5) * W11[k] * E / pz, 0.0)
        spese = 0.0
        morte = (q != 0) & ~vivo
        q[morte] = 0.0
        delta = obi - q
        da_fare = vivo & (np.abs(delta * np.nan_to_num(p)) > 1e-9)
        if minimi:
            qa = np.abs(delta)
            qr = np.where(passo > 0, np.floor(qa / np.where(passo > 0, passo, 1.0) + 1e-9) * passo, qa)
            val = qr * np.nan_to_num(p)
            ok = (qr > 0) & (qr >= qmin - 1e-12) & (val >= vmin - 1e-9)
            d = np.where(da_fare & ok, np.sign(delta) * qr, 0.0)
            voluti += int(da_fare.sum())
            saltati += int((da_fare & (d == 0)).sum())
            val_voluto += float(np.abs(delta[da_fare] * p[da_fare]).sum())
            val_saltato += float(np.abs(delta[da_fare & (d == 0)] * p[da_fare & (d == 0)]).sum())
        else:
            d = np.where(da_fare, delta, 0.0)
        dv = d * np.nan_to_num(p)
        spese += float((np.abs(dv) * costo).sum())
        q = q + d
        if minimi:
            q = np.where(passo > 0, np.round(q / np.where(passo > 0, passo, 1.0)) * passo, q)
        q = np.where(np.abs(q * np.nan_to_num(p)) < 1e-9, 0.0, q)
        valore = np.where(vivo, q * np.nan_to_num(p), 0.0)
        lordo = float((valore * R[k]).sum())
        fund = float((valore * F[k]).sum())
        netto = lordo - spese - fund
        righe.append({"giorno": int(gg[k]), "netto": netto / E, "lorda": float(np.abs(valore).sum() / E),
                      "fuori": float(np.abs(valore / E - np.where(vivo, obi * pz / E, 0)).sum()), "spese": spese / E})
        E = E + netto
        if E <= 0:
            break
    df = pd.DataFrame(righe).set_index("giorno")
    df.attrs = {"voluti": voluti, "saltati": saltati, "quota_saltati": saltati / max(1, voluti),
                "quota_valore_saltato": val_saltato / max(1e-9, val_voluto)}
    return df


def parte_conto():
    b = base()
    pan = sc.pannello()
    out = {}
    casi = {"insieme_1000": (1000, 0.5), "F5_sola_500": (500, 1.0), "G11_sola_500": (500, 0.0), "F5_sola_1000": (1000, 1.0)}
    for nome, (cap, w) in casi.items():
        for minimi in (False, True):
            t = time.time()
            df = simula(b, pan, cap, w, minimi)
            s = (1 + df["netto"]).groupby(pr.lunedi_del_giorno(df.index.to_numpy())).prod() - 1
            s = s.reindex(LUNEDI).fillna(0.0)
            out[f"{nome}_{'minimi' if minimi else 'senza'}"] = {"sharpe": sharpe(s), "composto": comp(s), "discesa": disc(s),
                                                               "spese_annue": float(df["spese"].mean() * 365), "fuori_medio": float(df["fuori"].mean()),
                                                               **df.attrs}
            log(nome, minimi, round(sharpe(s), 3), round(comp(s), 2), df.attrs, round(time.time() - t))
            if nome == "insieme_1000" and not minimi:
                out["_serie_insieme_senza"] = None
    # le due separate da 500 rimesse insieme ogni lunedi' (come la prova) per confronto con il conto unico
    salva("conto", out)


def parte_taglio():
    """Pesi di G11 di alcuni giorni ricalcolati con il pannello fermo al giorno prima (piu' l'apertura del giorno), e pesi di F5 di
    alcuni lunedi' con il pannello fermo alla domenica: se cambiano, la prova guarda avanti."""
    pan = sc.pannello()
    b = base()
    casi = [sc.giorno(2021, 5, 19), sc.giorno(2022, 6, 15), sc.giorno(2023, 3, 9), sc.giorno(2024, 8, 5), sc.giorno(2024, 12, 23)]
    out = {}
    for g in casi:
        i = g - pan["t0"]
        p2 = dict(pan)
        for kk in ("high", "low", "close", "quote_volume", "taker_buy_quote_volume", "funding", "funding_stimato"):
            if kk in p2 and isinstance(p2[kk], np.ndarray) and p2[kk].ndim == 2:
                a = p2[kk].astype(float).copy() if p2[kk].dtype != bool else p2[kk].copy()
                if a.dtype == bool:
                    a[i:] = False
                else:
                    a[i:] = np.nan
                p2[kk] = a
        a = p2["open"].astype(float).copy()
        a[i + 1:] = np.nan
        p2["open"] = a
        ps2 = te.pannello_settimane(p2, log=lambda x: None, indicatori_si=False)
        giorni = np.arange(se.INIZIO, g + 1, dtype=np.int64)
        idx = giorni - pan["t0"]
        Ud = pr.universo_del_giorno(giorni, ps2["lunedi"], ps2["U"]) if (pr.lunedi_del_giorno(np.array([g]))[0] in ps2["lunedi"]) else None
        if Ud is None:
            out[sc.data(g)] = "lunedi' non nel pannello tagliato"
            continue
        sig = ot.sigma_30(p2, idx)
        W = vq.pesi_banda(np.where(np.isfinite(sig), t13.segnale_fresco(p2, idx, Ud), np.nan), Ud, sig)
        k = int(np.flatnonzero(b["giorni"] == g)[0])
        out[sc.data(g)] = {"G11_max_diff": float(np.abs(W[-1] - b["W11"][k]).max()), "monete": int((W[-1] != 0).sum())}
        lu = pr.lunedi_del_giorno(np.array([g]))[0]
        if lu == g:
            lun = ps2["lunedi"] - pan["t0"]
            sg = ot.sigma_30(p2, lun)
            Wt = vq.pesi_banda(np.where(np.isfinite(sg), -se.funding_7(p2, lun), np.nan), ps2["U"], sg)
            j = int(np.flatnonzero(ps2["lunedi"] == g)[0])
            jj = int(np.flatnonzero(b["lunedi"] == g)[0])
            out[sc.data(g)]["F5_max_diff"] = float(np.abs(Wt[j] - b["Wt"][jj]).max())
        log(sc.data(g), out[sc.data(g)])
    salva("taglio", out)


def parte_dati():
    """Buchi, giorni fermi, funding stimato e regolamenti nel periodo per le monete tenute da F5 o G11."""
    pan = sc.pannello()
    b = base()
    giorni = b["giorni"]
    sv = (giorni >= PRIMO) & (giorni <= ULTIMO + 6)
    cf = (giorni >= CONF0) & (giorni <= CONF1 + 6)
    W5 = pesi_giornalieri_f5(b)
    tenute = (np.abs(W5) + np.abs(b["W11"])) > 0
    idx = giorni - pan["t0"]
    C, V = pan["close"][idx], pan["quote_volume"][idx]
    fs = pan["funding_stimato"][idx] if "funding_stimato" in pan else np.zeros_like(C, bool)
    out = {}
    for nome, m in (("sviluppo", sv), ("conferma", cf)):
        T = tenute[m]
        c, v, f = C[m], V[m], fs[m]
        prima = np.vstack([np.full((1, c.shape[1]), np.nan), c[:-1]])
        out[nome] = {"giorni_moneta_tenuti": int(T.sum()), "tenuti_senza_chiusura": int((T & ~np.isfinite(c)).sum()),
                     "tenuti_fermi_volume_zero": int((T & (np.nan_to_num(v) == 0) & (c == prima)).sum()),
                     "tenuti_funding_stimato": int((T & (f.astype(bool) if f.dtype != bool else f)).sum()),
                     "giorni_tutti_senza_chiusura": int((~np.isfinite(c)).all(axis=1).sum())}
    with np.errstate(invalid="ignore", divide="ignore"):
        r = C[1:] / C[:-1] - 1
    T1 = tenute[1:] & sv[1:, None]
    out["sviluppo"]["rendimenti_giorno_oltre_100pct_tenuti"] = int((T1 & (np.abs(np.nan_to_num(r)) > 1.0)).sum())
    # giorni del calendario che mancano a tutte le monete (archivio) dentro lo sviluppo
    mancanti = [sc.data(int(g)) for g, mm in zip(giorni, (~np.isfinite(C)).all(axis=1)) if mm and PRIMO <= g <= ULTIMO + 6]
    out["giorni_mancanti_a_tutte"] = mancanti[:20]
    salva("dati", out)


def parte_ore_rischio():
    """I 6 giorni peggiori del limite giornaliero, rifatti ora per ora (voce 52): per ogni ora, tutti i lunghi al minimo dell'ora e i corti
    al massimo, rispetto all'apertura del giorno a cui si fissano i pesi; e la chiusura peggiore di un'ora (posizioni vere)."""
    b = base()
    pan = sc.pannello()
    idx = b["giorni"] - pan["t0"]
    O, Hh, L = (pan[k][idx] for k in ("open", "high", "low"))
    W5 = pesi_giornalieri_f5(b)
    Wm = 1.5 * (0.5 * W5 + 0.5 * b["W11"])
    with np.errstate(invalid="ignore", divide="ignore"):
        peggio = np.where(Wm > 0, Wm * np.nan_to_num(L / O - 1), Wm * np.nan_to_num(Hh / O - 1)).sum(axis=1)
    sv = (b["giorni"] >= PRIMO) & (b["giorni"] <= ULTIMO + 6)
    peggiori = np.argsort(np.where(sv, peggio, 0))[:6]
    out = {}
    lorda = np.abs(Wm).sum(axis=1)
    kmax = int(np.argmax(np.where(sv, lorda, 0)))
    out["lorda_max"] = {"giorno": sc.data(int(b["giorni"][kmax])), "lorda": float(lorda[kmax])}
    for k in peggiori:
        g = int(b["giorni"][k])
        tenute = np.flatnonzero(Wm[k] != 0)
        lim, chi = np.zeros(24), np.zeros(24)
        manca = 0
        for j in tenute:
            o = es.ore_di(b["simboli"][j])
            if o.empty or "open" not in o.columns:
                o = pd.DataFrame(index=np.arange(g * 24, g * 24 + 24), columns=["open", "high", "low", "close"], dtype=float)
            o = o[~o.index.duplicated(keep="last")].reindex(np.arange(g * 24, g * 24 + 24))
            if o["open"].isna().any():
                manca += 1
                o = o.ffill().bfill()
                if o["open"].isna().all():      # senza ore: il minimo e il massimo del giorno in ogni ora (prudente)
                    o = pd.DataFrame({"open": O[k, j], "high": Hh[k, j], "low": L[k, j], "close": pan["close"][idx[k], j]},
                                     index=np.arange(g * 24, g * 24 + 24))
            p0 = O[k, j] if np.isfinite(O[k, j]) else float(o["open"].iloc[0])
            w = Wm[k, j]
            if w > 0:
                lim += w * (o["low"].to_numpy() / p0 - 1)
            else:
                lim += w * (o["high"].to_numpy() / p0 - 1)
            chi += w * (o["close"].to_numpy() / p0 - 1)
        out[sc.data(g)] = {"limite_giorno": float(peggio[k]), "limite_ora_peggiore": float(lim.min()), "ora": int(lim.argmin()),
                           "chiusura_ora_peggiore": float(chi.min()), "monete": int(len(tenute)), "senza_ore": manca}
        log(sc.data(g), out[sc.data(g)])
    salva("ore_rischio", out)


def parte_ritardo():
    """G11 con l'entrata all'apertura delle 01:00 invece che delle 00:00 (rendimenti dalle 01:00 alle 01:00, candele orarie della cache;
    dove manca l'ora, il rendimento del giorno), tutto a mercato nei due casi: il costo di un'ora di ritardo (voce 14)."""
    b = base()
    with open(CACHE / "ore_239.pkl", "rb") as h:
        H = pickle.load(h)
    O1 = H["O1"]
    with np.errstate(invalid="ignore", divide="ignore"):
        R1 = np.vstack([O1[1:] / O1[:-1] - 1, np.full((1, O1.shape[1]), np.nan)])
    R1 = np.where(np.isfinite(R1), R1, b["R"])
    f5 = leggi(F_F5).reindex(LUNEDI)
    out = {"ore_mancanti_quota": float(1 - np.isfinite(O1[:, H["fatti"]]).mean())}
    for nome, RR in (("alle_00", b["R"]), ("alle_01", R1)):
        g = te.conto(b["W11"], RR, b["F"], b["costo"])
        w = settimana_somma(g, b["giorni"]).reindex(LUNEDI)
        m = mix(f5, w)
        out[nome] = {"G11_sharpe": sharpe(w), "G11_composto": comp(w), "miscela_sharpe": sharpe(m), "guadagno": sharpe(m) - sharpe(f5)}
    salva("ritardo", out)


def parte_f5_registro():
    """Da dove puo' venire lo «0,58» di F5 «sulle stesse settimane» scritto nel registro (riga 239): F5 corretta 2021-2024, F5 corretta
    fino al 2026, F5 vecchia (risultati_ventiquattresima) 2021-2024 e fino al 2026."""
    bm = ast.mazzo()
    f5 = leggi(F_F5)
    vecchia = leggi(P6 / "risultati_ventiquattresima" / "settimane_F5.csv.gz")
    casi = {"239y F5 corretta 2021-2024": f5.reindex(LUNEDI), "239y F5 corretta 2021-2026": f5[(f5.index >= PRIMO) & (f5.index <= CONF1)],
            "239y F5 vecchia 2021-2024": vecchia.reindex(LUNEDI), "239y F5 vecchia 2021-2026": vecchia[(vecchia.index >= PRIMO) & (vecchia.index <= CONF1)]}
    out = {}
    for n, x in casi.items():
        r = esame_di({n: x}, bm, famiglia_in_v=False)[n]
        out[n] = {"probabilita": r["probabilita"], "t": r["t_robusto"], "sharpe": r["sharpe"], "settimane": r["settimane"]}
        log(n, out[n])
    salva("f5_registro", out)


PARTI = {"rifai": parte_rifai, "serie": parte_serie, "base": parte_base, "confronto": parte_confronto, "esecuzione": parte_esecuzione,
         "caso": parte_caso, "esame": parte_esame, "sensi": parte_sensi, "misure": parte_misure, "trecento": parte_trecento,
         "rischio": parte_rischio, "conto": parte_conto, "taglio": parte_taglio, "dati": parte_dati, "ore_rischio": parte_ore_rischio, "ritardo": parte_ritardo, "f5_registro": parte_f5_registro}

if __name__ == "__main__":
    PARTI[A.parte]()
