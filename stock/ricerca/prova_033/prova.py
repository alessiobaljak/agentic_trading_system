"""Prova 33: le coppie di azioni (regole: REGOLE.md; letture: VERIFICA.md). Lancio: python3 -m stock.ricerca.prova_033.prova
Scrive varianti.csv (una riga per variante, anche fallita, in sola aggiunta), risultati/ e RISULTATI.md. A schermo al massimo 20 righe."""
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
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_018 import conto, fabbrica as fb
from stock.ricerca.prova_029 import combinazione as cb
from stock.ricerca.prova_033 import coppie as cp
from stock.ricerca.prova_033.griglia import griglia

QUI = Path(__file__).parent
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
DATI = QUI.parent / "dati"
SEME = 33
INIZIO = pd.Timestamp("2017-01-01")
N_PROVE = 20
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "giorni", "inizio", "sharpe", "annuo_composto",
         "discesa_max", "t_robusto", "probabilita", "anni_non_positivi", "beta", "sharpe_senza_costi", "costo_bp_giorno", "operazioni_anno",
         "esito", "note"]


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


def carica_settori(simboli) -> np.ndarray:
    sc = {k: int(v) for k, v in json.loads((DATI / "p22_sec" / "simboli_cik.json").read_text()).items()}
    sic = {}
    with (DATI / "sec_sic.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["sic"].strip():
                sic[int(r["cik"])] = r["sic"].strip()
    return cb.settore_per_titolo(simboli, sc, sic)


def beta_su_spy(x: pd.Series, spy: pd.Series) -> float:
    s = spy.reindex(x.index)
    ok = x.notna() & s.notna()
    c = np.cov(x[ok], s[ok])
    return float(c[0, 1] / c[1, 1])


def giorni_partenza(date: pd.DatetimeIndex) -> list[int]:
    """Indici del primo giorno di borsa di ogni mese da gennaio 2017 a dicembre 2024."""
    m = date.to_period("M")
    prima = pd.Series(np.arange(len(date)), index=date).groupby(m).first()
    return [int(i) for p, i in prima.items() if p.to_timestamp() >= INIZIO]


def statistiche_operazioni(ops: list[dict], pann: fb.Pannello, anni: float) -> dict:
    if not ops:
        return {"aperture": 0, "operazioni_anno": 0.0, "durata_mediana": float("nan"), "q_incrocio": float("nan"), "q_perdita": float("nan"),
                "q_scadenza": float("nan"), "ordini_anno": 0.0}
    d = pd.DataFrame(ops)
    return {"aperture": int(len(d)), "ordini_anno": float(4 * len(d) / anni), "operazioni_anno": float(len(d) / anni),
            "durata_mediana": float(d["durata"].median()), "q_incrocio": float((d["causa"] == "incrocio").mean()),
            "q_perdita": float((d["causa"] == "perdita").mean()), "q_scadenza": float((d["causa"] == "scadenza").mean())}


def esegui() -> dict:
    RIS.mkdir(exist_ok=True)
    if CSV.exists():
        raise SystemExit("varianti.csv esiste gia': il registro e' in sola aggiunta, il lancio intero non si ripete sullo stesso file")
    cm = commit()
    ora = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    pann = fb.Pannello.da_dati()
    vault.controlla_serie(pd.Series(0, index=pann.date))
    spy = pd.Series(pann.spy, index=pann.date).pct_change()
    settore = carica_settori(pann.simboli)
    partenze = giorni_partenza(pann.date)
    t0 = partenze[0]
    anni = (pann.date[-1] - pann.date[t0]).days / 365.25
    C, Cf = pann.C, pann.Cf
    cache: dict = {}

    def scelte_per(famiglia: str, F: int, P: int, filtro: str) -> dict:
        # la scelta usa solo C[t-F:t]; la graduatoria dei primi 50 è la stessa per P = 20 e P = 50 (le prime 20 sono dentro le prime 50)
        chiave = (famiglia, F, filtro)
        if chiave not in cache:
            sett = settore if filtro == "stesso_settore" else None
            cache[chiave] = {t: (cp.scegli_distanza(C, pann.ammessi[t], t, F, 50, sett) if famiglia == "A"
                                 else cp.scegli_residuo(C, pann.ammessi[t], t, F, 50)) for t in partenze}
        return {t: v[:P] for t, v in cache[chiave].items()}

    serie, miss, errori = {}, {}, []
    for v in griglia():
        vn, F, P, K, filtro = v["nome"], v["F"], v["P"], v["K"], v["filtro"]
        fam = "A" if v["famiglia"].startswith("A") else "B"
        par = json.dumps({k: v[k] for k in ("famiglia", "F", "P", "K", "filtro")}, ensure_ascii=False)
        base = {"ora_utc": ora(), "prova": 33, "variante": vn, "parametri": par,
                "scala_di_tempo": "giorni di borsa, ordine alla chiusura del giorno dopo il segnale", "commit": cm, "seme": SEME}
        try:
            sc = scelte_per(fam, F, P, filtro)
            S, ops = cp.costruisci_posizioni(C, Cf, pann.ammessi, partenze, F, P, K, fam, sc, settore)
            r = fb.simula(S, 1, pann, t0 - 1)
            x = r["netta"]
            vault.controlla_serie(x)
            e = es.esame(x, spy.reindex(x.index))
            m, iv, cs = e["misure"], e["in_vigore"], e["confronto_spy"]
            st = statistiche_operazioni(ops, pann, anni)
            mm = {"esame": e, "giorni": m["giorni"], "inizio": str(x.index[0].date()), "sharpe": m["sharpe"], "annuo_composto": m["annuo_composto"],
                  "annuo_somma": m["annuo_somma"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "probabilita": iv["probabilita"],
                  "giorni_efficaci": iv["giorni_efficaci"], "asimmetria": m["asimmetria"], "curtosi": m["curtosi"],
                  "anni_non_positivi": e["esame"]["anni_non_positivi"], "motivi": e["esame"]["motivi"], "beta": beta_su_spy(x, spy),
                  "sharpe_senza_costi": es.sharpe(r["senza_costi"]), "sharpe_senza_salti": es.sharpe(r["netta_senza_salti"]),
                  "costo_bp_giorno": float(r["costi"].mean() * 1e4), "esposizione": float(r["esposizione"].mean()),
                  "sharpe_spy": cs["misure"]["sharpe"], "p_batte_spy": cs["probabilita_di_battere_lo_spy"],
                  "coppie_medie": float(np.mean([len(s) for s in sc.values()])), **st}
            serie[vn] = x
            miss[vn] = {"nome": vn, "famiglia": v["famiglia"], "F": F, "P": P, "K": K, "filtro": filtro, **mm}
            registra({**base, **{k: mm[k] for k in ("giorni", "inizio", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita",
                                                     "beta", "sharpe_senza_costi", "costo_bp_giorno")},
                      "operazioni_anno": round(st["operazioni_anno"], 1), "anni_non_positivi": ",".join(map(str, mm["anni_non_positivi"])),
                      "esito": "calcolata", "note": "; ".join(mm["motivi"])})
            print(f"{vn}: sharpe {mm['sharpe']:.2f}, operazioni/anno {st['operazioni_anno']:.0f}", flush=True)
        except Exception:
            errori.append(vn)
            registra({**base, "esito": "FALLITA", "note": traceback.format_exc(limit=3).replace("\n", " | ")[:400]})
    # ---- conto delle prove: N = 20, V = dispersione degli Sharpe delle 20
    sh = [m["sharpe"] for m in miss.values()]
    gr = conto.gruppi(serie) if len(serie) > 2 else []
    v_gr = conto.v_simmetrica(gr)
    for vn, m in miss.items():
        m["p_sconto"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh, N_PROVE)
        m["p_famiglie"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], v_gr, len(gr)) if gr else float("nan")
        m["candidata"] = bool(not m["motivi"] and m["p_sconto"] >= es.SOGLIA_PROBABILITA and -0.3 <= m["beta"] <= 0.3
                              and m["esame"]["confronto_spy"]["sharpe_piu_alto"] and m["p_batte_spy"] >= es.SOGLIA_PROBABILITA)
    tabella = pd.DataFrame(serie)
    vault.controlla_serie(tabella)
    tabella.to_csv(RIS / "serie_nette.csv.gz")
    out = {"soglia_sharpe": conto.soglia_sharpe(sh, N_PROVE), "n_varianti": len(sh), "falliti": errori, "gruppi": len(gr), "sharpe_spy": next(iter(miss.values()))["sharpe_spy"] if miss else None,
           "v_gruppi": v_gr, "variabili": {vn: {k: v for k, v in m.items() if k != "esame"} for vn, m in miss.items()}}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = esegui()
    c = [v for v, m in o["variabili"].items() if m["candidata"]]
    print(f"varianti calcolate {o['n_varianti']}, fallite {len(o['falliti'])}, candidate {len(c)}, gruppi per correlazione {o['gruppi']}")
