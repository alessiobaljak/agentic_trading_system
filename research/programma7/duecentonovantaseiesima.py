"""Prova 296 (DUECENTONOVANTASEIESIMA.md, regole a0fa35d; scelte sui punti ambigui in verifica_duecentonovantaseiesima.md): F5 e G1 si
sarebbero scelte così anche guardando solo il 2021-2024? 32 regole il lunedì (F5) e le stesse 32 ogni giorno (G1). È un controllo sulla
scelta già fatta: nessuna di queste regole si adotta da qui. Motore orario, stop, spese e funding delle prove 257, 275 e 278 (importati,
non modificati). Solo il periodo di sviluppo (research/src/vault.py).

Uso (dalla radice del repo), nell'ordine:
    python3 -m research.programma7.duecentonovantaseiesima cancello
    python3 -m research.programma7.duecentonovantaseiesima parte 1      # e 2, 3, anche insieme
    python3 -m research.programma7.duecentonovantaseiesima riassumi
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentocinquantasettesima as d257
from research.programma7 import duecentosettantacinquesima as d275
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentonovantaseiesima"
ID = "duecentonovantaseiesima"
SEME = 0
FINESTRE = (3, 7, 14, 30)
BANDE = {"20/20": (0.20, 0.20), "20/40": (0.20, 0.40), "10/30": (0.10, 0.30), "30/50": (0.30, 0.50)}
PESI = ("inv_vol", "uguali")
QUANDO = ("lunedi", "giorno")
USATA = (7, "20/40", "inv_vol")
ANNI = (2021, 2022, 2023, 2024)
NPARTI = 3
SCALA = {"lunedi": "settimanale con candele a 1 ora", "giorno": "giornaliera con candele a 1 ora"}
BASI = {"lunedi": ("F5", QUI / "risultati_duecentosettantottesima" / "base_F5_278.csv.gz"),
        "giorno": ("G1", QUI / "risultati_duecentosettantacinquesima" / "base_G1_275.csv.gz")}


def regole() -> list:
    return [(q, f, b, p) for q in QUANDO for f in FINESTRE for b in BANDE for p in PESI]


def nome(q, f, b, p) -> str:
    return f"{q}_f{f}_b{b.replace('/', '-')}_{p}"


def parametri(q, f, b, p) -> dict:
    return {"decisione": q, "finestra_funding_giorni": f, "banda": b, "pesi": p, "leva": "300%", "stop": 0.35, "periodo": "2021-01-04..2024-12-29"}


def somma_funding(pan: dict, idx: np.ndarray, n: int) -> np.ndarray:
    """Come sesta.funding_7 con n giorni: somma degli n giorni prima, a 12 decimali; l'inizio non scende sotto la riga 0 del pannello."""
    Fc = np.vstack([np.zeros((1, pan["funding"].shape[1])), np.cumsum(pan["funding"], axis=0)])
    idx = np.asarray(idx)
    return np.round(Fc[idx] - Fc[np.maximum(idx - n, 0)], 12)


def pesi_regola(ct, U, sig, entra: float, resta: float, uguali: bool) -> np.ndarray:
    """ventiquattresima.pesi_banda con banda e pesi dati. Con resta == entra non c'è banda: nessuna memoria del giorno prima."""
    from research.programma6 import terza as te
    W, S = ct.shape
    out = np.zeros((W, S))
    lunghi, corti = set(), set()
    for k in range(W):
        idx = np.flatnonzero(U[k] & np.isfinite(ct[k]) & np.isfinite(sig[k]) & (sig[k] > 0))
        if len(idx) < te.MIN_MONETE:
            lunghi, corti = set(), set()
            continue
        pr = pd.Series(ct[k, idx]).rank(pct=True).to_numpy()
        rango = dict(zip(idx.tolist(), pr))
        if resta == entra:
            lunghi, corti = set(), set()
        lunghi = {j for j in lunghi if rango.get(j, 0) >= 1 - resta} | {j for j, p in rango.items() if p > 1 - entra}
        corti = {j for j in corti if rango.get(j, 1) <= resta} | {j for j, p in rango.items() if p <= entra}
        for lato, segno in ((sorted(lunghi), 1.0), (sorted(corti), -1.0)):
            if lato:
                inv = np.ones(len(lato)) if uguali else 1.0 / sig[k, lato]
                out[k, lato] = segno * inv / inv.sum()
    return out


def contesto() -> dict:
    from research.programma6 import ottava as ot, sesta as se
    cx = d275.contesto()
    pan, ps = cx["pan"], cx["ps"]
    lun = ps["lunedi"] - pan["t0"]
    cx["sig_s"] = ot.sigma_30(pan, lun)
    cx["lun"] = lun
    g = cx["giorni"]
    assert len(g) == 1456 and g[0] == se.INIZIO and g[-1] == 20086
    righe = np.flatnonzero(ps["lunedi"] >= se.INIZIO)
    assert len(righe) == 208 and int(ps["lunedi"][righe[0]]) == int(g[0])
    cx["r0"] = int(righe[0])
    return cx


def pesi_di(cx, q, f, b, p) -> np.ndarray:
    entra, resta = BANDE[b]
    if q == "giorno":
        idx, U, sig = cx["idx"], cx["Ud"], cx["sig"]
    else:
        idx, U, sig = cx["lun"], cx["ps"]["U"], cx["sig_s"]
    ct = np.where(np.isfinite(sig), -somma_funding(cx["pan"], idx, f), np.nan)
    return pesi_regola(ct, U, sig, entra, resta, p == "uguali")


def corsa(cx, q, W):
    if q == "giorno":
        P = d275.periodi_G({**cx, "W": {"X": W}}, "X")
    else:
        P = d257.periodi_F5({**cx, "ctx5": {**cx["ctx5"], "W5": W}})
    s = d275.simula(P, None, True, "giusto")
    m, rg, wk = d275.metriche(s, cx["giorni"], None)
    vault.controlla_serie(pd.Series(rg, index=cx["giorni"]), "giorni")
    righe = W[cx["r0"]:] if q == "lunedi" else W
    m["monete_comprate_media"] = float((righe > 0).sum(axis=1).mean())
    m["monete_vendute_media"] = float((righe < 0).sum(axis=1).mean())
    m["senza_candele"] = {k: v for k, v in P["stat"].items() if k in ("monete_giorno_senza_candele", "su", "coppie", "totale", "quota_peso_senza_candele", "ordini")}
    return s, m, rg


def cancello() -> int:
    RIS.mkdir(parents=True, exist_ok=True)
    cm = d275.commit()
    cx = contesto()
    out = {"commit": cm}
    for q in QUANDO:
        strat, file = BASI[q]
        W = pesi_di(cx, q, *USATA)
        originale = cx["W5"] if q == "lunedi" else cx["W"]["G1"]
        uguali_i_pesi = bool(np.array_equal(W, originale))
        s, m, rg = corsa(cx, q, W)
        rif = pd.read_csv(file)
        assert (rif["giorno"].to_numpy() == cx["giorni"]).all()
        cf = rif["capitale_fine_giorno"].to_numpy()
        fermi = np.array_equal(cx["giorni"][rg == 0], cx["giorni"][rif["rendimento"].to_numpy() == 0])
        c = {"pesi_identici_a_quelli_originali": uguali_i_pesi, "finale_mio": float(s["E"][-1]), "finale_salvato": float(cf[-1]),
             "differenza_finale": float(abs(s["E"][-1] / cf[-1] - 1)), "differenza_massima_giornaliera": float(np.abs(s["E"] / cf - 1).max()),
             "differenza_massima_rendimento": float(np.abs(rg - rif["rendimento"].to_numpy()).max()), "stessi_giorni_fermi": bool(fermi),
             "sharpe_365": m["sharpe_365"], "stop": [(int(e["giorno"]), int(e["ora"])) for e in s["eventi"]]}
        c["regge"] = bool(uguali_i_pesi and fermi and c["differenza_finale"] < 1e-3 and c["differenza_massima_giornaliera"] < 1e-3)
        out[strat] = c
        prove.registra(ID, f"controllo_base_{strat}", {"controllo": f"regola usata ({q}) contro {file.name}", "soglia": 0.001}, SCALA[q], len(rg), c,
                       "regge" if c["regge"] else "NON regge", note="cancello di partenza, non regola", seme=SEME, commit=cm)
        print(f"[cancello {strat}] finale {c['finale_mio']:.6f} salvato {c['finale_salvato']:.6f} diff max {c['differenza_massima_giornaliera']:.2e} "
              f"pesi identici {uguali_i_pesi} fermi uguali {fermi} regge {c['regge']}", flush=True)
    (RIS / "cancello.json").write_text(json.dumps(out, indent=1, default=d275.conv))
    return 0 if out["F5"]["regge"] and out["G1"]["regge"] else 1


def parte(i: int) -> int:
    c = json.loads((RIS / "cancello.json").read_text())
    assert c["F5"]["regge"] and c["G1"]["regge"], "cancello non passato"
    cm = d275.commit()
    cx = contesto()
    mie = regole()[i - 1::NPARTI]
    res, serie, t0 = {}, {}, time.time()
    for r in mie:
        n = nome(*r)
        try:
            s, m, rg = corsa(cx, r[0], pesi_di(cx, *r))
            res[n] = m
            serie[n] = rg
            prove.registra(ID, n, parametri(*r), SCALA[r[0]], len(rg), m, "calcolata", note="controllo sulla scelta, non entra nel conto delle prove", seme=SEME, commit=cm)
        except Exception as e:  # anche fallita si registra
            res[n] = {"errore": repr(e)}
            prove.registra(ID, n, parametri(*r), SCALA[r[0]], 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
            print(f"ERRORE {n}: {e!r}", flush=True)
        (RIS / f"parte_{i}.json").write_text(json.dumps(res, indent=1, default=d275.conv))
    pd.DataFrame(serie, index=pd.Index(cx["giorni"], name="giorno")).to_csv(RIS / f"serie_parte_{i}.csv.gz")
    print(f"parte {i}: {len(serie)}/{len(mie)} in {time.time() - t0:.0f}s", flush=True)
    return 0


def lettura(pos: int, rapporto: float) -> str:
    if pos >= 17 or rapporto < 0.75:
        return "non regge"
    if pos <= 8 and rapporto >= 0.90:
        return "regge"
    return "incerta"


def confronti_g11_g1n() -> dict:
    """G11 e G1 neutra contro G1 sulle serie già salvate; si tengono solo i giorni fino al 29 dicembre 2024."""
    def sh(x, base):
        return float(x.mean() / x.std(ddof=1) * math.sqrt(base))

    def leggi(f, col, chiave, ultimo):
        d = pd.read_csv(f).set_index(chiave)
        return d.loc[(d.index >= 18631) & (d.index <= ultimo), col]

    def riga(x, base):
        anno = pd.to_datetime(x.index.to_numpy() * 86400, unit="s").year
        return {"sharpe": sh(x, base), "composto": float(np.prod(1 + x) - 1), "n": int(len(x)),
                "per_anno": {int(a): float(np.prod(1 + x[anno == a]) - 1) for a in sorted(set(anno))}}

    out = {}
    g = {"G11": leggi(QUI / "risultati_duecentosettantottesima" / "base_G11_278.csv.gz", "rendimento", "giorno", 20086),
         "G1": leggi(QUI / "risultati_duecentosettantacinquesima" / "base_G1_275.csv.gz", "rendimento", "giorno", 20086)}
    out["G11_300_giorni"] = {k: riga(v, 365) for k, v in g.items()}
    s = {k: leggi(QUI / "risultati_ventiseiesima" / f"settimane_{k}.csv.gz", "netto", "settimana", 20086 - 6) for k in ("G1N", "G1")}
    out["G1N_100_settimane_senza_stop"] = {k: riga(v, 52) for k, v in s.items()}
    a = {k: leggi(QUI / "risultati_duecentocinquantottesima" / f"giorni_avanti_{k}_senza_regola.csv.gz", "rendimento", "giorno", 20086) for k in ("G1N", "G1")}
    assert all(len(v) == 1094 for v in a.values())
    out["G1N_300_giorni_solo_2022_2024"] = {k: riga(v, 365) for k, v in a.items()}
    return out


def riassumi() -> int:
    res = {}
    for i in range(1, NPARTI + 1):
        res.update(json.loads((RIS / f"parte_{i}.json").read_text()))
    assert len(res) == len(regole()) == 64, len(res)
    righe = []
    for q, f, b, p in regole():
        m = res[nome(q, f, b, p)]
        r = {"regola": nome(q, f, b, p), "decisione": q, "finestra": f, "banda": b, "pesi": p, "usata": (f, b, p) == USATA}
        if "errore" in m:
            righe.append({**r, "errore": m["errore"]})
            continue
        pa = {int(k): v for k, v in m["per_anno_composto"].items()}
        r.update({"sharpe": m["sharpe_365"], "composto": m["rendimento_composto"], "discesa_orarie": m["discesa_con_chiusure_orarie"],
                  "discesa_fine_giorno": m["discesa_fine_giorno"], **{f"anno_{a}": pa[a] for a in ANNI}, "ogni_anno_positivo": all(pa[a] > 0 for a in ANNI),
                  "stop": m["stop_scatti"], "costo_annuo_punti": m["costo_annuo_punti"], "monete_comprate": m["monete_comprate_media"],
                  "monete_vendute": m["monete_vendute_media"]})
        righe.append(r)
    t = pd.DataFrame(righe)
    t["posizione_sharpe"] = t.groupby("decisione")["sharpe"].rank(ascending=False, method="min")
    t["quota_dello_sharpe_della_prima"] = t["sharpe"] / t.groupby("decisione")["sharpe"].transform("max")
    ordine = t.sort_values(["decisione", "ogni_anno_positivo", "sharpe"], ascending=[False, False, False]).index
    t.loc[ordine, "posizione_criterio"] = t.loc[ordine].groupby("decisione").cumcount().to_numpy() + 1
    t.to_csv(RIS / "tabella.csv", index=False)
    out = {}
    for q in QUANDO:
        x = t[t["decisione"] == q]
        u = x[x["usata"]].iloc[0]
        prima = x.loc[x["sharpe"].idxmax()]
        pos_cr = x[x["ogni_anno_positivo"].astype(bool)]
        prima_cr = pos_cr.loc[pos_cr["sharpe"].idxmax()] if len(pos_cr) else None
        out[q] = {"usata": u.to_dict(), "prima_per_sharpe": prima.to_dict(),
                  "prima_con_ogni_anno_positivo": None if prima_cr is None else prima_cr["regola"],
                  "lettura": lettura(int(u["posizione_sharpe"]), float(u["sharpe"] / prima["sharpe"])),
                  "lettura_fra_le_sole_ogni_anno_positivo": None if prima_cr is None or not u["ogni_anno_positivo"] else
                  lettura(int((pos_cr["sharpe"] > u["sharpe"]).sum()) + 1, float(u["sharpe"] / prima_cr["sharpe"])),
                  "sharpe_minimo": float(x["sharpe"].min()), "sharpe_mediana": float(x["sharpe"].median()), "sharpe_massimo": float(x["sharpe"].max()),
                  "con_ogni_anno_positivo": int(len(pos_cr)), "con_composto_positivo": int((x["composto"] > 0).sum()),
                  "medie_sharpe_per_voce": {v: {str(k): float(s) for k, s in x.groupby(v)["sharpe"].mean().items()} for v in ("finestra", "banda", "pesi")}}
    out["confronti"] = confronti_g11_g1n()
    (RIS / "riepilogo.json").write_text(json.dumps(out, indent=1, default=d275.conv))
    for q in QUANDO:
        o = out[q]
        u, p = o["usata"], o["prima_per_sharpe"]
        print(f"[{q}] usata posizione {u['posizione_sharpe']:.0f}/32 sharpe {u['sharpe']:.3f}; prima {p['regola']} {p['sharpe']:.3f}; min/med/max "
              f"{o['sharpe_minimo']:.2f}/{o['sharpe_mediana']:.2f}/{o['sharpe_massimo']:.2f}; ogni anno positivo {o['con_ogni_anno_positivo']}; {o['lettura']}")
    for k, v in out["confronti"].items():
        print(k, {a: round(b["sharpe"], 3) for a, b in v.items()})
    return 0


if __name__ == "__main__":
    cosa = sys.argv[1]
    sys.exit(cancello() if cosa == "cancello" else parte(int(sys.argv[2])) if cosa == "parte" else riassumi())
