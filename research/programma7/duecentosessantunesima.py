"""Prova 261 (DUECENTOSESSANTUNESIMA.md, regole 2e1e3e6): Bitcoin ed Ether in acquisto quando i grandi conti sono piu' long della folla.
Solo periodo di sviluppo (research/VAULT.md): nessun dato dopo il 31 dicembre 2024; prezzi e funding da vault.pannello_sviluppo().

Uso (dalla radice del repo):
    python3 -m research.programma7.duecentosessantunesima scarico    # i rapporti long/short dei file metrics (fuori da git, research/data/p7gb/)
    python3 -m research.programma7.duecentosessantunesima cancello   # cancello 0
    python3 -m research.programma7.duecentosessantunesima varianti   # le due varianti A e B, esame, confronti
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import hashlib
import io
import json
import math
import sys
import time
import traceback
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
RIS = QUI / "risultati_duecentosessantunesima"
DATI = RADICE / "research" / "data" / "p7gb"
ID = "duecentosessantunesima"
SEME = 261
MONETE = ("BTCUSDT", "ETHUSDT")
GIORNO_INIZIO_RICHIESTO = 18628          # 2021-01-01 (i file metrics non esistono prima: i 404 si contano)
MIN_VALORI = 100                          # su 288 valori del giorno (regole)
FINESTRA = 90
PARITA_F5 = QUI.parent / "programma6" / "risultati_controllo_parita" / "settimane_F5.csv.gz"


def commit() -> str:
    from research.src import prove
    return prove._commit()


# ------------------------------------------------------------------ scarico
def _un_giorno(s: str, g: int):
    from research.programma5.strumenti.scarico import BASE, _prendi
    from research.programma6 import seconda as sc
    from research.src import vault
    from research.src.dati import leggi_checksum
    assert g <= vault.GIORNO_FINE
    nome = f"{s}-metrics-{sc.data(g)}.zip"
    chiave = f"data/futures/um/daily/metrics/{s}/{nome}"
    time.sleep(0.15)
    grezzo = _prendi(BASE + chiave)
    if grezzo is None:
        return g, None, None
    somma = _prendi(BASE + chiave + ".CHECKSUM")
    impronta = hashlib.sha256(grezzo).hexdigest()
    if somma is not None and leggi_checksum(somma, chiave) != impronta:
        raise RuntimeError(f"CHECKSUM diverso per {chiave}")
    try:
        with zipfile.ZipFile(io.BytesIO(grezzo)) as z:
            df = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])))
        T = pd.to_numeric(df["sum_toptrader_long_short_ratio"], errors="coerce")
        C = pd.to_numeric(df["count_long_short_ratio"], errors="coerce")
        T = T[T > 0]
        C = C[C > 0]
        r = {"righe": int(len(df)), "nT": int(T.notna().sum()), "nC": int(C.notna().sum()),
             "T": float(T.median()) if len(T) else np.nan, "C": float(C.median()) if len(C) else np.nan}
        return g, r, f"{nome} {impronta}"
    except Exception:                                    # file vuoto o senza colonne: si conta ma non si usa
        return g, {"righe": 0, "nT": 0, "nC": 0, "T": np.nan, "C": np.nan}, f"{nome} {impronta}"


def scarico() -> int:
    from research.src import vault
    DATI.mkdir(parents=True, exist_ok=True)
    giorni = range(GIORNO_INIZIO_RICHIESTO, vault.GIORNO_FINE + 1)
    for s in MONETE:
        dest = DATI / f"{s}.pkl"
        fatto = pd.read_pickle(dest) if dest.exists() else pd.DataFrame()
        prov = DATI / f"{s}.provati.pkl"
        fatti = set(fatto.index) | (set(pd.read_pickle(prov)) if prov.exists() else set())
        da_fare = [g for g in giorni if g not in fatti]
        t0 = time.time()
        with ThreadPoolExecutor(max_workers=3) as ex:
            esiti = list(ex.map(lambda g: _un_giorno(s, g), da_fare))
        righe = {g: r for g, r, _ in esiti if r}
        nuovi = pd.DataFrame.from_dict(righe, orient="index") if righe else pd.DataFrame()
        tutto = pd.concat([fatto, nuovi]).sort_index() if len(nuovi) else fatto
        tutto.to_pickle(dest)
        pd.to_pickle(sorted(fatti | set(da_fare)), prov)
        with open(DATI / "impronte.txt", "a") as f:
            for _, _, x in esiti:
                if x:
                    f.write(x + "\n")
        print(f"[scarico] {s}: richiesti {len(da_fare)}, trovati {len(righe)} ({time.time() - t0:.0f}s)", flush=True)
    imp = sorted(set((DATI / "impronte.txt").read_text().splitlines()))
    RIS.mkdir(parents=True, exist_ok=True)
    (RIS / "impronte_scarico.json").write_text(json.dumps({"file": len(imp), "sha256_elenco": hashlib.sha256("\n".join(imp).encode()).hexdigest(),
                                                           "elenco_completo": "research/data/p7gb/impronte.txt (fuori da git)"}, indent=1))
    return 0


# ------------------------------------------------------------------ segnali
def serie_moneta(s: str) -> pd.DataFrame:
    """Per giorno: T e C del giorno (mediana dei valori non vuoti), NaN se meno di MIN_VALORI valori; indice = giorni dall'epoca, tutto il calendario richiesto."""
    from research.src import vault
    d = pd.read_pickle(DATI / f"{s}.pkl")
    d = d[d.index <= vault.GIORNO_FINE]
    idx = pd.RangeIndex(GIORNO_INIZIO_RICHIESTO, vault.GIORNO_FINE + 1)
    d = d.reindex(idx)
    ok = (d["nT"] >= MIN_VALORI) & (d["nC"] >= MIN_VALORI)
    out = pd.DataFrame({"T": d["T"].where(ok), "C": d["C"].where(ok)})
    return out


def z90(x: pd.Series) -> pd.Series:
    """z a 90 giorni del log: (log x del giorno - media dei 90 giorni che finiscono quel giorno) / deviazione (ddof=1); NaN se nella finestra mancano giorni."""
    lx = np.log(x)
    m = lx.rolling(FINESTRA, min_periods=FINESTRA).mean()
    sd = lx.rolling(FINESTRA, min_periods=FINESTRA).std(ddof=1)
    return (lx - m) / sd


def periodo_valido(v: np.ndarray, minimo: int = 60) -> int | None:
    """Indice del primo giorno che apre una striscia di almeno `minimo` giorni validi di fila (e da cui poi si resta nel periodo)."""
    n = len(v)
    i = 0
    while i < n:
        if v[i]:
            j = i
            while j < n and v[j]:
                j += 1
            if j - i >= minimo:
                return i
            i = j
        else:
            i += 1
    return None


def cancello() -> dict:
    from research.programma6 import seconda as sc
    from research.src import vault
    res = {"per_moneta": {}}
    zz = {}
    for s in MONETE:
        d = serie_moneta(s)
        ok = (d["T"].notna() & d["C"].notna()).to_numpy()
        gg = d.index.to_numpy()
        anni = pd.to_datetime(gg * 86400, unit="s").year
        per_anno = {int(a): int(ok[anni == a].sum()) for a in sorted(set(anni))}
        i0 = periodo_valido(ok)
        res["per_moneta"][s] = {"giorni_validi_per_anno": per_anno, "giorni_validi_totali": int(ok.sum()),
                                "primo_giorno_con_60_di_fila": sc.data(int(gg[i0])) if i0 is not None else None,
                                "primo_giorno_con_dati": sc.data(int(gg[np.flatnonzero(ok)[0]])) if ok.any() else None,
                                "buchi_dopo_l_inizio": int((~ok[i0:]).sum()) if i0 is not None else None}
        zz[s] = pd.DataFrame({"zT": z90(d["T"]), "zC": z90(d["C"])})
        res["per_moneta"][s]["giorni_con_z_valido"] = int(zz[s].notna().all(axis=1).sum())
        both = zz[s].dropna()
        res["per_moneta"][s]["correlazione_zT_zC"] = float(both["zT"].corr(both["zC"])) if len(both) > 10 else None
    # periodo comune: dal primo giorno in cui entrambe hanno z valido (segnale calcolabile) e restano validi (buchi si contano dopo)
    zok = np.logical_and.reduce([zz[s].notna().all(axis=1).to_numpy() for s in MONETE])
    gg = np.arange(GIORNO_INIZIO_RICHIESTO, vault.GIORNO_FINE + 1)
    res["giorni_con_z_validi_in_entrambe"] = int(zok.sum())
    res["primo_giorno_z_valido_entrambe"] = sc.data(int(gg[np.flatnonzero(zok)[0]])) if zok.any() else None
    res["anni_interi_con_z_valido"] = float(zok.sum() / 365.25)
    return res



def main_cancello() -> int:
    from research.src import prove
    RIS.mkdir(parents=True, exist_ok=True)
    r = cancello()
    (RIS / "cancello0.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    b, e = r["per_moneta"]["BTCUSDT"], r["per_moneta"]["ETHUSDT"]
    print(f"[cancello] BTC validi {b['giorni_validi_per_anno']} (dal {b['primo_giorno_con_dati']}); ETH validi {e['giorni_validi_per_anno']} (60 di fila dal {e['primo_giorno_con_60_di_fila']}); "
          f"z valido in entrambe dal {r['primo_giorno_z_valido_entrambe']}: {r['giorni_con_z_validi_in_entrambe']} giorni = {r['anni_interi_con_z_valido']:.2f} anni; "
          f"correlazione zT/zC BTC {b['correlazione_zT_zC']:.3f} ETH {e['correlazione_zT_zC']:.3f}")
    prove.registra(ID, "cancello0", {"dato": "mediana giornaliera di T e C, almeno 100 valori su 288", "periodo_max": "fino al 2024-12-31"}, "giornaliera", r["giorni_con_z_validi_in_entrambe"],
                   {"giorni_validi_ETH_per_anno": e["giorni_validi_per_anno"], "giorni_validi_BTC_per_anno": b["giorni_validi_per_anno"],
                    "primo_z_valido_entrambe": r["primo_giorno_z_valido_entrambe"], "anni_di_segnale": r["anni_interi_con_z_valido"],
                    "corr_zT_zC": [b["correlazione_zT_zC"], e["correlazione_zT_zC"]]},
                   "cancello 0: vedi rapporto", note="cancello 0, non variante", seme=SEME, commit=commit())
    return 0


# ------------------------------------------------------------------ conto
def segnali(d: dict, giorni: np.ndarray) -> dict:
    """pos[var][moneta] = booleano per giorno (segnale letto con i dati fino al giorno prima)."""
    out = {"A": {}, "B": {}}
    for s in MONETE:
        z = pd.DataFrame({"zT": z90(d[s]["T"]), "zC": z90(d[s]["C"])})
        zp = z.reindex(giorni - 1)           # giorno d legge z del giorno d-1
        assert zp.notna().all().all(), "z mancante nel periodo"
        out["A"][s] = ((zp["zT"] - zp["zC"]) > 0).to_numpy()
        out["B"][s] = ((zp["zT"] > 0) & (zp["zC"] < 0.5)).to_numpy()
    return out


def gambe(pan, giorni: np.ndarray) -> dict:
    t0 = int(pan["t0"])
    O, C, F = pan["open"], pan["close"], np.nan_to_num(pan["funding"])
    a0 = int(giorni[0]) - t0
    n = len(giorni)
    out = {}
    for s in MONETE:
        j = list(pan["simboli"]).index(s)
        o = O[a0:a0 + n, j]
        o_next = np.concatenate([O[a0 + 1:a0 + n, j], [C[a0 + n - 1, j]]])
        out[s] = o_next / o - 1 - F[a0:a0 + n, j]
    return out


def costo_giro() -> float:
    from research.programma5.strumenti import motore5 as m5
    assert m5.scarto("BTCUSDT") == m5.scarto("ETHUSDT")
    return m5.TAKER + m5.scarto("BTCUSDT")


def conta(pos: dict, g: dict, costo: float) -> tuple:
    """Per ogni moneta peso 0,5 se in posizione. Ogni apertura e chiusura costa `costo` sul peso della moneta; l'ultimo giorno si chiude. Ritorna (netto, spese)."""
    n = len(next(iter(g.values())))
    netto, spese = np.zeros(n), np.zeros(n)
    for s in MONETE:
        p = pos[s].astype(float)
        dp = np.abs(np.diff(np.concatenate([[0.0], p])))
        sp = 0.5 * costo * dp
        sp[-1] += 0.5 * costo * p[-1]
        netto += 0.5 * p * g[s] - sp
        spese += sp
    return netto, spese


def sharpe365(x) -> float:
    x = np.asarray(x, float)
    sd = np.std(x, ddof=1)
    return float(np.mean(x) / sd * math.sqrt(365)) if sd > 0 else 0.0


def discesa(x) -> float:
    eq = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x, float))])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def per_anno_comp(x: pd.Series) -> dict:
    anni = pd.to_datetime(x.index.to_numpy() * 86400, unit="s").year
    return {int(a): float(v) for a, v in ((1 + x).groupby(anni).prod() - 1).items()}


def settimanale(x: pd.Series, lunedi: np.ndarray) -> pd.Series:
    v = x.reindex(range(int(lunedi[0]), int(lunedi[-1]) + 7)).to_numpy()
    return pd.Series([np.prod(1 + v[int(d) - int(lunedi[0]): int(d) - int(lunedi[0]) + 7]) - 1 for d in lunedi], index=lunedi)


def misure_sett(x: pd.Series) -> dict:
    from research.programma6 import asticella as ast, terza as te
    v = x.to_numpy(float)
    eq = np.concatenate([[1.0], np.cumprod(1 + v)])
    n = te.numeri_settimana(x)
    return {"settimane": len(v), "rendimento_composto": float(eq[-1] - 1), "discesa_max": float((eq / np.maximum.accumulate(eq) - 1).min()),
            "sharpe_52": n["sharpe"], "per_anno_composto": ast.per_anno_composto(x)}


def mesi_di_rialzo_btc(pan, giorni: np.ndarray) -> np.ndarray:
    """Per ogni giorno: True se il mese di calendario di quel giorno ha chiuso sopra la sua apertura (Bitcoin, apertura primo giorno -> chiusura ultimo)."""
    t0 = int(pan["t0"])
    j = list(pan["simboli"]).index("BTCUSDT")
    O, C = pan["open"][:, j], pan["close"][:, j]
    mesi = pd.to_datetime(giorni * 86400, unit="s").to_period("M")
    out = np.zeros(len(giorni), bool)
    for m in sorted(set(mesi)):
        idx = np.flatnonzero(mesi == m)
        g0, g1 = int(giorni[idx[0]]) - t0, int(giorni[idx[-1]]) - t0
        out[idx] = C[g1] > O[g0]
    return out


def main_varianti() -> int:
    from research.programma6 import asticella as ast, terza as te
    from research.programma7.centottantatreesima import nw_t
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    cm = commit()
    pan = vault.pannello_sviluppo()
    assert pan["t0"] + pan["close"].shape[0] - 1 == vault.GIORNO_FINE
    d = {s: serie_moneta(s) for s in MONETE}
    zok = np.logical_and.reduce([pd.DataFrame({"a": z90(d[s]["T"]), "b": z90(d[s]["C"])}).notna().all(axis=1).to_numpy() for s in MONETE])
    gg = np.arange(GIORNO_INIZIO_RICHIESTO, vault.GIORNO_FINE + 1)
    g0 = int(gg[np.flatnonzero(zok)[0]]) + 1          # il segnale del giorno d usa z del giorno d-1: primo giorno di acquisto possibile = primo z valido + 1
    giorni = np.arange(g0, vault.GIORNO_FINE + 1)
    n = len(giorni)
    cfg = {"periodo": f"{g0}..{vault.GIORNO_FINE}", "finestra_z": FINESTRA, "min_valori_giorno": MIN_VALORI, "peso_per_moneta": 0.5, "leva": 1, "costo_giro": costo_giro(), "monete": "BTC, ETH"}
    scala = "giornaliera (apertura 00:00 UTC, segnale con i dati del giorno prima); esame sulle settimane lunedi'-domenica come F5"
    g = gambe(pan, giorni)
    for s in MONETE:
        assert np.isfinite(g[s]).all()
    pos = segnali(d, giorni)
    costo = costo_giro()
    pos["R0"] = {s: np.ones(n, bool) for s in MONETE}
    netto, spese, ser = {}, {}, {}
    for v in ("R0", "A", "B"):
        netto[v], spese[v] = conta(pos[v], g, costo)
        ser[v] = pd.Series(netto[v], index=giorni)
        vault.controlla_serie(ser[v], "giorni")
        pd.DataFrame({"netto": netto[v], "spese": spese[v], "pos_BTC": pos[v]["BTCUSDT"].astype(int), "pos_ETH": pos[v]["ETHUSDT"].astype(int)}, index=giorni).to_csv(RIS / f"giorni_{v}.csv.gz")
    # settimane come F5
    f5 = pd.read_csv(PARITA_F5, index_col=0)["netto"]
    lun = np.array([L for L in f5.index if L >= g0 and L + 6 <= vault.GIORNO_FINE])
    f5 = f5.loc[lun]
    vault.controlla_serie(f5, "settimane")
    sett = {v: settimanale(ser[v], lun) for v in ser}
    for v in sett:
        sett[v].rename("netto").to_frame().to_csv(RIS / f"settimane_{v}.csv.gz")
        vault.controlla_serie(sett[v], "settimane")
    anni_tot = n / 365.25
    rialzo = mesi_di_rialzo_btc(pan, giorni)
    rng = np.random.default_rng(SEME)
    info, caso = {}, {}
    for v in ("R0", "A", "B"):
        x = netto[v]
        gp = np.concatenate([pos[v][s] for s in MONETE])
        info[v] = {"giorni": n, "rendimento_composto": float(np.prod(1 + x) - 1), "annuo_composto": float(np.prod(1 + x) ** (1 / anni_tot) - 1), "discesa_max_giorni": discesa(x),
                   "sharpe_365": sharpe365(x), "quota_giorni_BTC": float(pos[v]["BTCUSDT"].mean()), "quota_giorni_ETH": float(pos[v]["ETHUSDT"].mean()),
                   "per_anno_composto": per_anno_comp(ser[v]), "giri_l_anno": float(sum(np.abs(np.diff(np.concatenate([[0.0], pos[v][s].astype(float)]))).sum() / 2 for s in MONETE) / 2 / anni_tot),
                   "spese_annue": float(spese[v].sum() / anni_tot), "costo_medio_per_giro": costo, "settimane": misure_sett(sett[v]),
                   "quota_giorni_in_posizione_nei_mesi_di_rialzo_BTC": float((np.concatenate([pos[v][s] & rialzo for s in MONETE])).sum() / max(gp.sum(), 1)),
                   "quota_di_tutti_i_giorni_nei_mesi_di_rialzo_BTC": float(rialzo.mean())}
    # confronto con F5 (settimane)
    for v in ("A", "B", "R0"):
        s = sett[v]
        perde = f5 < 0
        info[v]["con_F5"] = {"correlazione_settimane": float(np.corrcoef(s.to_numpy(), f5.to_numpy())[0, 1]), "settimane_F5_che_perde": int(perde.sum()),
                             "media_variante_nelle_settimane_F5_perde": float(s[perde].mean()), "media_F5_in_quelle": float(f5[perde].mean()),
                             "somma_variante_nelle_settimane_F5_perde": float(s[perde].sum())}
        # anche in giorni: F5 non ha serie giornaliera (solo settimane): lettura 2 nel rapporto
    # mescolamento: stesso numero di giorni in posizione per moneta, scelti a caso, 1000 volte
    for v in ("A", "B"):
        sh, rc = [], []
        k = {s: int(pos[v][s].sum()) for s in MONETE}
        for _ in range(1000):
            q = {s: np.isin(np.arange(n), rng.choice(n, k[s], replace=False)) for s in MONETE}
            xx, _ = conta(q, g, costo)
            sh.append(sharpe365(xx))
            rc.append(float(np.prod(1 + xx) - 1))
        sh, rc = np.array(sh), np.array(rc)
        caso[v] = {"sharpe_variante": info[v]["sharpe_365"], "percentile_sharpe": float((sh < info[v]["sharpe_365"]).mean()), "p95_sharpe": float(np.percentile(sh, 95)),
                   "mediana_sharpe": float(np.median(sh)), "rend_variante": info[v]["rendimento_composto"], "percentile_rendimento": float((rc < info[v]["rendimento_composto"]).mean()),
                   "p95_rendimento": float(np.percentile(rc, 95)), "mediana_rendimento": float(np.median(rc))}
    # esame in vigore
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {k_: s_[s_.index <= ultimo] for k_, s_ in serie_m.items()}
    nome = lambda k: f"261 {k}"
    cand = {nome(k): {**te.numeri_settimana(sett[k]), "annuo": float((1 + info[k]["settimane"]["rendimento_composto"]) ** (52 / len(lun)) - 1),
                      "per_anno": info[k]["settimane"]["per_anno_composto"]} for k in ("A", "B")}
    ex = ast.esame({nome(k): sett[k] for k in ("A", "B")}, cand, base=(serie_m, soli))
    dj = lambda o: o.item() if hasattr(o, "item") else str(o)
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=dj))
    out = {}
    for v in ("A", "B"):
        iv = ex["candidate"][nome(v)]["in_vigore"]
        r0 = info["R0"]
        anni_pos = all(val > 0 for val in info[v]["per_anno_composto"].values())
        cr = {"esame_in_vigore": {q: iv.get(q) for q in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")},
              "sharpe_sopra_sempre_tenuti": bool(info[v]["sharpe_365"] > r0["sharpe_365"]),
              "sopra_95_percentile_del_caso_sharpe": bool(caso[v]["percentile_sharpe"] >= 0.95),
              "corr_F5": info[v]["con_F5"]["correlazione_settimane"],
              "media_nelle_settimane_F5_perde_positiva": bool(info[v]["con_F5"]["media_variante_nelle_settimane_F5_perde"] > 0)}
        cr["promettente"] = bool(str(iv.get("esito", "")).startswith("PROMETT") and cr["sopra_95_percentile_del_caso_sharpe"] and cr["media_nelle_settimane_F5_perde_positiva"])
        out[v] = cr
        prove.registra(ID, v, cfg | {"variante": v}, scala, n,
                       {"rend": info[v]["rendimento_composto"], "dd": info[v]["discesa_max_giorni"], "sharpe": info[v]["sharpe_365"], "t": iv.get("t"), "p": iv.get("probabilita"),
                        "percentile_caso_sharpe": caso[v]["percentile_sharpe"], "corr_F5": cr["corr_F5"],
                        "media_F5_perde": info[v]["con_F5"]["media_variante_nelle_settimane_F5_perde"], "spese_annue": info[v]["spese_annue"]},
                       f"{iv.get('esito')}; {'promettente' if cr['promettente'] else 'non promettente'}", note="solo sviluppo; periodo comune alle due monete", seme=SEME, commit=cm)
    prove.registra(ID, "R0", cfg | {"variante": "R0"}, scala, n, {"rend": info["R0"]["rendimento_composto"], "dd": info["R0"]["discesa_max_giorni"], "sharpe": info["R0"]["sharpe_365"]},
                   "riferimento (sempre tenuti, non variante)", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "giorni": n, "primo_giorno": g0, "misure": info, "controllo_caso": caso, "criteri": out, "F5": misure_sett(f5)}, indent=1, default=dj))
    for v in ("R0", "A", "B"):
        i = info[v]
        print(f"{v:2} giorni {n} rend {i['rendimento_composto']:+.2%} dd {i['discesa_max_giorni']:.1%} sh365 {i['sharpe_365']:.2f} quota B/E {i['quota_giorni_BTC']:.2f}/{i['quota_giorni_ETH']:.2f} "
              f"spese/a {i['spese_annue']:.4f} anni {i['per_anno_composto']} rialzo {i['quota_giorni_in_posizione_nei_mesi_di_rialzo_BTC']:.2f}")
    for v in ("A", "B"):
        print(v, out[v], "caso", {k: round(x, 3) for k, x in caso[v].items()}, "F5", {k: round(x, 4) for k, x in info[v]["con_F5"].items()})
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    raise SystemExit({"scarico": scarico, "cancello": main_cancello, "varianti": main_varianti}.get(cmd, lambda: print(__doc__) or 2)())
