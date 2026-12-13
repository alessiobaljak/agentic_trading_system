"""Prova 34: la volatilità implicita come segnale sullo SPY (regole: REGOLE.md, letture: VERIFICA.md).
Lancio: python3 -m stock.ricerca.prova_034.prova   (scrive varianti.csv in sola aggiunta, risultati/ e RISULTATI.md; a schermo meno di 20 righe)."""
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
from stock.ricerca.prova_034.griglia import griglia

QUI = Path(__file__).parent
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
INIZIO, FINE = pd.Timestamp("2008-01-02"), pd.Timestamp("2024-12-31")
LATO, SEC, PRESTITO = 0.0001, 0.0000206, 0.003      # per lato; sulle vendite; l'anno
N_SCONTO, SEME = 18, 0
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "giorni", "inizio", "sharpe", "annuo_composto",
         "discesa_max", "t_robusto", "probabilita", "anni_non_positivi", "beta", "sharpe_senza_costi", "costo_bp_giorno", "esito", "note"]


# ------------------------------------------------------------------ dati e segnali
def carica() -> dict:
    spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    spy = vault.taglia(spy)
    out = {"spy": spy["Adj Close"].astype(float)}
    for n in ("VIX", "VIX3M"):
        out[n] = pd.read_csv(DATI / f"p34_yahoo_{n}.csv", index_col=0, parse_dates=True)["Close"].astype(float).reindex(spy.index)
    vault.controlla_serie(out["spy"])
    return out


def segnale(v: dict, d: dict) -> pd.Series:
    """Segnale acceso (True/False) con le chiusure del giorno t, indicizzato sui giorni di borsa dello SPY."""
    spy, vix, v3 = d["spy"], d["VIX"], d["VIX3M"]
    f = v["famiglia"][0]
    if f == "A":
        return (vix / v3) < v["soglia"]
    if f == "B":
        r = spy.pct_change()
        real = r.rolling(v["R"]).std(ddof=1) * np.sqrt(252) * 100
        pv = vix ** 2 - real ** 2
        if v["regola"] == "positivo":
            return pv > 0
        med = pv.shift(1).rolling(252).median()
        return pv > med
    cond = ((vix / vix.rolling(10).mean() - 1) >= v["X"]) & (spy > spy.rolling(200).mean())
    return cond


def posizione(v: dict, sig: pd.Series) -> pd.Series:
    """Posizione che guadagna il rendimento del giorno d: segnale di due giorni di borsa prima (ordine alla chiusura di t+1)."""
    s = sig.astype(float)
    ok = sig.notna()
    if v["famiglia"][0] == "C":
        p = s.shift(2).rolling(v["T"], min_periods=1).max()
        return p.fillna(0.0)
    p = s.shift(2)
    if v["lato"] == "lungo_o_corto":
        p = p.where(p > 0, -1.0)
    p = p.where(ok.shift(2, fill_value=False), np.nan)
    return p


def simula(pos: pd.Series, ret: pd.Series, cal: pd.Series, costi: bool = True) -> pd.Series:
    """Rendimento netto giornaliero: pos(d) * ret(d); costo del cambio da pos(d) a pos(d+1) tolto nel giorno d (ordine alla chiusura)."""
    lordo = pos * ret
    if not costi:
        return lordo
    nuova = pos.shift(-1)
    dv = (nuova - pos).fillna(0.0)
    venduto = (-dv).clip(lower=0.0)
    prest = PRESTITO / 365.0 * cal * (-pos).clip(lower=0.0)
    return lordo - (LATO * dv.abs() + SEC * venduto) - prest


# ------------------------------------------------------------------ misure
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


def misure(x: pd.Series, lordo: pd.Series, pos: pd.Series, spyr: pd.Series) -> dict:
    e = es.esame(x, spyr)
    m, iv, cs = e["misure"], e["in_vigore"], e["confronto_spy"]
    ca = composto_anno(x)
    neg = [a for a, r in ca.items() if not r > 0]
    cambi = int((pos.diff().abs() > 0).sum())
    return {"esame": e, "giorni": m["giorni"], "inizio": str(x.index[0].date()), "sharpe": m["sharpe"], "annuo_composto": m["annuo_composto"],
            "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "probabilita": iv["probabilita"], "giorni_efficaci": iv["giorni_efficaci"],
            "asimmetria": m["asimmetria"], "curtosi": m["curtosi"], "anni_non_positivi_composto": neg, "anni_non_positivi_media": e["esame"]["anni_non_positivi"],
            "sharpe_senza_costi": es.sharpe(lordo), "costo_bp_giorno": float((lordo - x).mean() * 1e4),
            "beta": float(np.cov(x, spyr)[0, 1] / np.var(spyr, ddof=1)), "correlazione_spy": float(np.corrcoef(x, spyr)[0, 1]),
            "giorni_lungo": int((pos > 0).sum()), "giorni_corto": int((pos < 0).sum()), "cambi_anno": cambi / 17.0,
            "sharpe_spy": cs["misure"]["sharpe"], "dd_spy": cs["misure"]["discesa_max"], "p_batte_spy": cs["probabilita_di_battere_lo_spy"],
            "sharpe_piu_alto": cs["sharpe_piu_alto"], "annuo_composto_spy": cs["misure"]["annuo_composto"], "anno_composto": ca}


def esegui() -> dict:
    RIS.mkdir(exist_ok=True)
    if CSV.exists():
        raise SystemExit("varianti.csv esiste gia': il registro e' in sola aggiunta, il lancio intero non si ripete sullo stesso file")
    cm, ora = commit(), (lambda: datetime.now(timezone.utc).isoformat(timespec="seconds"))
    d = carica()
    spy = d["spy"]
    ret = spy.pct_change()
    cal = pd.Series(spy.index.to_series().diff().dt.days.fillna(1).values, index=spy.index)
    fin = (spy.index >= INIZIO) & (spy.index <= FINE)
    spyr = ret[fin]
    serie, miss, falliti = {}, {}, []
    for v in griglia():
        base = {"ora_utc": ora(), "prova": 34, "variante": v["nome"], "parametri": json.dumps(v, ensure_ascii=False),
                "scala_di_tempo": "giorni di borsa, segnale a chiusura t, ordine a chiusura t+1", "commit": cm, "seme": SEME}
        try:
            pos = posizione(v, segnale(v, d))
            if pos[fin].isna().any():
                raise RuntimeError("posizione senza dato nel periodo")
            x = simula(pos, ret, cal)[fin]
            lordo = simula(pos, ret, cal, costi=False)[fin]
            mm = misure(x, lordo, pos[fin], spyr)
            serie[v["nome"]] = x
            miss[v["nome"]] = {"v": v, **mm}
        except Exception as ex:
            falliti.append(v["nome"])
            registra({**base, "esito": "FALLITA", "note": (str(ex) + " | " + traceback.format_exc(limit=2).replace("\n", " | "))[:300]})
    sh = [m["sharpe"] for m in miss.values()]
    gr = conto.gruppi(serie) if len(serie) > 2 else []
    vg = conto.v_simmetrica(gr) if gr else []
    for nome, m in miss.items():
        m["p_sconto"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh, N_SCONTO)
        m["p_famiglie"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], vg, len(gr)) if len(vg) > 1 else float("nan")
        cond = {"sconto>=0,80": m["p_sconto"] >= es.SOGLIA_PROBABILITA, "batte SPY>=0,80": m["p_batte_spy"] >= es.SOGLIA_PROBABILITA and m["sharpe_piu_alto"],
                "ogni anno positivo": not m["anni_non_positivi_composto"], "t>=3": m["t_robusto"] >= es.SOGLIA_T,
                "discesa minore dello SPY": abs(m["discesa_max"]) < abs(m["dd_spy"])}
        m["condizioni"] = {k: bool(c) for k, c in cond.items()}
        m["candidata"] = all(cond.values())
        v = m["v"]
        registra({"ora_utc": ora(), "prova": 34, "variante": nome, "parametri": json.dumps(v, ensure_ascii=False),
                  "scala_di_tempo": "giorni di borsa, segnale a chiusura t, ordine a chiusura t+1", "commit": cm, "seme": SEME,
                  **{k: m[k] for k in ("giorni", "inizio", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "beta", "sharpe_senza_costi", "costo_bp_giorno")},
                  "probabilita": m["p_sconto"], "anni_non_positivi": ",".join(map(str, m["anni_non_positivi_composto"])), "esito": "calcolata",
                  "note": "candidata" if m["candidata"] else "non candidata: " + ", ".join(k for k, c in m["condizioni"].items() if not c)})
    tab = pd.DataFrame(serie)
    vault.controlla_serie(tab)
    tab.to_csv(RIS / "serie_nette.csv.gz")
    out = {"n_sconto": N_SCONTO, "falliti": falliti, "gruppi": [{**g} for g in gr], "sharpe_dispersione": float(np.std(sh, ddof=1)) if len(sh) > 1 else None,
           "soglia_sharpe_sconto": float(conto.soglia_sharpe(sh, N_SCONTO)) if len(sh) > 1 else None,
           "spy": {"sharpe": next(iter(miss.values()))["sharpe_spy"], "discesa_max": next(iter(miss.values()))["dd_spy"],
                   "annuo_composto": next(iter(miss.values()))["annuo_composto_spy"]},
           "varianti": {n: {k: v for k, v in m.items() if k != "esame"} for n, m in miss.items()}}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    return out


def scrivi(o: dict) -> None:
    L = ["# Prova 34: risultati (periodo 2008-01-02 – 2024-12-31, 17 anni; non è un giudizio di credibilità)\n",
         f"Varianti calcolate {len(o['varianti'])}, fallite {len(o['falliti'])}. Registro: `varianti.csv`. Letture delle regole: `VERIFICA.md`. Codice non committato al momento del calcolo.\n",
         f"SPY comprato e tenuto (stessi giorni, chiusura corretta): Sharpe {o['spy']['sharpe']:.2f}, rendimento composto annuo {o['spy']['annuo_composto']*100:.1f}%, "
         f"discesa massima {o['spy']['discesa_max']*100:.1f}%. Sconto: N = 18, dispersione degli Sharpe {o['sharpe_dispersione']:.3f}, soglia dello Sharpe di confronto {o['soglia_sharpe_sconto']:.2f}.\n",
         "## Tabella delle 18 varianti (ordine di Sharpe)\n",
         "| variante | Sharpe | annuo composto | discesa max | t robusto | p sconto | p batte SPY | anni non pos. | beta | corr SPY | giorni lungo/corto | cambi/anno | Sharpe senza costi | costo bp/giorno | candidata |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n, m in sorted(o["varianti"].items(), key=lambda kv: -kv[1]["sharpe"]):
        L.append(f"| {n} | {m['sharpe']:.2f} | {m['annuo_composto']*100:.1f}% | {m['discesa_max']*100:.1f}% | {m['t_robusto']:.2f} | {m['p_sconto']:.2f} | {m['p_batte_spy']:.2f} | "
                 f"{','.join(map(str, m['anni_non_positivi_composto'])) or '-'} | {m['beta']:.2f} | {m['correlazione_spy']:.2f} | {m['giorni_lungo']}/{m['giorni_corto']} | "
                 f"{m['cambi_anno']:.1f} | {m['sharpe_senza_costi']:.2f} | {m['costo_bp_giorno']:.2f} | {'SI' if m['candidata'] else 'no'} |")
    cand = [n for n, m in o["varianti"].items() if m["candidata"]]
    L += ["", f"## Candidate secondo l'esame scritto prima: {len(cand)}", ", ".join(cand) or "nessuna", "",
          "## Quali condizioni mancano (per variante)"]
    for n, m in o["varianti"].items():
        L.append(f"* {n}: " + ("tutte passate" if m["candidata"] else "manca " + "; ".join(k for k, c in m["condizioni"].items() if not c)))
    s = np.array([m["sharpe"] for m in o["varianti"].values()])
    L += ["", "## Distribuzione degli Sharpe delle 18", f"minimo {s.min():.2f}, mediana {np.median(s):.2f}, massimo {s.max():.2f}, dispersione {s.std(ddof=1):.3f}; "
          f"sopra lo Sharpe dello SPY ({o['spy']['sharpe']:.2f}): {int((s > o['spy']['sharpe']).sum())} su {len(s)}.",
          "", "## Famiglie per correlazione (numero NON ufficiale)", f"gruppi: {len(o['gruppi'])}; probabilità con le famiglie nella tabella JSON (`p_famiglie`)."]
    for n, m in sorted(o["varianti"].items(), key=lambda kv: -kv[1]["sharpe"])[:3]:
        L.append(f"* {n}: p con sconto N=18 {m['p_sconto']:.2f}; p con le famiglie {m['p_famiglie']:.2f}")
    L += ["", "## Anni (rendimento composto netto) della variante di Sharpe più alto", ""]
    top = max(o["varianti"].items(), key=lambda kv: kv[1]["sharpe"])
    L.append(top[0] + ": " + ", ".join(f"{a} {r*100:.1f}%" for a, r in top[1]["anno_composto"].items()))
    L += ["", "## Varianti non previste che proporrei (non eseguite)", "(compilato a mano dopo il calcolo, vedi sotto se presente)"]
    (QUI / "RISULTATI.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    o = esegui()
    scrivi(o)
    c = [n for n, m in o["varianti"].items() if m["candidata"]]
    top = sorted(o["varianti"].items(), key=lambda kv: -kv[1]["sharpe"])[:3]
    print(f"varianti calcolate {len(o['varianti'])}, fallite {len(o['falliti'])}, candidate {len(c)}, gruppi {len(o['gruppi'])}; SPY Sharpe {o['spy']['sharpe']:.2f}")
    for n, m in top:
        print(f"  {n}: Sharpe {m['sharpe']:.2f}, annuo {m['annuo_composto']*100:.1f}%, dd {m['discesa_max']*100:.1f}%, t {m['t_robusto']:.2f}, p {m['p_sconto']:.2f}")
