"""Prova 42: premio della varianza (36, V1) piu' il segnale del credito HYG/IEF (regole: REGOLE.md, letture: VERIFICA.md).
Lancio: python3 -m stock.ricerca.prova_042.prova   (scrive varianti.csv in sola aggiunta, risultati/ e RISULTATI_AUTO.md; a schermo meno di 20 righe)."""
from __future__ import annotations

import csv
import json
import subprocess
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_018 import conto
from stock.ricerca.prova_036 import prova as p36
from stock.ricerca.prova_042.scarica import scarica

QUI = Path(__file__).parent
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
P34 = QUI.parent / "prova_034" / "risultati" / "risultati.json"
P36 = QUI.parent / "prova_036" / "risultati" / "risultati.json"
INIZIO, FINE = p36.INIZIO, p36.FINE
SEME = 0
N_PROVE = 32
SCALA = "giorni di borsa, segnale a chiusura t, ordine a chiusura t+1, peso dal rendimento t+2"
CAMPI = p36.CAMPI
VARIANTI = [{"nome": "V1_media_M50", "tipo": "media", "M": 50}, {"nome": "V2_media_M100", "tipo": "media", "M": 100},
            {"nome": "V3_prodotto_M50", "tipo": "prodotto", "M": 50}, {"nome": "V4_prodotto_M100", "tipo": "prodotto", "M": 100}]
ANNI_CHIAVE = (2008, 2018, 2022)


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def registra(riga: dict) -> None:
    nuovo = not CSV.exists()
    with CSV.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in CAMPI})


def voto_credito(idx: pd.DatetimeIndex, M: int) -> pd.Series:
    h = scarica()["AdjClose"].astype(float).reindex(idx)
    i = pd.read_csv(DATI / "p28_yahoo_IEF.csv", index_col=0, parse_dates=True)["AdjClose"].astype(float).reindex(idx)
    C = h / i
    media = C.rolling(M).mean()
    return (C > media).astype(float).where(media.notna() & C.notna())


def voto_S(idx: pd.DatetimeIndex, soglia: float) -> pd.Series:
    v = pd.read_csv(DATI / "p34_yahoo_VIX.csv", index_col=0, parse_dates=True)["Close"].astype(float).reindex(idx)
    v3 = pd.read_csv(DATI / "p34_yahoo_VIX3M.csv", index_col=0, parse_dates=True)["Close"].astype(float).reindex(idx)
    S = v / v3
    return (S < soglia).astype(float).where(S.notna())


def segnale(w36: pd.Series, vc: pd.Series, tipo: str) -> pd.Series:
    return (w36 + vc) / 2 if tipo == "media" else w36 * vc


def esegui() -> dict:
    RIS.mkdir(exist_ok=True)
    if CSV.exists():
        raise SystemExit("varianti.csv esiste gia': registro in sola aggiunta")
    cm, ora = commit(), (lambda: datetime.now(timezone.utc).isoformat(timespec="seconds"))
    d = p36.carica()
    ret = d["spy"].pct_change()
    idx = d["spy"].index
    fin = (idx >= INIZIO) & (idx <= FINE)
    spyr = ret[fin]
    V = p36.voti(d)
    w36 = p36.peso_segnale(V, "continuo")
    w36m = p36.peso_segnale(V, "maggioranza")
    vc = {M: voto_credito(idx, M) for M in (50, 100)}
    for M, s in vc.items():
        if s[fin].isna().any():
            raise SystemExit(f"voto_C M={M} con buchi nel periodo")
    serie, miss, falliti = {}, {}, []

    def prova_una(sig):
        pos = p36.posizione(sig)
        if pos[fin].isna().any():
            raise RuntimeError("posizione senza dato nel periodo")
        x, lordo = p36.simula(pos, ret)[fin], p36.simula(pos, ret, costi=False)[fin]
        return x, p36.misure(x, lordo, pos[fin], spyr)

    for v in VARIANTI:
        base = {"ora_utc": ora(), "prova": 42, "variante": v["nome"], "parametri": json.dumps(v), "commit": cm, "seme": SEME, "scala_di_tempo": SCALA}
        try:
            x, m = prova_una(segnale(w36, vc[v["M"]], v["tipo"]))
            serie[v["nome"]] = x
            miss[v["nome"]] = {"v": v, **m}
        except Exception as ex:
            falliti.append(v["nome"])
            registra({**base, "esito": "FALLITA", "note": (str(ex) + " | " + traceback.format_exc(limit=2).replace("\n", " | "))[:300]})
    # accanto: la 36 sola, voto_C da solo
    x36, m36 = prova_una(w36)
    accanto = {"36_V1_sola": m36}
    for M in (50, 100):
        accanto[f"voto_C_da_solo_M{M}"] = prova_una(vc[M])[1]
    sh_p34 = [m["sharpe"] for m in json.loads(P34.read_text(encoding="utf-8"))["varianti"].values()]
    sh_p36 = [m["sharpe"] for m in json.loads(P36.read_text(encoding="utf-8"))["varianti"].values()]
    sh_20 = sh_p34 + sh_p36
    sh_4 = [m["sharpe"] for m in miss.values()]
    sh_uff = sh_20 + sh_4
    for nome, m in miss.items():
        m["p_sconto"] = p36.p_con(m, sh_uff, N_PROVE)
        m["p_sconto_V_20"] = p36.p_con(m, sh_20, N_PROVE)
        m["p_sconto_V_4"] = p36.p_con(m, sh_4, N_PROVE) if len(sh_4) > 1 else float("nan")
        m["p_sconto_N100"] = p36.p_con(m, sh_uff, 100)
        cond = {"sconto N=32 >=0,80": m["p_sconto"] >= es.SOGLIA_PROBABILITA,
                "batte SPY >=0,80 e Sharpe piu' alto": m["p_batte_spy"] >= es.SOGLIA_PROBABILITA and m["sharpe_piu_alto"],
                "ogni anno positivo": not m["anni_non_positivi_media"], "t robusto >=3": m["t_robusto"] >= es.SOGLIA_T,
                "discesa minore dello SPY": abs(m["discesa_max"]) < abs(m["dd_spy"]), "netto positivo": m["annuo_composto"] > 0}
        m["condizioni"] = {k: bool(c) for k, c in cond.items()}
        m["candidata"] = all(cond.values())
        registra({"ora_utc": ora(), "prova": 42, "variante": nome, "parametri": json.dumps(m["v"]), "commit": cm, "seme": SEME, "scala_di_tempo": SCALA,
                  **{k: m[k] for k in ("giorni", "inizio", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "beta", "sharpe_senza_costi", "costo_bp_giorno")},
                  "probabilita": m["p_sconto"], "anni_non_positivi": ",".join(map(str, m["anni_non_positivi_media"])), "esito": "calcolata",
                  "note": "promettente" if m["candidata"] else "non promettente: " + ", ".join(k for k, c in m["condizioni"].items() if not c)})
    for nome, m in accanto.items():
        m["p_sconto"] = p36.p_con(m, sh_uff, N_PROVE)
        m["discesa_minore_spy"] = abs(m["discesa_max"]) < abs(m["dd_spy"])
    tab = pd.DataFrame(serie)
    vault.controlla_serie(tab)
    tab.to_csv(RIS / "serie_nette.csv.gz")
    # correlazioni (voti non ritardati)
    cor = {}
    riferimenti = {"w36_V1": w36, "voto_36_V2_maggioranza": w36m, "voto_S_0.95": voto_S(idx, 0.95), "voto_S_1.00": voto_S(idx, 1.0)}
    for M, s in vc.items():
        for k, r in riferimenti.items():
            cor[f"voto_C_M{M} vs {k}"] = float(pd.concat([s[fin], r[fin]], axis=1).dropna().corr().iloc[0, 1])
        cor[f"voto_C_M{M} giorni a 1"] = float(s[fin].mean())
    anni = {n: {a: r for a, r in m["anno_composto"].items() if a in ANNI_CHIAVE} for n, m in {**miss, "36_V1_sola": m36}.items()}
    spyc = {a: r for a, r in p36.composto_anno(spyr).items() if a in ANNI_CHIAVE}
    out = {"falliti": falliti, "sharpe_dispersione_ufficiale": float(np.std(sh_uff, ddof=1)), "soglia_sharpe_ufficiale": float(conto.soglia_sharpe(sh_uff, N_PROVE)),
           "spy": {k: m36[k] for k in ("sharpe_spy", "dd_spy", "annuo_composto_spy")}, "spy_anni_chiave": spyc, "anni_chiave": anni,
           "correlazioni": cor, "varianti": miss, "accanto": accanto}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    (RIS / "accanto.json").write_text(json.dumps(accanto, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    return out


def scrivi(o: dict) -> None:
    s = o["spy"]
    L = ["# Prova 42: risultati automatici (2008-01-02 – 2024-12-31, 17 anni; non è un giudizio di credibilità)\n",
         f"Registro: `varianti.csv`; letture: `VERIFICA.md`; codice non committato al calcolo. Fallite: {len(o['falliti'])}.\n",
         f"SPY comprato e tenuto: Sharpe {s['sharpe_spy']:.2f}, annuo composto {s['annuo_composto_spy']*100:.1f}%, discesa massima {s['dd_spy']*100:.1f}%. "
         f"Sconto ufficiale N=32, V = 24 Sharpe (18 della 34 + 2 della 36 + 4 di questa): dispersione {o['sharpe_dispersione_ufficiale']:.3f}, Sharpe di confronto {o['soglia_sharpe_ufficiale']:.2f}.\n",
         "## Le 4 varianti e, accanto, la 36 sola e voto_C da solo\n",
         "| variante | Sharpe | annuo comp. | discesa max | t robusto | giorni eff. | p sconto N=32 | p batte SPY | anni non pos. (media / composto) | beta | peso medio | cambi/anno | Sharpe senza costi | costo bp/giorno | promettente |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n, m in {**o["varianti"], **o["accanto"]}.items():
        pr = ("SI" if m["candidata"] else "no") if "candidata" in m else "(accanto)"
        L.append(f"| {n} | {m['sharpe']:.2f} | {m['annuo_composto']*100:.1f}% | {m['discesa_max']*100:.1f}% | {m['t_robusto']:.2f} | {m['giorni_efficaci']} | "
                 f"{m['p_sconto']:.2f} | {m['p_batte_spy']:.2f} | {','.join(map(str, m['anni_non_positivi_media'])) or '-'} / {','.join(map(str, m['anni_non_positivi_composto'])) or '-'} | "
                 f"{m['beta']:.2f} | {m['peso_medio']:.2f} | {m['cambi_anno']:.1f} | {m['sharpe_senza_costi']:.2f} | {m['costo_bp_giorno']:.2f} | {pr} |")
    L += ["", "## Conti accanto (non ufficiali)", "| variante | p N=32 (V 24) | p N=32 (V dei 20) | p N=32 (V dei 4) | p N=100 | p senza sconto | discesa minore dello SPY |", "|---|---|---|---|---|---|---|"]
    for n, m in o["varianti"].items():
        L.append(f"| {n} | {m['p_sconto']:.2f} | {m['p_sconto_V_20']:.2f} | {m['p_sconto_V_4']:.2f} | {m['p_sconto_N100']:.2f} | {m['p_in_vigore_senza_sconto']:.2f} | {'si' if abs(m['discesa_max']) < abs(m['dd_spy']) else 'no'} |")
    L.append("")
    for n, m in o["varianti"].items():
        L.append(f"* {n}: " + ("tutte le condizioni passate" if m["candidata"] else "manca " + "; ".join(k for k, c in m["condizioni"].items() if not c)) + f" (motivi di esame.py: {'; '.join(m['motivi_esame']) or 'nessuno'})")
    L += ["", "## Correlazioni dei voti (periodo 2008-2024, non ritardati)"] + [f"* {k}: {v:.3f}" for k, v in o["correlazioni"].items()]
    L += ["", "## Anni 2008, 2018, 2022 (composto netto)", f"* SPY: " + ", ".join(f"{a} {r*100:.1f}%" for a, r in o["spy_anni_chiave"].items())]
    for n, a in o["anni_chiave"].items():
        L.append(f"* {n}: " + ", ".join(f"{y} {r*100:.1f}%" for y, r in a.items()))
    L += ["", "## Tutti gli anni (composto netto)"]
    for n, m in {**o["varianti"], **o["accanto"]}.items():
        L.append(f"* {n}: " + ", ".join(f"{a} {r*100:.1f}%" for a, r in m["anno_composto"].items()))
    (QUI / "RISULTATI_AUTO.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    o = esegui()
    scrivi(o)
    for n, m in o["varianti"].items():
        print(f"{n}: Sharpe {m['sharpe']:.2f}, annuo {m['annuo_composto']*100:.1f}%, dd {m['discesa_max']*100:.1f}%, t {m['t_robusto']:.2f}, p {m['p_sconto']:.2f}, batte SPY {m['p_batte_spy']:.2f}, anni neg {m['anni_non_positivi_media']}, promettente {m['candidata']}")
    a = o["accanto"]["36_V1_sola"]
    print("36 sola: Sharpe", round(a["sharpe"], 3), "t", round(a["t_robusto"], 2), "anni neg", a["anni_non_positivi_media"], "p SPY", round(a["p_batte_spy"], 2))
    print("SPY Sharpe", round(o["spy"]["sharpe_spy"], 2))
