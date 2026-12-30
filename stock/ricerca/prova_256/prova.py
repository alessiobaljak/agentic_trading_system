"""Prova 256: il rimbalzo di fine seduta su un paniere di 13 fondi. Regole: REGOLE.md; letture: AMBIGUITA.md.
Lancio: python3 -m stock.ricerca.prova_256.prova
Un segnale con le barre fino alla chiusura di t si esegue all'apertura di t+1 e si chiude alla chiusura di t+2."""
from __future__ import annotations

import csv
import json
import math
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as es

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
DATI = QUI.parent / "dati" / "p256"
FONDI = ["SPY", "QQQ", "IWM", "DIA", "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]  # l'ordine delle regole (parita')
FRAZ_DOPO_2024 = {"XLB": 2.0, "XLE": 2.0, "XLK": 2.0, "XLU": 2.0, "XLY": 2.0}  # AMBIGUITA 1
BASE, SOGLIA, SEME, GIRI = 10_000.0, 0.10, 256, 100
SCARTO, SCARTO_ACCANTO = 0.0002, 0.0005
ASTA = 0.0043
SEC, FINRA, FINRA_MAX = 20.60 / 1e6, 0.000166, 8.30
TASSO_DEBITO, MARGINE = 0.0675, 0.30
VERSIONI = {"V0": 1.5, "V1": 1.0, "V2": 2.0}
ESAME = (pd.Timestamp("2016-01-04"), pd.Timestamp("2024-12-31"))
PRIMA = (pd.Timestamp("2000-01-03"), pd.Timestamp("2015-12-31"))
CAMPI = ["ora_utc", "prova", "variante", "tipo", "parametri", "periodo", "commit", "seme", "giorni", "operazioni", "annuo_composto", "discesa_max",
         "sharpe_oltre_contanti", "t_robusto", "probabilita", "anni_in_perdita_somma", "anni_in_perdita_composto", "costo_bp_operazione", "esito", "note"]


def carica() -> dict:
    """Matrici giorni x fondi sul calendario dello SPY. O_vero = apertura non corretta di quel giorno."""
    px = {}
    for s in FONDI:
        d = pd.read_csv(DATI / f"yahoo_{s}.csv", index_col=0, parse_dates=True)
        vault.controlla_serie(d)
        px[s] = d
    cal = px["SPY"].index
    m = {k: np.full((len(cal), len(FONDI)), np.nan) for k in ("ibs", "o_vero", "ao", "ac")}
    for j, s in enumerate(FONDI):
        d = px[s].reindex(cal)
        o, h, l, c, a = (d[k].to_numpy(float) for k in ("Open", "High", "Low", "Close", "AdjClose"))
        with np.errstate(invalid="ignore", divide="ignore"):
            m["ibs"][:, j] = np.where(h > l, (c - l) / (h - l), np.nan)
        sp = d["Split"].fillna(0.0).to_numpy(float)
        sp = np.where(sp > 0, sp, 1.0)
        dopo = np.append(np.cumprod(sp[::-1])[::-1][1:], 1.0) * FRAZ_DOPO_2024.get(s, 1.0)  # frazionamenti successivi al giorno
        m["o_vero"][:, j] = o * dopo
        m["ao"][:, j] = o * a / c
        m["ac"][:, j] = a
    m["cal"] = cal
    return m


def costo_vendita(valore: float, quote: int, scarto: float) -> float:
    return valore * (scarto + SEC) + min(quote * FINRA, FINRA_MAX) + quote * ASTA


def simula(m: dict, periodo, leva: float, contanti: np.ndarray, fondi=None, posti: int = 2, scarto: float = SCARTO,
           segnali: np.ndarray | None = None, priorita: np.ndarray | None = None) -> dict:
    """contanti = rendimento dei contanti per giorno del calendario. segnali/priorita: solo per il rimescolato."""
    cal = m["cal"]
    scelti_j = list(range(len(FONDI))) if fondi is None else [FONDI.index(f) for f in fondi]
    if segnali is None:
        with np.errstate(invalid="ignore"):
            segnali = m["ibs"] < SOGLIA
    if priorita is None:
        priorita = m["ibs"]
    i0 = int(cal.searchsorted(periodo[0]))
    i1 = int(cal.searchsorted(periodo[1], side="right")) - 1
    o_vero, ao, ac = m["o_vero"], m["ao"], m["ac"]
    cassa, conto = BASE, BASE
    aperte: list[dict] = []
    valori, occupati, ops = [], [], []
    tot = {"debito": 0.0, "interessi": 0.0, "spese": 0.0, "chiusure_forzate": 0, "senza_quote": 0, "segnali": 0}
    for d in range(i0, i1 + 1):
        if d > i0:
            t = d - 1
            cand = [j for j in scelti_j if segnali[t, j]]
            tot["segnali"] += len(cand)
            tenuti = {p["j"] for p in aperte}
            cand = sorted((j for j in cand if j not in tenuti), key=lambda j: (priorita[t, j], j))
            for j in cand[: max(0, posti - len(aperte))]:
                prezzo = o_vero[d, j]
                quote = int(math.floor(conto * leva / posti / prezzo))
                if quote < 1:
                    tot["senza_quote"] += 1
                    continue
                speso = quote * prezzo
                costo = speso * scarto + quote * ASTA
                cassa -= speso + costo
                tot["spese"] += costo
                aperte.append({"j": j, "quote": quote, "speso": speso, "entrata": d, "ao": ao[d, j], "costo": costo, "valore_conto": conto})
        occupati.append(len(aperte))
        interesse = contanti[d] * max(0.0, cassa)
        cassa += interesse
        tot["interessi"] += interesse

        def vendi(p):
            nonlocal cassa
            v = p["speso"] * ac[d, p["j"]] / p["ao"]
            c = costo_vendita(v, p["quote"], scarto)
            cassa += v - c
            tot["spese"] += c
            ops.append({"fondo": FONDI[p["j"]], "entrata": str(cal[p["entrata"]].date()), "uscita": str(cal[d].date()), "quote": p["quote"],
                        "apertura_vera": p["speso"] / p["quote"], "speso": p["speso"], "incassato": v, "spese": p["costo"] + c,
                        "conto_prima": p["valore_conto"], "guadagno": v - p["speso"] - p["costo"] - c, "lordo": v / p["speso"] - 1})

        restano = []
        for p in aperte:
            if d - p["entrata"] >= 1 or d == i1:
                vendi(p)
            else:
                restano.append(p)
        aperte = restano
        dentro = sum(p["speso"] * ac[d, p["j"]] / p["ao"] for p in aperte)
        nuovo = cassa + dentro
        if dentro > 0 and nuovo < MARGINE * dentro:
            tot["chiusure_forzate"] += 1
            for p in aperte:
                vendi(p)
            aperte, dentro, nuovo = [], 0.0, cassa
        if dentro > 0 and d < i1:
            debito = max(0.0, dentro - nuovo) * TASSO_DEBITO * (cal[d + 1] - cal[d]).days / 360.0
            cassa -= debito
            nuovo -= debito
            tot["debito"] += debito
        valori.append(nuovo)
        conto = nuovo
    idx = cal[i0 : i1 + 1]
    v = pd.Series(valori, index=idx)
    r = v / v.shift(1).fillna(BASE) - 1
    return {"r": r, "valore": v, "ops": ops, "occupati": pd.Series(occupati, index=idx), "tot": tot}


def composto(r: pd.Series) -> float:
    return float(np.prod(1 + r.to_numpy()) ** (es.GIORNI / len(r)) - 1)


def discesa(r: pd.Series) -> float:
    eq = np.concatenate([[1.0], np.cumprod(1 + r.to_numpy())])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def anni_composto(r: pd.Series, c: pd.Series) -> tuple[dict, dict]:
    """(conto composto meno contanti composti, composto dei rendimenti giornalieri oltre i contanti), per anno."""
    a = {int(y): float((1 + g).prod() - (1 + c[g.index]).prod()) for y, g in r.groupby(r.index.year)}
    b = {int(y): float((1 + g - c[g.index]).prod() - 1) for y, g in r.groupby(r.index.year)}
    return a, b


def misure(sim: dict, c: pd.Series) -> dict:
    r = sim["r"]
    x = r - c
    n = len(r)
    sh = es.sharpe(x)
    rap = es.rapporto_robusto(x, es.RITARDI)
    n_eff = max(3, int(round(n * rap)))
    mm = es.misure(x)
    a, b = anni_composto(r, c)
    senza5 = r.drop(r.nlargest(5).index)
    marzo = r["2020-03-01":"2020-03-31"]
    ops = sim["ops"]
    return {"giorni": n, "operazioni": len(ops), "annuo_composto": composto(r), "discesa_max": discesa(r), "sharpe": sh,
            "giorni_efficaci": n_eff, "t_robusto": sh * math.sqrt(n_eff / es.GIORNI), "t_capato": sh * math.sqrt(min(n_eff, n) / es.GIORNI),
            "probabilita": es.prob_non_fortuna(sh, n_eff, mm["asimmetria"], mm["curtosi"]),
            "probabilita_capata": es.prob_non_fortuna(sh, min(n_eff, n), mm["asimmetria"], mm["curtosi"]),
            "asimmetria": mm["asimmetria"], "curtosi": mm["curtosi"],
            "anni_somma": {int(y): float(g.sum()) for y, g in x.groupby(x.index.year)}, "anni_conto_meno_contanti": a, "anni_composto_oltre": b,
            "anni_conto": {int(y): float((1 + g).prod() - 1) for y, g in r.groupby(r.index.year)},
            "senza_5_migliori": composto(senza5) if len(senza5) else 0.0,
            "marzo_2020": float((1 + marzo).prod() - 1) if len(marzo) else None,
            "marzo_2020_discesa": discesa(marzo) if len(marzo) else None,
            "giorni_posti": {int(k): int(v) for k, v in sim["occupati"].value_counts().sort_index().items()},
            "lordo_medio_bp": float(np.mean([o["lordo"] for o in ops]) * 1e4) if ops else 0.0,
            "costo_medio_bp": float(np.mean([o["spese"] / o["speso"] for o in ops]) * 1e4) if ops else 0.0,
            "valore_finale": float(sim["valore"].iloc[-1]), **{k: float(v) for k, v in sim["tot"].items()}}


def registra(variante: str, tipo: str, parametri: dict, periodo, m: dict | None = None, esito: str = "calcolata", note: str = "") -> None:
    nuovo = not CSV.exists()
    per = f"{periodo[0].date()}..{periodo[1].date()}"
    if not nuovo and esito != "FALLITA":  # rilancio: la riga c'e' gia', si controlla che il numero sia lo stesso e non si aggiunge
        with CSV.open(newline="", encoding="utf-8") as f:
            for x in csv.DictReader(f):
                if x["variante"] == variante and x["periodo"] == per and x["esito"] != "FALLITA":
                    if m:
                        assert abs(float(x["annuo_composto"]) - m["annuo_composto"]) < 2e-5, f"{variante}: risultato diverso dal registro"
                    else:
                        assert x["esito"] == esito, f"{variante}: esito diverso dal registro"
                    return
    riga = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 256, "variante": variante, "tipo": tipo,
            "parametri": json.dumps(parametri), "periodo": f"{periodo[0].date()}..{periodo[1].date()}", "commit": "non letto (vietato dal brief)",
            "seme": SEME, "esito": esito, "note": note}
    if m:
        riga.update({"giorni": m["giorni"], "operazioni": m["operazioni"], "annuo_composto": round(m["annuo_composto"], 5),
                     "discesa_max": round(m["discesa_max"], 5), "sharpe_oltre_contanti": round(m["sharpe"], 4), "t_robusto": round(m["t_robusto"], 3),
                     "probabilita": round(m["probabilita"], 4), "costo_bp_operazione": round(m["costo_medio_bp"], 2),
                     "anni_in_perdita_somma": " ".join(str(y) for y, v in m["anni_somma"].items() if not v > 0),
                     "anni_in_perdita_composto": " ".join(str(y) for y, v in m["anni_conto_meno_contanti"].items() if not v > 0)})
    with CSV.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in CAMPI})


def contanti_prima(cal: pd.DatetimeIndex) -> pd.Series:
    """2000-2015 (solo informazione): contanti.py, che parte dal 2006; prima i contanti rendono zero (FRED non raggiungibile, AMBIGUITA 17)."""
    return contanti_giornalieri(cal)


def rimescola(m: dict, rng: np.random.Generator, i0: int, i1: int):
    with np.errstate(invalid="ignore"):
        vero = m["ibs"] < SOGLIA
    nuovo = np.zeros_like(vero)
    anni = m["cal"].year.to_numpy()
    for j in range(len(FONDI)):
        for y in range(anni[i0], anni[i1] + 1):
            giorni = np.flatnonzero((anni == y) & np.isfinite(m["ibs"][:, j]))
            giorni = giorni[(giorni >= i0) & (giorni <= i1)]
            k = int(vero[giorni, j].sum())
            if k:
                nuovo[rng.choice(giorni, size=k, replace=False), j] = True
    return nuovo, rng.random(vero.shape)


def main() -> None:
    RIS.mkdir(exist_ok=True)
    m = carica()
    cal = m["cal"]
    contanti = contanti_giornalieri(cal)
    ct = contanti.to_numpy()
    tsp = pd.read_csv(QUI.parent / "dati" / "SPY.csv", index_col=0, parse_dates=True)
    vault.controlla_serie(tsp)
    spy_tutto = tsp["Adj Close"].pct_change()

    sim, mis = {}, {}
    piani = [(v, "versione", {"leva": lv}, lv, {}) for v, lv in VERSIONI.items()]
    piani += [("originale_1,5", "confronto", {"fondo": "QQQ", "leva": 1.5, "posti": 1}, 1.5, {"fondi": ["QQQ"], "posti": 1}),
              ("originale_1", "confronto", {"fondo": "QQQ", "leva": 1.0, "posti": 1}, 1.0, {"fondi": ["QQQ"], "posti": 1}),
              ("V0_scarto_0,05", "informazione", {"leva": 1.5, "scarto": SCARTO_ACCANTO}, 1.5, {"scarto": SCARTO_ACCANTO}),
              ("originale_1,5_scarto_0,05", "informazione", {"fondo": "QQQ", "leva": 1.5, "scarto": SCARTO_ACCANTO}, 1.5,
               {"fondi": ["QQQ"], "posti": 1, "scarto": SCARTO_ACCANTO})]
    idx = cal[(cal >= ESAME[0]) & (cal <= ESAME[1])]
    c = contanti.reindex(idx)
    spy = spy_tutto.reindex(idx)
    assert not spy.isna().any()
    for nome, tipo, par, leva, kw in piani:
        try:
            sim[nome] = simula(m, ESAME, leva, ct, **kw)
            mis[nome] = misure(sim[nome], c)
            registra(nome, tipo, par, ESAME, mis[nome])
        except Exception:
            registra(nome, tipo, par, ESAME, esito="FALLITA", note=traceback.format_exc(limit=2).replace("\n", " | ")[:400])
            raise

    # SPY
    spy_m = {"annuo_composto": composto(spy), "discesa_max": discesa(spy), "sharpe": es.sharpe(spy - c),
             "senza_5_migliori": composto(spy.drop(spy.nlargest(5).index)),
             "marzo_2020": float((1 + spy["2020-03-01":"2020-03-31"]).prod() - 1), "marzo_2020_discesa": discesa(spy["2020-03-01":"2020-03-31"]),
             "anni_conto": {int(y): float((1 + g).prod() - 1) for y, g in spy.groupby(spy.index.year)}}

    # condizione 3 ed esame intero
    sh3 = [mis[v]["sharpe"] for v in VERSIONI]
    diff = {v: sim[v]["r"] - spy for v in VERSIONI}
    shd = [es.sharpe(diff[v]) for v in VERSIONI]
    esami = {}
    for v in VERSIONI:
        a = es.esame(sim[v]["r"], spy, contanti=c, sharpe_versioni=sh3, n_versioni=3)
        b = es.esame(diff[v], sharpe_versioni=shd, n_versioni=3)
        g = giudizio(a)
        mm = a["misure"]
        n, ne = mm["giorni"], a["in_vigore"]["giorni_efficaci"]
        md = b["misure"]
        neff_d = b["in_vigore"]["giorni_efficaci"]
        esami[v] = {"giudizio": g, "sconto": a["esame"]["sconto"], "t": a["in_vigore"]["t_robusto"], "giorni": n, "giorni_efficaci": ne,
                    "p_batte_spy": a["confronto_spy"]["probabilita_di_battere_lo_spy"],
                    "p_batte_spy_capata": es.prob_non_fortuna(mm["sharpe"], min(ne, n), mm["asimmetria"], mm["curtosi"], a["confronto_spy"]["misure"]["sharpe"]),
                    "p_differenza_scontata": b["esame"]["sconto"]["probabilita"], "giorni_efficaci_differenza": neff_d,
                    "p_differenza_senza_sconto": b["in_vigore"]["probabilita"], "sharpe_differenza": md["sharpe"],
                    "sharpe_spy_oltre": a["confronto_spy"]["misure"]["sharpe"], "n_eff_65": a["controllo_65_ritardi"]["giorni_efficaci"],
                    "t_65": a["controllo_65_ritardi"]["t_robusto"]}

    # condizione 4: segnale rimescolato
    rng = np.random.default_rng(SEME)
    i0, i1 = int(cal.searchsorted(ESAME[0])), int(cal.searchsorted(ESAME[1], side="right")) - 1
    giri = []
    for k in range(GIRI):
        s, pr = rimescola(m, rng, i0, i1)
        g = simula(m, ESAME, VERSIONI["V0"], ct, segnali=s, priorita=pr)
        giri.append({"giro": k, "annuo_composto": composto(g["r"]), "discesa_max": discesa(g["r"]), "operazioni": len(g["ops"])})
    tg = pd.DataFrame(giri)
    tg.to_csv(RIS / "rimescolato.csv", index=False)
    quanti = int((tg.annuo_composto >= mis["V0"]["annuo_composto"]).sum())
    registra("rimescolato_V0", "controllo", {"giri": GIRI, "leva": 1.5}, ESAME, esito=f"{quanti} giri su {GIRI} rendono quanto la V0 o di piu'",
             note=f"mediana {tg.annuo_composto.median():.4f} massimo {tg.annuo_composto.max():.4f}")

    v0, orig = mis["V0"], mis["originale_1,5"]
    anni_neg = [y for y, x in v0["anni_conto_meno_contanti"].items() if not x > 0]
    cond = {
        "1_batte_spy_e_discesa": bool(v0["annuo_composto"] > spy_m["annuo_composto"] and v0["discesa_max"] >= spy_m["discesa_max"]),
        "2_batte_originale": bool(v0["annuo_composto"] > orig["annuo_composto"] and v0["sharpe"] > orig["sharpe"]),
        "3_probabilita_080": bool(esami["V0"]["p_batte_spy"] >= 0.80 and esami["V0"]["p_differenza_scontata"] >= 0.80),
        "4_rimescolato": bool(quanti <= 5),
        "5_esame_intero": bool(esami["V0"]["giudizio"]["passa"]),
        "anni_composto_al_massimo_uno": len(anni_neg) <= 1,
    }

    # 2000-2015, solo informazione
    idx_p = cal[(cal >= PRIMA[0]) & (cal <= PRIMA[1])]
    cp = contanti_prima(cal)
    prima = {}
    for nome, leva, kw in [("V0", 1.5, {}), ("V1", 1.0, {}), ("V2", 2.0, {}), ("originale_1,5", 1.5, {"fondi": ["QQQ"], "posti": 1}),
                           ("originale_1", 1.0, {"fondi": ["QQQ"], "posti": 1})]:
        s = simula(m, PRIMA, leva, cp.to_numpy(), **kw)
        prima[nome] = misure(s, cp.reindex(idx_p))
        registra(nome, "informazione 2000-2015", {"leva": leva, **kw}, PRIMA, prima[nome])
    sp = spy_tutto.reindex(idx_p)
    prima["SPY"] = {"annuo_composto": composto(sp), "discesa_max": discesa(sp), "sharpe": es.sharpe(sp - cp.reindex(idx_p))}

    serie = pd.DataFrame({**{k: s["r"] for k, s in sim.items()}, "SPY": spy, "contanti": c})
    vault.controlla_serie(serie)
    serie.to_csv(RIS / "serie_giornaliere.csv.gz")
    pd.DataFrame(sim["V0"]["ops"]).to_csv(RIS / "operazioni_V0.csv", index=False)
    pd.DataFrame(sim["originale_1,5"]["ops"]).to_csv(RIS / "operazioni_originale.csv", index=False)
    out = {"condizioni": cond, "rimescolato": {"quanti": quanti, "mediana": float(tg.annuo_composto.median()), "massimo": float(tg.annuo_composto.max()),
                                                "minimo": float(tg.annuo_composto.min())},
           "misure": mis, "spy": spy_m, "esami": esami, "prima_2000_2015": prima}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")

    for k, x in mis.items():
        print(f"{k:26s} op {x['operazioni']:4d} annuo {x['annuo_composto']:.4f} dd {x['discesa_max']:.3f} sh {x['sharpe']:.3f} t {x['t_robusto']:.2f}/{x['t_capato']:.2f}")
    print(f"SPY annuo {spy_m['annuo_composto']:.4f} dd {spy_m['discesa_max']:.3f} sh {spy_m['sharpe']:.3f}")
    e = esami["V0"]
    print(f"p>SPY {e['p_batte_spy']:.3f}/{e['p_batte_spy_capata']:.3f} p diff {e['p_differenza_scontata']:.3f} sh diff {e['sharpe_differenza']:.3f} "
          f"neff {e['giorni_efficaci']}/{e['giorni_efficaci_differenza']} su {e['giorni']}")
    print("rimescolato", quanti, "su", GIRI, "mediana", round(float(tg.annuo_composto.median()), 4))
    print(e["giudizio"]["scritta"], "| anni composto in perdita", anni_neg)
    print(cond)


if __name__ == "__main__":
    main()
