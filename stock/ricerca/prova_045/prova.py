"""Prova 45: il ribilanciamento di fine mese e di fine trimestre (regole: REGOLE.md; letture: VERIFICA.md).
Lancio: python3 -m stock.ricerca.prova_045.prova   (8 varianti; varianti.csv in sola aggiunta; risultati/; a schermo al massimo 20 righe)
Per il collaudo: P45_USCITA=<cartella> sposta registro e risultati (mai per il lancio vero)."""
from __future__ import annotations

import csv
import json
import os
import subprocess
import traceback
from datetime import datetime, timezone
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_018 import conto
from stock.ricerca.prova_045 import motore as mo

QUI = Path(__file__).parent
DATI = QUI.parent / "dati"
USCITA = Path(os.environ["P45_USCITA"]) if os.environ.get("P45_USCITA") else QUI
RIS = USCITA / "risultati"
CSV = USCITA / "varianti.csv"
N_PROVE = 8
SEME = 45
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "giorni", "eventi", "inizio", "sharpe", "annuo_composto",
         "discesa_max", "t_robusto", "probabilita", "p_sconto", "p_batte_spy", "anni_non_positivi", "beta", "sharpe_senza_costi",
         "costo_bp_evento", "cambi_max_anno", "esito", "note"]
P20 = QUI.parent / "prova_020" / "risultati" / "serie_nette.csv.gz"


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (regole 96a0c2f; codice della prova non ancora committato)"


def registra(riga: dict) -> None:
    nuovo = not CSV.exists()
    with CSV.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in CAMPI})


def carica():
    """SPY (SPY.csv) e IEF (p28_yahoo_IEF.csv) da dicembre 2002, tagliati al 31/12/2024; copie in dati/p45_*."""
    spy = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True))["Adj Close"]
    ief = vault.taglia(pd.read_csv(DATI / "p28_yahoo_IEF.csv", index_col=0, parse_dates=True))["AdjClose"]
    spy, ief = spy.loc["2002-12-02":], ief.loc["2002-12-02":]
    assert spy.index.equals(ief.index), "date di SPY e IEF diverse"
    assert not (spy.isna().any() or ief.isna().any())
    vault.controlla_serie(spy, prova=45)
    spy.rename("AdjClose").to_csv(DATI / "p45_SPY.csv")
    ief.rename("AdjClose").to_csv(DATI / "p45_IEF.csv")
    return spy.index, spy.to_numpy(float), ief.to_numpy(float)


def beta_su_spy(x: pd.Series, spy: pd.Series) -> float:
    c = np.cov(x, spy.reindex(x.index))
    return float(c[0, 1] / c[1, 1])


def conti_accanto(righe: list[dict]) -> dict:
    out = {}
    for nome, segno in (("azioni_sopra_peso_solo_corto", 1), ("azioni_sotto_peso_solo_lungo", -1)):
        r = [x for x in righe if x["segno"] == segno]
        if not r:
            out[nome] = {"eventi": 0}
            continue
        lordo = np.array([x["lordo_bp"] for x in r]); netto = np.array([x["netto_bp"] for x in r])
        out[nome] = {"eventi": len(r), "lordo_medio_bp": float(lordo.mean()), "netto_medio_bp": float(netto.mean()),
                     "quota_positiva_netta": float((netto > 0).mean()), "quota_positiva_lorda": float((lordo > 0).mean()),
                     "errore_standard_netto_bp": float(netto.std(ddof=1) / np.sqrt(len(r))) if len(r) > 1 else float("nan")}
    return out


def correlazioni(x: pd.Series, fissa: pd.Series, p20: dict) -> dict:
    """Correlazione giornaliera con la ricostruzione (direzione fissa lunga, stessa finestra, stesso calendario) e, dove c'è, con la prova 20."""
    def corr(a, b, solo_attivi):
        d = pd.concat([a, b], axis=1, keys=["a", "b"]).dropna()
        if solo_attivi:
            d = d[(d.a != 0) | (d.b != 0)]
        return float(d.a.corr(d.b)) if len(d) > 5 and d.a.std() > 0 and d.b.std() > 0 else float("nan")
    out = {"ricostruzione_lungo_tutti_i_giorni": corr(x, fissa, False), "ricostruzione_lungo_giorni_attivi": corr(x, fissa, True)}
    for nome, s in p20.items():
        s = s.loc["2016-01-01":]
        out[f"prova20_{nome}_2016_2024_tutti"] = corr(x.loc["2016-01-01":], s, False)
        out[f"prova20_{nome}_2016_2024_attivi"] = corr(x.loc["2016-01-01":], s, True)
    return out


def serie_p20(fin: str) -> dict:
    """Prova 20, ultimo giorno del trimestre, SPY: A -> finestra (-2,0) (la (-3,0) non esiste), B -> (0,+1) (la (0,+2) non esiste)."""
    if not P20.exists():
        return {}
    a, b = ("-2", "0") if fin == "A" else ("0", "1")
    d = pd.read_csv(P20, index_col=0, parse_dates=True)
    out = {}
    for segno in ("lungo", "corto"):
        c = f"CAL|calendario=ultimo giorno del trimestre|entrata={a}|uscita={b}|strumento=SPY|segno={segno}"
        if c in d.columns:
            out[f"({a},{b})_{segno}"] = d[c]
    return out


def esegui() -> dict:
    RIS.mkdir(parents=True, exist_ok=True)
    if CSV.exists():
        raise SystemExit("varianti.csv esiste gia': il registro e' in sola aggiunta, il lancio intero non si ripete sullo stesso file")
    date, spy, ief = carica()
    cm = commit()
    ora = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    r_spy = np.r_[0.0, spy[1:] / spy[:-1] - 1]
    r_ief = np.r_[0.0, ief[1:] / ief[:-1] - 1]
    sel = date >= mo.INIZIO_OPERAZIONI
    idx = date[sel]
    spy_serie = pd.Series(r_spy[sel], index=idx)
    ev_cal = {c: mo.eventi(date, spy, ief, c) for c in ("mensile", "trimestrale")}
    assert len(ev_cal["mensile"]) == 264 and len(ev_cal["trimestrale"]) == 88, (len(ev_cal["mensile"]), len(ev_cal["trimestrale"]))
    varianti = [{"calendario": c, "finestra": f, "forma": fo} for c, f, fo in product(("mensile", "trimestrale"), ("A", "B"), (1, 2))]
    assert len(varianti) == 8
    miss, serie, fisse, righe_ev, errori = {}, {}, {}, {}, []
    for v in varianti:
        vn = f"{v['calendario']}|finestra {v['finestra']}|forma {v['forma']}"
        base = {"ora_utc": ora(), "prova": 45, "variante": vn, "parametri": json.dumps(v, ensure_ascii=False),
                "scala_di_tempo": "giorni di borsa; entrata e uscita alla chiusura", "commit": cm, "seme": SEME}
        try:
            ev = ev_cal[v["calendario"]]
            r = mo.valuta(date, r_spy, r_ief, ev, v["finestra"], v["forma"])
            fx = mo.valuta(date, r_spy, r_ief, ev, v["finestra"], 1, segno_fisso=-1)       # ricostruzione: SPY lungo, stessa finestra
            x = pd.Series(r["netta"][sel], index=idx)
            vault.controlla_serie(x, prova=45)
            e = es.esame(x, spy_serie)
            m, iv, cs = e["misure"], e["in_vigore"], e["confronto_spy"]
            lordo = pd.Series(r["lorda"][sel], index=idx)
            nev = len(r["eventi"])
            cambi_max = max(r["cambi_anno"].values())
            limite = 24 if v["calendario"] == "mensile" else 8
            assert cambi_max <= limite, f"cambi di posizione {cambi_max} sopra {limite}"
            mm = {"v": v, "esame": e, "eventi": nev, "giorni": m["giorni"], "inizio": str(x.index[0].date()), "sharpe": m["sharpe"],
                  "annuo_composto": m["annuo_composto"], "annuo_somma": m["annuo_somma"], "discesa_max": m["discesa_max"],
                  "t_robusto": iv["t_robusto"], "giorni_efficaci": iv["giorni_efficaci"], "probabilita": iv["probabilita"],
                  "asimmetria": m["asimmetria"], "curtosi": m["curtosi"], "t_semplice": iv["t_semplice"],
                  "anni_non_positivi": e["esame"]["anni_non_positivi"], "motivi": e["esame"]["motivi"], "beta": beta_su_spy(x, spy_serie),
                  "sharpe_senza_costi": es.sharpe(lordo), "costo_bp_evento": float(np.mean([q["costo_bp"] for q in r["eventi"]])),
                  "cambi_max_anno": cambi_max, "p_batte_spy": cs["probabilita_di_battere_lo_spy"], "sharpe_spy": cs["misure"]["sharpe"],
                  "annuo_composto_spy": cs["misure"]["annuo_composto"], "sharpe_piu_alto": cs["sharpe_piu_alto"], "per_anno": e["per_anno"],
                  "accanto": conti_accanto(r["eventi"]), "anno_per_anno_composto": e["per_anno_composto"]}
            xf = pd.Series(fx["netta"][sel], index=idx)
            mm["correlazioni"] = correlazioni(x, xf, serie_p20(v["finestra"]) if v["calendario"] == "trimestrale" else {})
            mm["fissa_lungo"] = {"sharpe": es.sharpe(xf), "annuo_composto": es.misure(xf)["annuo_composto"]}
            miss[vn], serie[vn], fisse[vn], righe_ev[vn] = mm, x, xf, r["eventi"]
        except Exception as ex:
            errori.append(vn)
            registra({**base, "esito": "FALLITA", "note": (str(ex) + " | " + traceback.format_exc(limit=2).replace("\n", " | "))[:300]})
    # ------------------------------------------------------------ il conto delle prove (N = 8)
    nomi = list(miss)
    sh = [miss[n]["sharpe"] for n in nomi]
    ts = [miss[n]["t_semplice"] for n in nomi]
    v_u = [s for s, t in zip(sh, ts) if abs(t) <= conto.T_PERDENTI]
    if len(v_u) < 2:
        v_u = sh        # con meno di 2 Sharpe nella V simmetrica la dispersione non si può calcolare: V di tutte (scritto nei risultati)
    for n in nomi:
        m = miss[n]
        args = (m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"])
        m["p_sconto"] = conto.sharpe_corretto(*args, v_u, N_PROVE)
        m["p_sconto_v_tutte"] = conto.sharpe_corretto(*args, sh, N_PROVE)
        m["candidata"] = bool(not m["motivi"] and m["p_sconto"] >= es.SOGLIA_PROBABILITA and m["sharpe_piu_alto"] and m["p_batte_spy"] >= es.SOGLIA_PROBABILITA)
        m["motivi_candidata"] = list(m["motivi"]) + ([f"con sconto N=8 probabilita' {m['p_sconto']:.2f} sotto 0,80"] if m["p_sconto"] < es.SOGLIA_PROBABILITA else []) \
            + ([] if m["sharpe_piu_alto"] else ["Sharpe non sopra lo SPY"]) \
            + ([f"probabilita' di battere lo SPY {m['p_batte_spy']:.2f} sotto 0,80"] if m["p_batte_spy"] < es.SOGLIA_PROBABILITA else [])
        registra({"ora_utc": ora(), "prova": 45, "variante": n, "parametri": json.dumps(m["v"], ensure_ascii=False),
                  "scala_di_tempo": "giorni di borsa; entrata e uscita alla chiusura", "commit": cm, "seme": SEME,
                  **{k: m[k] for k in ("giorni", "eventi", "inizio", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita", "p_sconto",
                                        "p_batte_spy", "beta", "sharpe_senza_costi", "costo_bp_evento", "cambi_max_anno")},
                  "anni_non_positivi": ",".join(map(str, m["anni_non_positivi"])), "esito": "calcolata; candidata" if m["candidata"] else "calcolata; non candidata",
                  "note": "; ".join(m["motivi_candidata"])})
    # ------------------------------------------------------------ file
    for n in nomi:
        pd.DataFrame(righe_ev[n]).to_csv(RIS / f"eventi_{n.replace('|', '_').replace(' ', '_')}.csv", index=False)
    pd.DataFrame({n: serie[n] for n in nomi}).to_csv(RIS / "serie_nette.csv.gz")
    pd.DataFrame({n: fisse[n] for n in nomi}).to_csv(RIS / "serie_ricostruzione_lungo.csv.gz")
    out = {"commit": cm, "seme": SEME, "N": N_PROVE, "v_simmetrica_usata": v_u, "errori": errori, "eventi_mensili": len(ev_cal["mensile"]),
           "eventi_trimestrali": len(ev_cal["trimestrale"]), "varianti": {n: {k: v for k, v in miss[n].items() if k != "esame"} for n in nomi}}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    return out


def riepilogo(out: dict) -> None:
    print(f"prova 45: {len(out['varianti'])} varianti calcolate, {len(out['errori'])} fallite; eventi mensili {out['eventi_mensili']}, trimestrali {out['eventi_trimestrali']}")
    print("variante | eventi | Sharpe | annuo comp. | disc.max | t rob. | p sconto | p batte SPY | anni neg. | candidata")
    for n, m in out["varianti"].items():
        print(f"{n} | {m['eventi']} | {m['sharpe']:.2f} | {m['annuo_composto']*100:.2f}% | {m['discesa_max']*100:.1f}% | {m['t_robusto']:.2f} | "
              f"{m['p_sconto']:.2f} | {m['p_batte_spy']:.2f} | {len(m['anni_non_positivi'])} | {'SI' if m['candidata'] else 'no'}")


if __name__ == "__main__":
    riepilogo(esegui())
