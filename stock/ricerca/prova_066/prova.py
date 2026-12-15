"""Prova 66: le societa' comprate per contanti: titolo «inchiodato» dopo il salto, tenuto. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_066.prova --controllo   # solo eventi e date (nessun rendimento di strategia): scrive risultati/controllo_dati.md
    python3 -m stock.ricerca.prova_066.prova               # 6 varianti, registrate in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_066.prova --prova       # senza registrare
Nessun caso casuale: nessun seme. Dati fino al 31/12/2024 (vault).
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
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_066 import scarica

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
COMMIT_REGOLE = "960114b"
INIZIO = pd.Timestamp("2016-01-04")
PESO, MAX_POS = 0.05, 20
COMM, SCARTO, SCARTO_ALTO = 0.0005, 0.0002, 0.0010
COMM_SPY, SCARTO_SPY = 0.0001, 0.0001          # solo il confronto con lo SPY (VERIFICA.md 12)
BASE_TASSO = 360.0
MIN_STORIA, FINESTRA_VUOTI, MAX_VUOTO = 60, 252, 20
SOGLIA_SPLIT = 0.01                              # cambio relativo del rapporto raw/aggiustato (VERIFICA.md 3)
STOP = 0.85
N_PROVE = 9
N_ALTRI = {"6 (solo le varianti)": 6, "71 (6 + 65 prove del registro)": 71}
SCALA = "eventi: decisione alla chiusura di D+5, ordine all'apertura di D+6, tenuta H giorni di borsa; conto sui giorni di borsa (252)"
INCH = {"base": (0.010, 0.020, 0.025), "largo": (0.020, 0.040, 0.050)}   # rendimento giornaliero, (Massimo-Minimo)/Chiusura, totale D..D+5

VARIANTI = {
    1: {"nome": "V1_15_H126", "salto": 0.15, "filtro": "base", "H": 126, "stop": False},
    2: {"nome": "V2_15_H252", "salto": 0.15, "filtro": "base", "H": 252, "stop": False},
    3: {"nome": "V3_15_H126_stop15", "salto": 0.15, "filtro": "base", "H": 126, "stop": True},
    4: {"nome": "V4_15_H126_filtro_largo", "salto": 0.15, "filtro": "largo", "H": 126, "stop": False},
    5: {"nome": "V5_25_H126", "salto": 0.25, "filtro": "base", "H": 126, "stop": False},
    6: {"nome": "V6_controllo_stesso_titolo", "salto": 0.15, "filtro": None, "H": 126, "stop": False},
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "ordini",
           "sharpe", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto", "prob_senza_sconto", "prob_battere_v6", "prob_battere_spy",
           "sharpe_v6", "sharpe_spy_stessa_esposizione", "anni_non_positivi", "costo_medio_per_posizione", "sharpe_scarto010", "n_usciti_borsa", "esito", "note"]


# ------------------------------------------------------------------ dati
def calendario() -> pd.DatetimeIndex:
    s = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    return s.index[s.index >= INIZIO]


def spy(cal: pd.DatetimeIndex) -> dict:
    d = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    vault.controlla_serie(d)
    d = d.reindex(cal)
    return {"O": (d["Open"] * d["Adj Close"] / d["Close"]).to_numpy(float), "C": d["Adj Close"].to_numpy(float)}


def tasso(nome: str, cal: pd.DatetimeIndex) -> np.ndarray:
    d = vault.taglia(pd.read_csv(DATI / f"p61_fred_{nome}.csv", index_col=0, parse_dates=True)).sort_index()
    vault.controlla_serie(d)
    s = pd.to_numeric(d[nome], errors="coerce")
    return (s.reindex(s.index.union(cal)).ffill().reindex(cal) / 100.0).to_numpy(float)


def carica(s: str, cal: pd.DatetimeIndex) -> dict | None:
    """Un simbolo sul calendario: raw (Close, High, Low) e aggiustati (Open, Close), volume. Righe con volume 0 o prezzo non positivo tolte (VERIFICA.md 5)."""
    r = pd.read_csv(scarica.percorso(s, "raw")); a = pd.read_csv(scarica.percorso(s, "all"))
    for d in (r, a):
        d["ora"] = pd.to_datetime(d["ora"].str[:10])
    r = r.set_index("ora"); a = a.set_index("ora")
    r = vault.taglia(r); a = vault.taglia(a)
    primo_volume_0 = bool(len(r) and r["Volume"].iloc[0] <= 0)
    j = r.join(a[["Open", "Close"]], rsuffix="_a", how="inner")
    n_tolte = int(((j["Volume"] <= 0) | (j["Close"] <= 0) | (j["Open_a"] <= 0) | (j["Close_a"] <= 0)).sum())
    j = j[(j["Volume"] > 0) & (j["Close"] > 0) & (j["Open_a"] > 0) & (j["Close_a"] > 0)]
    j = j[j.index.isin(cal)]
    if len(j) < 2:
        return None
    pos = cal.get_indexer(j.index)
    n = len(cal)
    def arr(c):
        x = np.full(n, np.nan); x[pos] = j[c].to_numpy(float); return x
    return {"s": s, "pos": pos, "Cr": arr("Close"), "H": arr("High"), "L": arr("Low"), "V": arr("Volume"), "O": arr("Open_a"), "C": arr("Close_a"),
            "primo_volume_0": primo_volume_0, "righe_tolte": n_tolte}


# ------------------------------------------------------------------ il riconoscimento (solo dati fino a D+5)
def riconosci(sym: dict, i: int, soglia: float) -> dict:
    """Valuta il giorno i come giorno D, usando SOLO i giorni fino a i+5. Restituisce le bandierine; 'motivo' dice dove si ferma."""
    C_, Cr, V, pos = sym["C"], sym["Cr"], sym["V"], sym["pos"]
    esiste = lambda k: 0 <= k < len(C_) and not np.isnan(C_[k])
    if not esiste(i) or not esiste(i - 1):
        return {"motivo": "senza giorno prima"}
    ret = C_[i] / C_[i - 1] - 1
    if not ret >= soglia:
        return {"motivo": "salto sotto soglia", "ret": ret}
    prima = pos[pos < i]
    if len(prima) < MIN_STORIA:
        return {"motivo": "meno di 60 giorni di prezzo prima", "ret": ret}
    mediana = float(np.median(V[prima[-60:]]))
    if not (mediana > 0 and V[i] >= 5 * mediana):
        return {"motivo": "volume sotto 5 volte la mediana", "ret": ret}
    if not Cr[i - 1] >= 3.0:
        return {"motivo": "prezzo prima del salto sotto 3 dollari", "ret": ret}
    if abs((Cr[i] / C_[i]) / (Cr[i - 1] / C_[i - 1]) - 1) > SOGLIA_SPLIT:
        return {"motivo": "frazionamento o dividendo straordinario", "ret": ret}
    # simbolo riusato: vuoti e primo giorno (regola scritta prima)
    fin = prima[prima >= i - FINESTRA_VUOTI]
    if len(fin) > 1 and np.diff(fin).max() > MAX_VUOTO:
        return {"motivo": "simbolo riusato: vuoto oltre 20 giorni nei 252 prima", "ret": ret}
    if sym["primo_volume_0"]:
        return {"motivo": "simbolo riusato: primo giorno senza volume", "ret": ret}
    # prezzo inchiodato
    fl = {}
    finestra = [esiste(i + k) for k in range(1, 6)]
    for nome, (r1, rg, tot) in INCH.items():
        if not all(finestra):
            fl[nome] = False; continue
        c = C_[i:i + 6]
        rr = np.abs(c[1:] / c[:-1] - 1)
        rng = (sym["H"][i + 1:i + 6] - sym["L"][i + 1:i + 6]) / Cr[i + 1:i + 6]
        fl[nome] = bool((rr <= r1).all() and (rng <= rg).all() and abs(c[5] / c[0] - 1) <= tot)
    return {"motivo": "", "ret": ret, "inchiodato": fl, "finestra_completa": all(finestra)}


def tutti_gli_eventi(simboli_dati: list[dict], cal) -> tuple[list[dict], dict]:
    """Tutti i giorni D che passano salto 15% + volume + prezzo + frazionamenti + simbolo riusato, con le bandierine del filtro. Nessun rendimento di strategia."""
    ev, scarti = [], {}
    for sym in simboli_dati:
        C_ = sym["C"]
        pos = sym["pos"]
        ok = pos[1:][(pos[1:] - pos[:-1] == 1)]
        cand = [int(i) for i in ok if C_[i] / C_[i - 1] - 1 >= 0.15]
        for i in cand:
            r = riconosci(sym, i, 0.15)
            if r["motivo"]:
                scarti.setdefault(r["motivo"], []).append((sym["s"], str(cal[i].date())))
                continue
            ev.append({"sym": sym, "simbolo": sym["s"], "D": i, "salto": r["ret"], "inchiodato": r["inchiodato"], "finestra_completa": r["finestra_completa"]})
    return ev, scarti


# ------------------------------------------------------------------ piano delle posizioni (prezzi usati solo per le uscite)
def uscita(sym: dict, E_: int, H: int, stop: bool, n: int) -> tuple[int, str, str]:
    """Giorno e modo d'uscita: ('chiusura'|'apertura', motivo). Solo date e prezzi fino a quel giorno."""
    U = int(sym["pos"][-1])
    X = E_ + H
    prog = X
    fine = n - 1
    uscito_borsa = U < n - 20                                   # ultimo prezzo prima della fine dei dati (come la prova 64)
    limite = min(X, U if uscito_borsa else fine, fine)
    if stop:
        soglia = STOP * sym["O"][E_]
        for t in range(E_, min(limite, n - 1)):
            if not np.isnan(sym["C"][t]) and sym["C"][t] < soglia and t + 1 <= limite:
                return t + 1, "apertura", "stop"
    if X <= fine and (not uscito_borsa or X <= U):
        return X, "chiusura", "tenuta"
    if uscito_borsa and U < X:
        return U, "chiusura", "uscito dalla borsa"
    return min(U, fine), "chiusura", "fine del periodo di sviluppo"


def piano(v: int, eventi: list[dict], n: int) -> tuple[list[dict], dict]:
    p = VARIANTI[v]
    info = {"eventi": 0, "senza_barra_D6": 0, "fine_dati": 0, "simbolo_aperto": 0, "posti_pieni": 0}
    cand = []
    for e in eventi:
        if e["salto"] < p["salto"]:
            continue
        if p["filtro"] and not e["inchiodato"][p["filtro"]]:
            continue
        info["eventi"] += 1
        sym, E_ = e["sym"], e["D"] + 6
        if E_ >= n or np.isnan(sym["O"][E_]) or not e["finestra_completa"]:
            info["senza_barra_D6"] += 1; continue
        if E_ + 20 > n - 1:
            info["fine_dati"] += 1; continue
        X, modo, motivo = uscita(sym, E_, p["H"], p["stop"], n)
        if X <= E_:
            info["fine_dati"] += 1; continue
        cand.append({"sym": sym, "simbolo": e["simbolo"], "D": e["D"], "E": E_, "X": X, "modo": modo, "motivo": motivo, "salto": e["salto"]})
    cand.sort(key=lambda q: (q["E"], q["D"], q["simbolo"]))
    tenute = []
    for q in cand:
        aperte = [a for a in tenute if a["E"] <= q["E"] and ((a["X"] > q["E"]) if a["modo"] == "apertura" else (a["X"] >= q["E"]))]
        if any(a["simbolo"] == q["simbolo"] for a in aperte):
            info["simbolo_aperto"] += 1; continue
        if len(aperte) >= MAX_POS:
            info["posti_pieni"] += 1; continue
        tenute.append(q)
    info["tenute"] = len(tenute)
    return tenute, info


def max_contemporanee(tenute: list[dict], n: int) -> int:
    k = np.zeros(n + 1, int)
    for q in tenute:
        k[q["E"]: (q["X"] if q["modo"] == "apertura" else q["X"] + 1)] += 1
    return int(k.max())


# ------------------------------------------------------------------ il conto giornaliero
def riempi(sym: dict) -> dict:
    """Chiusura riportata avanti nei giorni senza barra e apertura = chiusura di ieri se manca (come la prova 64). Solo per il conto, non per il riconoscimento."""
    if "Cf" not in sym:
        cf = pd.Series(sym["C"]).ffill()
        of = pd.Series(sym["O"]).fillna(cf.shift(1))
        sym["Cf"] = cf.to_numpy(float); sym["Of"] = of.to_numpy(float)
    return sym


def simula(tenute: list[dict], cal, dtb3, strumento: str = "titolo", spy_: dict | None = None, scarto: float = SCARTO) -> pd.DataFrame:
    """strumento 'titolo': le posizioni vere; 'spy': stessi giorni e stessi pesi su SPY. Capitale da 1; nessun prestito (la quota si riduce se non c'e' capitale)."""
    n = len(cal)
    giorni_cal = np.r_[0, np.diff(cal.values).astype("timedelta64[D]").astype(int)]
    comm, scr = (COMM, scarto) if strumento == "titolo" else (COMM_SPY, SCARTO_SPY)
    per_entrata = {}
    for q in tenute:
        per_entrata.setdefault(q["E"], []).append(q)
    eq = 1.0
    aperte, righe = [], []
    for t in range(n):
        eq_prec = eq
        px = (lambda q: {"C": riempi(q["sym"])["Cf"], "O": q["sym"]["Of"]}) if strumento == "titolo" else (lambda q: spy_)
        mv_prec = sum(a["Nq"] * px(a)["C"][t - 1] for a in aperte) if t > 0 else 0.0
        contanti = max(0.0, eq_prec - mv_prec)
        interessi = contanti * dtb3[t - 1] * giorni_cal[t] / BASE_TASSO if t > 0 else 0.0
        pnl = costo = 0.0
        nuove = per_entrata.get(t, [])
        mv_ora = mv_prec
        for a in nuove:
            N = min(PESO * eq_prec, max(0.0, eq_prec - mv_ora))
            a["N_" + strumento] = N
            a["Nq"] = N / px(a)["O"][t]
            mv_ora += N
            if N < PESO * eq_prec - 1e-12:
                a["ridotta"] = True
        for a in aperte + nuove:
            f = px(a)
            nuova = a in nuove
            sf = f["O"][t] if nuova else f["C"][t - 1]
            esci_ap = (a["modo"] == "apertura" and t == a["X"])
            ef = f["O"][t] if esci_ap else f["C"][t]
            pnl += a["Nq"] * (ef - sf)
            if nuova:
                costo += a["Nq"] * f["O"][t] * (comm + scr)
            if t == a["X"]:
                costo += a["Nq"] * ef * (comm + scr)
        aperte = [a for a in aperte + nuove if t < a["X"]]
        x = (pnl - costo + interessi) / eq_prec
        eq = eq_prec * (1 + x)
        mv_fine = sum(a["Nq"] * px(a)["C"][t] for a in aperte)
        righe.append((cal[t], x, pnl / eq_prec, costo / eq_prec, interessi / eq_prec, len(aperte), mv_fine / eq))
    return pd.DataFrame(righe, columns=["data", "netto", "lordo", "costo", "interessi", "posizioni", "esposizione"]).set_index("data")


# ------------------------------------------------------------------ misure per evento
def misure_eventi(tenute: list[dict], cal) -> dict:
    ten = [(q["X"] - q["E"]) for q in tenute]
    falliti = 0
    scarto_usciti = []
    for q in tenute:
        s = riempi(q["sym"])
        c = s["Cf"][q["E"]:q["X"] + 1]
        rr = c[1:] / c[:-1] - 1
        primo = c[0] / s["Of"][q["E"]] - 1
        mn = min(float(np.nanmin(rr)) if len(rr) else 0.0, primo)
        q["salto_peggiore"] = mn
        if mn <= -0.15:
            falliti += 1
        q["rend_posizione"] = float(s["Cf"][q["X"]] / s["Of"][q["E"]] - 1) if q["modo"] == "chiusura" else float(s["Of"][q["X"]] / s["Of"][q["E"]] - 1)
        if q["motivo"] == "uscito dalla borsa":
            scarto_usciti.append(q["rend_posizione"])
    anni = pd.Series([cal[q["E"]].year for q in tenute]).value_counts().sort_index().to_dict() if tenute else {}
    return {"tenuta_media": float(np.mean(ten)) if ten else float("nan"), "quota_falliti": falliti / max(len(tenute), 1), "n_falliti": falliti,
            "n_usciti_borsa": len(scarto_usciti), "scarto_medio_usciti": float(np.mean(scarto_usciti)) if scarto_usciti else float("nan"),
            "rend_medio_posizione": float(np.mean([q["rend_posizione"] for q in tenute])) if tenute else float("nan"),
            "n_stop": sum(1 for q in tenute if q["motivo"] == "stop"), "eventi_per_anno": {int(a): int(k) for a, k in anni.items()}}


# ------------------------------------------------------------------ esame
def sopra_contanti(x: pd.Series, dtb3: pd.Series) -> dict:
    c = dtb3.shift(1).reindex(x.index).fillna(0.0) * np.r_[0, np.diff(x.index.values).astype("timedelta64[D]").astype(int)] / BASE_TASSO
    ecc = x - c
    return {int(a): float((1 + g).prod() - 1) for a, g in ecc.groupby(ecc.index.year)} | {"sharpe": E.sharpe(ecc), "annuo_somma": float(ecc.mean() * 252)}


def valuta(v: int, sim: pd.DataFrame, v6: pd.Series | None, spy_s: pd.Series, spy_idx: pd.Series, dtb3s: pd.Series, tutti, v_lista, tenute, info, cal, scarto010: pd.DataFrame) -> dict:
    x = sim["netto"]
    ex = E.esame(x, spy_s)
    m, iv, cs = ex["misure"], ex["in_vigore"], ex["confronto_spy"]
    sr_prove = v_lista if len(v_lista) >= 2 else [g["sharpe"] for g in tutti]
    pN = C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, N_PROVE)
    pAlt = {k: C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, n) for k, n in N_ALTRI.items()}
    neg = ex["esame"]["anni_non_positivi"]
    comp = ex["per_anno_composto"]
    em = misure_eventi(tenute, cal)
    r = {"variante": v, **VARIANTI[v], "giorni": len(x), "ordini": len(tenute), **info, **em,
         "sharpe": m["sharpe"], "annuo_somma": m["annuo_somma"], "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"], "volatilita": m["volatilita"],
         "t_robusto": iv["t_robusto"], "t_semplice": iv["t_semplice"], "giorni_efficaci": iv["giorni_efficaci"], "t_controllo_65": ex["controllo_65_ritardi"]["t_robusto"],
         "prob_senza_sconto": iv["probabilita"], "prob_sconto": pN, "prob_altri_N": pAlt, "soglia_sharpe_sconto": C.soglia_sharpe(sr_prove, N_PROVE), "n_in_v": len(v_lista),
         "sharpe_spy_stessa_esposizione": cs["misure"]["sharpe"],
         "annuo_composto_spy_esp": cs["misure"]["annuo_composto"], "prob_battere_spy": cs["probabilita_di_battere_lo_spy"],
         "per_anno_composto": comp, "per_anno_somma": ex["per_anno"], "anni_non_positivi": neg,
         "sopra_contanti": sopra_contanti(x, dtb3s), "spy_esp_per_anno": {int(a): float((1 + g).prod() - 1) for a, g in spy_s.reindex(x.index).groupby(x.index.year)},
         "rendimento_2018": comp.get(2018), "rendimento_2020": comp.get(2020), "rendimento_2021": comp.get(2021), "rendimento_2022": comp.get(2022),
         "correlazione_spy": float(np.corrcoef(x.values[1:], spy_idx.reindex(x.index).values[1:])[0, 1]),
         "posizioni_in_media": float(sim["posizioni"].mean()), "massimo_insieme": max_contemporanee(tenute, len(cal)), "esposizione_max": float(sim["esposizione"].max()),
         "posizioni_ridotte_per_capitale": sum(1 for q in tenute if q.get("ridotta")),
         "costo_annuo": float(sim["costo"].sum() / (len(x) / 252)), "costo_medio_per_posizione": float(sim["costo"].sum() / max(len(tenute), 1)),
         "sharpe_scarto010": E.sharpe(scarto010["netto"]), "annuo_composto_scarto010": E.misure(scarto010["netto"])["annuo_composto"],
         "anni_con_meno_di_3_accordi": [a for a in range(2016, 2025) if em["eventi_per_anno"].get(a, 0) < 3]}
    if v6 is not None:
        c6 = E.esame(x, v6)["confronto_spy"]
        r["sharpe_v6"] = c6["misure"]["sharpe"]; r["annuo_composto_v6"] = c6["misure"]["annuo_composto"]; r["prob_battere_v6"] = c6["probabilita_di_battere_lo_spy"]
    else:
        r["sharpe_v6"] = m["sharpe"]; r["annuo_composto_v6"] = m["annuo_composto"]; r["prob_battere_v6"] = None
    motivi = []
    if not m["annuo_somma"] > 0: motivi.append("netto non positivo")
    if neg: motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T: motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if pN < E.SOGLIA_PROBABILITA: motivi.append(f"probabilita' con sconto N={N_PROVE} {pN:.2f} sotto 0,80")
    if v6 is not None and r["prob_battere_v6"] < E.SOGLIA_PROBABILITA: motivi.append(f"non batte la variante 6 (probabilita' {r['prob_battere_v6']:.2f})")
    r["motivi"] = motivi; r["passa"] = not motivi
    r["batte_spy_0_80"] = bool(r["prob_battere_spy"] >= E.SOGLIA_PROBABILITA)
    return r


def impronta(v: dict) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True).encode()).hexdigest()[:10]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def registra(riga: dict) -> None:
    RIS.mkdir(exist_ok=True)
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def riga_da(v: int, r: dict | None, errore: str | None = None) -> dict:
    par = VARIANTI[v]
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 66, "variante": par["nome"], "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    f = lambda x: "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)
    vals = {k: f(r[k]) for k in ("giorni", "ordini", "sharpe", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto", "prob_senza_sconto",
                                 "prob_battere_v6", "prob_battere_spy", "sharpe_v6", "sharpe_spy_stessa_esposizione", "costo_medio_per_posizione", "sharpe_scarto010")}
    vals["n_usciti_borsa"] = r["n_usciti_borsa"]
    return {**base, **vals, "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"])), "esito": "passa esame" if r["passa"] else "non promettente",
            "note": f"CORSA VALIDA: sostituisce le prime 6 righe del file, scritte da una corsa con un errore (giorni senza barra davano NaN, serie vuote); prob_sconto con N={N_PROVE}; ordini = accordi tenuti; costo_medio = costo totale / posizioni (quota di capitale); " + "; ".join(r["motivi"])}


# ------------------------------------------------------------------ preparazione, controllo, corsa
def preparazione():
    cal = calendario()
    dati = [d for d in (carica(s, cal) for s in scarica.simboli()) if d is not None]
    eventi, scarti = tutti_gli_eventi(dati, cal)
    return cal, dati, eventi, scarti


def scrivi_eventi(v: int, tenute: list[dict], cal) -> None:
    righe = [{"simbolo": q["simbolo"], "D": cal[q["D"]].date(), "ingresso": cal[q["E"]].date(), "uscita": cal[q["X"]].date(), "modo_uscita": q["modo"],
              "motivo_uscita": q["motivo"], "salto": round(q["salto"], 4)} for q in tenute]
    pd.DataFrame(righe).to_csv(RIS / f"eventi_v{v}.csv", index=False)


def controllo() -> None:
    RIS.mkdir(exist_ok=True)
    cal, dati, eventi, scarti = preparazione()
    n = len(cal)
    righe = ["# Prova 66: controllo dei dati (eventi e date; nessun rendimento di strategia)", "",
             f"Simboli con raw e all: {len(dati)}; righe con volume 0 o prezzo non positivo tolte: {sum(d['righe_tolte'] for d in dati)}; calendario {cal[0].date()} - {cal[-1].date()} ({n} giorni).",
             f"Eventi con salto >= 15% e volume >= 5 volte la mediana che superano prezzo >= 3 $, frazionamenti e simbolo riusato: {len(eventi)}.",
             "Scartati (per motivo, ogni giorno D con salto >= 15%):"]
    for k, l in sorted(scarti.items(), key=lambda kv: -len(kv[1])):
        righe.append(f"* {k}: {len(l)}" + (" (" + ", ".join(f"{a} {b}" for a, b in l) + ")" if k.startswith("simbolo riusato") else ""))
    righe += ["", f"Di cui con prezzo inchiodato (filtro base): {sum(e['inchiodato']['base'] for e in eventi)}; filtro largo: {sum(e['inchiodato']['largo'] for e in eventi)}; salto >= 25% e base: {sum(e['inchiodato']['base'] and e['salto'] >= 0.25 for e in eventi)}.", "",
              "Posizioni per variante (solo date):"]
    for v in VARIANTI:
        ten, info = piano(v, eventi, n)
        scrivi_eventi(v, ten, cal)
        mot = pd.Series([q["motivo"] for q in ten]).value_counts().to_dict()
        righe.append(f"* V{v}: {info}; massimo insieme {max_contemporanee(ten, n)}; uscite {mot}")
    righe += ["", "Elenco degli eventi di ogni variante (simbolo, D, ingresso, uscita, motivo di uscita): `eventi_v1.csv` ... `eventi_v6.csv`. Elenco della V1:", ""]
    righe += ["simbolo | D | ingresso | uscita | uscita per"]
    v1, _ = piano(1, eventi, n)
    righe += [f"{q['simbolo']} | {cal[q['D']].date()} | {cal[q['E']].date()} | {cal[q['X']].date()} | {q['motivo']}" for q in v1]
    (RIS / "controllo_dati.md").write_text("\n".join(righe) + "\n", encoding="utf-8")
    print("\n".join(righe[:30]))


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    cal, dati, eventi, scarti = preparazione()
    n = len(cal)
    dtb3 = tasso("DTB3", cal)
    spy_ = spy(cal)
    spy_idx = pd.Series(spy_["C"], index=cal).pct_change().fillna(0.0)
    dtb3s = pd.Series(dtb3, index=cal)
    sim, spyserie, scarto010, piani, falliti = {}, {}, {}, {}, {}
    for v in VARIANTI:
        try:
            ten, info = piano(v, eventi, n)
            piani[v] = (ten, info)
            sim[v] = simula(ten, cal, dtb3)
            spyserie[v] = simula(ten, cal, dtb3, "spy", spy_)
            scarto010[v] = simula(ten, cal, dtb3, scarto=SCARTO_ALTO)
            vault.controlla_serie(sim[v])
        except Exception as e:
            falliti[v] = f"{e!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
    tutti = [{"sharpe": E.sharpe(d["netto"]), "giorni": len(d)} for d in sim.values()]
    gr = C.gruppi({f"V{v}": sim[v]["netto"] for v in sim}) if len(sim) > 1 else []
    v_lista = C.v_simmetrica(tutti if len(sim) < 2 else gr) if sim else []
    out = []
    for v in VARIANTI:
        r = None
        if v not in falliti:
            try:
                ten, info = piani[v]
                r = valuta(v, sim[v], sim[6]["netto"] if (v != 6 and 6 in sim) else None, spyserie[v]["netto"], spy_idx, dtb3s, tutti, v_lista, ten, info, cal, scarto010[v])
            except Exception as e:
                falliti[v] = f"{e!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
        if r is None:
            out.append({"variante": v, "errore": falliti[v]})
            if registrare:
                registra(riga_da(v, None, falliti[v]))
            continue
        out.append(r)
        if registrare:
            registra(riga_da(v, r))
    for v in piani:
        scrivi_eventi(v, piani[v][0], cal)
    (RIS / "varianti.json").write_text(json.dumps({"varianti": out, "gruppi_per_correlazione": len(gr)}, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    ok = [v for v in sim if v not in falliti]
    d = pd.DataFrame({f"V{v}": sim[v]["netto"] for v in ok} | {f"spy_esp_V{v}": spyserie[v]["netto"] for v in ok})
    d.to_csv(RIS / "rendimenti_giornalieri.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    print("falliti", list(falliti), "gruppi", len(gr))
    for r in out:
        if "errore" in r:
            print(r["variante"], r["errore"][:100]); continue
        print(f"{r['nome']}: acc {r['ordini']} sh {r['sharpe']:.2f} ann.comp {r['annuo_composto']*100:.1f}% t {r['t_robusto']:.2f} pN {r['prob_sconto']:.2f} "
              f"vsV6 {r['prob_battere_v6']} vsSPY {r['prob_battere_spy']:.2f} anni neg {r['anni_non_positivi']} dd {r['discesa_max']*100:.0f}% -> {'PASSA' if r['passa'] else 'no'}")
    return out


if __name__ == "__main__":
    if "--controllo" in sys.argv:
        controllo()
    else:
        principale(registrare="--prova" not in sys.argv)
