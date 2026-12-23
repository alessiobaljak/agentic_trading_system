"""Prova 153: titoli di Stato di fine mese aggiunti sopra uno SPY sempre investito. Regole: REGOLE.md; letture: AMBIGUITA.md.

    python3 -W ignore -m stock.ricerca.prova_153.prova            # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -W ignore -m stock.ricerca.prova_153.prova --prova    # come sopra senza registrare
"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_088 import prova as P88
from stock.ricerca.prova_153.controllo_dati import leggi, yahoo

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
INIZIO, FINE = "2016-01-04", "2024-12-31"
PERIODI = {"2016_2024": (INIZIO, FINE), "2003_2015": ("2003-01-01", "2015-12-31")}
DEBITO, SEC = 0.0675, 0.0000206
COSTO = {"SPY": 0.0002, "IEF": 0.0002, "TLT": 0.0002, "TYD": 0.0005}
SCALA = "giorni di borsa (righe di p28_yahoo_IEF.csv); ordini alla chiusura, prezzi rettificati Yahoo; conto su 252 giorni"
# variante: (titolo, peso SPY nella finestra, peso titolo, finestra, spostamento)
VAR = {"V1": ("IEF", 1.00, 1.00, 3, 0), "V2": ("TLT", 1.00, 0.45, 3, 0), "V3": ("TYD", 0.67, 0.33, 3, 0),
       "V4": ("TYD", 1.00, 0.33, 3, 0), "V5": ("IEF", 1.00, 1.00, 5, 0), "V6": ("IEF", 1.00, 1.00, 3, 10)}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "operazioni",
           "annuo_conto", "annuo_spy", "discesa_conto", "discesa_spy", "sharpe_oltre_contanti", "t_robusto", "t_tetto", "prob_battere_spy",
           "parte_aggiunta_annua_2016_2024", "parte_aggiunta_annua_2003_2015", "costi_annui", "interessi_annui", "anni_non_positivi", "esito", "note"]


def carica():
    y = yahoo()
    cal = y["IEF"].index
    r = {s: d["AdjClose"].reindex(cal).pct_change(fill_method=None) for s, d in y.items()}
    f = leggi(DATI / "fred_DTB3.csv")
    t = pd.to_numeric(f.iloc[:, 0], errors="coerce").dropna()
    c = (t.reindex(t.index.union(cal)).ffill().shift(1).reindex(cal) / 100 / 252).fillna(0.0)
    return cal, r, c, y


def finestre(var: str, cal) -> list:
    """Calendario importato dalla 88: la sua V3 e' T-3..T0, la sua V1 e' T-5..T0."""
    _, _, _, k, sposta = VAR[var]
    base = P88.finestre("V3" if k == 3 else "V1", cal)
    return [(a + sposta, b + sposta) for a, b in base if b + sposta <= len(cal) - 1]


def pesi_dopo_costi(prima: dict, E0: float, pesi: dict, costo: dict):
    """Valori obiettivo = peso * conto dopo i costi. Ritorna (valori, costo totale)."""
    e = E0
    for _ in range(30):
        ob = {s: pesi.get(s, 0.0) * e for s in prima}
        k = sum(abs(ob[s] - prima[s]) * costo[s] + max(prima[s] - ob[s], 0.0) * SEC for s in prima)
        e = E0 - k
    return ob, E0 - e


def simula(var: str, cal, r: dict, fin=None, tasso=DEBITO, costo=None, taglio=False, ora: dict | None = None, inizio=None) -> pd.DataFrame:
    """Conto giorno per giorno. x = rendimento netto sul conto; spy = rendimento dello SPY. ora = {(indice, simbolo): prezzo 15:40 / chiusura}."""
    tit, ws, wb, _, _ = VAR[var]
    costo = costo or COSTO
    fin = finestre(var, cal) if fin is None else fin
    rs, rb = r["SPY"].to_numpy(float), r[tit].to_numpy(float)
    validi = np.flatnonzero(~np.isnan(rb))
    i0 = int(validi[0]) - 1 if inizio is None else inizio
    fin = [(a, b) for a, b in fin if a >= i0]
    apri, chiudi = {a for a, _ in fin}, {b for _, b in fin}
    assert not (apri & chiudi) and all(b1 < a2 for (_, b1), (a2, _) in zip(fin, fin[1:])), "finestre sovrapposte"
    S, B, K, prec, dentro = 1.0, 0.0, 0.0, 1.0, False
    righe = []
    for i in range(i0 + 1, len(cal)):
        giorni = (cal[i] - cal[i - 1]).days
        interesse = max(-K, 0.0) * tasso / 360 * giorni
        debito_notte = K < -1e-12
        ds, db = S * rs[i], (B * rb[i] if B else 0.0)
        deriva = (S / prec - 1.0) * rs[i]
        S, B, K = S + ds, B + db, K - interesse
        k_tot, mancanti = 0.0, 0
        ordine = i in apri or i in chiudi
        if i in apri:
            dentro = True
        if i in chiudi:
            dentro = False
        taglia_ora = taglio and dentro and not ordine and (S + B) / (S + B + K) > 2.0
        if ordine or taglia_ora:
            ks = kb = 1.0
            if ora is not None and ordine:
                mancanti = int((i, "SPY") not in ora) + int((i, tit) not in ora)
                ks, kb = ora.get((i, "SPY"), 1.0), ora.get((i, tit), 1.0)
            prima = {"SPY": S * ks, tit: B * kb}
            E0 = prima["SPY"] + prima[tit] + K
            if taglia_ora:
                lordo = prima["SPY"] + prima[tit]
                pesi = {"SPY": prima["SPY"] / lordo * 2.0, tit: prima[tit] / lordo * 2.0}
            else:
                pesi = {"SPY": ws, tit: wb} if i in apri else {"SPY": 1.0, tit: 0.0}
            ob, k_tot = pesi_dopo_costi(prima, E0, pesi, costo)
            K = E0 - k_tot - ob["SPY"] - ob[tit]
            S, B = ob["SPY"] / ks, ob[tit] / kb
        e = S + B + K
        righe.append((cal[i], e / prec - 1, rs[i], (S + B) / e, db / prec, interesse / prec, k_tot / prec, deriva, int(ordine), int(i in apri),
                      giorni if debito_notte else 0, mancanti))
        prec = e
    d = pd.DataFrame(righe, columns=["data", "x", "spy", "leva", "titoli", "interessi", "costi", "deriva", "ordine", "entrata", "giorni_debito", "senza_prezzo"])
    return d.set_index("data")


def annuo(x: pd.Series) -> float:
    return float((1 + x).prod() ** (252 / len(x)) - 1)


def discesa(x: pd.Series) -> float:
    eq = np.concatenate([[1.0], np.cumprod(1 + x.to_numpy(float))])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def taglia_periodo(d, ini, fin):
    return d[(d.index >= ini) & (d.index <= fin)]


def misura(d: pd.DataFrame, c: pd.Series) -> dict:
    """Tutte le misure di una finestra di tempo (d gia' tagliata)."""
    x, spy, cc = d["x"], d["spy"], c.reindex(d.index)
    ex = E.esame(x, spy, contanti=c)
    m, iv, cs = ex["misure"], ex["in_vigore"], ex["confronto_spy"]
    n_t = min(iv["giorni_efficaci"], m["giorni"])
    ms = cs["misure"]
    agg = x - spy
    anni = len(d) / 252
    per_anno = {int(a): {"conto": float((1 + g["x"]).prod() - 1), "spy": float((1 + g["spy"]).prod() - 1),
                         "oltre_somma": ex["per_anno"][a], "oltre_composto": ex["per_anno_composto"][a],
                         "parte_aggiunta_somma": float((g["x"] - g["spy"]).sum()), "parte_aggiunta_composta": float((1 + g["x"]).prod() - (1 + g["spy"]).prod()),
                         "giorni_a_debito": int(g["giorni_debito"].sum()), "interessi": float(g["interessi"].sum()), "costi": float(g["costi"].sum())}
                for a, g in d.groupby(d.index.year)}
    dif = x - spy
    r_dif = E.rapporto_robusto(dif, E.RITARDI)
    return {"dal": str(d.index[0].date()), "al": str(d.index[-1].date()), "giorni": len(d), "ordini": int(d["ordine"].sum()), "entrate": int(d["entrata"].sum()),
            "annuo_conto": annuo(x), "annuo_spy": annuo(spy), "discesa_conto": discesa(x), "discesa_spy": discesa(spy),
            "criterio": bool(annuo(x) > annuo(spy) and discesa(x) >= discesa(spy)),
            "sharpe": m["sharpe"], "sharpe_spy": ms["sharpe"], "annuo_oltre": m["annuo_composto"], "annuo_oltre_spy": ms["annuo_composto"],
            "discesa_oltre": m["discesa_max"], "volatilita": m["volatilita"],
            "t_robusto": iv["t_robusto"], "giorni_efficaci": iv["giorni_efficaci"], "t_tetto": float(m["sharpe"] * np.sqrt(n_t / 252)),
            "t_65": ex["controllo_65_ritardi"]["t_robusto"], "prob": iv["probabilita"],
            "prob_tetto": E.prob_non_fortuna(m["sharpe"], n_t, m["asimmetria"], m["curtosi"]),
            "prob_battere_spy": cs["probabilita_di_battere_lo_spy"],
            "prob_battere_spy_tetto": E.prob_non_fortuna(m["sharpe"], n_t, m["asimmetria"], m["curtosi"], soglia_annua=ms["sharpe"]),
            "anni_non_positivi": ex["esame"]["anni_non_positivi"], "motivi_esame": ex["esame"]["motivi"], "passa_esame": ex["esame"]["passa_esame_e_confronto"],
            "parte_aggiunta_annua": float(agg.mean() * 252), "parte_aggiunta_composta_annua": annuo(x) - annuo(spy),
            "parte_aggiunta_senza_debito_annua": float((agg + d["interessi"]).mean() * 252),
            "titoli_annui": float(d["titoli"].sum() / anni), "interessi_annui": float(d["interessi"].sum() / anni), "costi_annui": float(d["costi"].sum() / anni),
            "deriva_spy_annua": float(d["deriva"].sum() / anni),
            "t_differenza": float(dif.mean() / dif.std() * np.sqrt(min(max(3, round(len(dif) * r_dif)), len(dif)))),
            "giorni_calendario_a_debito_anno": float(d["giorni_debito"].sum() / anni), "leva_max": float(d["leva"].max()),
            "notti_sopra_2": int((d["leva"] > 2.0 + 1e-9).sum()), "per_anno": per_anno}


def pareggio(var, cal, r, ini, fin) -> float:
    """Tasso del debito a cui il conto rende quanto lo SPY (composto)."""
    def diff(t):
        d = taglia_periodo(simula(var, cal, r, tasso=t), ini, fin)
        return annuo(d["x"]) - annuo(d["spy"])
    lo, hi = -0.10, 0.60
    if diff(lo) < 0 or diff(hi) > 0:
        return float("nan")
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if diff(mid) > 0 else (lo, mid)
    return float(mid)


def prezzi_1540(cal) -> dict:
    d = leggi(DATI / "alpaca_1540.csv").reset_index()
    d["data"] = pd.to_datetime(d["data"])
    pos = {g: i for i, g in enumerate(cal)}
    chiusure = {s: leggi(DATI / f"alpaca_{s}_raw.csv")["Close"] for s in COSTO}
    return {(pos[g], s): p / chiusure[s][g] for g, s, p in zip(d["data"], d["simbolo"], d["prezzo"]) if g in pos}


def registra(riga: dict) -> None:
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c or '?'} (codice della prova non committato)"


def base_riga(v) -> dict:
    par = dict(zip(("titolo", "peso_spy", "peso_titolo", "giorni_finestra", "spostamento"), VAR[v]), debito=DEBITO, sec=SEC,
               costo_spy=COSTO["SPY"], costo_titolo=COSTO[VAR[v][0]])
    return {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 153, "variante": v, "parametri": json.dumps(par),
            "impronta_parametri": hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10], "scala_di_tempo": SCALA,
            "commit": commit(), "seme": "nessuno"}


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    cal, r, c, _ = carica()
    ris, serie, errori = {}, {}, {}
    for v in VAR:
        try:
            d = simula(v, cal, r)
            vault.controlla_serie(d, prova=153)
            serie[v] = d
            ris[v] = {nome: misura(taglia_periodo(d, *p), c) for nome, p in PERIODI.items()}
            ris[v]["discesa_marzo_2020"] = [discesa(taglia_periodo(d, "2020-01-01", "2020-04-30")[k]) for k in ("x", "spy")]
            ris[v]["discesa_2022"] = [discesa(taglia_periodo(d, "2022-01-01", "2022-12-31")[k]) for k in ("x", "spy")]
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
        m, q = (ris[v]["2016_2024"], ris[v]["2003_2015"]) if v in ris else (None, None)
        if not registrare:
            continue
        riga = base_riga(v)
        if m is None:
            registra({**riga, "esito": "FALLITA", "note": errori[v][:300]})
            continue
        esito = "controllo (non si giudica)" if v == "V6" else ("passa esame" if m["passa_esame"] else "non passa esame") + (", passa criterio" if m["criterio"] else ", non passa criterio")
        f4 = lambda z: f"{z:.4f}"
        registra({**riga, "giorni": m["giorni"], "operazioni": m["ordini"], "annuo_conto": f4(m["annuo_conto"]), "annuo_spy": f4(m["annuo_spy"]),
                  "discesa_conto": f4(m["discesa_conto"]), "discesa_spy": f4(m["discesa_spy"]), "sharpe_oltre_contanti": f4(m["sharpe"]),
                  "t_robusto": f4(m["t_robusto"]), "t_tetto": f4(m["t_tetto"]), "prob_battere_spy": f4(m["prob_battere_spy"]),
                  "parte_aggiunta_annua_2016_2024": f4(m["parte_aggiunta_annua"]), "parte_aggiunta_annua_2003_2015": f4(q["parte_aggiunta_annua"]),
                  "costi_annui": f4(m["costi_annui"]), "interessi_annui": f4(m["interessi_annui"]),
                  "anni_non_positivi": ",".join(map(str, m["anni_non_positivi"])), "esito": esito, "note": "; ".join(m["motivi_esame"])})
    # ------------------------------------------------ accanto, senza giudicare
    acc = {}
    ora = prezzi_1540(cal)
    for v in ("V1", "V2", "V5", "V6"):
        d = taglia_periodo(simula(v, cal, r, ora=ora), *PERIODI["2016_2024"])
        acc[f"{v}_ore_1540"] = {**misura(d, c), "ordini_senza_prezzo": int(d["senza_prezzo"].sum())}
    for v in ("V3", "V4"):
        for nome, p in PERIODI.items():
            acc[f"{v}_tyd_0,10_{nome}"] = misura(taglia_periodo(simula(v, cal, r, costo={**COSTO, "TYD": 0.001}), *p), c)
    for nome, p in PERIODI.items():
        acc[f"V1_taglio_a_2_{nome}"] = misura(taglia_periodo(simula("V1", cal, r, taglio=True), *p), c)
        acc[f"pareggio_{nome}"] = {v: pareggio(v, cal, r, *p) for v in VAR}
    out = pd.DataFrame({f"{v}_sul_conto": d["x"] for v, d in serie.items()})
    out["SPY"] = serie["V1"]["spy"]
    out["contanti"] = c.reindex(out.index)
    vault.controlla_serie(out, prova=153)
    out.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    v1, v6 = ris["V1"], ris["V6"]
    lettura = {"V1_passa_criterio_2016_2024": v1["2016_2024"]["criterio"],
               "V1_parte_aggiunta_positiva_2003_2015": bool(v1["2003_2015"]["parte_aggiunta_annua"] > 0),
               "V1_parte_aggiunta_composta_positiva_2003_2015": bool(v1["2003_2015"]["parte_aggiunta_composta_annua"] > 0),
               "V6_non_guadagna_2016_2024": bool(v6["2016_2024"]["parte_aggiunta_annua"] <= 0)}
    lettura["interessante"] = bool(lettura["V1_passa_criterio_2016_2024"] and lettura["V1_parte_aggiunta_positiva_2003_2015"] and lettura["V6_non_guadagna_2016_2024"])
    (RIS / "misure.json").write_text(json.dumps({"risultati": ris, "accanto": acc, "lettura": lettura, "errori": errori}, indent=1, ensure_ascii=False), encoding="utf-8")
    for v, x in ris.items():
        m, q = x["2016_2024"], x["2003_2015"]
        print(f"{v}: conto {m['annuo_conto']*100:.2f}% spy {m['annuo_spy']*100:.2f}% dd {m['discesa_conto']*100:.1f}/{m['discesa_spy']*100:.1f} sh {m['sharpe']:.2f}/{m['sharpe_spy']:.2f} "
              f"t {m['t_robusto']:.2f}/{m['t_tetto']:.2f} pSPY {m['prob_battere_spy']:.2f} agg {m['parte_aggiunta_annua']*100:.2f} ({q['parte_aggiunta_annua']*100:.2f}) neg {m['anni_non_positivi']} crit {m['criterio']}")
    print("lettura", lettura)
    print("errori", errori)


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
