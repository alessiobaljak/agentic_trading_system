"""Prova 32: le operazioni dei membri della Camera (regole: REGOLE.md; letture: VERIFICA.md). Lancio: python3 -m stock.ricerca.prova_032.prova
Scrive varianti.csv (una riga per variante, anche fallita o senza dato, in sola aggiunta), risultati/ e a schermo al massimo 20 righe.
Prima si lancia `controllo.py` (controllo del dato): questo programma si rifiuta di partire senza risultati/controllo_dati.md.
Per le prove di collaudo: P32_USCITA=<cartella> sposta registro e risultati (mai per il lancio vero)."""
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
from stock.ricerca.prova_018 import conto
from stock.ricerca.prova_032 import eventi as evm, griglia as gr, motore as mo

QUI = Path(__file__).parent
USCITA = Path(os.environ["P32_USCITA"]) if os.environ.get("P32_USCITA") else QUI
RIS = USCITA / "risultati"
CSV = USCITA / "varianti.csv"
N_PROVE = 18
MIN_EVENTI = 150
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "giorni", "eventi", "sharpe", "annuo_composto", "discesa_max",
         "t_robusto", "probabilita", "anni_non_positivi", "beta", "sharpe_senza_costi", "sharpe_costi_misurati", "costo_bp_giorno", "p_sconto",
         "p_batte_spy", "candidata", "esito", "note"]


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


def misure_variante(r: dict, rc: dict, spy: pd.Series, n_eventi: int) -> dict:
    x = r["netta"]
    e = es.esame(x, spy.reindex(x.index))
    ec = es.esame(rc["netta"], spy.reindex(x.index))
    m, iv, cs = e["misure"], e["in_vigore"], e["confronto_spy"]
    return {"esame": e, "giorni": m["giorni"], "eventi": n_eventi, "sharpe": m["sharpe"], "annuo_composto": m["annuo_composto"],
            "annuo_somma": m["annuo_somma"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "probabilita": iv["probabilita"],
            "giorni_efficaci": iv["giorni_efficaci"], "asimmetria": m["asimmetria"], "curtosi": m["curtosi"], "t_semplice": iv["t_semplice"],
            "anni_non_positivi": e["esame"]["anni_non_positivi"], "motivi": e["esame"]["motivi"], "beta": beta_su_spy(x, spy),
            "sharpe_senza_costi": es.sharpe(r["senza_costi"]), "sharpe_costi_misurati": ec["misure"]["sharpe"],
            "p_batte_spy_costi_misurati": ec["confronto_spy"]["probabilita_di_battere_lo_spy"], "annuo_composto_costi_misurati": ec["misure"]["annuo_composto"],
            "costo_bp_giorno": float(r["costi"].mean() * 1e4), "quota_investita": float((r["esposizione"] > 1e-9).mean()),
            "n_aperti_medio": float(r["n_aperti"].mean()), "n_aperti_max": float(r["n_aperti"].max()),
            "sharpe_spy": cs["misure"]["sharpe"], "annuo_somma_spy": cs["misure"]["annuo_somma"],
            "eccesso_su_spy": m["annuo_somma"] - cs["misure"]["annuo_somma"], "p_batte_spy": cs["probabilita_di_battere_lo_spy"],
            "passa_esame": bool(not e["esame"]["motivi"])}


def candidata(m: dict, p_sconto: float) -> bool:
    return bool(not m["motivi"] and p_sconto >= es.SOGLIA_PROBABILITA and m["esame"]["confronto_spy"]["sharpe_piu_alto"]
                and m["p_batte_spy"] >= es.SOGLIA_PROBABILITA and -0.3 <= m["beta"] <= 0.3 and m["eventi"] >= MIN_EVENTI)


def v_simm(sharpes: list, ts: list) -> list:
    return [s for s, t in zip(sharpes, ts) if abs(t) <= conto.T_PERDENTI]


def esegui() -> dict:
    if not (RIS / "controllo_dati.md").exists():
        raise SystemExit("manca risultati/controllo_dati.md: prima il controllo del dato (controllo.py)")
    if CSV.exists():
        raise SystemExit("varianti.csv esiste gia': il registro e' in sola aggiunta, il lancio intero non si ripete sullo stesso file")
    g = gr.griglia()
    assert len(g) == N_PROVE
    cm = commit()
    ora = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    ev, _ = evm.costruisci_eventi()
    P = mo.pannello(sorted(ev["ticker"].unique()))
    vault.controlla_serie(pd.Series(0, index=P.date))
    e, esclusi = mo.prepara_eventi(ev, P)
    costo_mis = P.costo_misurato()
    spy = pd.Series(P.R_spy[P.i0:], index=P.date[P.i0:])
    serie, miss, errori, sel_per = {}, {}, [], {}
    for v in g:
        vn = v["nome"]
        par = json.dumps({k: x for k, x in v.items() if k != "nome"}, ensure_ascii=False)
        base = {"ora_utc": ora(), "prova": 32, "variante": vn, "parametri": par, "seme": mo.SEME, "commit": cm,
                "scala_di_tempo": "giorni di borsa; segnale alla chiusura del primo giorno di borsa dopo il deposito (f), ordine alla chiusura di f+1"}
        if v["famiglia"][0] == "D":
            registra({**base, "esito": "senza_dato", "note": "nessun elenco storico gratuito delle commissioni raggiungibile (VERIFICA.md punto 15)"})
            continue
        try:
            sel = mo.seleziona(v, e, P)
            lato = -1 if v["lato"] == "pari_inverso" else 1
            r = mo.simula(sel, v["tenuta"], lato, P)
            rc = mo.simula(sel, v["tenuta"], lato, P, costo=costo_mis)
            m = misure_variante(r, rc, spy, len(sel))
            serie[vn], miss[vn], sel_per[vn] = r["netta"], {"v": v, **m}, sel
            registra({**base, **{k: m[k] for k in ("giorni", "eventi", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita", "beta",
                                                   "sharpe_senza_costi", "sharpe_costi_misurati", "costo_bp_giorno", "p_batte_spy")},
                      "anni_non_positivi": ",".join(map(str, m["anni_non_positivi"])), "esito": "calcolata", "note": "; ".join(m["motivi"])})
        except Exception as ex:
            errori.append(vn)
            registra({**base, "esito": "FALLITA", "note": (str(ex) + " | " + traceback.format_exc(limit=2).replace("\n", " | "))[:300]})
    # ------------------------------------------------------------ il conto delle prove (N = 18)
    nomi = list(miss)
    sh = [miss[n]["sharpe"] for n in nomi]
    ts = [miss[n]["t_semplice"] for n in nomi]
    v_s = v_simm(sh, ts)
    gruppi = conto.gruppi(serie)
    v_g = conto.v_simmetrica(gruppi)
    for n in nomi:
        m = miss[n]
        a = (m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"])
        m["p_sconto"] = conto.sharpe_corretto(*a, sh, N_PROVE)                    # ufficiale: V di tutte le varianti calcolate, N = 18
        m["p_sconto_v_simm"] = conto.sharpe_corretto(*a, v_s, N_PROVE) if len(v_s) > 1 else float("nan")
        m["p_sconto_gruppi"] = conto.sharpe_corretto(*a, v_g, len(gruppi)) if len(v_g) > 1 else float("nan")
        m["candidata"] = candidata(m, m["p_sconto"])
        m["candidata_v_simm"] = candidata(m, m["p_sconto_v_simm"]) if np.isfinite(m["p_sconto_v_simm"]) else False
        m["candidata_gruppi"] = candidata(m, m["p_sconto_gruppi"]) if np.isfinite(m["p_sconto_gruppi"]) else False
        registra({"ora_utc": ora(), "prova": 32, "variante": n, "commit": cm, "seme": mo.SEME, "esito": "verdetto",
                  "sharpe": m["sharpe"], "p_sconto": m["p_sconto"], "p_batte_spy": m["p_batte_spy"], "candidata": m["candidata"],
                  "note": f"sconto con V simmetrica {m['p_sconto_v_simm']:.3f}, con gruppi {m['p_sconto_gruppi']:.3f}; eventi {m['eventi']} (minimo {MIN_EVENTI})"})
    # ------------------------------------------------------------ file
    tabella = pd.DataFrame(serie)
    vault.controlla_serie(tabella)
    RIS.mkdir(parents=True, exist_ok=True)
    tabella.to_csv(RIS / "serie_nette.csv.gz")
    pd.concat([tabella, spy.rename("SPY")], axis=1).corr().to_csv(RIS / "correlazione.csv")
    per_anno = {n: sel_per[n].groupby(P.date[sel_per[n]["f"].to_numpy()].year).size().to_dict() for n in nomi}
    ritardo = {n: float(sel_per[n]["ritardo_giorni"].median()) for n in nomi}
    seconde = {}
    cand = [n for n in nomi if miss[n]["candidata"]]
    if cand:                                              # seconda lettura fissata: ordine a f+5
        e5, _ = mo.prepara_eventi(ev, P, ritardo=5)
        for n in cand:
            v = miss[n]["v"]
            r5 = mo.simula(mo.seleziona(v, e5, P), v["tenuta"], -1 if v["lato"] == "pari_inverso" else 1, P)
            x5 = es.esame(r5["netta"], spy.reindex(r5["netta"].index))
            a5 = (x5["misure"]["sharpe"], x5["in_vigore"]["giorni_efficaci"], x5["misure"]["asimmetria"], x5["misure"]["curtosi"])
            seconde[n] = {"sharpe": x5["misure"]["sharpe"], "annuo_composto": x5["misure"]["annuo_composto"], "t_robusto": x5["in_vigore"]["t_robusto"],
                          "anni_non_positivi": x5["esame"]["anni_non_positivi"], "p_sconto": conto.sharpe_corretto(*a5, sh, N_PROVE),
                          "p_batte_spy": x5["confronto_spy"]["probabilita_di_battere_lo_spy"]}
    migliore = max(nomi, key=lambda k: miss[k]["sharpe"]) if nomi else None
    sens = {}
    if migliore:                                          # lettura del punto 1 di VERIFICA.md: f dal giorno stesso del deposito
        ea, _ = mo.prepara_eventi(ev, P, stretto=False)
        v = miss[migliore]["v"]
        ra = mo.simula(mo.seleziona(v, ea, P), v["tenuta"], -1 if v["lato"] == "pari_inverso" else 1, P)
        xa = es.esame(ra["netta"], spy.reindex(ra["netta"].index))
        sens = {"variante": migliore, "sharpe": xa["misure"]["sharpe"], "annuo_composto": xa["misure"]["annuo_composto"], "t_robusto": xa["in_vigore"]["t_robusto"]}
    out = {"n_varianti_calcolate": len(nomi), "senza_dato": [x["nome"] for x in g if x["famiglia"][0] == "D"], "fallite": errori,
           "soglia_sharpe_ufficiale": conto.soglia_sharpe(sh, N_PROVE), "soglia_sharpe_v_simm": conto.soglia_sharpe(v_s, N_PROVE) if len(v_s) > 1 else None,
           "gruppi": len(gruppi), "gruppi_elenco": [{"membri": x["membri"], "sharpe": x["sharpe"], "giorni": x["giorni"]} for x in gruppi],
           "esclusi": esclusi, "eventi_per_anno": per_anno, "ritardo_mediano_giorni": ritardo, "seconda_lettura_f5": seconde, "sensibilita_f_stesso_giorno": sens,
           "migliore": migliore, "sharpe_spy": es.sharpe(spy),
           "variabili": {n: {k: v for k, v in m.items() if k != "esame"} for n, m in miss.items()}}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = esegui()
    V = o["variabili"]
    print(f"varianti calcolate {o['n_varianti_calcolate']}, senza dato {len(o['senza_dato'])}, fallite {len(o['fallite'])}; candidate (ufficiale) "
          f"{sum(m['candidata'] for m in V.values())}, con V simmetrica {sum(m['candidata_v_simm'] for m in V.values())}, con gruppi ({o['gruppi']}) "
          f"{sum(m['candidata_gruppi'] for m in V.values())}; Sharpe SPY {o['sharpe_spy']:.2f}")
    for n in sorted(V, key=lambda k: -V[k]["sharpe"])[:10]:
        m = V[n]
        print(f"{n[:46]:46s} ev {m['eventi']:5d} S {m['sharpe']:.2f} t {m['t_robusto']:.1f} p {m['p_sconto']:.2f} neg {len(m['anni_non_positivi'])} "
              f"beta {m['beta']:.2f} pSPY {m['p_batte_spy']:.2f}")
