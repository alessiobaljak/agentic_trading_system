"""Prova 27: allarmi e richieste nei documenti depositati alla SEC (regole: REGOLE.md; letture: VERIFICA.md).
Lancio: python3 -m stock.ricerca.prova_027.prova   (con P27_RIPETIZIONE=<motivo> solo per una ripetizione dichiarata; P27_SECCA=<cartella> per le prove del codice)
Scrive varianti.csv (una riga per variante, anche fallita, in sola aggiunta), risultati/. A schermo al massimo 20 righe.
Motore: prova_018/fabbrica.py (simula con H=1 sulle posizioni giornaliere dell'insieme di titoli attivi) e conto/esame come la prova 22; nessun file altrui modificato."""
from __future__ import annotations

import csv
import gzip
import hashlib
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
from stock.ricerca.prova_027.griglia import griglia

RADICE = Path(__file__).resolve().parents[3]
QUI = Path(__file__).parent
SECCA = os.environ.get("P27_SECCA")
BASE = Path(SECCA) if SECCA else QUI
RIS = BASE / "risultati"
CSV = BASE / "varianti.csv"
SEC27 = RADICE / "stock/ricerca/dati/p27_sec"
SIMB_CIK = RADICE / "stock/ricerca/dati/p22_sec/simboli_cik.json"
N_REGOLE = 36
MIN_TITOLI = 5
MIN_EVENTI = 60
COSTO_SPY = 0.0001
PREST_ALTRI, NON_PRESTABILE, SEME_PREST = 0.10, 0.30, 21
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "giorni", "inizio", "sharpe", "annuo_composto",
         "discesa_max", "t_robusto", "probabilita", "anni_non_positivi", "beta", "sharpe_senza_costi", "costo_bp_giorno",
         "eventi_grezzi", "eventi_entrati", "giorni_con_posizione", "sharpe_prestito_3", "esito", "note"]

VOCI = {"VOCE_4_02": "4.02", "VOCE_4_01": "4.01", "VOCE_3_01": "3.01", "VOCE_2_04": "2.04", "VOCE_2_06": "2.06", "VOCE_3_02": "3.02", "VOCE_2_05": "2.05"}
GRUPPI_SEGNALI = {"GRUPPO_CONTABILE": ("VOCE_4_02", "VOCE_4_01", "NT_10K", "NT_10Q"), "GRUPPO_CASSA": ("VOCE_3_01", "VOCE_2_04", "VOCE_2_06", "VOCE_3_02")}
SEMPLICI = ["VOCE_4_02", "VOCE_4_01", "NT_10K", "NT_10Q", "VOCE_3_01", "VOCE_2_04", "VOCE_2_06", "VOCE_3_02", "VOCE_2_05", "SC_13D"]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def registra(riga: dict) -> None:
    CSV.parent.mkdir(parents=True, exist_ok=True)
    nuovo = not CSV.exists()
    with CSV.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in CAMPI})


# ------------------------------------------------------------------------------------------------ dati
def carica(pann) -> dict[int, list]:
    """Per ogni colonna j del pannello con CIK e file scaricato: elenco di [modulo, voci, data di deposito, ...]. Ogni simbolo con quel CIK."""
    sc = json.loads(SIMB_CIK.read_text())
    out = {}
    for j, s in enumerate(pann.simboli):
        c = sc.get(s)
        if c is None:
            continue
        f = SEC27 / f"sub_{c:010d}.json.gz"
        if not f.exists():
            continue
        with gzip.open(f, "rt") as fh:
            out[j] = json.load(fh)
    return out


def date_segnale(righe: list, segnale: str) -> list[str]:
    """Date di deposito (stringhe) dei documenti che fanno scattare il segnale (moduli originali, non le modifiche)."""
    if segnale in GRUPPI_SEGNALI:
        return sorted({d for s in GRUPPI_SEGNALI[segnale] for d in date_segnale(righe, s)})
    out = []
    for form, voci, filed, _, _ in righe:
        if segnale in VOCI:
            if form == "8-K" and VOCI[segnale] in voci.split(","):
                out.append(filed)
        elif segnale == "NT_10K" and form == "NT 10-K":
            out.append(filed)
        elif segnale == "NT_10Q" and form == "NT 10-Q":
            out.append(filed)
        elif segnale == "SC_13D" and form == "SC 13D":
            out.append(filed)
    return out


def attivi(dati: dict, pann, segnale: str, H: int) -> tuple[np.ndarray, int, int]:
    """Matrice bool T x N: titolo tenuto dopo la chiusura del giorno u (entrata alla chiusura del primo giorno di borsa dopo il deposito,
    tenuta H giorni, un solo evento ogni H giorni per titolo). Restituisce anche eventi grezzi (con i requisiti di ingresso) ed entrati."""
    date = pann.date.to_numpy("datetime64[D]")
    T = len(date)
    A = np.zeros((T, pann.C.shape[1]), bool)
    grezzi = entrati = 0
    for j, righe in dati.items():
        rows = set()
        for f in date_segnale(righe, segnale):
            d = np.datetime64(f, "D")
            if d < date[0]:
                continue
            r = int(np.searchsorted(date, d, side="right"))       # primo giorno di borsa strettamente dopo il deposito
            if r >= T:
                continue
            assert date[r] > d, "un evento entra prima o nel giorno del deposito"
            if pann.ammessi[r, j] and np.isfinite(pann.C[r, j]):
                rows.add(r)
        ultimo = -10 ** 9
        for r in sorted(rows):
            grezzi += 1
            if r >= ultimo + H:
                A[r:min(T, r + H), j] = True
                ultimo = r
                entrati += 1
    return A, grezzi, entrati


def controlla_ingressi(dati: dict, pann, A: np.ndarray, segnale: str, H: int, n: int = 400, seme: int = 27) -> None:
    """Controllo indipendente a campione: un titolo e' attivo il giorno u solo se esiste un documento depositato PRIMA del giorno
    (strettamente) tale che u e' entro H giorni di borsa dall'entrata. Errore se una cella attiva non ha il documento."""
    date = pann.date.to_numpy("datetime64[D]")
    rng = np.random.default_rng(seme)
    celle = np.argwhere(A)
    if not len(celle):
        return
    for u, j in celle[rng.integers(0, len(celle), min(n, len(celle)))]:
        fs = [np.datetime64(f, "D") for f in date_segnale(dati[j], segnale)]
        ok = any(f < date[u] and np.searchsorted(date, f, side="right") <= u < np.searchsorted(date, f, side="right") + H for f in fs)
        assert ok, f"cella attiva senza documento: giorno {date[u]}, titolo {pann.simboli[j]}"
    # nessun titolo attivo prima della prima data di deposito
    for j in np.flatnonzero(A.any(0)):
        primo = int(np.argmax(A[:, j]))
        assert min(np.datetime64(f, "D") for f in date_segnale(dati[j], segnale)) < date[primo]


def uniforme(simbolo: str, mese: str) -> float:
    """Come prova_021.motore.uniforme (seme 21), copiata per non importare il motore della 21."""
    h = hashlib.md5(f"{SEME_PREST}|{simbolo}|{mese}".encode()).digest()
    return int.from_bytes(h[:8], "big") / 2.0 ** 64


def matrice_non_prestabili(pann) -> np.ndarray:
    mesi = pann.date.to_period("M")
    uniq = sorted(set(mesi))
    um = pd.DataFrame({s: [uniforme(s, m.strftime("%Y-%m")) for m in uniq] for s in pann.simboli}, index=pd.PeriodIndex(uniq))
    return (um.reindex(mesi).to_numpy(float) < NON_PRESTABILE)


# ------------------------------------------------------------------------------------------------ simulazione
def gamba_spy(on: np.ndarray, segno: int, pann, prima: int) -> dict:
    """SPY per 0,5 del capitale nei giorni `on` (segno +1 comprato, -1 venduto). Stessa contabilita' del motore: guadagno dal giorno dopo,
    costo 0,01% sul valore cambiato, tassa SEC sulle vendite, prestito 3% l'anno sul corto di ieri."""
    Cs = pd.Series(pann.spy).ffill().to_numpy()[:, None]
    P = np.where(on[:, None], segno * 0.5 / Cs, 0.0)
    Sp = np.vstack([np.zeros((1, 1)), P[:-1]])
    Cp = np.vstack([np.full((1, 1), np.nan), Cs[:-1]])
    lordo = (Sp * np.nan_to_num(Cs - Cp)).sum(1)
    dS = P - Sp
    valore = np.abs(dS) * Cs
    costo = (valore * COSTO_SPY).sum(1)
    sec = fb.TASSA_SEC * (np.clip(-dS, 0, None) * Cs).sum(1)
    prest = fb.PRESTITO * pann.giorni_di_calendario / 365.0 * (np.clip(-Sp, 0, None) * np.nan_to_num(Cp)).sum(1)
    f = lambda x: pd.Series(x, index=pann.date).iloc[prima + 1:]
    return {"netta": f(lordo - costo - sec - prest), "senza_costi": f(lordo - sec), "netta_senza_salti": f(lordo - costo - sec - prest),
            "costi": f(costo + sec + prest), "lordo": f(lordo), "esposizione": f(np.abs(P * Cs).sum(1)), "scambio": f(valore.sum(1))}


def somma(a: dict, b: dict) -> dict:
    return {k: a[k].add(b[k], fill_value=0.0) for k in a}


def simula(A: np.ndarray, lato: str, pann, non_prest: np.ndarray, prima: int) -> tuple[dict, dict, int]:
    """Restituisce (serie con prestito 3% e 30% dei titoli a 10%, serie con prestito 3% per tutti, giorni con posizione).
    Posizione: i titoli attivi di ogni giorno a pesi uguali (0,5 del capitale in tutto), SPY dall'altra parte per 0,5; sotto MIN_TITOLI attivi tutto a zero."""
    k = A.sum(1)
    on = k >= MIN_TITOLI
    Cf = np.where(np.isfinite(pann.Cf), pann.Cf, 1.0)
    W = np.where(A & on[:, None], 0.5 / np.where(k > 0, k, 1)[:, None], 0.0)
    segno = -1.0 if lato == "corto" else 1.0
    P = segno * W / Cf
    r = fb.simula(P, 1, pann, prima)
    # fb.simula parte da prima + H: con H = 1 la serie comincia a prima + 1, come la gamba SPY qui sotto
    g = gamba_spy(on, +1 if lato == "corto" else -1, pann, prima)
    r3 = somma(r, g)
    r10 = r3
    if lato == "corto":
        Sp = np.vstack([np.zeros((1, P.shape[1])), P[:-1]])
        Cfp = np.vstack([np.full((1, Cf.shape[1]), np.nan), Cf[:-1]])
        extra = (PREST_ALTRI - fb.PRESTITO) * pann.giorni_di_calendario / 365.0 * (np.clip(-Sp, 0, None) * np.nan_to_num(Cfp) * non_prest).sum(1)
        ex = pd.Series(extra, index=pann.date).iloc[prima + 1:]
        r10 = {kk: v.copy() for kk, v in r3.items()}
        for kk in ("netta", "netta_senza_salti"):
            r10[kk] = r10[kk] - ex
        r10["costi"] = r10["costi"] + ex
    return r10, r3, int(on.sum())


def esegui() -> dict:
    RIS.mkdir(parents=True, exist_ok=True)
    rip = os.environ.get("P27_RIPETIZIONE", "")
    if CSV.exists() and not rip:
        raise SystemExit("varianti.csv esiste gia': il registro e' in sola aggiunta; per una ripetizione dichiarata: P27_RIPETIZIONE=<motivo>")
    cm = commit()
    ora = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    pann = fb.Pannello.da_dati()
    vault.controlla_serie(pd.Series(0, index=pann.date))
    spy = pd.Series(pann.spy, index=pann.date).pct_change()
    dati = carica(pann)
    non_prest = matrice_non_prestabili(pann).astype(float)
    prima = int(np.flatnonzero(pann.ammessi.any(1))[0]) - 1       # la serie comincia il primo giorno con titoli ammessi (giorni fermi contati)
    cache: dict = {}
    serie, miss, serie3, errori = {}, {}, {}, []
    for v in griglia():
        vn, sg, H, lato = v["nome"], v["segnale"], v["tenuta"], v["lato"]
        base = {"ora_utc": ora(), "prova": 27, "variante": vn, "note": ("RIPETIZIONE: " + rip) if rip else "", "parametri": json.dumps(v, ensure_ascii=False),
                "scala_di_tempo": "giorni di borsa, entrata alla chiusura del primo giorno dopo il deposito", "commit": cm, "seme": SEME_PREST}
        try:
            A, grezzi, entrati = attivi(dati, pann, sg, H)
            controlla_ingressi(dati, pann, A, sg, H)
            r, r3, giorni_on = simula(A, lato, pann, non_prest, prima)
            mm = misure_variante(r, spy)
            sh3 = es.sharpe(r3["netta"])
            serie[vn] = r["netta"]
            serie3[vn] = r3["netta"]
            miss[vn] = {"nome": vn, "famiglia": v["famiglia"], "H": H, "lato": lato, **mm, "eventi_grezzi": grezzi, "eventi_entrati": entrati,
                        "giorni_con_posizione": giorni_on, "giorni_senza_posizione": int(len(r["netta"]) - giorni_on), "sharpe_prestito_3": sh3,
                        "pochi_eventi": bool(entrati < MIN_EVENTI)}
            registra({**base, **{kk: mm[kk] for kk in ("giorni", "inizio", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita",
                                                       "beta", "sharpe_senza_costi", "costo_bp_giorno")},
                      "anni_non_positivi": ",".join(map(str, mm["anni_non_positivi"])), "eventi_grezzi": grezzi, "eventi_entrati": entrati,
                      "giorni_con_posizione": giorni_on, "sharpe_prestito_3": sh3, "esito": "calcolata" + (" (pochi eventi: non candidabile)" if entrati < MIN_EVENTI else ""),
                      "note": (("RIPETIZIONE; " if rip else "") + "; ".join(mm["motivi"]))})
        except Exception as ex:
            errori.append(vn)
            registra({**base, "esito": "FALLITA", "note": ("RIPETIZIONE; " if rip else "") + (str(ex) + " | " + traceback.format_exc(limit=3).replace("\n", " | "))[:400]})
    # ---- conto delle prove (come la prova 22, N = 36)
    fin = lambda xs: [x for x in xs if np.isfinite(x)]
    sh_tutti = fin([m["sharpe"] for m in miss.values()])
    n_var = len(sh_tutti)
    soglia = conto.soglia_sharpe(sh_tutti, N_REGOLE) if n_var > 2 else float("nan")
    gr = conto.gruppi(serie) if n_var > 2 else []
    v_gr = fin(conto.v_simmetrica(gr))
    giudicabili = [m["sharpe"] for m in miss.values() if not m["pochi_eventi"] and np.isfinite(m["sharpe"])]
    for vn, m in miss.items():
        a = (m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"])
        ok_num = np.isfinite(m["sharpe"]) and np.isfinite(m["asimmetria"]) and np.isfinite(m["curtosi"])
        m["p_sconto"] = conto.sharpe_corretto(*a, sh_tutti, N_REGOLE) if ok_num else float("nan")
        m["p_famiglie"] = conto.sharpe_corretto(*a, v_gr, len(gr)) if ok_num and len(v_gr) > 2 else float("nan")
        m["p_sconto_solo_giudicabili"] = (conto.sharpe_corretto(*a, giudicabili, N_REGOLE) if ok_num and len(giudicabili) > 2 else float("nan"))
        spy_ok = m["esame"]["confronto_spy"]["sharpe_piu_alto"] and m["p_batte_spy"] >= es.SOGLIA_PROBABILITA
        comune = bool(not m["pochi_eventi"] and not m["motivi"] and -0.3 <= m["beta"] <= 0.3 and spy_ok)
        m["candidata"] = bool(comune and m["p_sconto"] >= es.SOGLIA_PROBABILITA)
        m["candidata_famiglie"] = bool(comune and m["p_famiglie"] >= es.SOGLIA_PROBABILITA)
        m["candidata_giudicabili"] = bool(comune and m["p_sconto_solo_giudicabili"] >= es.SOGLIA_PROBABILITA)
        # stesso esame con il prestito 3% per tutti (la differenza chiesta dalle regole)
        x3 = serie3[vn]
        e3 = es.esame(x3, spy.reindex(x3.index))
        m["candidata_prestito_3"] = bool(not m["pochi_eventi"] and not e3["esame"]["motivi"] and e3["esame"]["passa_esame_e_confronto"]
                                         and -0.3 <= misure_beta(x3, spy) <= 0.3
                                         and conto.sharpe_corretto(e3["misure"]["sharpe"], e3["in_vigore"]["giorni_efficaci"], e3["misure"]["asimmetria"],
                                                                   e3["misure"]["curtosi"], sh_tutti, N_REGOLE) >= es.SOGLIA_PROBABILITA)
    tabella = pd.DataFrame(serie)
    vault.controlla_serie(tabella)
    tabella.to_csv(RIS / "serie_nette.csv.gz")
    cand = [vn for vn, m in miss.items() if m["candidata"]]
    if cand:
        tabella[cand].corr().to_csv(RIS / "correlazione_candidate.csv")
    out = {"soglia_sharpe_ufficiale": soglia, "n_varianti": n_var, "n_regole": N_REGOLE, "falliti": errori, "gruppi": len(gr),
           "v_gruppi": v_gr, "gruppi_dettaglio": gr, "giudicabili": sum(1 for m in miss.values() if not m["pochi_eventi"]),
           "titoli_con_dati": len(dati), "variabili": {vn: {k: v for k, v in m.items() if k != "esame"} for vn, m in miss.items()}}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    return out


def misure_beta(x: pd.Series, spy: pd.Series) -> float:
    from stock.ricerca.prova_018.prova import beta_su_spy
    return beta_su_spy(x, spy)


if __name__ == "__main__":
    o = esegui()
    c = [v for v, m in o["variabili"].items() if m["candidata"]]
    print(f"varianti calcolate {o['n_varianti']}, fallite {len(o['falliti'])}, giudicabili (60 eventi o piu') {o['giudicabili']}, candidate {len(c)}, gruppi {o['gruppi']}")
