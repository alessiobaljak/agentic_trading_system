"""Prova 64: fondi tematici nuovi venduti allo scoperto, coperti con QQQ o SPY. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_064.prova --controllo   # solo date: campione, lanci, posti; NESSUN rendimento (scrive risultati/controllo_dati.md)
    python3 -m stock.ricerca.prova_064.prova               # 6 varianti, registrate in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_064.prova --prova       # senza registrare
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
from stock.ricerca.prova_064 import campione, scarica

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
COMMIT_REGOLE = "386da2f"
FINE = vault.FINE_SVILUPPO
INIZIO_DATI = pd.Timestamp("2016-01-04")          # primo giorno dei prezzi Alpaca (le regole dicevano 2015: VERIFICA.md 1)
LANCIO_DOPO = pd.Timestamp("2016-01-11")          # = «dopo l'11 gennaio» spostato di un anno con i dati (VERIFICA.md 1)
LANCIO_PRIMA = pd.Timestamp("2023-12-31")
PESO = 0.05
SALTO_MAX = 50.0
MAX_POS = 20
COMM_FONDO, COMM_INDICE, TASSA_SEC = 0.0005, 0.0001, 0.0000206
SCARTO_BASE, SCARTO_ALTO = 0.0010, 0.0020
PRESTITO_BASE, PRESTITO_ALTO = 0.03, 0.06
BASE_PRESTITO, BASE_TASSO = 365.0, 360.0
BETA_MIN, BETA_MAX = 0.5, 2.0
N_PROVE = 9                                       # 6 + le 3 famiglie vicine (7, 43, 58), VERIFICA.md 9
N_ALTRI = {"6 (solo le varianti)": 6, "6+60 (tutte le etichette di famiglia del registro)": 66}
SCALA = "eventi: una entrata e una uscita per fondo (entrata al giorno S dopo il primo prezzo, uscita dopo H giorni di borsa); conto sui giorni di borsa (252)"

VARIANTI = {
    1: {"nome": "V1_H252_QQQ", "S": 22, "H": 252, "indice": "QQQ", "beta": False},
    2: {"nome": "V2_H252_SPY", "S": 22, "H": 252, "indice": "SPY", "beta": False},
    3: {"nome": "V3_H126_QQQ", "S": 22, "H": 126, "indice": "QQQ", "beta": False},
    4: {"nome": "V4_H504_QQQ", "S": 22, "H": 504, "indice": "QQQ", "beta": False},
    5: {"nome": "V5_H252_QQQ_beta", "S": 22, "H": 252, "indice": "QQQ", "beta": True},
    6: {"nome": "V6_H252_QQQ_S63", "S": 63, "H": 252, "indice": "QQQ", "beta": False},
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "ordini",
           "sharpe", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto", "prob_senza_sconto", "prob_battere_paniere",
           "sharpe_paniere", "anni_non_positivi", "costo_medio_per_posizione", "sharpe_scarto020", "sharpe_prestito6", "n_fondi", "n_usciti", "esito", "note"]


# ------------------------------------------------------------------ dati
def calendario() -> pd.DatetimeIndex:
    s = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    return s.index[s.index >= INIZIO_DATI]


def indice(nome: str, cal: pd.DatetimeIndex) -> dict:
    d = vault.taglia(pd.read_csv(DATI / f"{nome}.csv", index_col=0, parse_dates=True)).sort_index()
    vault.controlla_serie(d)
    d = d.reindex(cal)
    return {"O": (d["Open"] * d["Adj Close"] / d["Close"]).to_numpy(float), "C": d["Adj Close"].to_numpy(float)}


def tasso(nome: str, cal: pd.DatetimeIndex) -> np.ndarray:
    d = vault.taglia(pd.read_csv(DATI / f"p61_fred_{nome}.csv", index_col=0, parse_dates=True)).sort_index()
    vault.controlla_serie(d)
    s = pd.to_numeric(d[nome], errors="coerce")
    return (s.reindex(s.index.union(cal)).ffill().reindex(cal) / 100.0).to_numpy(float)


def campione_fondi() -> tuple[pd.DataFrame, dict]:
    """Il campione con il suo cammino: una riga per simbolo (con data di lancio e uscita), scartati e motivi. Solo date, nessun rendimento."""
    el = scarica.elenco()
    c = campione.scegli(el)
    pr = scarica.prezzi([])
    g = pr.groupby("simbolo")["ora"].agg(primo="min", ultimo="max", barre="count")
    doppi = set(c.loc[c["simbolo"].duplicated(keep=False), "simbolo"])        # simbolo che compare attivo e uscito: titolo riusato, dati ambigui
    c = c.drop_duplicates("simbolo", keep="first").set_index("simbolo").join(g)
    # errore evidente dei dati (VERIFICA.md 17): un salto di prezzo oltre 50 volte da un giorno all'altro (barre senza scambi con prezzi di un altro titolo)
    pr = pr.sort_values(["simbolo", "ora"])
    rap = pr["Close"] / pr.groupby("simbolo")["Close"].shift(1)
    salto = set(pr.loc[(rap > SALTO_MAX) | (rap < 1 / SALTO_MAX), "simbolo"])
    motivo = []
    for s, r in c.iterrows():
        if s in doppi:
            motivo.append("simbolo riusato (attivo e uscito)")
        elif pd.isna(r["primo"]):
            motivo.append("senza prezzi fino al 31/12/2024" + (" (fondo uscito)" if r["stato"] == "inactive" else " (nato dopo o senza barre)"))
        elif s in salto:
            motivo.append("errore dei dati: salto di prezzo oltre 50 volte in un giorno")
        elif r["primo"] <= LANCIO_DOPO:
            motivo.append("nato prima dei dati (primo giorno " + str(r["primo"].date()) + ")")
        elif r["primo"] >= LANCIO_PRIMA:
            motivo.append("lancio dopo il 31/12/2023")
        else:
            motivo.append("")
    c["scartato"] = motivo
    return c.reset_index(), {"doppi": sorted(doppi)}


def percorsi(c: pd.DataFrame, cal: pd.DatetimeIndex) -> list[dict]:
    """Per ogni fondo tenuto: indice del lancio, ultimo giorno con barra, serie Open e Close sul calendario (Close riportata avanti nei buchi)."""
    pr = scarica.prezzi([])
    pr = pr[pr["simbolo"].isin(set(c.loc[c["scartato"] == "", "simbolo"]))]
    out = []
    for s, g in pr.groupby("simbolo"):
        g = g.drop_duplicates("ora").set_index("ora").sort_index()
        g = g[(g["Open"] > 0) & (g["Close"] > 0)]
        g = g[g.index.isin(cal)]
        if len(g) < 2:
            continue
        o = g["Open"].reindex(cal); cl = g["Close"].reindex(cal)
        barra = o.notna().to_numpy()
        clf = cl.ffill()
        of = o.fillna(clf.shift(1))
        L = int(cal.get_loc(g.index[0])); U = int(cal.get_loc(g.index[-1]))
        clf = clf.to_numpy(float); of = of.to_numpy(float)
        out.append({"simbolo": s, "L": L, "U": U, "barra": barra, "O": of, "C": clf})
    return sorted(out, key=lambda f: (f["L"], f["simbolo"]))


# ------------------------------------------------------------------ piano delle posizioni (solo date)
def piano(v: int, fondi: list[dict], n_cal: int) -> tuple[list[dict], dict]:
    p = VARIANTI[v]
    S, H = p["S"], p["H"]
    pos, saltati_pieno, senza_entrata = [], 0, 0
    for f in fondi:
        E0 = f["L"] + S
        if E0 >= n_cal:
            senza_entrata += 1; continue
        E_ = E0
        while E_ <= f["U"] and not f["barra"][E_]:
            E_ += 1
        if E_ > f["U"]:
            senza_entrata += 1; continue
        X = f["L"] + S + H
        if X <= f["U"] and X < n_cal:
            modo, X_ = "apertura", X
        elif f["U"] >= n_cal - 20:
            modo, X_ = "fine_periodo", min(f["U"], n_cal - 1)           # il periodo di sviluppo finisce prima della tenuta
        else:
            modo, X_ = "uscito", f["U"]                                  # ultimo prezzo del fondo uscito
        if modo == "apertura" and X_ <= E_:
            senza_entrata += 1; continue
        pos.append({"f": f, "E": E_, "X": X_, "modo": modo, "L": f["L"]})
    pos.sort(key=lambda q: (q["E"], q["L"], q["f"]["simbolo"]))
    tenute = []
    for q in pos:
        # posto libero: l'altro esce all'apertura di X (libero da X in poi) oppure alla chiusura di X (libero da X+1)
        aperte = [a for a in tenute if (a["E"] <= q["E"]) and ((a["X"] > q["E"]) if a["modo"] == "apertura" else (a["X"] >= q["E"]))]
        if len(aperte) >= MAX_POS:
            saltati_pieno += 1; q["saltato"] = True
        else:
            q["saltato"] = False; tenute.append(q)
    return tenute, {"saltati_posti_pieni": saltati_pieno, "senza_entrata": senza_entrata, "tenuti": len(tenute)}


def max_contemporanee(tenute: list[dict], n_cal: int) -> int:
    n = np.zeros(n_cal + 1, int)
    for q in tenute:
        fin = q["X"] if q["modo"] == "apertura" else q["X"] + 1
        n[q["E"]:fin] += 1
    return int(n.max())


# ------------------------------------------------------------------ il conto giornaliero
def beta_di(q: dict, S: int, qqq: dict) -> float:
    a = np.diff(q["f"]["C"][q["L"]:q["L"] + S]) / q["f"]["C"][q["L"]:q["L"] + S - 1]
    b = np.diff(qqq["C"][q["L"]:q["L"] + S]) / qqq["C"][q["L"]:q["L"] + S - 1]
    vb = np.var(b, ddof=1)
    return float(np.clip(np.cov(a, b)[0, 1] / vb, BETA_MIN, BETA_MAX)) if vb > 0 else 1.0


def simula(v: int, tenute: list[dict], cal: pd.DatetimeIndex, idx: dict, dtb3: np.ndarray, modo: str = "corto", scarto: float = SCARTO_BASE,
           prestito: float = PRESTITO_BASE) -> pd.DataFrame:
    """modo 'corto': corto del fondo + lungo dell'indice. modo 'tenuto': solo il fondo comprato (confronto). Equity partendo da 1."""
    p = VARIANTI[v]
    ind = idx[p["indice"]]
    n = len(cal)
    giorni_cal = np.r_[0, np.diff(cal.values).astype("timedelta64[D]").astype(int)]
    if not tenute:
        raise ValueError("nessuna posizione")
    t0 = min(q["E"] for q in tenute)
    for q in tenute:
        q["rapporto"] = beta_di(q, p["S"], idx["QQQ"]) if (p["beta"] and modo == "corto") else 1.0
    per_entrata, per_uscita = {}, {}
    for q in tenute:
        per_entrata.setdefault(q["E"], []).append(q)
    eq = 1.0
    righe = []
    aperte = []
    for t in range(t0, n):
        pnl = costo = prest = 0.0
        eq_prec = eq
        # interessi sui contanti e costo del prestito: sulle posizioni tenute alla chiusura prima
        lunghe = sum(a["Nq"] for a in aperte) if modo == "corto" else sum(a["N"] for a in aperte)
        contanti = max(0.0, eq_prec - lunghe)
        interessi = contanti * dtb3[t - 1] * giorni_cal[t] / BASE_TASSO if t > t0 else 0.0
        if modo == "corto":
            prest = sum(a["N"] for a in aperte) * prestito * giorni_cal[t] / BASE_PRESTITO
        nuove = per_entrata.get(t, [])
        for a in aperte + nuove:
            f, X = a["f"], a["X"]
            nuova = a in nuove
            if nuova:
                a["N"] = PESO * eq_prec
                a["Nf"] = a["N"] / f["O"][t]                       # quote del fondo
                a["Nq"] = a["N"] * a["rapporto"] if modo == "corto" else 0.0
                a["qq"] = a["Nq"] / ind["O"][t] if modo == "corto" else 0.0
            sf = f["O"][t] if nuova else f["C"][t - 1]
            esci_apertura = (a["modo"] == "apertura" and t == X)
            ef = f["O"][t] if esci_apertura else f["C"][t]
            if modo == "corto":
                sq = ind["O"][t] if nuova else ind["C"][t - 1]
                eq_ = ind["O"][t] if esci_apertura else ind["C"][t]
                pnl += -a["Nf"] * (ef - sf) + a["qq"] * (eq_ - sq)
            else:
                pnl += a["Nf"] * (ef - sf)
            if nuova:
                costo += a["N"] * (COMM_FONDO + scarto) + (a["N"] * TASSA_SEC if modo == "corto" else 0.0)
                if modo == "corto":
                    costo += a["Nq"] * COMM_INDICE
            if t == X:
                vf = a["Nf"] * ef
                costo += vf * (COMM_FONDO + scarto) + (vf * TASSA_SEC if modo == "tenuto" else 0.0)
                if modo == "corto":
                    vq = a["qq"] * eq_
                    costo += vq * (COMM_INDICE + TASSA_SEC)
        aperte = [a for a in aperte + nuove if t < a["X"]]
        x = (pnl - costo - prest) / eq_prec + interessi / eq_prec
        eq = eq_prec * (1 + x)
        righe.append((cal[t], x, pnl / eq_prec, costo / eq_prec, prest / eq_prec, interessi / eq_prec, len(aperte)))
    df = pd.DataFrame(righe, columns=["data", "netto", "lordo", "costo", "prestito", "interessi", "posizioni"]).set_index("data")
    return df


# ------------------------------------------------------------------ esame
def anni_stat(tenute: list[dict], cal: pd.DatetimeIndex) -> dict:
    out = {}
    for y in range(2016, 2025):
        out[y] = sum(1 for q in tenute if cal[q["E"]].year <= y <= cal[q["X"]].year)
    return out


def media_252(tenute: list[dict], S: int) -> dict:
    r = []
    for q in tenute:
        f = q["f"]; E_ = q["E"]; X = min(f["L"] + S + 252, f["U"])
        if X > E_:
            r.append(f["C"][X] / f["O"][E_] - 1)
    return {"media": float(np.mean(r)), "mediana": float(np.median(r)), "n": len(r)} if r else {"media": float("nan"), "mediana": float("nan"), "n": 0}


def valuta(v: int, sim: pd.DataFrame, paniere: pd.Series, qqq_ret: pd.Series, tutti: list, v_lista: list, tenute: list, cal, extra: dict, info: dict) -> dict:
    x = sim["netto"]
    ex = E.esame(x, paniere)
    m, iv, cs = ex["misure"], ex["in_vigore"], ex["confronto_spy"]
    sr_prove = v_lista if len(v_lista) >= 2 else [g["sharpe"] for g in tutti]
    pN = C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, N_PROVE)
    pAlt = {k: C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, n) for k, n in N_ALTRI.items()}
    neg = ex["esame"]["anni_non_positivi"]
    batte = cs["probabilita_di_battere_lo_spy"] >= E.SOGLIA_PROBABILITA
    motivi = []
    if not m["annuo_somma"] > 0: motivi.append("netto non positivo")
    if neg: motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T: motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if pN < E.SOGLIA_PROBABILITA: motivi.append(f"probabilita' con sconto N={N_PROVE} {pN:.2f} sotto 0,80")
    if not batte: motivi.append(f"non batte il paniere comprato (probabilita' {cs['probabilita_di_battere_lo_spy']:.2f})")
    ap = anni_stat(tenute, cal)
    anni_pochi = [a for a, k in ap.items() if k < 3]
    q_ = qqq_ret.reindex(x.index)
    comp = ex["per_anno_composto"]
    return {"variante": v, **VARIANTI[v], "giorni": len(x), "inizio": str(x.index[0].date()), "fine": str(x.index[-1].date()),
            "n_fondi_usati": len(tenute), "n_usciti_prima": sum(1 for q in tenute if q["modo"] == "uscito"),
            "n_troncati_a_fine_periodo": sum(1 for q in tenute if q["modo"] == "fine_periodo"), **info,
            "sharpe": m["sharpe"], "annuo_somma": m["annuo_somma"], "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"], "volatilita": m["volatilita"],
            "t_robusto": iv["t_robusto"], "t_semplice": iv["t_semplice"], "giorni_efficaci": iv["giorni_efficaci"], "settimane_efficaci": iv["giorni_efficaci"] / 5.0,
            "prob_senza_sconto": iv["probabilita"], "prob_sconto": pN, "prob_altri_N": pAlt, "soglia_sharpe_sconto": C.soglia_sharpe(sr_prove, N_PROVE), "n_in_v": len(v_lista),
            "prob_battere_paniere": cs["probabilita_di_battere_lo_spy"], "sharpe_paniere": cs["misure"]["sharpe"], "annuo_composto_paniere": cs["misure"]["annuo_composto"],
            "discesa_paniere": cs["misure"]["discesa_max"], "sharpe_piu_alto_del_paniere": bool(cs["sharpe_piu_alto"]),
            "sharpe_qqq_tenuto": E.sharpe(q_), "annuo_composto_qqq_tenuto": float((1 + q_).prod() ** (252 / len(q_)) - 1),
            "t_controllo_65": ex["controllo_65_ritardi"]["t_robusto"], "per_anno_somma": ex["per_anno"], "per_anno_composto": comp,
            "paniere_per_anno_composto": {int(a): float((1 + g).prod() - 1) for a, g in paniere.reindex(x.index).groupby(x.index.year)},
            "rendimento_2018": comp.get(2018), "rendimento_2020": comp.get(2020), "rendimento_2021": comp.get(2021), "rendimento_2022": comp.get(2022),
            "anni_non_positivi": neg, "posizioni_per_anno": ap, "anni_con_meno_di_3_posizioni": anni_pochi, "anni_con_almeno_3": sum(1 for k in ap.values() if k >= 3),
            "rendimento_fondi_252": extra, "costo_totale_per_posizione": float(sim["costo"].sum() / max(len(tenute), 1)),
            "costo_prestito_annuo": float(sim["prestito"].sum() / (len(x) / 252)), "costo_annuo": float(sim["costo"].sum() / (len(x) / 252)),
            "motivi": motivi, "passa": not motivi}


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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 64, "variante": par["nome"], "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    f = lambda x: "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)
    vals = {k: f(r[k]) for k in ("giorni", "sharpe", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto", "prob_senza_sconto",
                                 "prob_battere_paniere", "sharpe_paniere", "sharpe_scarto020", "sharpe_prestito6")}
    vals["ordini"] = r["n_fondi_usati"]; vals["n_fondi"] = r["n_fondi_usati"]; vals["n_usciti"] = r["n_usciti_prima"]
    vals["costo_medio_per_posizione"] = f(r["costo_totale_per_posizione"])
    return {**base, **vals, "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"])),
            "esito": "passa esame" if r["passa"] else "non promettente",
            "note": f"prob_sconto con N={N_PROVE}; ordini = fondi usati; costo_medio = costo totale / posizioni (quota di capitale); " + "; ".join(r["motivi"])}


# ------------------------------------------------------------------ controllo dei dati (solo date) e corsa
def preparazione():
    cal = calendario()
    c, extra = campione_fondi()
    fondi = percorsi(c, cal)
    idx = {"QQQ": indice("QQQ", cal), "SPY": indice("SPY", cal)}
    return cal, c, extra, fondi, idx


def controllo() -> None:
    RIS.mkdir(exist_ok=True)
    cal, c, extra, fondi, idx = preparazione()
    t = c.copy()
    t["lancio"] = t["primo"].dt.date; t["ultimo_prezzo"] = t["ultimo"].dt.date
    t[["simbolo", "borsa", "stato", "nome", "lancio", "ultimo_prezzo", "barre", "scartato"]].to_csv(RIS / "campione_elenco.csv", index=False)
    righe = ["# Prova 64: controllo dei dati (solo date, nessun rendimento)", "",
             f"Campione per nome: {len(c)} simboli distinti ({int((c['stato'] == 'active').sum())} attivi, {int((c['stato'] == 'inactive').sum())} usciti); elenco intero in `campione_elenco.csv`.",
             "Scartati per motivo:"]
    for k, n in c["scartato"].replace("", "TENUTO").value_counts().items():
        righe.append(f"* {k}: {n}")
    tenuti = c[c["scartato"] == ""]
    righe += ["", f"Tenuti: {len(tenuti)} fondi ({int((tenuti['stato'] == 'inactive').sum())} usciti dall'elenco, {int((tenuti['stato'] == 'active').sum())} attivi).",
              "Lanci per anno: " + str(tenuti["primo"].dt.year.value_counts().sort_index().to_dict()),
              "Fondi usciti del campione per nome senza prezzi: " + str(int(((c["stato"] == "inactive") & c["primo"].isna()).sum())) + f" su {int((c['stato'] == 'inactive').sum())}",
              "Simboli riusati (attivo e uscito), esclusi: " + ", ".join(extra["doppi"]), "", "Posizioni per variante (solo date):"]
    for v in VARIANTI:
        ten, info = piano(v, fondi, len(cal))
        righe.append(f"* V{v}: tenute {info['tenuti']}, senza entrata {info['senza_entrata']}, saltate per posti pieni {info['saltati_posti_pieni']}, "
                     f"massimo insieme {max_contemporanee(ten, len(cal))}, uscite per fondo uscito {sum(1 for q in ten if q['modo'] == 'uscito')}, troncate a fine 2024 {sum(1 for q in ten if q['modo'] == 'fine_periodo')}")
    (RIS / "controllo_dati.md").write_text("\n".join(righe) + "\n", encoding="utf-8")
    print("\n".join(righe))


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    cal, c, extra, fondi, idx = preparazione()
    dtb3 = tasso("DTB3", cal)
    qqq_ret = pd.Series(idx["QQQ"]["C"], index=cal).pct_change().dropna()
    sim, par, falliti, piani = {}, {}, {}, {}
    for v in VARIANTI:
        try:
            ten, info = piano(v, fondi, len(cal))
            piani[v] = (ten, info)
            base = simula(v, ten, cal, idx, dtb3)
            tenuto = simula(v, ten, cal, idx, dtb3, modo="tenuto")
            a = simula(v, ten, cal, idx, dtb3, scarto=SCARTO_ALTO)
            b = simula(v, ten, cal, idx, dtb3, prestito=PRESTITO_ALTO)
            vault.controlla_serie(base)
            sim[v] = base; par[v] = {"tenuto": tenuto, "scarto020": a, "prestito6": b}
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
                r = valuta(v, sim[v], par[v]["tenuto"]["netto"], qqq_ret, tutti, v_lista, ten, cal, media_252(ten, VARIANTI[v]["S"]), info)
                r["sharpe_scarto020"] = E.sharpe(par[v]["scarto020"]["netto"]); r["sharpe_prestito6"] = E.sharpe(par[v]["prestito6"]["netto"])
                r["annuo_composto_scarto020"] = E.misure(par[v]["scarto020"]["netto"])["annuo_composto"]
                r["annuo_composto_prestito6"] = E.misure(par[v]["prestito6"]["netto"])["annuo_composto"]
                r["massimo_insieme"] = max_contemporanee(ten, len(cal))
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
    ok = [v for v in sim if v not in falliti]
    (RIS / "varianti.json").write_text(json.dumps({"varianti": out, "gruppi_per_correlazione": len(gr)}, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    d = pd.DataFrame({f"V{v}": sim[v]["netto"] for v in ok} | {f"paniere_V{v}": par[v]["tenuto"]["netto"] for v in ok})
    d.to_csv(RIS / "rendimenti_giornalieri.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    print("falliti", list(falliti), "gruppi", len(gr))
    for r in out:
        if "errore" in r:
            print(r["variante"], r["errore"][:100]); continue
        print(f"{r['nome']}: fondi {r['n_fondi_usati']} sh {r['sharpe']:.2f} (paniere {r['sharpe_paniere']:.2f}) ann.comp {r['annuo_composto']*100:.1f}% t {r['t_robusto']:.2f} "
              f"pN {r['prob_sconto']:.2f} vsPaniere {r['prob_battere_paniere']:.2f} anni neg {r['anni_non_positivi']} dd {r['discesa_max']*100:.0f}% -> {'PASSA' if r['passa'] else 'no'}")
    return out


if __name__ == "__main__":
    if "--controllo" in sys.argv:
        controllo()
    else:
        principale(registrare="--prova" not in sys.argv)
