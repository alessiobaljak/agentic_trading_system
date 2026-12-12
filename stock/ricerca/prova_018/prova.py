"""Prova 18: la fabbrica dei segnali (regole: REGOLE.md; letture: VERIFICA.md). Lancio: python3 -m stock.ricerca.prova_018.prova
Scrive varianti.csv (una riga per variante, anche fallita, in sola aggiunta), risultati/ e RISULTATI.md. A schermo al massimo 20 righe."""
from __future__ import annotations

import csv
import json
import math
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

QUI = Path(__file__).parent
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
TENUTE = (1, 5, 21)
N_REGOLE = 129          # il numero scritto nelle regole (i segnali scritti sono 37, cioe' 111 varianti: VERIFICA.md punto 1)
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "giorni", "inizio", "sharpe", "annuo_composto",
         "discesa_max", "t_robusto", "probabilita", "anni_non_positivi", "beta", "sharpe_senza_costi", "costo_bp_giorno", "esito", "note"]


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


def beta_su_spy(x: pd.Series, spy: pd.Series) -> float:
    s = spy.reindex(x.index)
    ok = x.notna() & s.notna()
    c = np.cov(x[ok], s[ok])
    return float(c[0, 1] / c[1, 1])


def misure_variante(r: dict, spy: pd.Series) -> dict:
    x = r["netta"]
    e = es.esame(x, spy.reindex(x.index))
    m, iv, cs = e["misure"], e["in_vigore"], e["confronto_spy"]
    return {"esame": e, "giorni": m["giorni"], "inizio": str(x.index[0].date()), "sharpe": m["sharpe"], "annuo_composto": m["annuo_composto"],
            "annuo_somma": m["annuo_somma"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "probabilita": iv["probabilita"],
            "giorni_efficaci": iv["giorni_efficaci"], "asimmetria": m["asimmetria"], "curtosi": m["curtosi"],
            "anni_non_positivi": e["esame"]["anni_non_positivi"], "motivi": e["esame"]["motivi"], "beta": beta_su_spy(x, spy),
            "sharpe_senza_costi": es.sharpe(r["senza_costi"]), "sharpe_senza_salti": es.sharpe(r["netta_senza_salti"]),
            "costo_bp_giorno": float(r["costi"].mean() * 1e4), "esposizione": float(r["esposizione"].mean()),
            "scambio_giorno": float(r["scambio"].mean()), "sharpe_spy": cs["misure"]["sharpe"],
            "p_batte_spy": cs["probabilita_di_battere_lo_spy"], "annuo_somma_spy": cs["misure"]["annuo_somma"]}


def esegui() -> dict:
    RIS.mkdir(exist_ok=True)
    if CSV.exists():
        raise SystemExit("varianti.csv esiste gia': il registro e' in sola aggiunta, il lancio intero non si ripete sullo stesso file")
    cm = commit()
    ora = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    pann = fb.Pannello.da_dati()
    vault.controlla_serie(pd.Series(0, index=pann.date))
    spy = pd.Series(pann.spy, index=pann.date).pct_change()
    serie, miss, errori = {}, {}, []
    for nome, (fam, f) in sg.tutti().items():
        try:
            sig = f(pann)
            P, prima = fb.posizioni(sig, pann)
            if prima is None:
                raise RuntimeError("nessun giorno con almeno 50 ammessi con segnale")
        except Exception:
            P = prima = None
            err = traceback.format_exc(limit=2).replace("\n", " | ")
        for H in TENUTE:
            vn = f"{nome} | H{H}"
            par = json.dumps({"segnale": nome, "famiglia": fam, "tenuta": H, "quota": fb.QUOTA}, ensure_ascii=False)
            base = {"ora_utc": ora(), "prova": 18, "variante": vn, "parametri": par, "scala_di_tempo": "giorni di borsa, entrata alla chiusura",
                    "commit": cm, "seme": fb.SEME}
            try:
                if P is None:
                    raise RuntimeError(err)
                r = fb.simula(P, H, pann, prima)
                mm = misure_variante(r, spy)
                serie[vn] = r["netta"]
                miss[vn] = {"nome": nome, "famiglia": fam, "H": H, **mm}
                registra({**base, **{k: mm[k] for k in ("giorni", "inizio", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita",
                                                         "beta", "sharpe_senza_costi", "costo_bp_giorno")},
                          "anni_non_positivi": ",".join(map(str, mm["anni_non_positivi"])), "esito": "calcolata",
                          "note": "; ".join(mm["motivi"])})
            except Exception as ex:
                errori.append(vn)
                registra({**base, "esito": "FALLITA", "note": str(ex)[:300]})
    # ---- conto delle prove
    sh_tutti = [m["sharpe"] for m in miss.values()]
    n_var = len(sh_tutti)
    soglia_ufficiale = conto.soglia_sharpe(sh_tutti, N_REGOLE)
    gr = conto.gruppi(serie)
    v_gr = conto.v_simmetrica(gr)
    for vn, m in miss.items():
        p_off = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh_tutti, N_REGOLE)
        p_111 = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh_tutti, n_var)
        p_gr = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], v_gr, len(gr))
        m.update({"p_sconto": p_off, "p_sconto_111": p_111, "p_famiglie": p_gr})
        m["candidata"] = bool(not m["motivi"] and p_off >= es.SOGLIA_PROBABILITA and -0.3 <= m["beta"] <= 0.3
                              and m["esame"]["confronto_spy"]["sharpe_piu_alto"] and m["p_batte_spy"] >= es.SOGLIA_PROBABILITA)
        # solo informativo: sullo stesso periodo comune 2018-2024
        x18 = serie[vn][serie[vn].index >= "2018-01-01"]
        e18 = es.esame(x18, spy.reindex(x18.index))
        m["candidata_2018"] = bool(not e18["esame"]["motivi"]
                                   and conto.sharpe_corretto(e18["misure"]["sharpe"], e18["in_vigore"]["giorni_efficaci"], e18["misure"]["asimmetria"],
                                                              e18["misure"]["curtosi"], sh_tutti, N_REGOLE) >= es.SOGLIA_PROBABILITA
                                   and -0.3 <= beta_su_spy(x18, spy) <= 0.3 and e18["confronto_spy"]["probabilita_di_battere_lo_spy"] >= es.SOGLIA_PROBABILITA)
    # serie complete su file (periodo di sviluppo: controllato)
    tabella = pd.DataFrame(serie)
    vault.controlla_serie(tabella)
    tabella.to_csv(RIS / "serie_nette.csv.gz")
    out = {"soglia_sharpe_ufficiale": soglia_ufficiale, "n_varianti": n_var, "n_regole": N_REGOLE, "falliti": errori, "gruppi": len(gr),
           "v_gruppi": v_gr,
           "variabili": {vn: {k: v for k, v in m.items() if k != "esame"} for vn, m in miss.items()}}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    cand = [vn for vn, m in miss.items() if m["candidata"]]
    if cand:
        pd.DataFrame(serie)[cand].corr().to_csv(RIS / "correlazione_candidate.csv")
    return out


if __name__ == "__main__":
    o = esegui()
    c = [v for v, m in o["variabili"].items() if m["candidata"]]
    print(f"varianti calcolate {o['n_varianti']}, fallite {len(o['falliti'])}, candidate {len(c)}, gruppi per correlazione {o['gruppi']}")
