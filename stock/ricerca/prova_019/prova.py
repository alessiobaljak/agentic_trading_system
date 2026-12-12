"""Prova 19: la fabbrica in giornata. Lancio dalla radice:  python3 -m stock.ricerca.prova_019.prova [--prova]
--prova: poche varianti, niente registro (per provare il codice). Senza: le 462 varianti, registro in sola aggiunta in varianti.csv (si ferma se esiste gia').
A schermo al massimo 20 righe; i risultati completi in risultati/."""
from __future__ import annotations

import csv
import json
import math
import subprocess
import sys
import time
import traceback
import warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import dati_comuni as dc, vault
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_018 import conto
from stock.ricerca.prova_019 import auto, motore as mt, segnali as sg
from stock.ricerca.prova_019.griglia import griglia
from stock.ricerca.prova_019.pannello import carica

QUI = Path(__file__).parent
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
N_VARIANTI = 462
SEME = 19
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "giorni", "inizio", "operazioni", "sharpe", "annuo_composto",
         "discesa_max", "t_robusto", "probabilita", "anni_non_positivi", "beta", "sharpe_senza_costi", "lordo_bp", "costo_bp", "non_eseguite", "esito", "note"]
warnings.filterwarnings("ignore")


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


def beta_su(x: pd.Series, spy: pd.Series) -> float:
    s = spy.reindex(x.index)
    ok = x.notna() & s.notna()
    c = np.cov(x[ok], s[ok])
    return float(c[0, 1] / c[1, 1])


def sharpe_np(v) -> float:
    v = np.asarray(v, float)
    sd = v.std(ddof=1)
    return float(v.mean() / sd * math.sqrt(es.GIORNI)) if len(v) > 2 and sd > 0 else 0.0


def esegui_piano(P, pc: dict, limite: bool, ritardo: int = 0) -> dict:
    return mt.operazioni(P, pc["r"], pc["e"], pc["lato"], x=pc["x"], stop=pc["stop"], target=pc["target"], target_add=pc["target_add"],
                         limite=limite, ritardo=ritardo)


def misure(P, op, peso, idx_giorni, spy_ret, parametri_fam11=False) -> dict:
    """Serie e misure di una variante. idx_giorni = indici di calendario dei giorni della prova."""
    nd_ok = np.zeros(P.nd, bool); nd_ok[idx_giorni] = True
    def ser(**kw):
        s = mt.serie(P, op, peso, **kw)
        return pd.Series(s[idx_giorni], index=P.date[idx_giorni])
    x = ser()
    e = es.esame(x, spy_ret.reindex(x.index))
    m, iv, cs = e["misure"], e["in_vigore"], e["confronto_spy"]
    ese = op["eseguita"]
    n_op = int(ese.sum())
    lordo = float(op["lordo"][ese].mean() * 1e4) if n_op else 0.0
    costo = float((op["spese"] + op["tassa"])[ese].mean() * 1e4) if n_op else 0.0
    # sotto-gruppi (fondi / azioni) con gli stessi pesi
    peso_v = np.broadcast_to(np.asarray(peso, float), op["lordo"].shape) if len(op["r"]) else np.zeros(0)
    gruppi = {}
    for nome, mask in (("fondi", P.fondo[op["r"]]), ("azioni", P.azione[op["r"]])):
        if mask.any():
            sub = {k: (v[mask] if isinstance(v, np.ndarray) and v.shape == mask.shape else v) for k, v in op.items()}
            s = pd.Series(mt.serie(P, sub, peso_v[mask])[idx_giorni])
            gruppi[nome] = {"sharpe": sharpe_np(s.values), "operazioni": int(sub["eseguita"].sum())}
    x2 = ser(kc=2.0)
    xs = ser(senza_costi=True)
    xj = ser(senza_salti=True)
    top10 = x.sort_values(ascending=False).iloc[:10]
    senza_top = float(x.sum() - top10.sum())
    return {"serie": x, "esame": e, "operazioni": n_op, "non_eseguite": int((~ese).sum()), "giorni": m["giorni"], "inizio": str(x.index[0].date()),
            "sharpe": m["sharpe"], "annuo_composto": m["annuo_composto"], "annuo_somma": m["annuo_somma"], "discesa_max": m["discesa_max"],
            "t_robusto": iv["t_robusto"], "probabilita": iv["probabilita"], "giorni_efficaci": iv["giorni_efficaci"], "asimmetria": m["asimmetria"],
            "curtosi": m["curtosi"], "anni_non_positivi": e["esame"]["anni_non_positivi"], "motivi": e["esame"]["motivi"], "beta": beta_su(x, spy_ret),
            "sharpe_senza_costi": es.sharpe(xs), "sharpe_senza_salti": es.sharpe(xj), "sharpe_costi_doppi": es.sharpe(x2),
            "costi_doppi_ok": bool(x2.mean() > 0), "senza_10_migliori_ok": bool(senza_top > 0), "somma_senza_10": senza_top,
            "lordo_bp": lordo, "costo_bp": costo, "op_giorno": n_op / max(1, (nd_ok & (P.Nu > 0)).sum()), "sharpe_spy": cs["misure"]["sharpe"],
            "p_batte_spy": cs["probabilita_di_battere_lo_spy"], "passa_esame_e_confronto": e["esame"]["passa_esame_e_confronto"],
            "sharpe_piu_alto_spy": cs["sharpe_piu_alto"], "gruppi": gruppi}


def spy_giornaliero(P) -> pd.Series:
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
    c = spy["Close"].copy()
    c.index = c.index.tz_localize(None).normalize()
    return c.pct_change()


def main(prova: bool = False):
    RIS.mkdir(exist_ok=True)
    if not prova and CSV.exists():
        raise SystemExit("varianti.csv esiste gia': il registro e' in sola aggiunta, il lancio intero non si ripete sullo stesso file")
    t0 = time.time()
    g = griglia()
    assert len(g) == N_VARIANTI and len({v["nome"] for v in g}) == N_VARIANTI, "conto delle varianti diverso da 462: si ferma tutto"
    P = carica()
    vault.controlla_serie(pd.Series(0, index=P.date))
    spy_ret = spy_giornaliero(P).reindex(P.date)
    spy_ret.index = P.date
    idx_gen = np.flatnonzero(P.Nu > 0)
    idx_2019 = np.flatnonzero((P.Nu > 0) & (P.date >= "2019-01-01"))
    cm, ora = commit(), (lambda: datetime.now(timezone.utc).isoformat(timespec="seconds"))
    cache, miss, serie, errori, pianocache = {}, {}, {}, [], {}
    elenco = g if not prova else [v for v in g if v["nome"].startswith(("ORB|R=5|filtro=nessuno|uscita=fine", "SALTO|forma=singolo|soglia=0.5|entrata=5|uscita=60|verso=contro",
                                                                          "VWAP|forma=fondi", "FALSA|R=5|F=5|bersaglio=centro", "CODA|segnale=somma|entrata=360|filtro=tutti|verso=con"))
                                  or (v["famiglia"] == "ricerca automatica" and v["tenuta"] == 30 and v["quantile"] == 99)]
    auto_piani, auto_info = None, None
    for i, v in enumerate(elenco):
        nome = v["nome"]
        base = sg.nome_base(nome)
        par = json.dumps({k: val for k, val in v.items() if k != "nome"}, ensure_ascii=False)
        riga = {"ora_utc": ora(), "prova": 19, "variante": nome, "parametri": par, "scala_di_tempo": "minuti, entrata all'apertura della barra dopo il segnale, uscita entro le 15:58:59",
                "commit": cm, "seme": SEME}
        try:
            limite = v["esecuzione"] == "limite"
            if v["famiglia"] == "ricerca automatica":
                if auto_piani is None:
                    auto_piani, auto_info = auto.piani_auto(P, log=lambda *a: None)
                pc = auto_piani[(v["tenuta"], v["modello"], v["quantile"])]
                giorni = idx_2019
            else:
                if base not in pianocache:
                    pianocache[base] = sg.piano(P, v)
                pc = pianocache[base]
                giorni = idx_gen
            op = esegui_piano(P, pc, limite)
            mm = misure(P, op, pc["peso"], giorni, spy_ret)
            mm["pc"] = (nome, limite)
            serie[nome] = mm["serie"]
            miss[nome] = {k: val for k, val in mm.items() if k != "serie"}
            miss[nome]["famiglia"] = v["famiglia"]
            miss[nome]["limite"] = limite
            cache[nome] = (pc, limite, giorni)
            if not prova:
                registra({**riga, **{k: mm[k] for k in ("giorni", "inizio", "operazioni", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita", "beta",
                                                         "sharpe_senza_costi", "lordo_bp", "costo_bp", "non_eseguite")},
                          "anni_non_positivi": ",".join(map(str, mm["anni_non_positivi"])), "esito": "calcolata", "note": "; ".join(mm["motivi"])})
        except Exception as ex:
            errori.append(nome)
            if not prova:
                registra({**riga, "esito": "FALLITA", "note": (str(ex) + " | " + traceback.format_exc(limit=2).replace("\n", " | "))[:400]})
            else:
                print("FALLITA", nome, traceback.format_exc(limit=3))
        if (i + 1) % 50 == 0:
            print(f"{i+1}/{len(elenco)} {time.time()-t0:.0f}s", flush=True)
    # ---- il conto delle prove (N = 462 sempre, V = dispersione di tutte le varianti eseguite)
    sh = [m["sharpe"] for m in miss.values()]
    gr = conto.gruppi(serie) if not prova and len(serie) > 2 else []
    v_gr = conto.v_simmetrica(gr) if gr else []
    for nome, m in miss.items():
        m["p_sconto"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh, N_VARIANTI) if len(sh) > 2 else float("nan")
        m["p_famiglie"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], v_gr, len(gr)) if len(v_gr) > 2 else float("nan")
        m["p_11"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh, 11) if len(sh) > 2 else float("nan")
        m["resto_ok"] = bool(m["passa_esame_e_confronto"] and m["p_sconto"] >= es.SOGLIA_PROBABILITA and -0.3 <= m["beta"] <= 0.3 and m["operazioni"] >= 1000
                             and m["costi_doppi_ok"] and m["senza_10_migliori_ok"])
    # ---- controllo (b): un minuto di ritardo, solo per chi ha passato il resto e per le prime 10 per Sharpe
    ordinate = sorted(miss, key=lambda n: -miss[n]["sharpe"])
    da_ritardo = set(ordinate[:10]) | {n for n, m in miss.items() if m["resto_ok"]}
    for nome in da_ritardo:
        pc, limite, giorni = cache[nome]
        try:
            if nome.startswith("AUTO"):
                miss[nome]["ritardo_ok"] = None
                continue
            op = esegui_piano(P, pc, limite, ritardo=1)
            s = mt.serie(P, op, pc["peso"])[giorni]
            miss[nome]["ritardo_ok"] = bool(s.mean() > 0)
            miss[nome]["sharpe_ritardo"] = es.sharpe(pd.Series(s))
        except Exception as ex:
            miss[nome]["ritardo_ok"] = None
            miss[nome]["ritardo_errore"] = str(ex)[:200]
    for nome, m in miss.items():
        m["candidata"] = bool(m["resto_ok"] and m.get("ritardo_ok") is True)
    # ---- su file
    if not prova:
        tab = pd.DataFrame(serie)
        vault.controlla_serie(tab)
        tab.to_csv(RIS / "serie_nette.csv.gz")
        out = {"n_varianti": len(miss), "falliti": errori, "gruppi": len(gr), "v_gruppi": v_gr, "auto_info": auto_info,
               "n_stock_giorni": int(P.n), "variabili": {n: {k: val for k, val in m.items() if k not in ("esame", "pc")} for n, m in miss.items()}}
        (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
        np.savez_compressed(RIS / "gruppi.npz", gruppi=np.array(json.dumps(gr, default=float)))
    cand = [n for n, m in miss.items() if m["candidata"]]
    print(f"varianti calcolate {len(miss)}, fallite {len(errori)}, candidate {len(cand)}, tempo {time.time()-t0:.0f}s")
    for n in ordinate[:5]:
        m = miss[n]
        print(f"{n[:70]:70s} Sharpe {m['sharpe']:.2f} op {m['operazioni']} lordo {m['lordo_bp']:.1f}bp costo {m['costo_bp']:.1f}bp p_sconto {m['p_sconto']:.2f}")
    return miss


if __name__ == "__main__":
    main(prova="--prova" in sys.argv)
