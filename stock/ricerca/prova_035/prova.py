"""Prova 35: il ritorno alla media da manuale (IBS e RSI a 2 giorni). Regole: REGOLE.md; letture: VERIFICA.md.
Lancio: python3 -m stock.ricerca.prova_035.prova [--a-secco]   (a secco: niente scrittura nel registro delle varianti)
Scrive varianti.csv (una riga per variante, anche fallita, in sola aggiunta) e risultati/. A schermo al massimo 20 righe.
Un segnale con le barre fino alla chiusura di t si esegue all'apertura di t+1 (mai alla chiusura di t)."""
from __future__ import annotations

import csv
import dataclasses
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
from stock.ricerca.prova_018 import conto, fabbrica as fb
from stock.ricerca.prova_035.griglia import griglia

QUI = Path(__file__).parent
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
SEME = 35
N_PROVE = 20
INIZIO_FONDI = pd.Timestamp("2000-01-03")
INIZIO_AZIONI = pd.Timestamp("2016-05-02")
LATO_FONDO = 0.0001 + 0.0001          # commissione + scarto dell'asta d'apertura, per lato (VERIFICA 11)
LATO_FONDO_SOLO_ENTRATA = (LATO_FONDO, 0.0001)   # lettura alternativa: scarto d'apertura solo sull'entrata
SCARTO_APERTURA_AZIONI = 0.0005
MAX_GIORNI_B = 10
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "giorni", "inizio", "operazioni", "giorni_in_posizione",
         "sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita", "p_sconto_n20", "anni_non_positivi", "beta", "sharpe_senza_costi",
         "annuo_2013_2024", "costo_bp_giorno", "costo_bp_operazione", "esito", "note"]


# ------------------------------------------------------------------------------------------------ indicatori (solo righe <= t)
def ibs(H: np.ndarray, L: np.ndarray, C: np.ndarray) -> np.ndarray:
    rng = H - L
    with np.errstate(divide="ignore", invalid="ignore"):
        out = (C - L) / rng
    return np.where(rng > 0, out, np.nan)


def rsi2(c: np.ndarray, partenza: int = 10) -> np.ndarray:
    """RSI a 2 giorni di Wilder: medie con alfa = 1/2, partenza con la media semplice delle prime `partenza` variazioni (VERIFICA 9)."""
    n = len(c)
    out = np.full(n, np.nan)
    d = np.diff(c)
    g, p = np.clip(d, 0, None), np.clip(-d, 0, None)
    if len(d) < partenza:
        return out
    mg, mp = g[:partenza].mean(), p[:partenza].mean()
    for i in range(partenza - 1, len(d)):
        if i >= partenza:
            mg, mp = 0.5 * mg + 0.5 * g[i], 0.5 * mp + 0.5 * p[i]
        out[i + 1] = 100.0 - 100.0 / (1.0 + mg / mp) if mp > 0 else (100.0 if mg > 0 else 50.0)
    return out


def media(c: np.ndarray, k: int) -> np.ndarray:
    return pd.Series(c).rolling(k, min_periods=k).mean().to_numpy()


# ------------------------------------------------------------------------------------------------ fondi
def carica_fondi() -> dict:
    from stock.ricerca import dati_comuni as dc

    px = dc.giornalieri_yahoo(["SPY", "QQQ", "IWM"])
    for d in px.values():
        vault.controlla_serie(d)
    return px


def _fine(rend, costo, ops, date, i0, in_pos):
    s = pd.Series(rend - costo, index=date).iloc[i0:]
    return {"netta": s, "senza_costi": pd.Series(rend, index=date).iloc[i0:], "costi": pd.Series(costo, index=date).iloc[i0:],
            "operazioni": ops, "giorni_in_posizione": int(in_pos[i0:].sum())}


def simula_ibs(d: pd.DataFrame, soglia: float, U: int, costi=(LATO_FONDO, LATO_FONDO)) -> dict:
    """A: IBS(t) < soglia -> comprato all'apertura di t+1, venduto alla chiusura di t+U. Niente nuova entrata mentre si e' in posizione."""
    date = d.index
    T = len(d)
    AO, AC = d["AdjOpen"].to_numpy(float), d["AdjClose"].to_numpy(float)
    x = ibs(d["High"].to_numpy(float), d["Low"].to_numpy(float), d["Close"].to_numpy(float))
    with np.errstate(invalid="ignore"):
        sig = x < soglia
    i0 = int(np.searchsorted(date.to_numpy("datetime64[ns]"), np.datetime64(INIZIO_FONDI)))
    rend, costo, in_pos, ops = np.zeros(T), np.zeros(T), np.zeros(T, bool), []
    fine_prec = -1
    for t in range(i0, T - 1):
        if not sig[t] or fine_prec > 2 * (t + 1):
            continue
        u_end = min(t + U, T - 1)
        r_tot = 1.0
        for u in range(t + 1, u_end + 1):
            r = AC[u] / AO[u] - 1 if u == t + 1 else AC[u] / AC[u - 1] - 1
            rend[u] += r
            in_pos[u] = True
            r_tot *= 1 + r
        costo[t + 1] += costi[0]
        costo[u_end] += costi[1]
        ops.append({"entrata": t + 1, "uscita": u_end, "lordo": r_tot - 1, "costo": costi[0] + costi[1]})
        fine_prec = 2 * u_end + 1
    return _fine(rend, costo, ops, date, i0, in_pos)


def simula_rsi(d: pd.DataFrame, soglia: float, costi=(LATO_FONDO, LATO_FONDO), uscita_all_apertura: bool = False) -> dict:
    """B: RSI2(t) < soglia e chiusura(t) > media 200: comprato all'apertura di t+1; venduto alla chiusura del primo giorno con chiusura > media 5
    (fra t+1 e t+10, al decimo comunque). Lettura alternativa (non ufficiale): decisione alla chiusura, uscita all'apertura del giorno dopo."""
    date = d.index
    T = len(d)
    AO, AC = d["AdjOpen"].to_numpy(float), d["AdjClose"].to_numpy(float)
    r2, m200, m5 = rsi2(AC), media(AC, 200), media(AC, 5)
    with np.errstate(invalid="ignore"):
        sig = (r2 < soglia) & (AC > m200)
    i0 = int(np.searchsorted(date.to_numpy("datetime64[ns]"), np.datetime64(INIZIO_FONDI)))
    i0 = max(i0, int(np.flatnonzero(np.isfinite(m200))[0]))
    rend, costo, in_pos, ops = np.zeros(T), np.zeros(T), np.zeros(T, bool), []
    fine_prec = -1
    for t in range(i0, T - 1):
        if not sig[t] or fine_prec > 2 * (t + 1):
            continue
        r_tot, u_ult, ora_uscita = 1.0, t, None
        for k in range(1, MAX_GIORNI_B + 1):
            u = t + k
            if u > T - 1:
                break
            r = AC[u] / AO[u] - 1 if k == 1 else AC[u] / AC[u - 1] - 1
            rend[u] += r
            in_pos[u] = True
            r_tot *= 1 + r
            u_ult = u
            cond = bool(AC[u] > m5[u]) if np.isfinite(m5[u]) else False
            if cond or k == MAX_GIORNI_B:
                if uscita_all_apertura and u + 1 <= T - 1:
                    r2n = AO[u + 1] / AC[u] - 1
                    rend[u + 1] += r2n
                    in_pos[u + 1] = True
                    r_tot *= 1 + r2n
                    u_ult, ora_uscita = u + 1, 2 * (u + 1)
                break
        if ora_uscita is None:
            ora_uscita = 2 * u_ult + 1
        costo[t + 1] += costi[0]
        costo[u_ult] += costi[1]
        ops.append({"entrata": t + 1, "uscita": u_ult, "lordo": r_tot - 1, "costo": costi[0] + costi[1]})
        fine_prec = ora_uscita
    return _fine(rend, costo, ops, date, i0, in_pos)


# ------------------------------------------------------------------------------------------------ azioni (C)
def carica_azioni() -> dict:
    from stock.ricerca import dati_comuni as dc

    pann = fb.Pannello.da_dati()
    d = dc.giornalieri_universo(500)
    H = d.pivot(index="ora", columns="simbolo", values="High").reindex(index=pann.date, columns=pann.simboli).to_numpy(float)
    L = d.pivot(index="ora", columns="simbolo", values="Low").reindex(index=pann.date, columns=pann.simboli).to_numpy(float)
    s = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
    s.index = s.index.tz_localize(None).normalize()
    s = s.reindex(pann.date)
    return {"pann": pann, "H": H, "L": L, "spy_open": s["Open"].to_numpy(float), "spy_close": s["Close"].to_numpy(float)}


def simula_azioni(dati: dict, filtro: str) -> dict:
    """C: ogni giorno t, il 10% con IBS piu' basso (fra gli ammessi, con filtro opzionale chiusura > media 200), pesi uguali 0,5 del capitale,
    comprati all'apertura di t+1 e venduti alla chiusura di t+1; SPY venduto per 0,5 e ricomprato alla stessa chiusura."""
    pann: fb.Pannello = dati["pann"]
    T = pann.T
    x = ibs(dati["H"], dati["L"], pann.C)
    amm = pann.ammessi & np.isfinite(x)
    if filtro == "sopra_media_200":
        m200 = pd.DataFrame(pann.C).rolling(200, min_periods=200).mean().to_numpy()
        with np.errstate(invalid="ignore"):
            amm = amm & (pann.C > m200)
    p2 = dataclasses.replace(pann, ammessi=amm)
    _, scelti, k, _ = fb.classifica(x, p2, seme=SEME)                      # i piu' bassi per IBS
    W = np.where(scelti, 1.0 / np.where(k > 0, k, 1)[:, None], 0.0)       # peso per titolo dentro la gamba (somma 1)
    Wp = np.vstack([np.zeros((1, W.shape[1])), W[:-1]])                   # decisione di ieri, eseguita oggi
    kp = np.concatenate([[0], k[:-1]])
    with np.errstate(invalid="ignore", divide="ignore"):
        R = pann.C / pann.O - 1
    R = np.nan_to_num(R)
    R_senza = np.where(np.abs(R) > fb.SALTO_ASSURDO, 0.0, R)
    spy_r = np.nan_to_num(dati["spy_close"] / dati["spy_open"] - 1)
    attivo = kp > 0
    lordo = np.where(attivo, 0.5 * (Wp * R).sum(1) - 0.5 * spy_r, 0.0)
    lordo_senza = np.where(attivo, 0.5 * (Wp * R_senza).sum(1) - 0.5 * spy_r, 0.0)
    lato = np.where(pann.top100, fb.COSTO_TOP100, fb.COSTO_ALTRE) + SCARTO_APERTURA_AZIONI
    c_az = 2 * 0.5 * (Wp * lato).sum(1)                                   # due lati
    c_spy = np.where(attivo, 2 * 0.5 * LATO_FONDO, 0.0)
    sec = np.where(attivo, fb.TASSA_SEC * 1.0, 0.0)                       # titoli venduti alla chiusura 0,5 + SPY venduto all'apertura 0,5
    prestito = np.where(attivo, fb.PRESTITO * pann.giorni_di_calendario / 365.0 * 0.5, 0.0)
    costo = c_az + c_spy + sec + prestito
    date = pann.date
    i0 = int(np.searchsorted(date.to_numpy("datetime64[ns]"), np.datetime64(INIZIO_AZIONI)))
    prima = np.flatnonzero(attivo)
    i0 = max(i0, int(prima[0]))
    return {"netta": pd.Series(lordo - costo, index=date).iloc[i0:], "senza_costi": pd.Series(lordo - sec, index=date).iloc[i0:],
            "netta_senza_salti": pd.Series(lordo_senza - costo, index=date).iloc[i0:], "costi": pd.Series(costo, index=date).iloc[i0:],
            "operazioni": int(kp[i0:].sum()), "giorni_in_posizione": int(attivo[i0:].sum()),
            "giorni_senza_posizione": int((~attivo[i0:]).sum())}


# ------------------------------------------------------------------------------------------------ misure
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


def misure_variante(r: dict, spy: pd.Series, famiglia: str) -> dict:
    x = r["netta"]
    e = es.esame(x, spy.reindex(x.index))
    m, iv, cs = e["misure"], e["in_vigore"], e["confronto_spy"]
    n_op = r["operazioni"] if isinstance(r["operazioni"], int) else len(r["operazioni"])
    costo_tot = float(r["costi"].sum())
    x13 = x[x.index >= "2013-01-01"]
    out = {"esame": e, "giorni": m["giorni"], "inizio": str(x.index[0].date()), "operazioni": n_op, "giorni_in_posizione": r["giorni_in_posizione"],
           "sharpe": m["sharpe"], "annuo_composto": m["annuo_composto"], "annuo_somma": m["annuo_somma"], "discesa_max": m["discesa_max"],
           "t_robusto": iv["t_robusto"], "probabilita": iv["probabilita"], "giorni_efficaci": iv["giorni_efficaci"], "asimmetria": m["asimmetria"],
           "curtosi": m["curtosi"], "anni_non_positivi": e["esame"]["anni_non_positivi"], "motivi": e["esame"]["motivi"],
           "beta": beta_su_spy(x, spy), "sharpe_senza_costi": es.sharpe(r["senza_costi"]), "costo_bp_giorno": float(r["costi"].mean() * 1e4),
           "costo_bp_operazione": costo_tot / n_op * 1e4 if n_op else float("nan"), "sharpe_spy": cs["misure"]["sharpe"],
           "p_batte_spy": cs["probabilita_di_battere_lo_spy"], "annuo_somma_spy": cs["misure"]["annuo_somma"],
           "annuo_2013_2024": float(x13.mean() * es.GIORNI) if len(x13) else float("nan"),
           "composto_2013_2024": float((1 + x13).prod() ** (es.GIORNI / len(x13)) - 1) if len(x13) else float("nan")}
    if famiglia.startswith(("A", "B")):
        ops = r["operazioni"]
        out["rend_medio_operazione_bp"] = float(np.mean([o["lordo"] for o in ops]) * 1e4) if ops else float("nan")
        out["rend_medio_operazione_netto_bp"] = float(np.mean([o["lordo"] - o["costo"] for o in ops]) * 1e4) if ops else float("nan")
        out["giorni_medi_posizione"] = float(np.mean([o["uscita"] - o["entrata"] + 1 for o in ops])) if ops else float("nan")
    else:
        out["rend_medio_operazione_netto_bp"] = float(x.sum() / n_op * 1e4) if n_op else float("nan")
        out["sharpe_senza_salti"] = es.sharpe(r["netta_senza_salti"])
        out["giorni_senza_posizione"] = r["giorni_senza_posizione"]
    return out


def esegui(a_secco: bool = False) -> dict:
    RIS.mkdir(exist_ok=True)
    if CSV.exists() and not a_secco:
        raise SystemExit("varianti.csv esiste gia': il registro e' in sola aggiunta, il lancio intero non si ripete sullo stesso file")
    cm = commit()
    ora = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    reg = (lambda r: None) if a_secco else registra
    px = carica_fondi()
    az = carica_azioni()
    spy_f = px["SPY"]["AdjClose"].pct_change()
    spy_a = pd.Series(az["pann"].spy, index=az["pann"].date).pct_change()
    serie, miss, errori, alt = {}, {}, [], {}
    for v in griglia():
        base = {"ora_utc": ora(), "prova": 35, "variante": v["nome"], "parametri": json.dumps(v, ensure_ascii=False),
                "scala_di_tempo": "giorni di borsa, segnale alla chiusura di t, ordine all'apertura di t+1", "commit": cm, "seme": SEME}
        try:
            fam = v["famiglia"]
            if fam.startswith("A"):
                r = simula_ibs(px[v["fondo"]], v["soglia"], v["U"])
                a = simula_ibs(px[v["fondo"]], v["soglia"], v["U"], costi=LATO_FONDO_SOLO_ENTRATA)
                alt[v["nome"]] = {"sharpe_scarto_solo_entrata": es.sharpe(a["netta"])}
                spy = spy_f
            elif fam.startswith("B"):
                r = simula_rsi(px[v["fondo"]], v["soglia"])
                a = simula_rsi(px[v["fondo"]], v["soglia"], costi=LATO_FONDO_SOLO_ENTRATA)
                b = simula_rsi(px[v["fondo"]], v["soglia"], uscita_all_apertura=True)
                eb = es.esame(b["netta"], spy_f.reindex(b["netta"].index))
                alt[v["nome"]] = {"sharpe_scarto_solo_entrata": es.sharpe(a["netta"]), "sharpe_uscita_all_apertura": es.sharpe(b["netta"]),
                                  "operazioni_uscita_all_apertura": len(b["operazioni"]), "annuo_uscita_all_apertura": eb["misure"]["annuo_somma"],
                                  "t_uscita_all_apertura": eb["in_vigore"]["t_robusto"], "anni_non_positivi_uscita_all_apertura": eb["esame"]["anni_non_positivi"],
                                  "motivi_uscita_all_apertura": eb["esame"]["motivi"]}
                spy = spy_f
            else:
                r = simula_azioni(az, v["filtro"])
                spy = spy_a
            mm = misure_variante(r, spy, fam)
            serie[v["nome"]] = r["netta"]
            miss[v["nome"]] = {"famiglia": fam, **mm}
        except Exception as ex:
            errori.append(v["nome"])
            reg({**base, "esito": "FALLITA", "note": (str(ex) + " | " + traceback.format_exc(limit=2).replace("\n", " | "))[:400]})
            continue
        miss[v["nome"]]["_base"] = base
    # ---- conto delle prove: N = 20 (regole), V = dispersione degli Sharpe netti di tutte le varianti calcolate
    sh = [m["sharpe"] for m in miss.values()]
    gr = conto.gruppi(serie)
    v_gr = conto.v_simmetrica(gr)
    for vn, m in miss.items():
        m["p_sconto_n20"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh, N_PROVE)
        m["p_famiglie"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], v_gr, len(gr))
        m["soglia_sharpe_n20"] = conto.soglia_sharpe(sh, N_PROVE)
        ab = m["famiglia"].startswith(("A", "B"))
        cond = {"esame": not m["motivi"], "sharpe_sopra_spy": bool(m["esame"]["confronto_spy"]["sharpe_piu_alto"]),
                "batte_spy_080": m["p_batte_spy"] >= es.SOGLIA_PROBABILITA, "sconto_n20_080": m["p_sconto_n20"] >= es.SOGLIA_PROBABILITA,
                ("almeno_200_operazioni" if ab else "beta_fra_-0,3_e_0,3"): (m["operazioni"] >= 200) if ab else (-0.3 <= m["beta"] <= 0.3)}
        m["condizioni"] = cond
        m["candidata"] = bool(all(cond.values()))
        base = m.pop("_base")
        reg({**base, **{k: m[k] for k in ("giorni", "inizio", "operazioni", "giorni_in_posizione", "sharpe", "annuo_composto", "discesa_max", "t_robusto",
                                          "probabilita", "p_sconto_n20", "beta", "sharpe_senza_costi", "annuo_2013_2024", "costo_bp_giorno",
                                          "costo_bp_operazione")},
             "anni_non_positivi": ",".join(map(str, m["anni_non_positivi"])), "esito": "calcolata", "note": "; ".join(m["motivi"]) + (" | CANDIDATA" if m["candidata"] else "")})
    tab = pd.DataFrame(serie)
    vault.controlla_serie(tab)
    tab.to_csv(RIS / ("serie_nette_prova_a_secco.csv.gz" if a_secco else "serie_nette.csv.gz"))
    out = {"n_varianti": len(miss), "n_prove_sconto": N_PROVE, "falliti": errori, "gruppi_per_correlazione": len(gr), "v_gruppi": v_gr,
           "alternative_non_ufficiali": alt, "variabili": {vn: {k: v for k, v in m.items() if k != "esame"} for vn, m in miss.items()}}
    (RIS / ("risultati_a_secco.json" if a_secco else "risultati.json")).write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = esegui(a_secco="--a-secco" in sys.argv)
    c = [v for v, m in o["variabili"].items() if m["candidata"]]
    print(f"varianti calcolate {o['n_varianti']}, fallite {len(o['falliti'])}, candidate {len(c)}, gruppi per correlazione {o['gruppi_per_correlazione']}")
    for vn, m in sorted(o["variabili"].items(), key=lambda kv: -kv[1]["sharpe"])[:20]:
        print(f"{vn[:42]:42s} op {m['operazioni']:6d} sh {m['sharpe']:6.2f} p20 {m['p_sconto_n20']:.2f} t {m['t_robusto']:5.2f} neg {len(m['anni_non_positivi'])}")
