"""Prova 21: la fabbrica sulle azioni piccole. Lancio: python3 -m stock.ricerca.prova_021.prova
Una riga in varianti.csv per variante (anche fallita), in sola aggiunta; risultati/ ; A schermo una riga."""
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
from stock.ricerca.prova_018 import conto
from stock.ricerca.prova_021 import griglia as gr, motore as mo

QUI = Path(__file__).parent
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
N_VAR = 252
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


def misure(r: dict, spy: pd.Series) -> dict:
    x = r["netta"]
    e = es.esame(x, spy.reindex(x.index))
    m, iv, cs = e["misure"], e["in_vigore"], e["confronto_spy"]
    lordo = float(r["lordo"].mean() * 1e4)
    return {"esame": e, "giorni": m["giorni"], "inizio": str(x.index[0].date()), "sharpe": m["sharpe"], "annuo_composto": m["annuo_composto"],
            "annuo_somma": m["annuo_somma"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "probabilita": iv["probabilita"],
            "giorni_efficaci": iv["giorni_efficaci"], "asimmetria": m["asimmetria"], "curtosi": m["curtosi"],
            "anni_non_positivi": e["esame"]["anni_non_positivi"], "motivi": e["esame"]["motivi"], "beta": beta_su_spy(x, spy),
            "sharpe_senza_costi": es.sharpe(r["senza_costi"]), "sharpe_senza_salti": es.sharpe(r["netta_senza_salti"]),
            "costo_bp_giorno": float(r["costi"].mean() * 1e4), "lordo_bp_giorno": lordo,
            "c_f0": float(r["c_f0"].mean() * 1e4), "c_f1": float(r["c_f1"].mean() * 1e4), "c_f2": float(r["c_f2"].mean() * 1e4),
            "c_spy": float(r["c_spy"].mean() * 1e4), "c_sec": float(r["c_sec"].mean() * 1e4), "c_prestito": float(r["c_prestito"].mean() * 1e4),
            "esposizione": float(r["esposizione"].mean()), "scambio_giorno": float(r["scambio"].mean()),
            "sharpe_spy": cs["misure"]["sharpe"], "p_batte_spy": cs["probabilita_di_battere_lo_spy"], "sharpe_piu_alto": cs["sharpe_piu_alto"]}


def sharpe_variante(p21, spec: dict, **kw) -> float:
    """Per le sensibilita': ricalcola la serie netta con scarti piu' alti (aggiunta) o un'altra quota non prestabile."""
    np_ = kw.get("non_prestabile", mo.NON_PRESTABILE)
    sig = mo.segnale(p21, spec)
    cl = mo.classifica(sig, p21, non_prestabile=np_)
    P, Ps, prima, _ = mo.posizioni(cl, p21, spec["quota"], spec["copertura"])
    r = mo.simula(P, Ps, spec["tenuta"], p21, prima, aggiunta=kw.get("aggiunta", 0.0))
    return es.sharpe(r["netta"])


def esegui() -> dict:
    RIS.mkdir(exist_ok=True)
    if CSV.exists():
        raise SystemExit("varianti.csv esiste gia': il registro e' in sola aggiunta, il lancio intero non si ripete sullo stesso file")
    cm = commit()
    ora = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    p21 = mo.costruisci()
    vault.controlla_serie(pd.Series(0, index=p21.base.date))
    spy = pd.Series(p21.base.spy, index=p21.base.date).pct_change()
    g = gr.griglia()
    assert len(g) == N_VAR
    serie, miss, errori, info_segnali = {}, {}, [], {}
    cache_sig = {}
    for v in g:
        chiave = json.dumps({k: v[k] for k in v if k not in ("tenuta", "quota", "copertura", "nome")}, sort_keys=True)
        par = json.dumps({k: v[k] for k in v if k != "nome"}, ensure_ascii=False)
        base = {"ora_utc": ora(), "prova": 21, "variante": v["nome"], "parametri": par, "scala_di_tempo": "giorni di borsa, entrata alla chiusura",
                "commit": cm, "seme": mo.SEME}
        try:
            if chiave not in cache_sig:
                cache_sig.clear()
                sig = mo.segnale(p21, v)
                cl = mo.classifica(sig, p21)
                cache_sig[chiave] = cl
                att = cl.n >= mo.MIN_AMMESSI
                info_segnali[chiave] = {"nome": v["nome"].split("|tenuta")[0], "giorni_con_cohorte": int(att.sum()),
                                        "giorni_totali": int(len(cl.n)), "ammessi_medi_con_segnale": float(cl.n[att].mean()) if att.any() else 0.0,
                                        "primo_giorno": str(p21.base.date[np.flatnonzero(att)[0]].date()) if att.any() else None}
            cl = cache_sig[chiave]
            P, Ps, prima, k = mo.posizioni(cl, p21, v["quota"], v["copertura"])
            if prima is None:
                raise RuntimeError("nessun giorno con almeno 300 ammessi con segnale")
            r = mo.simula(P, Ps, v["tenuta"], p21, prima)
            mm = misure(r, spy)
            serie[v["nome"]] = r["netta"]
            miss[v["nome"]] = {"famiglia": v["famiglia"], "segnale": v["segnale"], "H": v["tenuta"], "quota": v["quota"], "copertura": v["copertura"], "spec": v, **mm}
            registra({**base, **{k_: mm[k_] for k_ in ("giorni", "inizio", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita",
                                                       "beta", "sharpe_senza_costi", "costo_bp_giorno")},
                      "anni_non_positivi": ",".join(map(str, mm["anni_non_positivi"])), "esito": "calcolata", "note": "; ".join(mm["motivi"])})
        except Exception as ex:
            errori.append(v["nome"])
            registra({**base, "esito": "FALLITA", "note": (str(ex) + " | " + traceback.format_exc(limit=2).replace("\n", " | "))[:400]})
    # ---- conto delle prove
    sh_tutti = [m["sharpe"] for m in miss.values()]
    gruppi = conto.gruppi(serie)
    v_gr = conto.v_simmetrica(gruppi)
    soglia_a = conto.soglia_sharpe(sh_tutti, N_VAR)
    for vn, m in miss.items():
        args = (m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"])
        m["p_252"] = conto.sharpe_corretto(*args, sh_tutti, N_VAR)
        m["p_famiglie"] = conto.sharpe_corretto(*args, v_gr, len(gruppi))
        m["p_363"] = conto.sharpe_corretto(*args, sh_tutti, N_VAR + 111)
        m["p_sconto"] = min(m["p_252"], m["p_famiglie"])
        resto = (not m["motivi"] and -0.3 <= m["beta"] <= 0.3 and m["sharpe_piu_alto"] and m["p_batte_spy"] >= es.SOGLIA_PROBABILITA)
        pre, pre_a, pre_f = (resto and m["p_sconto"] >= es.SOGLIA_PROBABILITA, resto and m["p_252"] >= es.SOGLIA_PROBABILITA,
                             resto and m["p_famiglie"] >= es.SOGLIA_PROBABILITA)
        m.update(pre_sensibilita=bool(pre), pre_solo_252=bool(pre_a), pre_solo_famiglie=bool(pre_f))
        m["sens"] = None
        if pre or pre_a or pre_f:
            v = m["spec"]
            m["sens"] = {"scarti_piu_alti": sharpe_variante(p21, v, aggiunta=0.0005),
                         "prestabile_50": sharpe_variante(p21, v, non_prestabile=0.50) if v["copertura"] == "pari" else m["sharpe"],
                         "prestabile_0": sharpe_variante(p21, v, non_prestabile=0.0) if v["copertura"] == "pari" else m["sharpe"]}
        sens_ok = m["sens"] is not None and m["sens"]["scarti_piu_alti"] > 0 and m["sens"]["prestabile_50"] > 0
        m["candidata"] = bool(pre and sens_ok)
        m["candidata_solo_252"] = bool(pre_a and sens_ok)
        m["candidata_solo_famiglie"] = bool(pre_f and sens_ok)
        m["dipende_dai_salti"] = bool(m["sharpe_senza_salti"] < 0.5 * m["sharpe"])
    tabella = pd.DataFrame(serie)
    vault.controlla_serie(tabella)
    tabella.to_csv(RIS / "serie_nette.csv.gz")
    out = {"n_varianti": len(miss), "falliti": errori, "gruppi": len(gruppi), "v_gruppi": v_gr, "soglia_sharpe_252": soglia_a,
           "gruppi_dettaglio": [{"membri": len(x["membri"]), "sharpe": x["sharpe"], "giorni": x["giorni"]} for x in gruppi],
           "segnali": info_segnali, "salti_100": int(((p21.base.r() > 1) & p21.base.ammessi).sum()), "salti_50": int(((p21.base.r() > 0.5) & p21.base.ammessi).sum()),
           "coppie_ammesse": int(p21.base.ammessi.sum()),
           "variabili": {vn: {k_: v_ for k_, v_ in m.items() if k_ not in ("esame", "spec")} for vn, m in miss.items()}}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    cand = [vn for vn, m in miss.items() if m["candidata"]]
    if cand:
        pd.DataFrame(serie)[cand].corr().to_csv(RIS / "correlazione_candidate.csv")
    return out


if __name__ == "__main__":
    o = esegui()
    c = [v for v, m in o["variabili"].items() if m["candidata"]]
    print(f"varianti calcolate {o['n_varianti']}, fallite {len(o['falliti'])}, candidate {len(c)}, famiglie per correlazione {o['gruppi']}")
