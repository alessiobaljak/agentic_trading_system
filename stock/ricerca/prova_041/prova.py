"""Prova 41: premio della varianza (36, V1) piu' struttura a termine VIX/VIX3M, e ordine all'apertura (regole: REGOLE.md, letture: VERIFICA.md).
Lancio: python3 -m stock.ricerca.prova_041.prova   (scrive varianti.csv in sola aggiunta, risultati/ e RISULTATI_AUTO.md; a schermo meno di 20 righe)."""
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
from stock.ricerca.prova_034 import prova as p34
from stock.ricerca.prova_036 import prova as p36

QUI = Path(__file__).parent
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
P34 = QUI.parent / "prova_034" / "risultati" / "risultati.json"
P36 = QUI.parent / "prova_036" / "risultati" / "risultati.json"
INIZIO, FINE = p36.INIZIO, p36.FINE
SEME = 0
N_PROVE = 32
SCALA = "giorni di borsa, segnale a chiusura t, ordine a chiusura t+1, peso dal rendimento t+2 (variante 5: ordine all'apertura t+2, tratto apertura t+2 - apertura t+3, etichetta = giorno finale)"
CAMPI = p36.CAMPI
VARIANTI = [{"nome": "V1_media_s0.95", "tipo": "media", "soglia": 0.95}, {"nome": "V2_media_s1.00", "tipo": "media", "soglia": 1.00},
            {"nome": "V3_prodotto_s0.95", "tipo": "prodotto", "soglia": 0.95}, {"nome": "V4_prodotto_s1.00", "tipo": "prodotto", "soglia": 1.00},
            {"nome": "V5_ordine_apertura_w36", "tipo": "apertura", "soglia": None}]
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


def voto_S(idx: pd.DatetimeIndex, soglia: float) -> pd.Series:
    v = pd.read_csv(DATI / "p34_yahoo_VIX.csv", index_col=0, parse_dates=True)["Close"].astype(float).reindex(idx)
    v3 = pd.read_csv(DATI / "p34_yahoo_VIX3M.csv", index_col=0, parse_dates=True)["Close"].astype(float).reindex(idx)
    S = v / v3
    return (S < soglia).astype(float).where(S.notna())


def segnale(w36: pd.Series, vs: pd.Series, tipo: str) -> pd.Series:
    return (w36 + vs) / 2 if tipo == "media" else w36 * vs


def aperture_aggiustate(idx: pd.DatetimeIndex) -> pd.Series:
    s = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).reindex(idx)
    return (s["Open"] * s["Adj Close"] / s["Close"]).astype(float)


def pos_apertura(sig: pd.Series) -> pd.Series:
    """Peso deciso alla chiusura di t, vale dall'apertura di t+2: tratto t+2 -> t+3, etichetta t+3 (shift 3)."""
    return sig.shift(3)


def correlazione(a: pd.Series, b: pd.Series, fin) -> float:
    return float(pd.concat([a[fin], b[fin]], axis=1).dropna().corr().iloc[0, 1])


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
    ap = aperture_aggiustate(idx)
    ret_o = ap.pct_change()
    spyr_o = ret_o[fin]
    V = p36.voti(d)
    w36 = p36.peso_segnale(V, "continuo")
    w36m = p36.peso_segnale(V, "maggioranza")
    vs = {s: voto_S(idx, s) for s in (0.95, 1.0)}
    serie, miss, falliti = {}, {}, []

    def prova_una(pos, r, spy_ref, simu=p36.simula):
        if pos[fin].isna().any():
            raise RuntimeError("posizione senza dato nel periodo")
        x, lordo = simu(pos, r)[fin], simu(pos, r, costi=False)[fin]
        return x, p36.misure(x, lordo, pos[fin], spy_ref)

    for v in VARIANTI:
        base = {"ora_utc": ora(), "prova": 41, "variante": v["nome"], "parametri": json.dumps(v), "commit": cm, "seme": SEME, "scala_di_tempo": SCALA}
        try:
            if v["tipo"] == "apertura":
                x, m = prova_una(pos_apertura(w36), ret_o, spyr_o)
            else:
                x, m = prova_una(p36.posizione(segnale(w36, vs[v["soglia"]], v["tipo"])), ret, spyr)
            serie[v["nome"]] = x
            miss[v["nome"]] = {"v": v, **m}
        except Exception as ex:
            falliti.append(v["nome"])
            registra({**base, "esito": "FALLITA", "note": (str(ex) + " | " + traceback.format_exc(limit=2).replace("\n", " | "))[:300]})
    # accanto
    x36, m36 = prova_una(p36.posizione(w36), ret, spyr)
    accanto = {"36_V1_sola": m36}
    accanto["voto_S_0.95_da_solo_costi36"] = prova_una(p36.posizione(vs[0.95]), ret, spyr)[1]
    accanto["voto_S_1.00_da_solo_costi36"] = prova_una(p36.posizione(vs[1.0]), ret, spyr)[1]
    # la 34 A 0,95 lungo o fuori con il suo codice e i suoi costi
    d34 = p34.carica()
    cal = pd.Series(idx.to_series().diff().dt.days.fillna(1).values, index=idx)
    v34 = {"famiglia": "A struttura a termine", "nome": "A termine|soglia=0.95|lungo_o_fuori", "soglia": 0.95, "lato": "lungo_o_fuori"}
    pos34 = p34.posizione(v34, p34.segnale(v34, d34))
    accanto["34_A_0.95_lungo_o_fuori_costi34"] = prova_una(pos34, ret, spyr, simu=lambda p, r, costi=True: p34.simula(p, r, cal, costi))[1]
    # V5: la 36 V1 chiusura-chiusura confrontata con SPY chiusura-chiusura e V5 contro SPY chiusura-chiusura
    if "V5_ordine_apertura_w36" in miss:
        x5 = serie["V5_ordine_apertura_w36"]
        miss["V5_ordine_apertura_w36"]["contro_spy_chiusura"] = es.esame(x5, spyr)["confronto_spy"]["probabilita_di_battere_lo_spy"]
    sh_p34 = [m["sharpe"] for m in json.loads(P34.read_text(encoding="utf-8"))["varianti"].values()]
    sh_p36 = [m["sharpe"] for m in json.loads(P36.read_text(encoding="utf-8"))["varianti"].values()]
    sh_20 = sh_p34 + sh_p36
    sh_5 = [m["sharpe"] for m in miss.values()]
    sh_uff = sh_20 + sh_5
    for nome, m in miss.items():
        m["p_sconto"] = p36.p_con(m, sh_uff, N_PROVE)
        m["p_sconto_V_20"] = p36.p_con(m, sh_20, N_PROVE)
        m["p_sconto_V_5"] = p36.p_con(m, sh_5, N_PROVE) if len(sh_5) > 1 else float("nan")
        m["p_sconto_N100"] = p36.p_con(m, sh_uff, 100)
        cond = {"sconto N=32 >=0,80": m["p_sconto"] >= es.SOGLIA_PROBABILITA,
                "batte SPY >=0,80 e Sharpe piu' alto": m["p_batte_spy"] >= es.SOGLIA_PROBABILITA and m["sharpe_piu_alto"],
                "ogni anno positivo": not m["anni_non_positivi_media"], "t robusto >=3": m["t_robusto"] >= es.SOGLIA_T,
                "discesa minore dello SPY": abs(m["discesa_max"]) < abs(m["dd_spy"]), "netto positivo": m["annuo_composto"] > 0}
        m["condizioni"] = {k: bool(c) for k, c in cond.items()}
        m["candidata"] = all(cond.values())
        registra({"ora_utc": ora(), "prova": 41, "variante": nome, "parametri": json.dumps(m["v"]), "commit": cm, "seme": SEME, "scala_di_tempo": SCALA,
                  **{k: m[k] for k in ("giorni", "inizio", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "beta", "sharpe_senza_costi", "costo_bp_giorno")},
                  "probabilita": m["p_sconto"], "anni_non_positivi": ",".join(map(str, m["anni_non_positivi_media"])), "esito": "calcolata",
                  "note": "promettente" if m["candidata"] else "non promettente: " + ", ".join(k for k, c in m["condizioni"].items() if not c)})
    for nome, m in accanto.items():
        m["p_sconto"] = p36.p_con(m, sh_uff, N_PROVE)
        m["discesa_minore_spy"] = abs(m["discesa_max"]) < abs(m["dd_spy"])
    tab = pd.DataFrame(serie)
    vault.controlla_serie(tab)
    tab.to_csv(RIS / "serie_nette.csv.gz")
    cor = {}
    for s, v in vs.items():
        cor[f"voto_S_{s} vs w36_V1"] = correlazione(v, w36, fin)
        cor[f"voto_S_{s} vs voto_36_V2_maggioranza"] = correlazione(v, w36m, fin)
        cor[f"voto_S_{s} vs 36_acceso(V1>0.5)"] = correlazione(v, (w36 > 0.5).astype(float).where(w36.notna()), fin)
        cor[f"voto_S_{s} giorni a 1"] = float(v[fin].mean())
    cor["voto_36_acceso(V1>0.5) giorni a 1"] = float((w36[fin] > 0.5).mean())
    cor["w36_V1 peso medio"] = float(w36[fin].mean())
    cor["correlazione fra le serie nette V1 e 36 sola"] = float(np.corrcoef(serie["V1_media_s0.95"], x36)[0, 1]) if "V1_media_s0.95" in serie else float("nan")
    anni = {n: {a: r for a, r in m["anno_composto"].items() if a in ANNI_CHIAVE} for n, m in {**miss, **accanto}.items()}
    spyc = {a: r for a, r in p36.composto_anno(spyr).items() if a in ANNI_CHIAVE}
    spyc_o = {a: r for a, r in p36.composto_anno(spyr_o).items() if a in ANNI_CHIAVE}
    out = {"falliti": falliti, "sharpe_dispersione_ufficiale": float(np.std(sh_uff, ddof=1)), "soglia_sharpe_ufficiale": float(conto.soglia_sharpe(sh_uff, N_PROVE)),
           "spy": {k: m36[k] for k in ("sharpe_spy", "dd_spy", "annuo_composto_spy")}, "spy_apertura": {"annuo": float((1 + spyr_o).prod() ** (252 / len(spyr_o)) - 1)},
           "spy_anni_chiave": spyc, "spy_anni_chiave_apertura": spyc_o, "anni_chiave": anni, "correlazioni": cor, "varianti": miss, "accanto": accanto}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    return out


def scrivi(o: dict) -> None:
    s = o["spy"]
    L = ["# Prova 41: risultati automatici (2008-01-02 – 2024-12-31, 17 anni; non è un giudizio di credibilità)\n",
         f"Registro: `varianti.csv`; letture: `VERIFICA.md`; codice non committato al calcolo. Fallite: {len(o['falliti'])}.\n",
         f"SPY comprato e tenuto (chiusura-chiusura): Sharpe {s['sharpe_spy']:.2f}, annuo composto {s['annuo_composto_spy']*100:.1f}%, discesa massima {s['dd_spy']*100:.1f}%. "
         f"Sconto ufficiale N=32, V = 25 Sharpe (18 della 34 + 2 della 36 + 5 di questa): dispersione {o['sharpe_dispersione_ufficiale']:.3f}, Sharpe di confronto {o['soglia_sharpe_ufficiale']:.2f}.\n",
         "## Le 5 varianti e, accanto, la 36 sola, voto_S da solo e la 34 A 0,95\n",
         "| variante | Sharpe | annuo comp. | discesa max | discesa SPY usata | t robusto | giorni eff. | p sconto N=32 | p batte SPY | anni non pos. (media / composto) | beta | peso medio | cambi/anno | Sharpe senza costi | costo bp/giorno | promettente |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n, m in {**o["varianti"], **o["accanto"]}.items():
        pr = ("SI" if m["candidata"] else "no") if "candidata" in m else "(accanto)"
        L.append(f"| {n} | {m['sharpe']:.2f} | {m['annuo_composto']*100:.1f}% | {m['discesa_max']*100:.1f}% | {m['dd_spy']*100:.1f}% | {m['t_robusto']:.2f} | {m['giorni_efficaci']} | "
                 f"{m['p_sconto']:.2f} | {m['p_batte_spy']:.2f} | {','.join(map(str, m['anni_non_positivi_media'])) or '-'} / {','.join(map(str, m['anni_non_positivi_composto'])) or '-'} | "
                 f"{m['beta']:.2f} | {m['peso_medio']:.2f} | {m['cambi_anno']:.1f} | {m['sharpe_senza_costi']:.2f} | {m['costo_bp_giorno']:.2f} | {pr} |")
    L += ["", "## Conti accanto (non ufficiali)", "| variante | p N=32 (V 25) | p N=32 (V dei 20) | p N=32 (V dei 5) | p N=100 | p senza sconto | discesa minore dello SPY | p batte SPY chiusura (solo V5) |", "|---|---|---|---|---|---|---|---|"]
    for n, m in o["varianti"].items():
        L.append(f"| {n} | {m['p_sconto']:.2f} | {m['p_sconto_V_20']:.2f} | {m['p_sconto_V_5']:.2f} | {m['p_sconto_N100']:.2f} | {m['p_in_vigore_senza_sconto']:.2f} | {'si' if abs(m['discesa_max']) < abs(m['dd_spy']) else 'no'} | {m.get('contro_spy_chiusura', float('nan')):.2f} |")
    L.append("")
    for n, m in o["varianti"].items():
        L.append(f"* {n}: " + ("tutte le condizioni passate" if m["candidata"] else "manca " + "; ".join(k for k, c in m["condizioni"].items() if not c)) + f" (motivi di esame.py: {'; '.join(m['motivi_esame']) or 'nessuno'})")
    L += ["", "## Correlazioni dei voti (2008-2024, non ritardati) e altri numeri"] + [f"* {k}: {v:.3f}" for k, v in o["correlazioni"].items()]
    L += ["", "## Anni 2008, 2018, 2022 (composto netto)", "* SPY chiusura: " + ", ".join(f"{a} {r*100:.1f}%" for a, r in o["spy_anni_chiave"].items()),
          "* SPY apertura-apertura: " + ", ".join(f"{a} {r*100:.1f}%" for a, r in o["spy_anni_chiave_apertura"].items())]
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
    for n, m in o["accanto"].items():
        print(f"accanto {n}: Sharpe {m['sharpe']:.3f}, t {m['t_robusto']:.2f}, anni neg {m['anni_non_positivi_media']}, p SPY {m['p_batte_spy']:.2f}, dd {m['discesa_max']*100:.1f}%")
    print("SPY Sharpe", round(o["spy"]["sharpe_spy"], 2))
