"""Prova 39: le prove 4 e 6 rifatte con costo misurato. Il codice d'origine non si tocca: le due funzioni dei costi si prendono dal sorgente
d'origine, con UNA riga cambiata (si controlla che la sostituzione sia avvenuta), e si eseguono in memoria.
Uso: python3 -m stock.ricerca.prova_039.prove_4_6 <stima|misurato>"""
from __future__ import annotations

import inspect
import json
import math
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.prova_004 import prova as p4
from stock.ricerca.prova_006 import prova as p6
from stock.ricerca.prova_039 import costi as cs

QUI = Path(__file__).parent
es = p4.es

# ---- prova 4: unica riga cambiata = il vettore dei costi per lato di ogni scambio
s4 = inspect.getsource(p4.esegui)
v4 = "tasso = np.array([COSTO_TOP if k in (top or set()) else COSTO_ALTRE for k in range(len(n))])"
assert s4.count(v4) == 1
s4 = s4.replace("def esegui(", "def esegui_c(").replace(v4, "tasso = CM[d] if CM is not None else np.array([COSTO_TOP if k in (top or set()) else COSTO_ALTRE for k in range(len(n))])")
p4.CM = None
exec(s4, p4.__dict__)

# ---- prova 6: aggiunta una colonna 'mis' (entrata alla chiusura + uscita all'apertura, per titolo); le altre colonne restano identiche
s6 = inspect.getsource(p6.serie_variante)
a = 'out = {k: np.full(len(cal), np.nan) for k in ("lordo", "meta", "pieni")}'
b = '            out[nome][i + 1] = lordo - (PESO * 2 * sum(tassi) + fisso)'
assert s6.count(a) == 1 and s6.count(b) == 1
s6 = s6.replace("def serie_variante(", "def serie_variante_c(").replace(a, 'out = {k: np.full(len(cal), np.nan) for k in ("lordo", "meta", "pieni", "mis")}')
s6 = s6.replace(b, b + '\n        if CC is not None:\n            tit = np.concatenate([lunghi, corti])\n'
                '            out["mis"][i + 1] = lordo - (PESO * float((CC[i, tit] + CO[i, tit]).sum()) + fisso)')
p6.CC = p6.CO = None
exec(s6, p6.__dict__)


def riga(x, e, extra=None):
    m, iv = e["misure"], e["in_vigore"]
    return {"giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"],
            "t_robusto": iv["t_robusto"], "probabilita": iv["probabilita"], "giorni_efficaci": iv["giorni_efficaci"],
            "asimmetria": m["asimmetria"], "curtosi": m["curtosi"], "anni_non_positivi": e["esame"]["anni_non_positivi"], **(extra or {})}


def prova4(modo):
    spy, op, cl, vo, dv, membri = p4.carica()
    sp = spy["Close"].pct_change()
    R = cs.rango_mensile(cl.index, cl.columns)
    p4.CM = cs.costo_da_rango(R, "chiusura" if modo == "sens_apertura" else "apertura") if modo != "stima" else None
    out = {}
    for v in (1, 2, 3):
        try:
            x, nota = p4.esegui_c(v, spy, op, cl, vo, dv, membri)
            s = sp.reindex(x.index)
            r = es.esame(x, s); rg = p4.regressione(x, s)
            diff = x - s; md = es.misure(diff); rd = es.rapporto_robusto(diff, 20)
            neff = max(3, int(round(len(diff) * rd)))
            p_diff = es.prob_non_fortuna(md["sharpe"], neff, md["asimmetria"], md["curtosi"])
            p_spy = r["confronto_spy"]["probabilita_di_battere_lo_spy"]
            motivi = list(r["esame"]["motivi"])
            if not r["confronto_spy"]["sharpe_piu_alto"]: motivi.append("Sharpe non sopra lo SPY")
            if min(p_spy, p_diff) < 0.80: motivi.append(f"probabilita' di battere lo SPY {min(p_spy, p_diff):.2f} sotto 0,80")
            if not -0.3 <= rg["beta"] <= 0.3: motivi.append(f"beta {rg['beta']:.2f} fuori da -0,3/+0,3")
            out[f"4|variante{v}"] = riga(x, r, {"beta": rg["beta"], "costo_bp_giorno": nota["costi_totali"] / r["misure"]["giorni"] * 1e4,
                                                "p_batte_spy": min(p_spy, p_diff), "motivi": motivi, "passa": not motivi, "scambi": nota["scambi"]})
            x.to_frame("rendimento").to_csv(QUI / "risultati" / f"p4_{modo}_variante{v}.csv")
        except Exception:
            out[f"4|variante{v}"] = {"errore": traceback.format_exc(limit=3)}
    return out


def prova6(modo):
    P, spy, u = p6.carica()
    cal = P["Close"].index
    spy_cc = (spy["Close"] / spy["Close"].shift(1) - 1).dropna()
    spy_notte = (spy["Open"] / spy["Close"].shift(1) - 1).dropna()
    notte, elig, scambi = p6.prepara(P, u)
    if modo != "stima":
        R = cs.rango_mensile(cal, notte.columns)
        p6.CC, p6.CO = cs.costo_da_rango(R, "chiusura"), cs.costo_da_rango(R, "chiusura" if modo == "sens_apertura" else "apertura")
    else:
        p6.CC = p6.CO = None
    out = {}
    for nome, W in p6.VARIANTI.items():
        try:
            s, info = p6.serie_variante_c(W, notte, elig, scambi, cal)
            k = "meta" if modo == "stima" else "mis"
            x = s[k]
            e = es.esame(x, spy_cc.reindex(x.index))
            e["beta_spy_giorno"] = p6.regressione(x, spy_cc); e["beta_spy_notte"] = p6.regressione(x, spy_notte)
            beta_ok = bool(all(abs(e[b]["beta"]) <= 0.3 for b in ("beta_spy_giorno", "beta_spy_notte")))
            passa = bool(e["esame"]["passa_esame_e_confronto"] and beta_ok)
            motivi = e["esame"]["motivi"] + ([] if beta_ok else ["beta fuori da ±0,3"]) + ([] if e["confronto_spy"]["sharpe_piu_alto"] else ["Sharpe non più alto dello SPY"])
            out[f"6|{nome}"] = riga(x, e, {"beta": e["beta_spy_giorno"]["beta"], "beta_notte": e["beta_spy_notte"]["beta"], "p_batte_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
                                           "costo_bp_giorno": float((s["lordo"] - x).mean() * 1e4), "motivi": motivi, "passa": passa, "info": info})
            pd.DataFrame(s).to_csv(QUI / "risultati" / f"p6_{modo}_W{W}.csv", index_label="giorno")
        except Exception:
            out[f"6|{nome}"] = {"errore": traceback.format_exc(limit=3)}
    return out


if __name__ == "__main__":
    modo = sys.argv[1]
    o = {**prova4(modo), **prova6(modo)}
    (QUI / "risultati" / f"p4_6_{modo}.json").write_text(json.dumps(o, indent=1, default=float, ensure_ascii=False), encoding="utf-8")
    for k, v in o.items():
        print(k, "ERRORE" if "errore" in v else f"Sh {v['sharpe']:.3f} passa {v['passa']} costo {v['costo_bp_giorno']:.2f}bp")
