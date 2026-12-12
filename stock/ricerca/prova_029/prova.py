"""Prova 29 (regole: REGOLE.md; letture: VERIFICA.md).
Lancio: python3 -m stock.ricerca.prova_029.prova punteggi <a|b|c> <cartella_cache>   (tre processi, uno per modello)
        python3 -m stock.ricerca.prova_029.prova finale <cartella_cache>              (6 varianti, registro, risultati)"""
from __future__ import annotations

import csv
import json
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_018 import conto, fabbrica as fb, segnali as sg
from stock.ricerca.prova_029 import combinazione as cb

QUI = Path(__file__).parent
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
DATI = QUI.parent / "dati"
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "giorni", "inizio", "sharpe", "annuo_composto",
         "discesa_max", "t_robusto", "probabilita", "anni_non_positivi", "beta", "sharpe_senza_costi", "costo_bp_giorno", "rotazione_giorno",
         "p_sconto_117", "p_sconto_6", "esito", "note"]
NOMI_MODELLO = {"a": "ridge", "b": "media dei segni", "c": "alberi"}
N_PROVA, N_PRECEDENTI = 6, 111


def carica_settori(simboli):
    sc = {k: int(v) for k, v in json.loads((DATI / "p22_sec" / "simboli_cik.json").read_text()).items()}
    sic = {}
    with (DATI / "sec_sic.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["sic"].strip():
                sic[int(r["cik"])] = r["sic"].strip()
    return cb.settore_per_titolo(simboli, sc, sic)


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


def punteggi_modello(m: str, cache: Path) -> None:
    pann = fb.Pannello.da_dati()
    vault.controlla_serie(pd.Series(0, index=pann.date))
    sett = carica_settori(pann.simboli)
    X, ok, nomi = cb.prepara(pann, {n: f for n, (_, f) in sg.tutti().items()}, sett)
    sc, peso = cb.punteggi(pann, X, ok, m, log=lambda s: print(s, flush=True) if s.endswith("-01") or "-01-" in s else None)
    np.save(cache / f"punteggi_{m}.npy", sc)
    (cache / f"pesi_{m}.json").write_text(json.dumps({n: float(p) for n, p in zip(nomi, peso)}))
    print("fatto", m, flush=True)


def finale(cache: Path) -> None:
    RIS.mkdir(exist_ok=True)
    if CSV.exists():
        raise SystemExit("varianti.csv esiste gia': registro in sola aggiunta")
    cm = commit()
    ora = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    pann = fb.Pannello.da_dati()
    vault.controlla_serie(pd.Series(0, index=pann.date))
    sett = carica_settori(pann.simboli)
    spy = pd.Series(pann.spy, index=pann.date).pct_change()
    sh18 = [v["sharpe"] for v in json.loads((QUI.parent / "prova_018" / "risultati" / "risultati.json").read_text())["variabili"].values()]
    serie, miss, errori = {}, {}, []
    for m in "abc":
        for banda in (False, True):
            vn = f"{m} {NOMI_MODELLO[m]} | {'banda 20%' if banda else 'ribilancio ogni giorno'}"
            par = json.dumps({"modello": m, "banda": banda, "quota": cb.QUOTA, "lambda": cb.LAMBDA, "seme": cb.SEME, "addestramento_fino_a": "R-22"},
                             ensure_ascii=False)
            base = {"ora_utc": ora(), "prova": 29, "variante": vn, "parametri": par, "scala_di_tempo": "giorni di borsa, entrata alla chiusura, bersaglio 21 giorni",
                    "commit": cm, "seme": cb.SEME}
            try:
                sc = np.load(cache / f"punteggi_{m}.npy")
                W = cb.pesi_portafoglio(sc, pann, sett, banda)
                r = cb.simula_pesi(W, pann)
                x = r["netta"]
                e = es.esame(x, spy.reindex(x.index))
                mi, iv, cs = e["misure"], e["in_vigore"], e["confronto_spy"]
                s_, c = x.to_numpy(), spy.reindex(x.index)
                ok_ = x.notna() & c.notna()
                beta = float(np.cov(x[ok_], c[ok_])[0, 1] / np.var(c[ok_], ddof=1))
                net = np.zeros((len(W), sett.max() + 1)); lor = np.zeros_like(net)
                for g in range(sett.max() + 1):
                    cols = sett == g
                    if cols.any():
                        net[:, g] = W[:, cols].sum(1); lor[:, g] = np.abs(W[:, cols]).sum(1)
                att = np.abs(W).sum(1) > 0
                top5 = np.sort(lor[att].mean(0))[::-1][:5]
                mm = {"esame": e, "giorni": mi["giorni"], "inizio": str(x.index[0].date()), "sharpe": mi["sharpe"], "annuo_composto": mi["annuo_composto"],
                      "annuo_somma": mi["annuo_somma"], "discesa_max": mi["discesa_max"], "t_robusto": iv["t_robusto"], "probabilita": iv["probabilita"],
                      "giorni_efficaci": iv["giorni_efficaci"], "asimmetria": mi["asimmetria"], "curtosi": mi["curtosi"],
                      "anni_non_positivi": e["esame"]["anni_non_positivi"], "motivi": e["esame"]["motivi"], "beta": beta,
                      "sharpe_senza_costi": es.sharpe(r["senza_costi"]), "sharpe_senza_salti": es.sharpe(r["netta_senza_salti"]),
                      "costo_bp_giorno": float(r["costi"].mean() * 1e4), "rotazione_giorno": float(r["scambio"].mean()),
                      "esposizione": float(r["esposizione"].mean()), "sharpe_spy": cs["misure"]["sharpe"], "p_batte_spy": cs["probabilita_di_battere_lo_spy"],
                      "sett_netto_medio": float(np.abs(net[att]).sum(1).mean()), "sett_lordo_top5": [float(v) for v in top5],
                      "titoli_medi": float((W[att] != 0).sum(1).mean()), "pesi_segnali": json.loads((cache / f"pesi_{m}.json").read_text())}
                serie[vn] = x
                miss[vn] = mm
            except Exception as ex:
                errori.append(vn)
                registra({**base, "esito": "FALLITA", "note": (str(ex) + traceback.format_exc(limit=2).replace("\n", " | "))[:300]})
                continue
            miss[vn]["_base"] = base
    sh6 = [m["sharpe"] for m in miss.values()]
    for vn, m in miss.items():
        m["p_117"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh6 + sh18, N_PROVA + N_PRECEDENTI)
        m["p_6"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh6, N_PROVA)
        m["candidata"] = bool(not m["motivi"] and m["p_117"] >= es.SOGLIA_PROBABILITA and -0.3 <= m["beta"] <= 0.3
                              and m["esame"]["confronto_spy"]["sharpe_piu_alto"] and m["p_batte_spy"] >= es.SOGLIA_PROBABILITA)
        registra({**m.pop("_base"), **{k: m[k] for k in ("giorni", "inizio", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita", "beta",
                                                          "sharpe_senza_costi", "costo_bp_giorno", "rotazione_giorno")},
                  "anni_non_positivi": ",".join(map(str, m["anni_non_positivi"])), "p_sconto_117": m["p_117"], "p_sconto_6": m["p_6"],
                  "esito": "calcolata, candidata" if m["candidata"] else "calcolata, non candidata", "note": "; ".join(m["motivi"])})
    tab = pd.DataFrame(serie)
    vault.controlla_serie(tab)
    tab.to_csv(RIS / "serie_nette.csv.gz")
    out = {"falliti": errori, "n_prova": N_PROVA, "n_con_prova_18": N_PROVA + N_PRECEDENTI,
           "variabili": {vn: {k: v for k, v in m.items() if k != "esame"} for vn, m in miss.items()}}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    tab.corr().to_csv(RIS / "correlazione_varianti.csv")
    print(f"varianti {len(miss)}, fallite {len(errori)}, candidate {sum(m['candidata'] for m in miss.values())}")
    for vn, m in miss.items():
        print(f"{vn}: sharpe {m['sharpe']:.2f} (senza costi {m['sharpe_senza_costi']:.2f}) rend {m['annuo_composto']:.1%} disc {m['discesa_max']:.1%} "
              f"t {m['t_robusto']:.2f} anni neg {m['anni_non_positivi']} p117 {m['p_117']:.2f} rot {m['rotazione_giorno']:.2f}")


if __name__ == "__main__":
    if sys.argv[1] == "punteggi":
        punteggi_modello(sys.argv[2], Path(sys.argv[3]))
    else:
        finale(Path(sys.argv[2]))
