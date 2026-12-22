"""Prova 144: accordi di acquisto per contanti con i simboli di allora. Regole in REGOLE.md, letture in AMBIGUITA.md.
Uso, dalla radice (prima: scarica.py, copertura.py, prezzi.py): python3 -B -W ignore -m stock.ricerca.prova_144.prova
Nessun caso casuale: nessun seme. Dati fino al 31/12/2024."""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import contanti, dati_comuni as dc, vault
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_143 import prova as P143          # solo l'elenco e la lettura delle serie promosse (correlazioni)
from stock.ricerca.prova_144 import eventi as EV

P70 = EV.P70
QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati"
INIZIO = pd.Timestamp("2016-01-04")
DEBITO = 0.0675
TASSA_SEC = 20.60e-6
COSTO = {"accordo": 0.0005 + 0.0002, "SPY": 0.0002, "SSO": 0.0005}
LEVA_MAX = 2.0

VARIANTI = {
    "V1": {"fondi": {"SSO": 0.5}, "quota": 0.5, "tetto": 0.05, "resto": None, "filtro": True, "solo_fails": False},
    "V2": {"fondi": {}, "quota": 1.0, "tetto": 0.10, "resto": None, "filtro": True, "solo_fails": False},
    "V3": {"fondi": {"SPY": 1.0}, "quota": 1.0, "tetto": 0.10, "resto": None, "filtro": True, "solo_fails": False},
    "V4": {"fondi": {"SSO": 0.4, "SPY": 0.2}, "quota": 0.4, "tetto": 0.05, "resto": None, "filtro": True, "solo_fails": False},
    "V5": {"fondi": {"SSO": 0.5}, "quota": 0.5, "tetto": 0.05, "resto": "SPY", "filtro": True, "solo_fails": False},
    "V6": {"fondi": {"SSO": 0.5}, "quota": 0.5, "tetto": 0.05, "resto": None, "filtro": False, "solo_fails": False},
    "C1_accordi_in_contanti": {"fondi": {"SSO": 0.5}, "quota": 0.0, "tetto": 0.0, "resto": None, "filtro": True, "solo_fails": False},
    "C2_solo_fails": {"fondi": {"SSO": 0.5}, "quota": 0.5, "tetto": 0.05, "resto": None, "filtro": True, "solo_fails": True},
}


def piano(eventi: list[dict], filtro: bool, solo_fails: bool, n: int) -> tuple[list[dict], dict]:
    """Ordine all'apertura di D+6; uscita della 70; un solo accordo aperto per simbolo; nessun accordo saltato per capienza."""
    conta = {"validi": 0, "non_inchiodati": 0, "senza_barra_D6": 0, "fine_dati": 0, "simbolo_aperto": 0}
    cand = []
    for e in eventi:
        if e["sym"] is None or (solo_fails and not e["ftd"]):
            continue
        conta["validi"] += 1
        if filtro and not e["inchiodato"]:
            conta["non_inchiodati"] += 1
            continue
        sym, E = e["sym"], e["D"] + 6
        if E >= n or np.isnan(sym["O"][E]):
            conta["senza_barra_D6"] += 1
            continue
        if E + 20 > n - 1:
            conta["fine_dati"] += 1
            continue
        X, modo, motivo = P70.uscita(sym, E, False, n)
        if X <= E:
            conta["fine_dati"] += 1
            continue
        cand.append({"sym": sym, "simbolo": e["simbolo"], "nome": e["nome"], "forma": e["forma"], "cik": e["cik"], "D": e["D"], "E": E,
                     "X": X, "motivo": motivo})
    cand.sort(key=lambda q: (q["E"], q["D"], q["simbolo"]))
    tenute = []
    for q in cand:
        if any(a["simbolo"] == q["simbolo"] and a["E"] <= q["E"] <= a["X"] for a in tenute):
            conta["simbolo_aperto"] += 1
            continue
        tenute.append(q)
    conta["tenute"] = len(tenute)
    return tenute, conta


def simula(tenute: list[dict], mk: dict, cal: pd.DatetimeIndex, i0: int, cont: np.ndarray, fondi: dict, quota: float, tetto: float,
           resto: str | None) -> dict:
    """mk = {simbolo: (aperture, chiusure)} sul calendario. Capitale 1. Restituisce serie giornaliera e conti."""
    n = len(cal)
    cassa, prima, qa, qf = 1.0, 1.0, {}, {s: 0.0 for s in set(fondi) | ({resto} if resto else set())}
    entra, esce = {}, {}
    for k, q in enumerate(tenute):
        entra.setdefault(q["E"], []).append(k)
        esce.setdefault(q["X"], []).append(k)
    righe, domani, oltre = [], False, False
    for t in range(i0, n):
        costo = 0.0
        if cassa >= 0:
            cassa += cassa * cont[t]
        else:
            i = -cassa * DEBITO * (cal[t] - cal[t - 1]).days / 360.0
            cassa -= i
            costo += i
        mese = t == i0 or cal[t].month != cal[t - 1].month
        tocca_accordi = domani or oltre or (t in entra and quota > 0)
        tocca_fondi = mese or oltre
        domani = False
        if quota > 0:
            for k in entra.get(t, []):
                qa[k] = 0.0
        if tocca_accordi or tocca_fondi:
            apertura = {k: P70.riempi(tenute[k]["sym"])["Of"][t] for k in qa}
            valore = cassa + sum(qa[k] * apertura[k] for k in qa) + sum(qf[s] * mk[s][0][t] for s in qf)
            w = P70.pesi(len(qa), tetto, quota)
            pagato = 0.0
            for passo in (0, 1, 2):
                v = valore - pagato
                mosse = []                                                  # (tipo, chiave, delta quote, prezzo, costo per lato)
                if tocca_accordi:
                    mosse += [("a", k, w * v / apertura[k] - qa[k], apertura[k], COSTO["accordo"]) for k in qa]
                if tocca_fondi:
                    mosse += [("f", s, p * v / mk[s][0][t] - qf[s], mk[s][0][t], COSTO[s]) for s, p in fondi.items()]
                if resto and (tocca_fondi or tocca_accordi):
                    p = max(0.0, quota - w * len(qa))
                    mosse.append(("f", resto, p * v / mk[resto][0][t] - qf[resto], mk[resto][0][t], COSTO[resto]))
                pagato = sum(abs(d) * px * (c + (TASSA_SEC if d < 0 else 0.0)) for _, _, d, px, c in mosse)
            for tipo, chiave, d, px, c in mosse:
                spesa = abs(d) * px * (c + (TASSA_SEC if d < 0 else 0.0))
                cassa -= d * px + spesa
                costo += spesa
                (qa if tipo == "a" else qf)[chiave] += d
        for k in esce.get(t, []):
            if k not in qa:
                continue
            q = tenute[k]
            if q["motivo"] == "fine del periodo di sviluppo":
                continue
            v = qa.pop(k) * P70.riempi(q["sym"])["Cf"][t]
            spesa = 0.0 if q["motivo"] == "uscito dalla borsa" else v * (COSTO["accordo"] + TASSA_SEC)
            cassa += v - spesa
            costo += spesa
            domani = True
        va = sum(qa[k] * P70.riempi(tenute[k]["sym"])["Cf"][t] for k in qa)
        vf = sum(qf[s] * mk[s][1][t] for s in qf)
        eq = cassa + va + vf
        if not eq > 0:
            raise RuntimeError(f"conto a zero il {cal[t].date()}")
        oltre = (va + vf) / eq > LEVA_MAX + 1e-9
        righe.append((cal[t], eq / prima - 1, costo / prima, len(qa), va / eq, (va + vf) / eq, cassa / eq))
        prima = eq
    return pd.DataFrame(righe, columns=["data", "netto", "costo", "accordi_aperti", "esposizione_accordi", "lunghi", "cassa"]).set_index("data")


# ------------------------------------------------------------------ dati e misure
def mercato(cal):
    px = dc.giornalieri_yahoo(["SPY", "SSO"], inizio="1999-01-04")
    mk = {}
    for s, d in px.items():
        x = d.reindex(cal)
        assert x.loc[INIZIO:, ["AdjOpen", "AdjClose"]].notna().all().all(), f"buchi in {s}"
        mk[s] = (x["AdjOpen"].to_numpy(float), x["AdjClose"].to_numpy(float))
    spy = px["SPY"]["AdjClose"].reindex(cal).pct_change()
    return mk, spy[spy.index >= INIZIO]


def anni_composti(x):
    return {int(a): float((1 + g).prod() - 1) for a, g in x.groupby(x.index.year)}


def misura(sim: pd.DataFrame, spy: pd.Series, cont_s: pd.Series) -> dict:
    r = sim["netto"]
    ex = es.esame(r, spy, contanti=cont_s)
    m, s = es.misure(r), es.misure(spy)
    crollo = spy < -0.02
    anni = len(r) / es.GIORNI
    return {"giorni": len(r), "annuo_conto": m["annuo_composto"], "discesa": m["discesa_max"], "annuo_spy": s["annuo_composto"],
            "discesa_spy": s["discesa_max"], "sharpe_oltre_contanti": ex["misure"]["sharpe"], "sharpe_spy_oltre_contanti": ex["confronto_spy"]["misure"]["sharpe"],
            "t_robusto": ex["in_vigore"]["t_robusto"], "t_semplice": ex["in_vigore"]["t_semplice"], "probabilita": ex["in_vigore"]["probabilita"],
            "prob_batte_spy": ex["confronto_spy"]["probabilita_di_battere_lo_spy"], "anni_somma_oltre": ex["per_anno"],
            "anni_composto_oltre": ex["per_anno_composto"], "anni_conto": anni_composti(r), "anni_spy": anni_composti(spy),
            "anni_non_positivi": ex["esame"]["anni_non_positivi"], "motivi": ex["esame"]["motivi"],
            "passa_esame": ex["esame"]["passa_esame_e_confronto"],
            "criterio_proprietario": bool(m["annuo_composto"] > s["annuo_composto"] and m["discesa_max"] >= s["discesa_max"]),
            "beta": float(np.cov(r, spy)[0, 1] / spy.var()), "giorni_spy_sotto_2": int(crollo.sum()),
            "media_nei_crolli": float(r[crollo].mean()), "media_spy_nei_crolli": float(spy[crollo].mean()),
            "costi_anno": float(sim["costo"].sum() / anni), "accordi_aperti_medi": float(sim["accordi_aperti"].mean()),
            "accordi_aperti_max": int(sim["accordi_aperti"].max()), "esposizione_accordi_media": float(sim["esposizione_accordi"].mean()),
            "lunghi_medi": float(sim["lunghi"].mean()), "lunghi_max": float(sim["lunghi"].max()), "cassa_minima": float(sim["cassa"].min())}


def per_accordo(tenute, cal) -> pd.DataFrame:
    righe = []
    for q in tenute:
        s = P70.riempi(q["sym"])
        o, c = s["Of"][q["E"]], s["Cf"][q["X"]]
        fine = q["motivo"] == "fine del periodo di sviluppo"
        uscita = 0.0 if q["motivo"] == "uscito dalla borsa" or fine else COSTO["accordo"] + TASSA_SEC
        giorni = s["Cf"][q["E"]:q["X"] + 1]
        passi = np.r_[giorni[0] / o - 1, giorni[1:] / giorni[:-1] - 1]
        righe.append({"societa": q["nome"], "cik": q["cik"], "simbolo": q["simbolo"], "modulo": q["forma"], "D": cal[q["D"]].date(),
                      "ingresso": cal[q["E"]].date(), "uscita": cal[q["X"]].date(), "motivo": q["motivo"], "giorni": int(q["X"] - q["E"]),
                      "resa": float(c * (1 - uscita) / (o * (1 + COSTO["accordo"])) - 1), "giorno_peggiore": float(passi.min()),
                      "giorno_migliore": float(passi.max()), "minimo": float(giorni.min() / o - 1)})
    return pd.DataFrame(righe)


COLONNE = ("ora_utc,prova,variante,parametri,impronta_parametri,scala_di_tempo,commit,seme,giorni,accordi,costi_anno,annuo_conto,discesa,"
           "annuo_spy,discesa_spy,sharpe_oltre_contanti,t_robusto,anni_non_positivi,prob_batte_spy,criterio_proprietario,esame,esito,note").split(",")


def registra(riga: dict) -> None:
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    with f.open("a", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def main() -> None:
    RIS.mkdir(exist_ok=True)
    cal = P70.calendario()
    i0 = int(cal.searchsorted(INIZIO))
    ev = EV.prepara(cal)
    mk, spy = mercato(cal)
    cont = contanti.contanti_giornalieri(cal).to_numpy(float)
    cont_s = contanti.contanti_giornalieri(cal[i0:])
    cont_s.iloc[0] = cont[i0]                       # primo giorno: stesso tasso che il conto incassa
    capo = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=str(QUI)).stdout.strip()
    ris, serie, sims = {}, {}, {}
    for nome, p in VARIANTI.items():
        par = json.dumps(p, sort_keys=True)
        base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 144, "variante": nome, "parametri": par,
                "impronta_parametri": hashlib.sha256(par.encode()).hexdigest()[:10], "scala_di_tempo": "eventi, conto giornaliero",
                "commit": capo + " (codice non committato)", "seme": "nessuno"}
        try:
            ten, conta = piano(ev, p["filtro"], p["solo_fails"], len(cal)) if p["quota"] > 0 else ([], {})
            sim = simula(ten, mk, cal, i0, cont, p["fondi"], p["quota"], p["tetto"], p["resto"])
            vault.controlla_serie(sim)
            m = misura(sim, spy, cont_s)
        except Exception as e:
            registra({**base, "esito": "FALLITA", "note": repr(e)[:300]})
            raise
        ris[nome] = {**m, "piano": conta}
        sims[nome] = sim
        serie[nome] = sim["netto"]
        if nome in ("V1", "V6"):
            per_accordo(ten, cal).to_csv(RIS / f"operazioni_{nome}.csv", index=False)
        controllo = nome.startswith("C")
        registra({**base, "giorni": m["giorni"], "accordi": len(ten), **{k: f"{m[k]:.4f}" for k in (
            "costi_anno", "annuo_conto", "discesa", "annuo_spy", "discesa_spy", "sharpe_oltre_contanti", "t_robusto", "prob_batte_spy")},
            "anni_non_positivi": " ".join(map(str, m["anni_non_positivi"])), "criterio_proprietario": m["criterio_proprietario"],
            "esame": m["passa_esame"], "esito": "controllo (informazione)" if controllo else
            ("passa esame e criterio" if m["passa_esame"] and m["criterio_proprietario"] else "non passa"), "note": "; ".join(m["motivi"])})
    for n, c in P143.correlazioni(serie).items():
        for nome, v in c.items():
            ris[nome].setdefault("correlazioni", {})[n] = v
    d = pd.DataFrame(serie)
    d["SPY"] = spy
    vault.controlla_serie(d)
    d.to_csv(RIS / "rendimenti_giornalieri.csv")
    (RIS / "risultati.json").write_text(json.dumps(ris, indent=1, ensure_ascii=False), encoding="utf-8")
    for nome, m in ris.items():
        print(f"{nome[:8]:8s} n={m['piano'].get('tenute', 0):4d} conto {m['annuo_conto']*100:5.1f}% (SPY {m['annuo_spy']*100:4.1f}) dd {m['discesa']*100:5.1f} "
              f"(SPY {m['discesa_spy']*100:5.1f}) sh {m['sharpe_oltre_contanti']:.2f} t {m['t_robusto']:.2f} P {m['prob_batte_spy']:.2f} "
              f"neg {m['anni_non_positivi']} esame {m['passa_esame']} crit {m['criterio_proprietario']} costi {m['costi_anno']*100:.2f}% L {m['lunghi_max']:.2f}")


if __name__ == "__main__":
    main()
