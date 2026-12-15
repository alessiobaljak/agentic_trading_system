"""Prova 67: i cambi dell'S&P 500 dopo l'annuncio (lungo chi entra, corto chi esce). Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_067.prova --controllo   # solo date e simboli: nessun rendimento (scrive risultati/controllo_dati.md)
    python3 -m stock.ricerca.prova_067.prova               # 6 varianti, registrate in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_067.prova --prova       # senza registrare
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
from stock.ricerca.prova_067 import eventi as V

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
COMMIT_REGOLE = "960114b"
PESO = 0.05
MAX_GAMBE = 20
COMM, SEC = 0.0005, 0.0000206
SCARTO_SPY, SCARTO_ALTRE, SCARTO_ALTO = 0.0001, 0.0002, 0.0010
PRESTITO, PRESTITO_ALTO = 0.01, 0.05
BASE_PRESTITO, BASE_TASSO = 365.0, 360.0
BETA_MIN, BETA_MAX, BETA_GIORNI, BETA_MIN_RENDIMENTI = 0.3, 2.0, 252, 60
N_PROVE = 9                                   # 6 varianti + le famiglie vicine 9, 20, 32 (una ciascuna)
N_ALTRI = {"6": 6, "71": 71}
SCALA = "eventi: ordine all'apertura dopo l'annuncio, uscita alla chiusura prima dell'entrata in vigore (3-15 giorni di borsa); conto sui giorni di borsa (252)"

VARIANTI = {
    1: {"nome": "V1_entrate_lunghe_spy", "tipo": "entrate", "ritardo": 1, "uscita": "chiusura", "solo_cap": False},
    2: {"nome": "V2_uscite_corte_spy", "tipo": "uscite", "ritardo": 1, "uscita": "chiusura", "solo_cap": False},
    3: {"nome": "V3_coppia", "tipo": "coppia", "ritardo": 1, "uscita": "chiusura", "solo_cap": False},
    4: {"nome": "V4_coppia_dopo5", "tipo": "coppia", "ritardo": 1, "uscita": "dopo5", "solo_cap": False},
    5: {"nome": "V5_entrate_migrazioni", "tipo": "entrate", "ritardo": 1, "uscita": "chiusura", "solo_cap": True},
    6: {"nome": "V6_coppia_ritardo", "tipo": "coppia", "ritardo": 2, "uscita": "chiusura", "solo_cap": False},
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "ordini",
           "sharpe", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto", "prob_senza_sconto", "prob_battere_confronto",
           "sharpe_confronto", "anni_non_positivi", "costo_medio_per_evento", "sharpe_scarto010", "sharpe_prestito5", "sharpe_senza_interessi", "n_eventi", "n_gambe_saltate",
           "esito", "note"]


# ------------------------------------------------------------------ dati
def indice_spy(cal: pd.DatetimeIndex) -> dict:
    d = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    vault.controlla_serie(d)
    d = d.reindex(cal)
    return {"O": (d["Open"] * d["Adj Close"] / d["Close"]).to_numpy(float), "C": d["Adj Close"].to_numpy(float)}


def tasso(nome: str, cal: pd.DatetimeIndex) -> np.ndarray:
    d = vault.taglia(pd.read_csv(DATI / f"p61_fred_{nome}.csv", index_col=0, parse_dates=True)).sort_index()
    vault.controlla_serie(d)
    s = pd.to_numeric(d[nome], errors="coerce")
    return (s.reindex(s.index.union(cal)).ffill().reindex(cal) / 100.0).to_numpy(float)


def titolo(simbolo: str, cal: pd.DatetimeIndex) -> dict | None:
    """Open e Close sul calendario (Close riportata avanti nei buchi; Open mancante = Close di ieri), barre presenti, primo e ultimo giorno."""
    b = V.barre(simbolo)
    if len(b) == 0:
        return None
    b = b[b.index.isin(cal)]
    if len(b) < 2:
        return None
    o = b["Open"].reindex(cal); c = b["Close"].reindex(cal)
    barra = o.notna().to_numpy()
    cf = c.ffill()
    of = o.fillna(cf.shift(1))
    return {"simbolo": simbolo, "O": of.to_numpy(float), "C": cf.to_numpy(float), "barra": barra,
            "L": int(cal.get_loc(b.index[0])), "U": int(cal.get_loc(b.index[-1]))}


def beta_di(C_titolo: np.ndarray, C_spy: np.ndarray, iA: int) -> float:
    """Beta sui rendimenti chiusura-chiusura dei BETA_GIORNI giorni che finiscono al giorno iA (compreso); nessun giorno dopo iA."""
    a = C_titolo[max(0, iA - BETA_GIORNI):iA + 1]
    b = C_spy[max(0, iA - BETA_GIORNI):iA + 1]
    ra, rb = a[1:] / a[:-1] - 1, b[1:] / b[:-1] - 1
    ok = np.isfinite(ra) & np.isfinite(rb)
    ra, rb = ra[ok], rb[ok]
    if len(ra) < BETA_MIN_RENDIMENTI or np.var(rb, ddof=1) <= 0:
        return 1.0
    return float(np.clip(np.cov(ra, rb)[0, 1] / np.var(rb, ddof=1), BETA_MIN, BETA_MAX))


# ------------------------------------------------------------------ piano degli eventi (solo date)
def prepara(cal: pd.DatetimeIndex, spy: dict) -> tuple[pd.DataFrame, dict]:
    ev = V.costruisci()
    cache = {}
    def get(s):
        if s not in cache:
            cache[s] = titolo(s, cal)
        return cache[s]
    ev["ti"] = [get(s) if (r == "" and s) else None for s, r in zip(ev["entra"], ev["motivo_entra"])]
    ev["tu"] = [get(s) if (r == "" and s) else None for s, r in zip(ev["esce"], ev["motivo_esce"])]
    return ev, cache


def piano(v: int, ev: pd.DataFrame, n_cal: int, spy: dict) -> tuple[list[dict], dict]:
    p = VARIANTI[v]
    info = {"eventi_tenuti_tabella": int((ev["esito_evento"] == "tenuto").sum()), "senza_gamba_valida": 0, "senza_barra_ingresso": 0, "n_troppo_corto": 0,
            "non_migrazione": 0, "saltati_posti_pieni": 0, "gambe_saltate": 0, "troncati_fine_periodo": 0, "uscito_prima": 0}
    pos = []
    for _, r in ev[ev["esito_evento"] == "tenuto"].iterrows():
        ti, tu = r["ti"], r["tu"]
        if p["tipo"] == "entrate" and ti is None or p["tipo"] == "uscite" and tu is None or p["tipo"] == "coppia" and (ti is None or tu is None):
            info["senza_gamba_valida"] += 1; continue
        if p["solo_cap"] and "market capitalization" not in r["motivo"].lower():
            info["non_migrazione"] += 1; continue
        tin = int(r["iA"]) + p["ritardo"]
        modo, X = ("apertura", int(r["dopo5"])) if p["uscita"] == "dopo5" else ("chiusura", int(r["iE"]) - 1)
        if X >= n_cal:
            modo, X = "chiusura", n_cal - 1; info["troncati_fine_periodo"] += 1
        if tin > X or (modo == "apertura" and tin >= X):
            info["n_troppo_corto"] += 1; continue
        gambe = [g for g in ((ti,) if p["tipo"] == "entrate" else (tu,) if p["tipo"] == "uscite" else (ti, tu))]
        if any(not g["barra"][tin] for g in gambe):
            info["senza_barra_ingresso"] += 1; continue
        # un titolo che smette di avere prezzi prima dell'uscita: chiusura dell'ultimo giorno
        U = min(g["U"] for g in gambe)
        if U < X:
            X, modo = U, "chiusura"; info["uscito_prima"] += 1
            if tin > X:
                info["n_troppo_corto"] += 1; continue
        beta = beta_di((ti if p["tipo"] == "entrate" else tu)["C"], spy["C"], int(r["iA"])) if p["tipo"] in ("entrate", "uscite") else 1.0
        pos.append({"E": r["E"], "A": r["A"], "entra": r["entra"], "esce": r["esce"], "ti": ti, "tu": tu, "iA": int(r["iA"]), "tin": tin, "X": X, "modo": modo,
                    "beta": beta, "gambe": len(gambe), "nome": f"{r['entra']}/{r['esce']}"})
    pos.sort(key=lambda q: (q["tin"], q["E"], q["entra"], q["esce"]))
    tenute = []
    for q in pos:
        aperte = [a for a in tenute if a["tin"] <= q["tin"] and ((a["X"] > q["tin"]) if a["modo"] == "apertura" else (a["X"] >= q["tin"]))]
        if sum(a["gambe"] for a in aperte) + q["gambe"] > MAX_GAMBE:
            info["saltati_posti_pieni"] += 1; info["gambe_saltate"] += q["gambe"]
        else:
            tenute.append(q)
    info["tenuti"] = len(tenute)
    return tenute, info


def max_gambe_insieme(tenute: list[dict], n_cal: int) -> int:
    n = np.zeros(n_cal + 2, int)
    for q in tenute:
        n[q["tin"]:(q["X"] if q["modo"] == "apertura" else q["X"] + 1)] += q["gambe"]
    return int(n.max())


# ------------------------------------------------------------------ il conto giornaliero
def costruisci_gambe(v: int, q: dict, modo: str, spy: dict) -> list[dict]:
    """Gambe di un evento. modo: 'base' (la variante), 'tenuto' (solo il titolo lungo, nessuna copertura), 'spy' (SPY lungo per lo stesso valore di un titolo),
    'copertura' (solo lo SPY lungo di beta x valore: confronto della variante 2)."""
    p = VARIANTI[v]
    st = lambda g, s: {"arr": g, "segno": s, "mult": 1.0, "titolo": True}
    sp = lambda s, m: {"arr": spy, "segno": s, "mult": m, "titolo": False}
    if modo == "base":
        if p["tipo"] == "entrate":
            return [st(q["ti"], +1), sp(-1, q["beta"])]
        if p["tipo"] == "uscite":
            return [st(q["tu"], -1), sp(+1, q["beta"])]
        return [st(q["ti"], +1), st(q["tu"], -1)]
    if modo == "tenuto":
        return [st(q["tu"], +1)] if p["tipo"] == "uscite" else [st(q["ti"], +1)]
    if modo == "spy":
        return [sp(+1, 1.0)]
    if modo == "copertura":
        return [sp(+1, q["beta"])]
    raise ValueError(modo)


def simula(v: int, tenute: list[dict], cal: pd.DatetimeIndex, spy: dict, dtb3: np.ndarray, modo: str = "base", scarto: float = SCARTO_ALTRE,
           prestito: float = PRESTITO) -> tuple[pd.DataFrame, dict]:
    """Capitale = 1 al primo giorno di entrata. Un evento = una o due gambe in titoli (+ SPY). Ritorna la serie giornaliera e le misure per evento."""
    if not tenute:
        raise ValueError("nessuna posizione")
    n = len(cal)
    giorni_cal = np.r_[0, np.diff(cal.values).astype("timedelta64[D]").astype(int)]
    t0 = min(q["tin"] for q in tenute)
    per_entrata = {}
    for i, q in enumerate(tenute):
        q["g"] = costruisci_gambe(v, q, modo, spy)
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
                    pr = g["N"] * prestito * giorni_cal[t] / BASE_PRESTITO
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
                sc = scarto if g["titolo"] else SCARTO_SPY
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
    df["netto_senza_interessi"] = df["netto"] - df["interessi"]
    return df, {"lordo_per_evento": float(ev_pnl.mean()), "costo_per_evento": float(ev_costo.mean()), "prestito_per_evento": float(ev_prest.mean()),
                "lorda_max": float(lorda_max), "netto_per_evento": float((ev_pnl - ev_costo - ev_prest).mean())}


# ------------------------------------------------------------------ esame
def eventi_per_anno(tenute: list[dict]) -> dict:
    out = {}
    for q in tenute:
        out[q["E"].year] = out.get(q["E"].year, 0) + 1
    return dict(sorted(out.items()))


def prob_battere(m: dict, iv: dict, sh_conf: float) -> float:
    return E.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=sh_conf)


def valuta(v: int, sim: pd.DataFrame, conf: dict, tutti: list, v_lista: list, tenute: list, info: dict, extra: dict) -> dict:
    x = sim["netto"]
    principale = conf["principale"]
    ex = E.esame(x, principale)
    m, iv, cs = ex["misure"], ex["in_vigore"], ex["confronto_spy"]
    sr_prove = v_lista if len(v_lista) >= 2 else [g["sharpe"] for g in tutti]
    pN = C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, N_PROVE)
    pAlt = {k: C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, n) for k, n in N_ALTRI.items()}
    neg = ex["esame"]["anni_non_positivi"]
    prob_conf = {"principale": cs["probabilita_di_battere_lo_spy"]}
    sh_conf = {"principale": cs["misure"]["sharpe"]}
    if "copertura" in conf:
        c2 = conf["copertura"].reindex(x.index).dropna()
        sh_conf["copertura_spy"] = E.sharpe(c2); prob_conf["copertura_spy"] = prob_battere(m, iv, sh_conf["copertura_spy"])
    c3 = conf["spy"].reindex(x.index).dropna()
    sh_spy = E.sharpe(c3); p_spy = prob_battere(m, iv, sh_spy)
    batte = all(p >= E.SOGLIA_PROBABILITA for p in prob_conf.values()) and cs["sharpe_piu_alto"]
    p_min = min(prob_conf.values())
    sh_conf_max = max(sh_conf.values())
    motivi = []
    if not m["annuo_somma"] > 0: motivi.append("netto non positivo")
    if neg: motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T: motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if pN < E.SOGLIA_PROBABILITA: motivi.append(f"probabilita' con sconto N={N_PROVE} {pN:.2f} sotto 0,80")
    if not batte: motivi.append("non batte il confronto con probabilita' 0,80: " + ", ".join(f"{k} {p:.2f}" for k, p in prob_conf.items()))
    comp = ex["per_anno_composto"]
    xs = sim["netto_senza_interessi"]
    exs = E.esame(xs)
    return {"variante": v, **VARIANTI[v], "giorni": len(x), "inizio": str(x.index[0].date()), "fine": str(x.index[-1].date()), "n_eventi": len(tenute), **info,
            "sharpe": m["sharpe"], "annuo_somma": m["annuo_somma"], "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"], "volatilita": m["volatilita"],
            "t_robusto": iv["t_robusto"], "t_semplice": iv["t_semplice"], "giorni_efficaci": iv["giorni_efficaci"],
            "prob_senza_sconto": iv["probabilita"], "prob_sconto": pN, "prob_altri_N": pAlt, "soglia_sharpe_sconto": C.soglia_sharpe(sr_prove, N_PROVE), "n_in_v": len(v_lista),
            "prob_battere_confronto": p_min, "prob_confronti": prob_conf, "sharpe_confronti": sh_conf, "sharpe_confronto": sh_conf_max,
            "annuo_composto_confronto": cs["misure"]["annuo_composto"], "sharpe_piu_alto_del_confronto": bool(cs["sharpe_piu_alto"]),
            "sharpe_spy_stessa_esposizione": sh_spy, "prob_battere_spy_stessa_esposizione": p_spy,
            "t_controllo_65": ex["controllo_65_ritardi"]["t_robusto"], "per_anno_somma": ex["per_anno"], "per_anno_composto": comp,
            "rendimento_2018": comp.get(2018), "rendimento_2020": comp.get(2020), "rendimento_2021": comp.get(2021), "rendimento_2022": comp.get(2022),
            "anni_non_positivi": neg, "eventi_per_anno": eventi_per_anno(tenute),
            "senza_interessi": {"sharpe": exs["misure"]["sharpe"], "annuo_somma": exs["misure"]["annuo_somma"], "t_robusto": exs["in_vigore"]["t_robusto"],
                                "anni_non_positivi": exs["esame"]["anni_non_positivi"], "per_anno_composto": exs["per_anno_composto"]},
            **extra, "costo_annuo": float(sim["costo"].sum() / (len(x) / 252)), "costo_prestito_annuo": float(sim["prestito"].sum() / (len(x) / 252)),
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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 67, "variante": par["nome"], "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    f = lambda x: "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)
    vals = {k: f(r[k]) for k in ("giorni", "sharpe", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto", "prob_senza_sconto",
                                 "prob_battere_confronto", "sharpe_confronto", "sharpe_scarto010", "sharpe_prestito5")}
    vals["ordini"] = r["n_eventi"]; vals["n_eventi"] = r["n_eventi"]; vals["n_gambe_saltate"] = r["gambe_saltate"]
    vals["costo_medio_per_evento"] = f(r["costo_per_evento"]); vals["sharpe_senza_interessi"] = f(r["senza_interessi"]["sharpe"])
    return {**base, **vals, "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"])),
            "esito": "passa esame" if r["passa"] else "non promettente",
            "note": f"prob_sconto con N={N_PROVE}; ordini = eventi tenuti; costo_medio = costo per evento (quota di capitale); " + "; ".join(r["motivi"])}


# ------------------------------------------------------------------ controllo dei dati (solo date) e corsa
def preparazione():
    cal = V.calendario()
    spy = indice_spy(cal)
    ev, cache = prepara(cal, spy)
    return cal, spy, ev


def controllo() -> None:
    RIS.mkdir(exist_ok=True)
    cal, spy, ev = preparazione()
    ev = ev.copy()
    for c in ("E", "A"):
        ev[c] = ev[c].dt.date
    tab = ev[["E", "A", "n", "entra", "nome_entra", "esce", "nome_esce", "motivo", "esito_evento", "motivo_entra", "motivo_esce"]].copy()
    tab["motivo"] = tab["motivo"].str.slice(0, 90)
    tab["gamba_entrata"] = np.where(ev["esito_evento"] != "tenuto", "-", np.where(ev["motivo_entra"] == "", "valida", ev["motivo_entra"].str.slice(0, 70)))
    tab["gamba_uscita"] = np.where(ev["esito_evento"] != "tenuto", "-", np.where(ev["motivo_esce"] == "", "valida", ev["motivo_esce"].str.slice(0, 70)))
    tab.drop(columns=["motivo_entra", "motivo_esce"]).to_csv(RIS / "eventi.csv", index=False)
    anno = pd.to_datetime(ev["E"]).dt.year
    righe = ["# Prova 67: controllo dei dati (solo date, simboli e presenza dei prezzi; nessun rendimento)", "",
             f"Righe della tabella con entrata in vigore fra il 4/1/2016 e il 31/12/2024: {len(ev)}. Elenco intero in `eventi.csv` (colonne: E, A, n = giorni di borsa fra A e E, gambe e motivi).",
             "Pagina: " + (V.DATI / "p67_wikipedia_sp500.ora.txt").read_text().strip(), "", "## Eventi per anno e quanti esclusi",
             "anno | righe | senza data | E-A fuori 1-15 o 1 | tenuti | entrata valida | uscita valida | coppia valida", "--- | --- | --- | --- | --- | --- | --- | ---"]
    for a in range(2016, 2025):
        s = ev[anno == a]; tn = s[s["esito_evento"] == "tenuto"]
        righe.append(f"{a} | {len(s)} | {int(s['esito_evento'].str.contains('senza data').sum())} | {int(s['esito_evento'].str.contains('E-A').sum())} | {len(tn)} | "
                     f"{int((tn['motivo_entra'] == '').sum())} | {int((tn['motivo_esce'] == '').sum())} | {int(((tn['motivo_entra'] == '') & (tn['motivo_esce'] == '')).sum())}")
    righe += ["", "## Eventi esclusi per motivo"]
    for k, n in ev["esito_evento"].str.replace(r"-?\d+ giorni", "N giorni", regex=True).str.replace(r"\(.*", "", regex=True).value_counts().items():
        righe.append(f"* {k}: {n}")
    tn = ev[ev["esito_evento"] == "tenuto"]
    righe += ["", "## Gambe scartate per motivo (eventi tenuti)", "Entrata:"]
    for k, n in tn["motivo_entra"].replace("", "VALIDA").str.replace(r"\d+ giorni", "N giorni", regex=True).str.replace(r"\[.*\]", "[...]", regex=True).str.slice(0, 70).value_counts().items():
        righe.append(f"* {k}: {n}")
    righe.append("Uscita:")
    for k, n in tn["motivo_esce"].replace("", "VALIDA").str.replace(r"\d+ giorni", "N giorni", regex=True).str.replace(r"\[.*\]", "[...]", regex=True).str.replace(r"motivo non valido per il corto: .*", "motivo non valido per il corto (fusione, spin-off, fallimento, altro)", regex=True).str.slice(0, 80).value_counts().items():
        righe.append(f"* {k}: {n}")
    sp = ev[ev["motivo_entra"].str.contains("riusato") | ev["motivo_esce"].str.contains("riusato")]
    righe += ["", f"## Simboli scartati come riusati o con storia insufficiente ({len(sp)} eventi con almeno una gamba): elenco intero in `eventi.csv`",
              "Scartati per nome Alpaca diverso: " + "; ".join(f"{r['entra'] or r['esce']} ({(r['motivo_entra'] or r['motivo_esce'])[:60]})" for _, r in sp.iterrows() if "nome Alpaca" in (r["motivo_entra"] + r["motivo_esce"]))]
    righe += ["", "## Giorni da A a E (eventi tenuti)", str(tn["n"].value_counts().sort_index().to_dict())]
    ap = ev[ev["esito_evento"] != "tenuto"]
    from stock.ricerca.prova_067 import scarica, tabella
    t = tabella.leggi(scarica.pagina())
    t = t[t["effettiva"].notna()]
    t = t[(pd.to_datetime(t["effettiva"]) >= V.INIZIO_E) & (pd.to_datetime(t["effettiva"]) <= V.FINE_E)]
    lett = tabella.SITI[:3]
    perse = {}
    for _, r in t.iterrows():
        if tabella.annuncio(r["riferimenti"])[0] is not None and tabella.annuncio(r["riferimenti"], lett)[0] is None:
            perse[r["effettiva"].year] = perse.get(r["effettiva"].year, 0) + 1
    righe += ["", "## Lettura letterale dei siti di S&P (senza spindices.com): eventi che avrebbero perso la data",
              f"Per anno: {dict(sorted(perse.items()))}, totale {sum(perse.values())} (scelta: spindices.com contato come S&P, VERIFICA.md 3)."]
    righe += ["", "## Posizioni per variante (solo date)"]
    n = len(cal)
    for v in VARIANTI:
        ten, info = piano(v, ev, n, spy)
        righe.append(f"* V{v}: tenuti {info['tenuti']}, senza gamba valida {info['senza_gamba_valida']}, non migrazioni {info['non_migrazione']}, n troppo corto {info['n_troppo_corto']}, senza barra all'ingresso "
                     f"{info['senza_barra_ingresso']}, saltati per posti pieni {info['saltati_posti_pieni']}, massimo di gambe insieme {max_gambe_insieme(ten, n) if ten else 0}, "
                     f"uscita per fine dati o titolo uscito {info['troncati_fine_periodo']}/{info['uscito_prima']}; per anno {eventi_per_anno(ten)}")
    (RIS / "controllo_dati.md").write_text("\n".join(righe) + "\n", encoding="utf-8")
    print("\n".join(righe[:60]))


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    cal, spy, ev = preparazione()
    dtb3 = tasso("DTB3", cal)
    n = len(cal)
    sim, par, falliti, piani = {}, {}, {}, {}
    for v in VARIANTI:
        try:
            ten, info = piano(v, ev, n, spy)
            piani[v] = (ten, info)
            base, m_base = simula(v, ten, cal, spy, dtb3)
            tenuto, _ = simula(v, ten, cal, spy, dtb3, modo="tenuto")
            spy_tenuto, _ = simula(v, ten, cal, spy, dtb3, modo="spy")
            conf = {"principale": tenuto["netto"], "spy": spy_tenuto["netto"]}
            if VARIANTI[v]["tipo"] == "uscite":
                cop, _ = simula(v, ten, cal, spy, dtb3, modo="copertura")
                conf["copertura"] = cop["netto"]
            a, _ = simula(v, ten, cal, spy, dtb3, scarto=SCARTO_ALTO)
            b, _ = simula(v, ten, cal, spy, dtb3, prestito=PRESTITO_ALTO)
            vault.controlla_serie(base)
            sim[v] = base; par[v] = {"conf": conf, "scarto010": a, "prestito5": b, "misure": m_base}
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
                extra = {**par[v]["misure"], "sharpe_scarto010": E.sharpe(par[v]["scarto010"]["netto"]), "sharpe_prestito5": E.sharpe(par[v]["prestito5"]["netto"]),
                         "annuo_composto_scarto010": E.misure(par[v]["scarto010"]["netto"])["annuo_composto"],
                         "annuo_composto_prestito5": E.misure(par[v]["prestito5"]["netto"])["annuo_composto"],
                         "massimo_gambe_insieme": max_gambe_insieme(ten, n)}
                r = valuta(v, sim[v], par[v]["conf"], tutti, v_lista, ten, info, extra)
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
    d = pd.DataFrame({f"V{v}": sim[v]["netto"] for v in ok} | {f"confronto_V{v}": par[v]["conf"]["principale"] for v in ok})
    d.to_csv(RIS / "rendimenti_giornalieri.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    print("falliti", list(falliti), "gruppi", len(gr))
    for r in out:
        if "errore" in r:
            print(r["variante"], r["errore"][:100]); continue
        print(f"{r['nome']}: eventi {r['n_eventi']} sh {r['sharpe']:.2f} (confr. {r['sharpe_confronto']:.2f}) ann.comp {r['annuo_composto']*100:.1f}% t {r['t_robusto']:.2f} "
              f"pN {r['prob_sconto']:.2f} vsConfr {r['prob_battere_confronto']:.2f} anni neg {r['anni_non_positivi']} dd {r['discesa_max']*100:.0f}% -> {'PASSA' if r['passa'] else 'no'}")
    return out


if __name__ == "__main__":
    if "--controllo" in sys.argv:
        controllo()
    else:
        principale(registrare="--prova" not in sys.argv)
