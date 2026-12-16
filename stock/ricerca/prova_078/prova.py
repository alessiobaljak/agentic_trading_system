"""Prova 78: le uscite da S&P 500, MidCap 400 e SmallCap 600 vendute allo scoperto fino al giorno prima dell'entrata in vigore. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_078.prova --controllo   # solo date, simboli, prezzo e volume di ieri: nessun rendimento (scrive risultati/controllo_dati.md)
    python3 -m stock.ricerca.prova_078.prova               # 6 varianti, registrate in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_078.prova --prova       # senza registrare
Nessun caso casuale: nessun seme. Dati fino al 31/12/2024 (vault). Codice della 67 (prezzi, beta, calendario) riusato senza modifiche.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_067 import prova as P67
from stock.ricerca.prova_078 import eventi as V

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
COMMIT_REGOLE = "99409d5"
PESO, MAX_GAMBE = 0.05, 20
COMM, SEC = P67.COMM, P67.SEC
SCARTO_ETF, SCARTO_TITOLI, SCARTO_ALTO = 0.0001, 0.0002, 0.0010
PREST_BASSO, PREST_ALTO = 0.01, 0.10
BASE_PRESTITO, BASE_TASSO = 365.0, 360.0
SPOSTA = 60
N_PROVE = 15                                   # 6 varianti + le 6 della 67 + le famiglie vicine 9, 20 e 32 (una ciascuna)
N_REGISTRATE = 4955                            # righe di tutti i varianti.csv delle prove 1-76 (conto del 16/12/2026, VERIFICA.md)
N_ALTRI = {"6": 6, "75": 75, str(N_REGISTRATE): N_REGISTRATE}
SCALA = "eventi: ordine all'apertura dopo l'annuncio, riacquisto alla chiusura prima dell'entrata in vigore (2-14 giorni di borsa); conto sui giorni di borsa (252)"

VARIANTI = {
    1: {"nome": "V1_uscite_pure_etf", "classi": ("pura400_600",), "ritardo": 1, "uscita": "chiusura", "sposta": 0, "etf": "indice"},
    2: {"nome": "V2_uscite_pure_dopo5", "classi": ("pura400_600",), "ritardo": 1, "uscita": "dopo5", "sposta": 0, "etf": "indice"},
    3: {"nome": "V3_migrazioni_basso", "classi": ("migrazione_basso",), "ritardo": 1, "uscita": "chiusura", "sposta": 0, "etf": "arrivo"},
    4: {"nome": "V4_tutte_spy", "classi": ("pura400_600", "pura500", "migrazione_basso"), "ritardo": 1, "uscita": "chiusura", "sposta": 0, "etf": "spy"},
    5: {"nome": "V5_uscite_pure_un_giorno_dopo", "classi": ("pura400_600",), "ritardo": 2, "uscita": "chiusura", "sposta": 0, "etf": "indice"},
    6: {"nome": "V6_controllo_60_giorni_prima", "classi": ("pura400_600",), "ritardo": 1, "uscita": "chiusura", "sposta": SPOSTA, "etf": "indice"},
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "ordini",
           "sharpe_oltre_contanti", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto15", "prob_N6", "prob_senza_sconto",
           "prob_battere_controllo", "prob_battere_copertura", "anni_non_positivi", "anni_senza_eventi", "costo_medio_per_evento", "lordo_per_evento", "sharpe_scarto010",
           "sharpe_prestito1", "sharpe_prestito10", "n_gambe_saltate", "esito", "note"]


# ------------------------------------------------------------------ classi per variante
def classe_variante(r: pd.Series) -> str:
    if r["classe"] == "pura":
        return "pura500" if r["indice"] == "500" else "pura400_600"
    return r["classe"]


def etf_di(v: int, r: pd.Series) -> str:
    modo = VARIANTI[v]["etf"]
    if modo == "spy":
        return "SPY"
    return V.ETF[r["indice_arrivo"]] if modo == "arrivo" else V.ETF[r["indice"]]


def prestito_di(r: pd.Series) -> float:
    """Indice dove il titolo e' (uscite pure) o dove arriva (migrazioni): 3% per 500 e 400, 5% per 600 (VERIFICA.md)."""
    return V.PRESTITO[r["indice_arrivo"] if r["classe"] == "migrazione_basso" else r["indice"]]


def finestre(v: int, iA: int, iE: int, dopo5: int, n_cal: int) -> tuple[int, int, str]:
    """(ingresso tin, uscita X, modo). L'ordine e' all'apertura del giorno iA + ritardo; il riacquisto alla chiusura di iE - 1 (variante 2: all'apertura del quinto giorno
    dopo E). Variante 6: tutto spostato di 60 giorni di borsa prima, stessi giorni di tenuta."""
    p = VARIANTI[v]
    tin = iA + p["ritardo"]
    modo, X = ("apertura", dopo5) if p["uscita"] == "dopo5" else ("chiusura", iE - 1)
    if X >= n_cal:
        modo, X = "chiusura", n_cal - 1
    return tin - p["sposta"], X - p["sposta"], modo


def beta_fine(v: int, iA: int) -> int:
    """Ultimo giorno dei dati del beta: il giorno A (nessun giorno dopo A); nel controllo spostato, il giorno A spostato."""
    return iA - VARIANTI[v]["sposta"]


# ------------------------------------------------------------------ piano degli eventi (solo date)
def prepara(cal: pd.DatetimeIndex):
    ev = V.costruisci()
    cache = {}
    def get(s):
        if s not in cache:
            cache[s] = P67.titolo(s, cal)
        return cache[s]
    ev["classe_v"] = [classe_variante(r) if r["esito_evento"] == "tenuto" else "" for _, r in ev.iterrows()]
    ev["tit"] = [get(r["esce"]) if r["esito_evento"] == "tenuto" else None for _, r in ev.iterrows()]
    for e in ("SPY", "IJH", "IJR"):
        if e != "SPY":
            cache[e] = P67.titolo(e, cal)
    return ev, cache


def piano(v: int, ev: pd.DataFrame, n_cal: int, hedge: dict, i_inizio: int) -> tuple[list[dict], dict]:
    p = VARIANTI[v]
    info = {"eventi_tenuti_tabella": 0, "senza_titolo": 0, "senza_barra_ingresso": 0, "n_troppo_corto": 0, "prima_del_periodo": 0, "saltati_posti_pieni": 0,
            "troncati_fine_periodo": 0, "uscito_prima": 0}
    pos = []
    for _, r in ev[(ev["esito_evento"] == "tenuto") & ev["classe_v"].isin(p["classi"])].iterrows():
        info["eventi_tenuti_tabella"] += 1
        t = r["tit"]
        if t is None:
            info["senza_titolo"] += 1; continue
        tin, X, modo = finestre(v, int(r["iA"]), int(r["iE"]), int(r["dopo5"]), n_cal)
        if int(r["dopo5"]) >= n_cal and p["uscita"] == "dopo5":
            info["troncati_fine_periodo"] += 1
        if tin < i_inizio:
            info["prima_del_periodo"] += 1; continue
        if tin > X or (modo == "apertura" and tin >= X):
            info["n_troppo_corto"] += 1; continue
        if not t["barra"][tin]:
            info["senza_barra_ingresso"] += 1; continue
        if t["U"] < X:                                  # il titolo smette di avere prezzi prima dell'uscita: chiusura dell'ultimo giorno
            X, modo = t["U"], "chiusura"; info["uscito_prima"] += 1
            if tin > X:
                info["n_troppo_corto"] += 1; continue
        h = hedge[etf_di(v, r)]
        beta = P67.beta_di(t["C"], h["C"], beta_fine(v, int(r["iA"])))
        pos.append({"E": r["E"], "A": r["A"], "indice": r["indice"], "classe": r["classe"], "arrivo": r["indice_arrivo"], "esce": r["esce"], "tu": t, "hedge": h, "etf": etf_di(v, r),
                    "iA": int(r["iA"]), "tin": tin, "X": X, "modo": modo, "beta": beta, "gambe": 1, "prestito": prestito_di(r), "n": int(r["n"]), "nome": r["esce"]})
    pos.sort(key=lambda q: (q["tin"], q["E"], q["esce"]))
    tenute = []
    for q in pos:
        aperte = [a for a in tenute if a["tin"] <= q["tin"] and ((a["X"] > q["tin"]) if a["modo"] == "apertura" else (a["X"] >= q["tin"]))]
        if sum(a["gambe"] for a in aperte) + q["gambe"] > MAX_GAMBE:
            info["saltati_posti_pieni"] += 1
        else:
            tenute.append(q)
    info["tenuti"] = len(tenute)
    return tenute, info


# ------------------------------------------------------------------ il conto giornaliero (la `simula` della 67 con la copertura propria di ogni evento)
def costruisci_gambe(q: dict, modo: str) -> list[dict]:
    """'base': titolo corto + ETF lungo per beta; 'copertura': solo l'ETF lungo per beta (la copertura tenuta da sola)."""
    corto = {"arr": q["tu"], "segno": -1, "mult": 1.0, "titolo": True}
    etf = {"arr": q["hedge"], "segno": +1, "mult": q["beta"], "titolo": False}
    return [corto, etf] if modo == "base" else [etf]


def simula(tenute: list[dict], cal: pd.DatetimeIndex, dtb3: np.ndarray, modo: str = "base", scarto: float = SCARTO_TITOLI, prestito: float | None = None):
    if not tenute:
        raise ValueError("nessuna posizione")
    n = len(cal)
    giorni_cal = np.r_[0, np.diff(cal.values).astype("timedelta64[D]").astype(int)]
    t0 = min(q["tin"] for q in tenute)
    per_entrata = {}
    for i, q in enumerate(tenute):
        q["g"] = costruisci_gambe(q, modo)
        q["i"] = i
        per_entrata.setdefault(q["tin"], []).append(q)
    eq, aperte = 1.0, []
    righe, ev_pnl, ev_costo, ev_prest = [], np.zeros(len(tenute)), np.zeros(len(tenute)), np.zeros(len(tenute))
    lorda_max = 0.0
    for t in range(t0, n):
        eq_prec = eq
        nuove = per_entrata.get(t, [])
        lunghe = sum(g["N"] for a in aperte for g in a["g"] if g["segno"] > 0)
        contanti = max(0.0, eq_prec - lunghe)
        interessi = contanti * dtb3[t - 1] * giorni_cal[t] / BASE_TASSO if t > t0 else 0.0
        prest = 0.0
        for a in aperte:
            for g in a["g"]:
                if g["segno"] < 0 and g["titolo"]:
                    pr = g["N"] * (a["prestito"] if prestito is None else prestito) * giorni_cal[t] / BASE_PRESTITO
                    prest += pr; ev_prest[a["i"]] += pr / eq_prec
        pnl = costo = 0.0
        lorda = sum(g["N"] for a in aperte for g in a["g"])
        for a in aperte + nuove:
            nuova = a in nuove
            X = a["X"]
            esci_apertura = (a["modo"] == "apertura" and t == X)
            p_pnl = p_costo = 0.0
            for g in a["g"]:
                arr = g["arr"]
                if nuova:
                    g["N"] = PESO * eq_prec * g["mult"]
                    g["quote"] = g["N"] / arr["O"][t]
                sc = scarto if g["titolo"] else SCARTO_ETF
                s0 = arr["O"][t] if nuova else arr["C"][t - 1]
                s1 = arr["O"][t] if esci_apertura else arr["C"][t]
                p_pnl += g["segno"] * g["quote"] * (s1 - s0)
                if nuova:
                    p_costo += g["N"] * (COMM + sc) + (g["N"] * SEC if g["segno"] < 0 else 0.0)
                if t == X:
                    val = g["quote"] * s1
                    p_costo += val * (COMM + sc) + (val * SEC if g["segno"] > 0 else 0.0)
            pnl += p_pnl; costo += p_costo
            ev_pnl[a["i"]] += p_pnl / eq_prec; ev_costo[a["i"]] += p_costo / eq_prec
        aperte = [a for a in aperte + nuove if t < a["X"]]
        lorda += sum(g["N"] for a in nuove for g in a["g"])
        lorda_max = max(lorda_max, lorda / eq_prec)
        x = (pnl - costo - prest + interessi) / eq_prec
        eq = eq_prec * (1 + x)
        righe.append((cal[t], x, pnl / eq_prec, costo / eq_prec, prest / eq_prec, interessi / eq_prec, len(aperte)))
    df = pd.DataFrame(righe, columns=["data", "netto", "lordo", "costo", "prestito", "interessi", "posizioni"]).set_index("data")
    return df, {"lordo_per_evento": float(ev_pnl.mean()), "costo_per_evento": float(ev_costo.mean()), "prestito_per_evento": float(ev_prest.mean()),
                "lorda_max": float(lorda_max), "netto_per_evento": float((ev_pnl - ev_costo - ev_prest).mean()),
                "per_evento": [{"E": str(q["E"].date()), "indice": q["indice"], "classe": q["classe"], "esce": q["esce"], "lordo": float(ev_pnl[i]), "costo": float(ev_costo[i]),
                                "prestito": float(ev_prest[i])} for i, q in enumerate(tenute)]}


# ------------------------------------------------------------------ esame
def per_anno_indice(tenute: list[dict]) -> dict:
    out = {}
    for q in tenute:
        k = f"{q['indice']}{'>' + q['arrivo'] if q['classe'] == 'migrazione_basso' else ''}"
        out.setdefault(k, {}); out[k][q["E"].year] = out[k].get(q["E"].year, 0) + 1
    return {k: dict(sorted(v.items())) for k, v in sorted(out.items())}


def eccesso(x: pd.Series, indice) -> pd.Series:
    return x.reindex(indice).fillna(0.0) - contanti_giornalieri(indice)


def valuta(v: int, sim: pd.DataFrame, cop: pd.DataFrame, ctrl: pd.DataFrame | None, v_lista: list, tenute: list, info: dict, extra: dict) -> dict:
    x = sim["netto"]
    c = contanti_giornalieri(x.index)
    ex = E.esame(x, cop["netto"], contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    pN = C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], v_lista, N_PROVE)
    pAlt = {k: C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], v_lista, n) for k, n in N_ALTRI.items()}
    prob = lambda sh: E.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=sh)
    sh_cop = E.sharpe(eccesso(cop["netto"], x.index)); p_cop = prob(sh_cop)
    sh_ctrl = p_ctrl = None
    if ctrl is not None:
        sh_ctrl = E.sharpe(eccesso(ctrl["netto"], x.index)); p_ctrl = prob(sh_ctrl)
    anni_eventi = {q["E"].year for q in tenute}
    con_pos = {d.year for d in sim.index[sim["lordo"] != 0]}
    senza_ev = [a for a in range(2016, 2025) if a not in con_pos]          # anche gli anni prima del primo ordine (fuori dalla serie): si dicono, non contano come positivi
    neg = ex["esame"]["anni_non_positivi"]
    motivi = []
    if not m["annuo_somma"] > 0: motivi.append("oltre i contanti non positivo")
    if neg: motivi.append("anni non positivi " + ",".join(map(str, neg)) + (f" (di cui senza posizioni {','.join(str(a) for a in neg if a in senza_ev)})" if any(a in senza_ev for a in neg) else ""))
    if senza_ev: motivi.append("anni senza posizioni (non contano come positivi) " + ",".join(map(str, senza_ev)))
    if iv["t_robusto"] < E.SOGLIA_T: motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if pN < E.SOGLIA_PROBABILITA: motivi.append(f"probabilita' con sconto N={N_PROVE} {pN:.2f} sotto 0,80")
    if p_cop < E.SOGLIA_PROBABILITA: motivi.append(f"non batte la copertura tenuta lunga ({p_cop:.2f})")
    if p_ctrl is not None and p_ctrl < E.SOGLIA_PROBABILITA: motivi.append(f"non batte il controllo spostato ({p_ctrl:.2f})")
    comp = ex["per_anno_composto"]
    mar20 = sim.loc["2020-03-01":"2020-03-31", "netto"]
    lordo_su_costo = extra["lordo_per_evento"] / extra["costo_per_evento"] if extra["costo_per_evento"] else float("nan")
    return {"variante": v, **{k: p for k, p in VARIANTI[v].items() if k != "classi"}, "classi": list(VARIANTI[v]["classi"]), "giorni": len(x), "inizio": str(x.index[0].date()),
            "fine": str(x.index[-1].date()), "n_eventi": len(tenute), **info, "sharpe": m["sharpe"], "annuo_somma": m["annuo_somma"], "annuo_composto": m["annuo_composto"],
            "discesa_max": m["discesa_max"], "volatilita": m["volatilita"], "t_robusto": iv["t_robusto"], "t_semplice": iv["t_semplice"], "giorni_efficaci": iv["giorni_efficaci"],
            "t_controllo_65": ex["controllo_65_ritardi"]["t_robusto"], "prob_senza_sconto": iv["probabilita"], "prob_sconto": pN, "prob_altri_N": pAlt,
            "soglia_sharpe_sconto": C.soglia_sharpe(v_lista, N_PROVE), "n_in_v": len(v_lista), "sharpe_copertura": sh_cop, "prob_battere_copertura": p_cop,
            "sharpe_controllo": sh_ctrl, "prob_battere_controllo": p_ctrl, "per_anno_somma": ex["per_anno"], "per_anno_composto": comp,
            "rendimento_2018": comp.get(2018), "rendimento_2020": comp.get(2020), "rendimento_2021": comp.get(2021), "rendimento_2022": comp.get(2022),
            "marzo_2020_netto": float((1 + mar20).prod() - 1) if len(mar20) else None, "anni_non_positivi": neg, "anni_senza_posizioni": senza_ev,
            "eventi_per_indice_anno": per_anno_indice(tenute), "lordo_su_costo": lordo_su_costo, **extra,
            "costo_annuo": float(sim["costo"].sum() / (len(x) / 252)), "costo_prestito_annuo": float(sim["prestito"].sum() / (len(x) / 252)),
            "giorni_da_A_a_E": {int(k): int(n) for k, n in pd.Series([q["n"] for q in tenute]).value_counts().sort_index().items()},
            "motivi": motivi, "passa": not motivi}


def impronta(v: dict) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True).encode()).hexdigest()[:10]


def commit() -> str:
    import subprocess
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
    par = {**VARIANTI[v], "classi": list(VARIANTI[v]["classi"])}
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 78, "variante": par["nome"], "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    f = lambda x: "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)
    vals = {"giorni": r["giorni"], "ordini": r["n_eventi"], "sharpe_oltre_contanti": f(r["sharpe"]), "annuo_somma": f(r["annuo_somma"]), "annuo_composto": f(r["annuo_composto"]),
            "discesa_max": f(r["discesa_max"]), "t_robusto": f(r["t_robusto"]), "prob_sconto15": f(r["prob_sconto"]), "prob_N6": f(r["prob_altri_N"]["6"]),
            "prob_senza_sconto": f(r["prob_senza_sconto"]), "prob_battere_controllo": f(r["prob_battere_controllo"]), "prob_battere_copertura": f(r["prob_battere_copertura"]),
            "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"])), "anni_senza_eventi": ",".join(map(str, r["anni_senza_posizioni"])),
            "costo_medio_per_evento": f(r["costo_per_evento"]), "lordo_per_evento": f(r["lordo_per_evento"]), "sharpe_scarto010": f(r["sharpe_scarto010"]),
            "sharpe_prestito1": f(r["sharpe_prestito1"]), "sharpe_prestito10": f(r["sharpe_prestito10"]), "n_gambe_saltate": r["saltati_posti_pieni"]}
    return {**base, **vals, "esito": "passa esame" if r["passa"] else "non promettente",
            "note": f"prob_sconto15 con N={N_PROVE}; ordini = eventi tenuti; costo e lordo per evento = quota di capitale; " + "; ".join(r["motivi"])}


# ------------------------------------------------------------------ controllo dei dati (solo date) e corsa
def preparazione():
    cal = V.calendario()
    spy = P67.indice_spy(cal)
    ev, cache = prepara(cal)
    hedge = {"SPY": spy, "IJH": cache["IJH"], "IJR": cache["IJR"]}
    i0 = int(cal.searchsorted(V.INIZIO_E))
    return cal, hedge, ev, i0


def controllo() -> None:
    RIS.mkdir(exist_ok=True)
    cal, hedge, ev, i0 = preparazione()
    e = ev.copy()
    for c in ("E", "A"):
        e[c] = e[c].dt.date
    e[["indice", "E", "A", "fonte_A", "n", "entra", "esce", "nome_esce", "classe", "indice_arrivo", "esito_evento", "motivo_titolo", "motivo"]].assign(motivo=e["motivo"].str.slice(0, 120)).to_csv(RIS / "eventi.csv", index=False)
    anno = pd.to_datetime(ev["E"]).dt.year
    quote = V.quote_con_data(V.tabelle())
    righe = ["# Prova 78: controllo dei dati (solo date, simboli, motivi, prezzo e volume di ieri; nessun rendimento)", "",
             f"Righe con una gamba in uscita e E fra il 4/1/2016 e il 31/12/2024: {len(ev)}. Elenco intero in `eventi.csv`.",
             "Pagine: " + " | ".join((V.scarica.DATI / f"p78_wikipedia_sp{i}.ora.txt").read_text().strip() for i in ("400", "600")), "",
             "## Righe con data d'annuncio per indice e anno (se sotto il 50% l'anno e' escluso)", "indice-anno | con data / righe"]
    righe += [f"{k[0]}-{k[1]} | {c}/{n}{'  ESCLUSO' if n and c / n < V.QUOTA_MIN_DATE else ''}" for k, (c, n) in sorted(quote.items())]
    righe += ["", "## Eventi esclusi per motivo (tutti gli indici)"]
    for k, n in ev["esito_evento"].str.replace(r"-?\d+ giorni", "N giorni", regex=True).str.replace(r"anno \d+", "anno AAAA", regex=True).str.replace(r"chiusura [\d.]+ sotto", "chiusura sotto", regex=True)\
            .str.replace(r"volume medio a 20 giorni [\d,]+", "volume basso", regex=True).str.replace(r"\[.*", "", regex=True).str.slice(0, 95).value_counts().items():
        righe.append(f"* {k}: {n}")
    t = ev[ev["esito_evento"] == "tenuto"]
    righe += ["", "## Eventi tenuti per classe, indice e anno", "classe-indice | " + " | ".join(str(a) for a in range(2016, 2025))]
    for (cl, ind), g in t.groupby(["classe", "indice"]):
        cnt = g["E"].dt.year.value_counts()
        righe.append(f"{cl}-{ind}{'>' + '/'.join(sorted(set(g['indice_arrivo']))) if cl == 'migrazione_basso' else ''} | " + " | ".join(str(int(cnt.get(a, 0))) for a in range(2016, 2025)))
    righe += ["", "## Giorni da A a E (eventi tenuti)", str(t["n"].value_counts().sort_index().to_dict()),
              "", "## Fonte della data d'annuncio (eventi tenuti)", str(t["fonte_A"].value_counts().to_dict()),
              "", "## Posizioni per variante (solo date)"]
    n = len(cal)
    for v in VARIANTI:
        ten, info = piano(v, ev, n, hedge, i0)
        righe.append(f"* V{v}: tenuti {info['tenuti']} (tabella {info['eventi_tenuti_tabella']}), senza titolo {info['senza_titolo']}, prima del periodo {info['prima_del_periodo']}, n troppo corto {info['n_troppo_corto']}, "
                     f"senza barra all'ingresso {info['senza_barra_ingresso']}, saltati per posti pieni {info['saltati_posti_pieni']}, massimo di gambe insieme {P67.max_gambe_insieme(ten, n) if ten else 0}, "
                     f"uscita per fine dati o titolo uscito {info['troncati_fine_periodo']}/{info['uscito_prima']}; per indice e anno {per_anno_indice(ten)}")
    sc = ev[ev["esito_evento"].str.startswith("scartato")]
    righe += ["", f"## Titoli scartati dopo la classe ({len(sc)}): simbolo riusato, prezzo sotto 5 $ o volume sotto 100.000", "; ".join(f"{r['esce']} {str(r['E'].date())} ({r['motivo_titolo'][:45]})" for _, r in sc.iterrows())]
    (RIS / "controllo_dati.md").write_text("\n".join(righe) + "\n", encoding="utf-8")
    print("\n".join(righe[:25]))


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    cal, hedge, ev, i0 = preparazione()
    dtb3 = P67.tasso("DTB3", cal)
    n = len(cal)
    sim, par, falliti, piani = {}, {}, {}, {}
    for v in VARIANTI:
        try:
            ten, info = piano(v, ev, n, hedge, i0)
            piani[v] = (ten, info)
            base, m_base = simula(ten, cal, dtb3)
            cop, _ = simula(ten, cal, dtb3, modo="copertura")
            a, _ = simula(ten, cal, dtb3, scarto=SCARTO_ALTO)
            b1, _ = simula(ten, cal, dtb3, prestito=PREST_BASSO)
            b10, _ = simula(ten, cal, dtb3, prestito=PREST_ALTO)
            vault.controlla_serie(base)
            sim[v] = base; par[v] = {"cop": cop, "scarto010": a, "prestito1": b1, "prestito10": b10, "misure": m_base}
        except Exception as e:
            falliti[v] = f"{e!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
    ecc = {v: eccesso(sim[v]["netto"], sim[v].index) for v in sim}
    gr = C.gruppi({f"V{v}": ecc[v] for v in sim}) if len(sim) > 1 else []
    v_lista = C.v_simmetrica(gr) if gr else []
    if len(v_lista) < 2:
        v_lista = [E.sharpe(ecc[v]) for v in sim]
    out = []
    for v in VARIANTI:
        r = None
        if v not in falliti:
            try:
                ten, info = piani[v]
                extra = {**{k: x for k, x in par[v]["misure"].items() if k != "per_evento"},
                         "sharpe_scarto010": E.sharpe(eccesso(par[v]["scarto010"]["netto"], sim[v].index)),
                         "sharpe_prestito1": E.sharpe(eccesso(par[v]["prestito1"]["netto"], sim[v].index)),
                         "sharpe_prestito10": E.sharpe(eccesso(par[v]["prestito10"]["netto"], sim[v].index)),
                         "annuo_composto_prestito10": E.misure(eccesso(par[v]["prestito10"]["netto"], sim[v].index))["annuo_composto"],
                         "massimo_gambe_insieme": P67.max_gambe_insieme(ten, n)}
                r = valuta(v, sim[v], par[v]["cop"], sim.get(6) if v != 6 else None, v_lista, ten, info, extra)
                if v == 4 or v == 3 or v == 1:
                    r["per_evento"] = par[v]["misure"]["per_evento"]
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
    (RIS / "varianti.json").write_text(json.dumps({"varianti": out, "gruppi_per_correlazione": len(gr), "v_lista": v_lista}, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    d = pd.DataFrame({f"V{v}": sim[v]["netto"] for v in ok} | {f"copertura_V{v}": par[v]["cop"]["netto"] for v in ok})
    d.to_csv(RIS / "rendimenti_giornalieri.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    print("falliti", list(falliti), "gruppi", len(gr), "V", [round(x, 2) for x in v_lista])
    for r in out:
        if "errore" in r:
            print(r["variante"], r["errore"][:100]); continue
        pc = r["prob_battere_controllo"]
        print(f"{r['nome']}: eventi {r['n_eventi']} sh {r['sharpe']:.2f} ann.comp {r['annuo_composto']*100:.1f}% t {r['t_robusto']:.2f} pN {r['prob_sconto']:.2f} "
              f"vsCop {r['prob_battere_copertura']:.2f} vsCtrl {'-' if pc is None else format(pc, '.2f')} anni neg {r['anni_non_positivi']} dd {r['discesa_max']*100:.0f}% -> {'PASSA' if r['passa'] else 'no'}")
    return out


if __name__ == "__main__":
    if "--controllo" in sys.argv:
        controllo()
    else:
        principale(registrare="--prova" not in sys.argv)
