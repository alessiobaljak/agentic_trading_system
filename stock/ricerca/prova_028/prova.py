"""Prova 28: la griglia fra paesi e classi (regole: REGOLE.md; letture: VERIFICA.md). Lancio: python3 -m stock.ricerca.prova_028.prova
Scrive varianti.csv (una riga per variante, anche fallita, in sola aggiunta), risultati/ e a schermo al massimo 20 righe.
Per le prove di collaudo: P28_USCITA=<cartella> sposta registro e risultati (mai per il lancio vero)."""
from __future__ import annotations

import csv
import json
import math
import os
import subprocess
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_018 import conto
from stock.ricerca.prova_028 import griglia as gr, motore as mo

QUI = Path(__file__).parent
USCITA = Path(os.environ["P28_USCITA"]) if os.environ.get("P28_USCITA") else QUI
RIS = USCITA / "risultati"
CSV = USCITA / "varianti.csv"
N_PROVE = 102
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "giorni", "inizio", "sharpe", "annuo_composto",
         "discesa_max", "t_robusto", "probabilita", "anni_non_positivi", "beta", "sharpe_senza_costi", "costo_bp_giorno", "giorni_mancanti",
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


def beta_su_spy(x: pd.Series, spy: pd.Series) -> float:
    s = spy.reindex(x.index)
    ok = x.notna() & s.notna()
    c = np.cov(x[ok], s[ok])
    return float(c[0, 1] / c[1, 1])


def serie_di(r: dict, date: pd.DatetimeIndex, chiave: str) -> pd.Series:
    return pd.Series(np.asarray(r[chiave], float), index=date[r["inizio"]: r["inizio"] + len(r[chiave])])


def misure_variante(r: dict, date: pd.DatetimeIndex, spy: pd.Series) -> dict:
    x = serie_di(r, date, "netta")
    e = es.esame(x, spy.reindex(x.index))
    m, iv, cs = e["misure"], e["in_vigore"], e["confronto_spy"]
    sg = lambda a, b: (es.sharpe(x[(x.index >= a) & (x.index <= b)]) if ((x.index >= a) & (x.index <= b)).sum() > 252 else float("nan"))
    return {"esame": e, "giorni": m["giorni"], "inizio": str(x.index[0].date()), "sharpe": m["sharpe"], "annuo_composto": m["annuo_composto"],
            "annuo_somma": m["annuo_somma"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "probabilita": iv["probabilita"],
            "giorni_efficaci": iv["giorni_efficaci"], "asimmetria": m["asimmetria"], "curtosi": m["curtosi"], "t_semplice": iv["t_semplice"],
            "anni_non_positivi": e["esame"]["anni_non_positivi"], "motivi": e["esame"]["motivi"], "beta": beta_su_spy(x, spy),
            "sharpe_senza_costi": es.sharpe(serie_di(r, date, "senza_costi")),
            "costo_bp_giorno": float(np.nanmean(r["costi"]) * 1e4), "quota_investita": float(np.mean(np.asarray(r["esposizione"]) > 1e-9)),
            "scambio_giorno": float(np.nanmean(r["scambio"])), "sharpe_spy": cs["misure"]["sharpe"], "annuo_somma_spy": cs["misure"]["annuo_somma"],
            "eccesso_su_spy": m["annuo_somma"] - cs["misure"]["annuo_somma"], "p_batte_spy": cs["probabilita_di_battere_lo_spy"],
            "sharpe_96_07": sg("1996-01-01", "2007-12-31"), "sharpe_08_24": sg("2008-01-01", "2024-12-31")}


def usa_beta(v: dict) -> bool:
    """Solo le varianti 'pari' fuori dalla famiglia B (VERIFICA.md punto 19)."""
    return v.get("lato") == "pari" and v["famiglia"][0] != "B"


def candidata(m: dict, v: dict, p_sconto: float) -> bool:
    ok = bool(not m["motivi"] and p_sconto >= es.SOGLIA_PROBABILITA and m["esame"]["confronto_spy"]["sharpe_piu_alto"]
              and m["p_batte_spy"] >= es.SOGLIA_PROBABILITA)
    if usa_beta(v):
        ok = ok and -0.3 <= m["beta"] <= 0.3
    return ok


def v_simm(sharpes: list, ts: list) -> list:
    return [s for s, t in zip(sharpes, ts) if abs(t) <= conto.T_PERDENTI]


def giorni_mancanti(P: mo.Pannello) -> dict:
    out = {}
    for j, s in enumerate(mo.SIMBOLI):
        a = P.A[:, j]
        primo = int(np.flatnonzero(~np.isnan(a))[0])
        out[s] = {"prima_data": str(P.date[primo].date()), "giorni": int((~np.isnan(a)).sum()), "senza_prezzo_dopo_nascita": int(np.isnan(a[primo:]).sum()),
                  "volume_zero": int((P.V[primo:, j] == 0).sum()), "volume_sotto_1000": int((P.V[primo:, j] < 1000).sum()),
                  "quota_volume_sotto_1000": float((P.V[primo:, j] < 1000).mean())}
    return out


def esegui() -> dict:
    RIS.mkdir(parents=True, exist_ok=True)
    if CSV.exists():
        raise SystemExit("varianti.csv esiste gia': il registro e' in sola aggiunta, il lancio intero non si ripete sullo stesso file")
    g = gr.griglia()
    assert len(g) == N_PROVE
    cm = commit()
    ora = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    P = mo.Pannello.da_dati()
    vault.controlla_serie(pd.Series(0, index=P.date))
    gm = giorni_mancanti(P)
    nmanc = sum(d["senza_prezzo_dopo_nascita"] for d in gm.values())
    spy = pd.Series(P.R[:, mo.I_SPY], index=P.date)
    serie, miss, errori, righe = {}, {}, [], {}
    for v in g:
        vn = v["nome"]
        par = json.dumps({k: x for k, x in v.items() if k != "nome"}, ensure_ascii=False)
        base = {"ora_utc": ora(), "prova": 28, "variante": vn, "parametri": par, "scala_di_tempo": "giorni di borsa; ordine alla chiusura (F: notte)",
                "commit": cm, "seme": mo.SEME, "giorni_mancanti": nmanc}
        try:
            r = mo.variante(P, v)
            m = misure_variante(r, P.date, spy)
            serie[vn] = serie_di(r, P.date, "netta")
            miss[vn] = {"v": v, **m}
            righe[vn] = r
            registra({**base, **{k: m[k] for k in ("giorni", "inizio", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita", "beta",
                                                   "sharpe_senza_costi", "costo_bp_giorno")},
                      "anni_non_positivi": ",".join(map(str, m["anni_non_positivi"])), "esito": "calcolata", "note": "; ".join(m["motivi"])})
        except Exception as ex:
            errori.append(vn)
            registra({**base, "esito": "FALLITA", "note": (str(ex) + " | " + traceback.format_exc(limit=2).replace("\n", " | "))[:300]})
    # ------------------------------------------------------------ il conto delle prove
    nomi = list(miss)
    sh = [miss[n]["sharpe"] for n in nomi]
    ts = [miss[n]["t_semplice"] for n in nomi]
    v_u = v_simm(sh, ts)                                    # ufficiale: V simmetrica, N = 102
    gruppi = conto.gruppi(serie)
    v_g = conto.v_simmetrica(gruppi)
    fam_ser = {}
    for n in nomi:
        fam_ser.setdefault(miss[n]["v"]["famiglia"], []).append(serie[n])
    fam_media = {f: pd.concat(s, axis=1).mean(axis=1, skipna=True).dropna() for f, s in fam_ser.items()}
    sh_fam = [conto.sharpe(x) for x in fam_media.values()]
    for n in nomi:
        m = miss[n]
        args = (m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"])
        m["p_sconto"] = conto.sharpe_corretto(*args, v_u, N_PROVE)                       # ufficiale
        m["p_sconto_v_tutte"] = conto.sharpe_corretto(*args, sh, N_PROVE)                # V di tutte le 102 (come la prova 18)
        m["p_sconto_gruppi"] = conto.sharpe_corretto(*args, v_g, len(gruppi))            # famiglie per correlazione
        m["p_sconto_10_famiglie"] = conto.sharpe_corretto(*args, sh_fam, len(sh_fam))    # 10 famiglie dichiarate
        v = m["v"]
        m["candidata"] = candidata(m, v, m["p_sconto"])
        m["candidata_v_tutte"] = candidata(m, v, m["p_sconto_v_tutte"])
        m["candidata_gruppi"] = candidata(m, v, m["p_sconto_gruppi"])
        m["candidata_10_famiglie"] = candidata(m, v, m["p_sconto_10_famiglie"])
        m["usa_beta"] = usa_beta(v)
    # ------------------------------------------------------------ la stessa tabella con i soli ultimi 9 anni (non decide niente)
    nove = {}
    for n in nomi:
        x = serie[n][serie[n].index >= "2016-01-01"]
        e = es.esame(x, spy.reindex(x.index))
        nove[n] = {"esame": e, "beta": beta_su_spy(x, spy)}
    sh9 = [nove[n]["esame"]["misure"]["sharpe"] for n in nomi]
    ts9 = [nove[n]["esame"]["in_vigore"]["t_semplice"] for n in nomi]
    v9 = v_simm(sh9, ts9)
    for n in nomi:
        e = nove[n]["esame"]; m9 = e["misure"]; iv = e["in_vigore"]
        p9 = conto.sharpe_corretto(m9["sharpe"], iv["giorni_efficaci"], m9["asimmetria"], m9["curtosi"], v9, N_PROVE)
        okc = bool(not e["esame"]["motivi"] and p9 >= es.SOGLIA_PROBABILITA and e["confronto_spy"]["sharpe_piu_alto"]
                   and e["confronto_spy"]["probabilita_di_battere_lo_spy"] >= es.SOGLIA_PROBABILITA)
        if usa_beta(miss[n]["v"]):
            okc = okc and -0.3 <= nove[n]["beta"] <= 0.3
        nove[n] = {"sharpe": m9["sharpe"], "annuo_composto": m9["annuo_composto"], "discesa_max": m9["discesa_max"], "t_robusto": iv["t_robusto"],
                   "p_sconto": p9, "anni_non_positivi": e["esame"]["anni_non_positivi"], "beta": nove[n]["beta"],
                   "p_batte_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"], "candidata": okc, "motivi": e["esame"]["motivi"]}
    # ------------------------------------------------------------ file
    tabella = pd.DataFrame(serie)
    vault.controlla_serie(tabella)
    tabella.to_csv(RIS / "serie_nette.csv.gz")
    cand = [n for n in nomi if miss[n]["candidata"]]
    if len(cand) > 1:
        pd.concat([tabella[cand], spy.rename("SPY")], axis=1).corr().to_csv(RIS / "correlazione_candidate.csv")
    out = {"n_varianti_calcolate": len(nomi), "fallite": errori, "soglia_sharpe_ufficiale": conto.soglia_sharpe(v_u, N_PROVE),
           "soglia_sharpe_v_tutte": conto.soglia_sharpe(sh, N_PROVE), "n_in_v": len(v_u), "gruppi": len(gruppi), "v_gruppi": len(v_g),
           "gruppi_elenco": [{"membri": x["membri"], "sharpe": x["sharpe"], "giorni": x["giorni"]} for x in gruppi],
           "sharpe_famiglie": dict(zip(fam_media, sh_fam)), "giorni_mancanti": gm, "nove_anni": nove,
           "sharpe_spy_periodo_comune": es.sharpe(spy.dropna()),
           "variabili": {n: {k: v for k, v in m.items() if k != "esame"} for n, m in miss.items()}}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    pd.DataFrame({n: {k: v for k, v in m.items() if k not in ("esame", "v", "motivi", "anni_non_positivi")} for n, m in miss.items()}).T.to_csv(RIS / "tabella.csv")
    return out


if __name__ == "__main__":
    o = esegui()
    V = o["variabili"]
    c = [n for n, m in V.items() if m["candidata"]]
    print(f"varianti calcolate {o['n_varianti_calcolate']}, fallite {len(o['fallite'])}, candidate (ufficiale) {len(c)}, "
          f"con V di tutte {sum(m['candidata_v_tutte'] for m in V.values())}, con gruppi ({o['gruppi']}) {sum(m['candidata_gruppi'] for m in V.values())}, "
          f"con 10 famiglie {sum(m['candidata_10_famiglie'] for m in V.values())}; con 9 anni {sum(m['candidata'] for m in o['nove_anni'].values())}")
    for n in sorted(V, key=lambda k: -V[k]["sharpe"])[:10]:
        m = V[n]
        print(f"{n[:58]:58s} S {m['sharpe']:.2f} t {m['t_robusto']:.1f} p {m['p_sconto']:.2f} neg {len(m['anni_non_positivi'])} beta {m['beta']:.2f}")
