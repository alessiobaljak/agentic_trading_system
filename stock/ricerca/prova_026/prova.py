"""Prova 26: il momento del comunicato degli utili (regole: REGOLE.md; letture: VERIFICA.md). Lancio: python3 -m stock.ricerca.prova_026.prova
Scrive varianti.csv (una riga per variante, anche fallita, in sola aggiunta), risultati/. A schermo al massimo 20 righe."""
from __future__ import annotations

import csv
import json
import os
import subprocess
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_018 import conto, fabbrica as fb
from stock.ricerca.prova_018.prova import misure_variante
from stock.ricerca.prova_022 import segnali22 as s22
from stock.ricerca.prova_022.prova import somma
from stock.ricerca.prova_026 import segnali26 as sg
from stock.ricerca.prova_026.griglia import griglia

QUI = Path(__file__).parent
SECCA = os.environ.get("P26_PROVA_SECCA")
BASE = Path(SECCA) if SECCA else QUI
RIS = BASE / "risultati"
CSV = BASE / "varianti.csv"
N_REGOLE = 31
MIN_ATTIVI = 10
MIN_EVENTI = 100
COSTO_SPY = 0.0001
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "giorni", "inizio", "sharpe", "annuo_composto",
         "discesa_max", "t_robusto", "probabilita", "anni_non_positivi", "beta", "sharpe_senza_costi", "costo_bp_giorno", "esito", "note"]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


SOLO = [x for x in os.environ.get("P26_SOLO", "").split(";;") if x]     # ripetizione dichiarata: si registrano solo queste varianti (si ricalcolano tutte)


def registra(riga: dict) -> None:
    if SOLO and riga.get("variante") not in SOLO:
        return
    CSV.parent.mkdir(parents=True, exist_ok=True)
    nuovo = not CSV.exists()
    with CSV.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in CAMPI})


def gamba_spy(attivo: np.ndarray, H: int, pann, prima: int | None, segno: int) -> dict:
    """SPY per lo stesso valore (0,5 del capitale della cohorte, nei giorni attivi): segno +1 lungo, -1 corto. Con segno -1 e' identica
    a prova_022.prova.gamba_spy (controllata in test_prova26.py). Costo 0,01%, tassa SEC sulle vendite, prestito 3% sul corto di ieri."""
    Cs = pd.Series(pann.spy).ffill().to_numpy()[:, None]
    P = np.where(attivo[:, None], segno * 0.5 / Cs, 0.0)
    S = fb.tenuta(P, H)
    Sp = np.vstack([np.zeros((1, 1)), S[:-1]])
    Cp = np.vstack([np.full((1, 1), np.nan), Cs[:-1]])
    lordo = (Sp * np.nan_to_num(Cs - Cp)).sum(1)
    dS = S - Sp
    valore = np.abs(dS) * Cs
    costo = (valore * COSTO_SPY).sum(1)
    sec = fb.TASSA_SEC * (np.clip(-dS, 0, None) * Cs).sum(1)
    prest = fb.PRESTITO * pann.giorni_di_calendario / 365.0 * (np.clip(-Sp, 0, None) * np.nan_to_num(Cp)).sum(1)
    da = None if prima is None else prima + H
    f = lambda x: (pd.Series(x, index=pann.date) if da is None else pd.Series(x, index=pann.date).iloc[da:])
    return {"netta": f(lordo - costo - sec - prest), "senza_costi": f(lordo - sec), "netta_senza_salti": f(lordo - costo - sec - prest),
            "costi": f(costo + sec + prest), "lordo": f(lordo), "esposizione": f(np.abs(S * Cs).sum(1)), "scambio": f(valore.sum(1))}


def simula_classifica(sig: np.ndarray, v: dict, pann) -> tuple[dict, dict]:
    H, q, cop = v["tenuta"], v["quota"], v["copertura"]
    lunghi, corti, k, n = fb.classifica(sig, pann, quota=q)
    if not (k > 0).any():
        raise RuntimeError("nessun giorno con almeno 50 titoli con segnale")
    prima = int(np.flatnonzero(k > 0)[0])
    if cop == "pari":
        P, prima = fb.posizioni(sig, pann, quota=q)
        r = fb.simula(P, H, pann, prima)
    else:       # solo i corti in ritardo, SPY lungo per lo stesso valore
        kk = np.where(k > 0, k, 1)[:, None]
        W = -(corti * 0.5) / kk
        Cs = np.where(np.isfinite(pann.C), pann.C, 1.0)
        P = np.where(W != 0, W / Cs, 0.0)
        r = somma(fb.simula(P, H, pann, prima), gamba_spy(k > 0, H, pann, prima, +1))
    return r, {"giorni_con_posizione": int((k > 0).sum()), "eventi": None}


def simula_eventi(v: dict, S: dict, pann) -> tuple[dict, dict]:
    H, sig = v["tenuta"], v["segnale"]
    ok = pann.ammessi & np.isfinite(pann.C)
    Cs = np.where(np.isfinite(pann.C), pann.C, 1.0)
    if sig == "ANTICIPO_E_RITARDO":
        L = sg.attivi(S["start"]["IN_ANTICIPO"], H, pann) & ok
        K = sg.attivi(S["start"]["IN_RITARDO"], H, pann) & ok
        nL, nK = L.sum(1), K.sum(1)
        valido = (nL >= MIN_ATTIVI) & (nK >= MIN_ATTIVI)
        W = np.where(valido[:, None], L * 0.5 / np.maximum(nL, 1)[:, None] - K * 0.5 / np.maximum(nK, 1)[:, None], 0.0)
        eventi = int((np.isin(0, [])) or 0)
        eventi = sum(1 for r, j in S["start"]["IN_ANTICIPO"] if ok[r, j]) + sum(1 for r, j in S["start"]["IN_RITARDO"] if ok[r, j])
    else:
        A = sg.attivi(S["start"][sig], H, pann) & ok
        nA = A.sum(1)
        valido = nA >= MIN_ATTIVI
        lato = 1.0 if v["lato"] == "lungo" else -1.0
        W = np.where(valido[:, None], lato * A * 0.5 / np.maximum(nA, 1)[:, None], 0.0)
        eventi = sum(1 for r, j in S["start"][sig] if ok[r, j])
    P = np.where(W != 0, W / Cs, 0.0)
    if not valido.any():
        raise RuntimeError("nessun giorno con almeno 10 titoli attivi")
    prima = int(np.flatnonzero(valido)[0])
    r = fb.simula(P, 1, pann, prima)
    if sig != "ANTICIPO_E_RITARDO":
        r = somma(r, gamba_spy(valido, 1, pann, prima, -1 if v["lato"] == "lungo" else +1))
    return r, {"giorni_con_posizione": int(valido.sum()), "eventi": eventi}


def esegui() -> dict:
    RIS.mkdir(parents=True, exist_ok=True)
    rip = os.environ.get("P26_RIPETIZIONE", "")
    if CSV.exists() and not rip:
        raise SystemExit("varianti.csv esiste gia': il registro e' in sola aggiunta; per una ripetizione dichiarata: P26_RIPETIZIONE=<motivo>")
    cm = commit()
    ora = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    pann = fb.Pannello.da_dati()
    vault.controlla_serie(pd.Series(0, index=pann.date))
    spy = pd.Series(pann.spy, index=pann.date).pct_change()
    dati = s22.carica(pann)
    S = sg.costruisci(dati, pann)
    serie, miss, errori = {}, {}, []
    for v in griglia():
        vn = v["nome"]
        base = {"ora_utc": ora(), "prova": 26, "variante": vn, "note": ("RIPETIZIONE: " + rip) if rip else "", "parametri": json.dumps(v, ensure_ascii=False),
                "scala_di_tempo": "giorni di borsa, entrata alla chiusura", "commit": cm, "seme": fb.SEME}
        try:
            if v["segnale"] in ("RITARDO_ANNO", "RITARDO_MEDIA"):
                r, info = simula_classifica(-S[v["segnale"]], v, pann)
            else:
                r, info = simula_eventi(v, S, pann)
            mm = misure_variante(r, spy)
            serie[vn] = r["netta"]
            miss[vn] = {"nome": vn, "famiglia": v["famiglia"], "H": v["tenuta"], **mm, **info, "giorni_senza_posizione": int((r["esposizione"] == 0).sum())}
            note = "; ".join(mm["motivi"])
            if info["eventi"] is not None and info["eventi"] < MIN_EVENTI:
                note = "POCHI EVENTI; " + note
            registra({**base, **{k: mm[k] for k in ("giorni", "inizio", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita", "beta",
                                                     "sharpe_senza_costi", "costo_bp_giorno")},
                      "anni_non_positivi": ",".join(map(str, mm["anni_non_positivi"])), "esito": "calcolata", "note": (("RIPETIZIONE; " if rip else "") + note)})
        except Exception as ex:
            errori.append(vn)
            registra({**base, "esito": "FALLITA", "note": ("RIPETIZIONE; " if rip else "") + (str(ex) + " | " + traceback.format_exc(limit=3).replace("\n", " | "))[:400]})
    sh_tutti = [m["sharpe"] for m in miss.values()]
    n_var = len(sh_tutti)
    soglia = conto.soglia_sharpe(sh_tutti, N_REGOLE) if n_var > 2 else float("nan")
    gr = conto.gruppi(serie) if n_var > 2 else []
    v_gr = conto.v_simmetrica(gr)
    for vn, m in miss.items():
        m["p_sconto"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh_tutti, N_REGOLE)
        m["p_sconto_n"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh_tutti, n_var)
        m["p_famiglie"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], v_gr, len(gr)) if len(v_gr) > 2 else float("nan")
        pochi = m["eventi"] is not None and m["eventi"] < MIN_EVENTI
        m["pochi_eventi"] = bool(pochi)
        base_ok = bool(not m["motivi"] and -0.3 <= m["beta"] <= 0.3 and m["esame"]["confronto_spy"]["sharpe_piu_alto"]
                       and m["p_batte_spy"] >= es.SOGLIA_PROBABILITA and not pochi)
        m["candidata"] = bool(base_ok and m["p_sconto"] >= es.SOGLIA_PROBABILITA)
        m["candidata_famiglie"] = bool(base_ok and m["p_famiglie"] >= es.SOGLIA_PROBABILITA)     # non ufficiale
        m["candidata_senza_sconto"] = bool(base_ok and m["probabilita"] >= es.SOGLIA_PROBABILITA)  # non ufficiale
    tabella = pd.DataFrame(serie)
    vault.controlla_serie(tabella)
    tabella.to_csv(RIS / "serie_nette.csv.gz")
    cand = [vn for vn, m in miss.items() if m["candidata"]]
    if cand:
        tabella[cand].corr().to_csv(RIS / "correlazione_candidate.csv")
    amm = pann.ammessi
    con_cik = np.zeros(pann.C.shape[1], bool)
    con_cik[list(dati)] = True
    anni = pann.date.year.to_numpy()
    cop = {"quota_azioni_giorno_con_cik": float(amm[:, con_cik].sum() / amm.sum()), "comunicati_tenuti_nel_pannello": S["n_comunicati"],
           "eventi_per_sigla": {k: len(x) for k, x in S["start"].items()},
           "eventi_per_sigla_e_anno": {k: {int(a): int(sum(1 for r, j in x if anni[r] == a)) for a in range(2016, 2025)} for k, x in S["start"].items()},
           "copertura_ritardo_anno": float((amm & np.isfinite(S["RITARDO_ANNO"])).sum() / amm.sum()),
           "copertura_ritardo_media": float((amm & np.isfinite(S["RITARDO_MEDIA"])).sum() / amm.sum())}
    out = {"soglia_sharpe_ufficiale": soglia, "n_varianti": n_var, "n_regole": N_REGOLE, "falliti": errori, "gruppi": len(gr), "v_gruppi": v_gr,
           "gruppi_dettaglio": [{"membri": g["membri"], "sharpe": g["sharpe"]} for g in gr],
           "copertura": cop, "variabili": {vn: {k: v for k, v in m.items() if k != "esame"} for vn, m in miss.items()}}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = esegui()
    c = [v for v, m in o["variabili"].items() if m["candidata"]]
    print(f"varianti calcolate {o['n_varianti']}, fallite {len(o['falliti'])}, candidate {len(c)}, gruppi per correlazione {o['gruppi']}")
