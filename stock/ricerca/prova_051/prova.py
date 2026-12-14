"""Prova 51: il volume delle vendite allo scoperto di ogni giorno (FINRA), azioni contro azioni. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_051.prova            # esegue le 14 varianti, registra in varianti.csv (sola aggiunta) e scrive risultati/ e RISULTATI_AUTO.md
Seme 51. Dati fino al 31/12/2024 (vault)."""
from __future__ import annotations

import csv
import json
import math
import subprocess
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_018 import conto, fabbrica as fb
from stock.ricerca.prova_018.prova import beta_su_spy, misure_variante

QUI = Path(__file__).parent
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
FINRA = DATI / "p51_finra"
SEME = 51
N_FAMIGLIA = 14
MIN_VOLUME = 10_000
MIN_PUNTEGGI = 100
COSTO_SPY, TASSA_SEC = 0.0001, fb.TASSA_SEC
VARIANTI = [  # (n, segnale, H, forma)
    (1, "A", 5, "pari"), (2, "A", 10, "pari"), (3, "A", 5, "spy"), (4, "A", 10, "spy"),
    (5, "B", 5, "pari"), (6, "B", 10, "pari"), (7, "B", 5, "spy"), (8, "B", 10, "spy"),
    (9, "C", 5, "pari"), (10, "C", 10, "pari"), (11, "C", 5, "spy"), (12, "C", 10, "spy"),
    (13, "A", 5, "contrario"), (14, "A", 10, "contrario")]
CAMPI = ["ora_utc", "prova", "variante", "descrizione", "commit_regole", "seme", "giorni", "inizio", "sharpe", "annuo_somma", "t_robusto",
         "prob_sconto14", "prob_senza_sconto", "prob_battere_spy", "sharpe_spy", "anni_non_positivi", "beta", "discesa_max", "scambio_giorno",
         "costo_annuo", "esito", "note"]


# ------------------------------------------------------------------------------------------------ dati
def matrice_q(pann: fb.Pannello) -> tuple[np.ndarray, dict]:
    """Q = ShortVolume/TotalVolume (T x N) sulle date e i simboli del pannello; vuota dove manca il file, il simbolo o il volume e' sotto 10.000."""
    T, N = pann.C.shape
    Q = np.full((T, N), np.nan)
    colonna = {s: i for i, s in enumerate(pann.simboli)}
    riga = {d: i for i, d in enumerate(pann.date)}
    file_ok = 0
    righe_totali = righe_abbinate = 0
    for f in sorted(FINRA.glob("*.csv.gz")):
        d = pd.read_csv(f, dtype={"Symbol": str}, keep_default_na=False, parse_dates=["Date"])
        if d.empty:
            continue
        g = d["Date"].iloc[0]
        vault.controlla_serie(d.set_index("Date"))
        if g not in riga:
            continue
        file_ok += 1
        righe_totali += len(d)
        ok = d["Symbol"].isin(colonna) & (d["TotalVolume"] >= MIN_VOLUME)
        righe_abbinate += int(d["Symbol"].isin(colonna).sum())
        dd = d[ok]
        Q[riga[g], [colonna[s] for s in dd["Symbol"]]] = (dd["ShortVolume"] / dd["TotalVolume"]).to_numpy(float)
    return Q, {"file": file_ok, "righe_universo": righe_totali, "righe_abbinate": righe_abbinate}


def media_valida(x: np.ndarray, K: int) -> np.ndarray:
    """Media dei K giorni che finiscono in t con i soli dati presenti; vuota se i giorni presenti sono meno dell'80% di K."""
    d = pd.DataFrame(x)
    s = d.rolling(K, min_periods=1).sum().to_numpy()
    c = d.notna().astype(float).rolling(K, min_periods=1).sum().to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        m = s / c
    return np.where(c >= 0.8 * K, m, np.nan)


def spost(x: np.ndarray, k: int) -> np.ndarray:
    """Riga t vede la riga t-k."""
    return fb._giorni_dopo(x, k)


def punteggio(Q: np.ndarray, nome: str) -> np.ndarray:
    if nome == "A":
        return media_valida(Q, 5) - spost(media_valida(Q, 60), 5)
    if nome == "B":
        return np.where(np.isfinite(Q), Q, np.nan) - spost(media_valida(Q, 60), 1)
    if nome == "C":
        return media_valida(Q, 20) - spost(media_valida(Q, 120), 20)
    raise ValueError(nome)


def segnale_per_apertura(score: np.ndarray) -> np.ndarray:
    """Il punteggio di t decide la cohorte che entra alla chiusura di t+1: la riga u vede il punteggio di u-1."""
    return spost(score, 1)


# ------------------------------------------------------------------------------------------------ simulazione
def lati(segnale: np.ndarray, pann: fb.Pannello):
    """(P_alto, P_basso, prima): azioni per dollaro di ciascun lato (peso 1 per lato), alto = punteggio piu' alto."""
    lunghi, corti, k, n = fb.classifica(segnale, pann, min_ammessi=MIN_PUNTEGGI, seme=SEME)
    kk = np.where(k > 0, k, 1)[:, None]
    Cc = np.where(np.isfinite(pann.C), pann.C, 1.0)
    P_alto = np.where(lunghi, 1.0 / kk, 0.0) / Cc
    P_basso = np.where(corti, 1.0 / kk, 0.0) / Cc
    prima = np.flatnonzero(k > 0)
    return P_alto, P_basso, (int(prima[0]) if len(prima) else None)


def simula_forma(P_alto, P_basso, prima, H, forma, pann, spy_ret):
    if forma == "pari":
        P = P_basso - P_alto
    elif forma == "contrario":
        P = P_alto - P_basso
    else:
        P = -P_alto
    nessun_top = np.zeros_like(pann.top100)          # 0,05% per lato su tutte le azioni
    r = fb.simula(P, H, pann, prima, costi_top100=nessun_top)
    if forma == "spy":
        idx = r["netta"].index
        sr = spy_ret.reindex(idx).fillna(0.0)
        costo_spy = 2.0 / H * COSTO_SPY + TASSA_SEC / H          # 1/H comprato e 1/H venduto ogni giorno (lettura prudente, VERIFICA 9)
        for k in ("netta", "senza_costi", "netta_senza_salti"):
            r[k] = r[k] + sr - (costo_spy if k != "senza_costi" else TASSA_SEC / H)
        r["costi"] = r["costi"] + costo_spy
        r["esposizione"] = r["esposizione"] + 1.0
        r["scambio"] = r["scambio"] + 2.0 / H
    return r


def serie_lorda_prestito(P_alto, P_basso, prima, H, forma, pann, spy_ret, tasso):
    vecchio = fb.PRESTITO
    fb.PRESTITO = tasso
    try:
        return simula_forma(P_alto, P_basso, prima, H, forma, pann, spy_ret)["netta"]
    finally:
        fb.PRESTITO = vecchio


# ------------------------------------------------------------------------------------------------ registro
def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return "879d1dc (regole); codice " + c + " non committato"


def registra(riga: dict) -> None:
    nuovo = not CSV.exists()
    with CSV.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in CAMPI})


def t_su_beta(x: pd.Series, spy: pd.Series, beta: float) -> float:
    ex = (x - beta * spy.reindex(x.index)).dropna()
    r = es.rapporto_robusto(ex, es.RITARDI)
    n_eff = max(3, int(round(len(ex) * r)))
    return es.sharpe(ex) * math.sqrt(n_eff / es.GIORNI)


def esegui() -> dict:
    RIS.mkdir(exist_ok=True)
    if CSV.exists():
        raise SystemExit("varianti.csv esiste gia': il registro e' in sola aggiunta; non si rilancia l'insieme sullo stesso file")
    ora = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    cm = commit()
    pann = fb.Pannello.da_dati()
    vault.controlla_serie(pd.Series(0, index=pann.date))
    spy = pd.Series(pann.spy, index=pann.date).pct_change()
    spy_ret = spy.fillna(0.0)
    Q, info = matrice_q(pann)
    cal = pann.date[pann.date >= "2018-08-01"]
    mancanti = [str(d.date()) for d in cal if not (FINRA / f"{d:%Y%m%d}.csv.gz").exists()]
    amm_giorni = pann.ammessi[pann.date >= "2018-08-01"].sum()
    trovate = int((pann.ammessi & np.isfinite(Q)).sum())
    quota_trovate = trovate / max(1, int(amm_giorni))
    info.update({"giorni_calendario": len(cal), "giorni_mancanti": mancanti, "quota_mancanti": len(mancanti) / len(cal),
                 "quota_azioni_giorno_trovate": quota_trovate})
    if info["quota_mancanti"] > 0.03:
        raise SystemExit(f"giorni mancanti {info['quota_mancanti']:.1%} sopra il 3%: la prova non si giudica")
    punteggi = {n: segnale_per_apertura(punteggio(Q, n)) for n in "ABC"}
    posiz = {n: lati(punteggi[n], pann) for n in "ABC"}
    serie, miss, extra, errori = {}, {}, {}, []
    for (n, sg, H, forma) in VARIANTI:
        vn = f"{n}_{sg}_H{H}_{forma}"
        base = {"ora_utc": ora(), "prova": 51, "variante": vn, "descrizione": f"segnale {sg}, tenuta {H}, forma {forma}", "commit_regole": cm, "seme": SEME}
        try:
            Pa, Pb, prima = posiz[sg]
            if prima is None:
                raise RuntimeError("nessun giorno con almeno 100 azioni con punteggio")
            r = simula_forma(Pa, Pb, prima, H, forma, pann, spy_ret)
            mm = misure_variante(r, spy)
            x = r["netta"]
            serie[vn] = x
            peggiori = spy.reindex(x.index).nsmallest(20).index
            extra[vn] = {"rend_20_peggiori_spy_somma": float(x.reindex(peggiori).sum()),
                         "sharpe_prestito_6": es.sharpe(serie_lorda_prestito(Pa, Pb, prima, H, forma, pann, spy_ret, 0.06)),
                         "sharpe_prestito_10": es.sharpe(serie_lorda_prestito(Pa, Pb, prima, H, forma, pann, spy_ret, 0.10)),
                         "t_su_beta": t_su_beta(x, spy, mm["beta"]), "forma": forma, "segnale": sg, "H": H}
            miss[vn] = {"n": n, **mm}
        except Exception:
            errori.append(vn)
            registra({**base, "esito": "FALLITA", "note": traceback.format_exc(limit=2).replace("\n", " | ")[:300]})
    # ---- conto delle prove: sconto N = 14, V = dispersione dei 14 Sharpe (come le prove 46-50); accanto V simmetrica dei gruppi
    sh = [m["sharpe"] for m in miss.values()]
    gr = conto.gruppi(serie) if len(serie) > 1 else []
    v_gr = conto.v_simmetrica(gr) if gr else sh
    for vn, m in miss.items():
        e = extra[vn]
        m["p_sconto14"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh, N_FAMIGLIA)
        m["p_sconto_gruppi"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], v_gr, max(2, len(gr)))
        batte = m["p_batte_spy"] >= es.SOGLIA_PROBABILITA and m["esame"]["confronto_spy"]["sharpe_piu_alto"]
        alt = e["forma"] in ("pari", "contrario") and m["sharpe"] > m["sharpe_spy"] and e["t_su_beta"] >= es.SOGLIA_T
        m["batte_spy"], m["batte_spy_alternativa"] = bool(batte), bool(alt)
        motivi = list(m["motivi"])
        if m["p_sconto14"] < es.SOGLIA_PROBABILITA:
            motivi.append(f"probabilita' con sconto N=14 {m['p_sconto14']:.2f} sotto 0,80")
        if not (batte or alt):
            motivi.append("non batte lo SPY (probabilita' sotto 0,80" + ("; neppure sharpe sopra lo SPY e t su beta da 3" if e["forma"] != "spy" else "") + ")")
        m["motivi_tutti"] = motivi
        m["promettente"] = not motivi
        registra({"ora_utc": ora(), "prova": 51, "variante": vn, "descrizione": f"segnale {e['segnale']}, tenuta {e['H']}, forma {e['forma']}",
                  "commit_regole": cm, "seme": SEME, "giorni": m["giorni"], "inizio": m["inizio"], "sharpe": round(m["sharpe"], 4),
                  "annuo_somma": round(m["annuo_somma"], 4), "t_robusto": round(m["t_robusto"], 4), "prob_sconto14": round(m["p_sconto14"], 4),
                  "prob_senza_sconto": round(m["probabilita"], 4), "prob_battere_spy": round(m["p_batte_spy"], 4), "sharpe_spy": round(m["sharpe_spy"], 4),
                  "anni_non_positivi": ",".join(map(str, m["anni_non_positivi"])), "beta": round(m["beta"], 4), "discesa_max": round(m["discesa_max"], 4),
                  "scambio_giorno": round(m["scambio_giorno"], 4), "costo_annuo": round(m["costo_bp_giorno"] * 252 / 1e4, 4),
                  "esito": "promettente" if m["promettente"] else "non promettente", "note": "; ".join(motivi)})
    tab = pd.DataFrame(serie)
    vault.controlla_serie(tab)
    tab.to_csv(RIS / "serie_nette.csv.gz")
    corr = tab.corr()
    corr.round(3).to_csv(RIS / "correlazione_varianti.csv")
    # correlazione con la variante di Sharpe piu' alto delle prove 18, 20, 21, 22 (nessuna e' candidata: VERIFICA 12)
    vicine = {}
    for p in (18, 20, 21, 22):
        try:
            s = pd.read_csv(QUI.parent / f"prova_{p:03d}" / "risultati" / "serie_nette.csv.gz", index_col=0, parse_dates=True)
            top = max(s.columns, key=lambda c: es.sharpe(s[c]))
            vicine[f"prova{p}:{top}"] = {v: float(tab[v].corr(s[top])) for v in tab.columns}
        except Exception as ex:
            vicine[f"prova{p}"] = {"errore": str(ex)[:100]}
    out = {"info_dati": info, "n_varianti": len(miss), "falliti": errori, "gruppi_per_correlazione": len(gr), "v_gruppi": v_gr,
           "variabili": {vn: {k: v for k, v in m.items() if k != "esame"} for vn, m in miss.items()}, "extra": extra, "correlazione_con_prove_18_22": vicine}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = esegui()
    i = o["info_dati"]
    print(f"giorni nel calendario {i['giorni_calendario']}, mancanti {len(i['giorni_mancanti'])} ({i['quota_mancanti']:.2%}); azioni-giorno trovate {i['quota_azioni_giorno_trovate']:.1%}")
    print(f"varianti calcolate {o['n_varianti']}, fallite {len(o['falliti'])}, gruppi per correlazione {o['gruppi_per_correlazione']}")
    for vn, m in sorted(o["variabili"].items(), key=lambda kv: -kv[1]["sharpe"])[:20]:
        print(f"{vn:22s} sharpe {m['sharpe']:+.2f} t {m['t_robusto']:+.2f} p14 {m['p_sconto14']:.2f} batteSPY {m['p_batte_spy']:.2f} anni- {len(m['anni_non_positivi'])} promettente {m['promettente']}")
