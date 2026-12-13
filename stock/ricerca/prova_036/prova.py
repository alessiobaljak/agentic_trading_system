"""Prova 36: il premio della volatilità come famiglia (regole: REGOLE.md, letture: VERIFICA.md).
Lancio: python3 -m stock.ricerca.prova_036.prova   (scrive varianti.csv in sola aggiunta, risultati/ e RISULTATI_AUTO.md; a schermo meno di 20 righe)."""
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

QUI = Path(__file__).parent
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
P34 = QUI.parent / "prova_034" / "risultati" / "risultati.json"
INIZIO, FINE = pd.Timestamp("2008-01-02"), pd.Timestamp("2024-12-31")
LATO, SEC = 0.0002, 0.0000206
RS = list(range(5, 22))
SEME = 0
SCALA = "giorni di borsa, segnale a chiusura t, ordine a chiusura t+1, peso dal rendimento t+2"
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "giorni", "inizio", "sharpe", "annuo_composto",
         "discesa_max", "t_robusto", "probabilita", "anni_non_positivi", "beta", "sharpe_senza_costi", "costo_bp_giorno", "esito", "note"]
VARIANTI = [{"nome": "V1_media_dei_voti", "tipo": "continuo"}, {"nome": "V2_maggioranza_9_su_17", "tipo": "maggioranza"}]


def carica() -> dict:
    spy = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True))
    vix = pd.read_csv(DATI / "p34_yahoo_VIX.csv", index_col=0, parse_dates=True)["Close"].astype(float).reindex(spy.index)
    vault.controlla_serie(spy)
    return {"spy": spy["Adj Close"].astype(float), "VIX": vix}


def voti(d: dict) -> pd.DataFrame:
    """Voto_R(t) = 1 se (VIX/100)^2 - varianza realizzata annualizzata (log, media dei quadrati x 252) sugli ultimi R giorni > 0; NaN senza dati."""
    lr = np.log(d["spy"]).diff()
    out = {}
    for R in RS:
        real = (lr ** 2).rolling(R).mean() * 252
        premio = (d["VIX"] / 100) ** 2 - real
        out[R] = (premio > 0).astype(float).where(premio.notna())
    return pd.DataFrame(out)


def peso_segnale(v: pd.DataFrame, tipo: str) -> pd.Series:
    s = v.sum(axis=1, min_count=len(RS))
    if tipo == "continuo":
        return v.mean(axis=1).where(s.notna())
    return (s >= 9).astype(float).where(s.notna())


def posizione(sig: pd.Series) -> pd.Series:
    return sig.shift(2)


def simula(pos: pd.Series, ret: pd.Series, costi: bool = True) -> pd.Series:
    lordo = pos * ret
    if not costi:
        return lordo
    dv = (pos.shift(-1) - pos).fillna(0.0)
    return lordo - (LATO * dv.abs() + SEC * (-dv).clip(lower=0.0))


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


def composto_anno(x: pd.Series) -> dict:
    return {int(a): float((1 + s).prod() - 1) for a, s in x.groupby(x.index.year)}


def misure(x, lordo, pos, spyr) -> dict:
    e = es.esame(x, spyr)
    m, iv, cs = e["misure"], e["in_vigore"], e["confronto_spy"]
    ca = composto_anno(x)
    return {"giorni": m["giorni"], "inizio": str(x.index[0].date()), "sharpe": m["sharpe"], "annuo_composto": m["annuo_composto"],
            "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "giorni_efficaci": iv["giorni_efficaci"],
            "giorni_efficaci_tetto": min(iv["giorni_efficaci"], m["giorni"]), "asimmetria": m["asimmetria"], "curtosi": m["curtosi"],
            "anni_non_positivi_media": e["esame"]["anni_non_positivi"], "anni_non_positivi_composto": [a for a, r in ca.items() if not r > 0],
            "sharpe_senza_costi": es.sharpe(lordo), "costo_bp_giorno": float((lordo - x).mean() * 1e4),
            "beta": float(np.cov(x, spyr)[0, 1] / np.var(spyr, ddof=1)), "correlazione_spy": float(np.corrcoef(x, spyr)[0, 1]),
            "peso_medio": float(pos.mean()), "giorni_peso_positivo": int((pos > 0).sum()), "cambi_anno": float((pos.diff().abs() > 0).sum() / 17.0),
            "sharpe_spy": cs["misure"]["sharpe"], "dd_spy": cs["misure"]["discesa_max"], "annuo_composto_spy": cs["misure"]["annuo_composto"],
            "p_batte_spy": cs["probabilita_di_battere_lo_spy"], "sharpe_piu_alto": cs["sharpe_piu_alto"], "anno_composto": ca,
            "motivi_esame": e["esame"]["motivi"], "p_in_vigore_senza_sconto": iv["probabilita"]}


def p_con(m, sh, n, giorni=None):
    return conto.sharpe_corretto(m["sharpe"], giorni or m["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh, n)


def esegui() -> dict:
    RIS.mkdir(exist_ok=True)
    if CSV.exists():
        raise SystemExit("varianti.csv esiste gia': registro in sola aggiunta")
    cm, ora = commit(), (lambda: datetime.now(timezone.utc).isoformat(timespec="seconds"))
    d = carica()
    ret = d["spy"].pct_change()
    fin = (d["spy"].index >= INIZIO) & (d["spy"].index <= FINE)
    spyr = ret[fin]
    V = voti(d)
    serie, miss, falliti = {}, {}, []

    def prova_una(sig):
        pos = posizione(sig)
        if pos[fin].isna().any():
            raise RuntimeError("posizione senza dato nel periodo")
        x, lordo = simula(pos, ret)[fin], simula(pos, ret, costi=False)[fin]
        return x, misure(x, lordo, pos[fin], spyr)

    for v in VARIANTI:
        base = {"ora_utc": ora(), "prova": 36, "variante": v["nome"], "parametri": json.dumps(v), "commit": cm, "seme": SEME, "scala_di_tempo": SCALA}
        try:
            x, m = prova_una(peso_segnale(V, v["tipo"]))
            serie[v["nome"]] = x
            miss[v["nome"]] = {"v": v, **m}
        except Exception as ex:
            falliti.append(v["nome"])
            registra({**base, "esito": "FALLITA", "note": (str(ex) + " | " + traceback.format_exc(limit=2).replace("\n", " | "))[:300]})
    singoli = {R: prova_una(V[R])[1] for R in RS}
    sh_p34 = [m["sharpe"] for m in json.loads(P34.read_text(encoding="utf-8"))["varianti"].values()]
    sh_due = [m["sharpe"] for m in miss.values()]
    sh_uff = sh_p34 + sh_due
    sh_r = [singoli[R]["sharpe"] for R in RS] + sh_due
    for nome, m in miss.items():
        m["p_sconto"] = p_con(m, sh_uff, 20)
        m["p_sconto_V_due"] = p_con(m, sh_due, 20) if len(sh_due) > 1 else float("nan")
        m["p_sconto_V_17R"] = p_con(m, sh_r, 20)
        m["p_sconto_N100"] = p_con(m, sh_uff, 100)
        m["p_sconto_giorni_tetto"] = p_con(m, sh_uff, 20, m["giorni_efficaci_tetto"])
        cond = {"sconto N=20 >=0,80": m["p_sconto"] >= es.SOGLIA_PROBABILITA,
                "batte SPY >=0,80 e Sharpe piu' alto": m["p_batte_spy"] >= es.SOGLIA_PROBABILITA and m["sharpe_piu_alto"],
                "ogni anno positivo": not m["anni_non_positivi_media"], "t robusto >=3": m["t_robusto"] >= es.SOGLIA_T,
                "netto positivo": m["annuo_composto"] > 0}
        m["condizioni"] = {k: bool(c) for k, c in cond.items()}
        m["candidata"] = all(cond.values())
        m["discesa_minore_spy"] = abs(m["discesa_max"]) < abs(m["dd_spy"])
        registra({"ora_utc": ora(), "prova": 36, "variante": nome, "parametri": json.dumps(m["v"]), "commit": cm, "seme": SEME, "scala_di_tempo": SCALA,
                  **{k: m[k] for k in ("giorni", "inizio", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "beta", "sharpe_senza_costi", "costo_bp_giorno")},
                  "probabilita": m["p_sconto"], "anni_non_positivi": ",".join(map(str, m["anni_non_positivi_media"])), "esito": "calcolata",
                  "note": "promettente" if m["candidata"] else "non promettente: " + ", ".join(k for k, c in m["condizioni"].items() if not c)})
    tab = pd.DataFrame(serie)
    vault.controlla_serie(tab)
    tab.to_csv(RIS / "serie_nette.csv.gz")
    pd.DataFrame({R: {k: v for k, v in m.items() if not isinstance(v, (dict, list))} for R, m in singoli.items()}).T.to_csv(RIS / "singoli_R.csv")
    out = {"falliti": falliti, "sharpe_dispersione_ufficiale": float(np.std(sh_uff, ddof=1)),
           "soglia_sharpe_ufficiale": float(conto.soglia_sharpe(sh_uff, 20)),
           "spy": {k: next(iter(miss.values()))[k] for k in ("sharpe_spy", "dd_spy", "annuo_composto_spy")},
           "varianti": miss, "singoli_R": {str(R): m for R, m in singoli.items()}}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    return out


def scrivi(o: dict) -> None:
    s = o["spy"]
    L = ["# Prova 36: risultati automatici (2008-01-02 – 2024-12-31, 17 anni; non è un giudizio di credibilità)\n",
         f"Registro: `varianti.csv`; letture: `VERIFICA.md`; codice non committato al calcolo. Fallite: {len(o['falliti'])}.\n",
         f"SPY comprato e tenuto: Sharpe {s['sharpe_spy']:.2f}, annuo composto {s['annuo_composto_spy']*100:.1f}%, discesa massima {s['dd_spy']*100:.1f}%. "
         f"Sconto ufficiale N=20, V = 18 Sharpe della 34 + 2: dispersione {o['sharpe_dispersione_ufficiale']:.3f}, Sharpe di confronto {o['soglia_sharpe_ufficiale']:.2f}.\n",
         "## Le 2 varianti\n",
         "| variante | Sharpe | annuo comp. | discesa max | t robusto | giorni eff. (tetto) | p sconto N=20 | p batte SPY | anni non pos. (media / composto) | beta | corr | peso medio | cambi/anno | Sharpe senza costi | costo bp/giorno | promettente |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n, m in o["varianti"].items():
        L.append(f"| {n} | {m['sharpe']:.2f} | {m['annuo_composto']*100:.1f}% | {m['discesa_max']*100:.1f}% | {m['t_robusto']:.2f} | {m['giorni_efficaci']} ({m['giorni_efficaci_tetto']}) | "
                 f"{m['p_sconto']:.2f} | {m['p_batte_spy']:.2f} | {','.join(map(str, m['anni_non_positivi_media'])) or '-'} / {','.join(map(str, m['anni_non_positivi_composto'])) or '-'} | "
                 f"{m['beta']:.2f} | {m['correlazione_spy']:.2f} | {m['peso_medio']:.2f} | {m['cambi_anno']:.1f} | {m['sharpe_senza_costi']:.2f} | {m['costo_bp_giorno']:.2f} | {'SI' if m['candidata'] else 'no'} |")
    L += ["", "## Conti accanto (non ufficiali)", "| variante | p N=20 (V 18+2) | p N=20 (V dei 2) | p N=20 (V 17 R + 2) | p N=100 | p N=20 giorni col tetto | p senza sconto | discesa minore dello SPY |", "|---|---|---|---|---|---|---|---|"]
    for n, m in o["varianti"].items():
        L.append(f"| {n} | {m['p_sconto']:.2f} | {m['p_sconto_V_due']:.2f} | {m['p_sconto_V_17R']:.2f} | {m['p_sconto_N100']:.2f} | {m['p_sconto_giorni_tetto']:.2f} | {m['p_in_vigore_senza_sconto']:.2f} | {'si' if m['discesa_minore_spy'] else 'no'} |")
    L.append("")
    for n, m in o["varianti"].items():
        L.append(f"* {n}: " + ("tutte le condizioni passate" if m["candidata"] else "manca " + "; ".join(k for k, c in m["condizioni"].items() if not c)) + f" (motivi di esame.py: {'; '.join(m['motivi_esame']) or 'nessuno'})")
    L += ["", "## I singoli R da 5 a 21 (premio positivo → SPY, altrimenti fuori; solo per capire)", "| R | Sharpe | annuo comp. | discesa max | t robusto | anni non pos. | cambi/anno |", "|---|---|---|---|---|---|---|"]
    for R, m in o["singoli_R"].items():
        L.append(f"| {R} | {m['sharpe']:.2f} | {m['annuo_composto']*100:.1f}% | {m['discesa_max']*100:.1f}% | {m['t_robusto']:.2f} | {','.join(map(str, m['anni_non_positivi_media'])) or '-'} | {m['cambi_anno']:.1f} |")
    sr = np.array([m["sharpe"] for m in o["singoli_R"].values()])
    L += ["", f"Sharpe dei 17 R: minimo {sr.min():.2f}, mediana {np.median(sr):.2f}, massimo {sr.max():.2f}; R del massimo {max(o['singoli_R'], key=lambda r: o['singoli_R'][r]['sharpe'])}.", "",
          "## Anni (composto netto) per variante"]
    for n, m in o["varianti"].items():
        L.append(f"* {n}: " + ", ".join(f"{a} {r*100:.1f}%" for a, r in m["anno_composto"].items()))
    (QUI / "RISULTATI_AUTO.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    o = esegui()
    scrivi(o)
    for n, m in o["varianti"].items():
        print(f"{n}: Sharpe {m['sharpe']:.2f}, annuo {m['annuo_composto']*100:.1f}%, dd {m['discesa_max']*100:.1f}%, t {m['t_robusto']:.2f}, p {m['p_sconto']:.2f}, batte SPY {m['p_batte_spy']:.2f}, promettente {m['candidata']}")
    print("SPY Sharpe", round(o["spy"]["sharpe_spy"], 2))
