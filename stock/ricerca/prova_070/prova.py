"""Prova 70: tutti gli accordi di acquisto per contanti ricostruiti dai moduli della SEC, capitale diviso fra gli accordi aperti.
Regole: REGOLE.md (commit 8ddff89); letture scelte: VERIFICA.md. Dati: dati/p70_sec/ (scarica.py), prezzi Alpaca raw e all, SPY, DTB3, DFF.

Lancio (tutto con percorsi assoluti, `python3 -I`):
    prova.py --simboli      # simboli di ogni evento dai documenti dei bilanci: scrive dati/p70_sec/eventi_simboli.csv e simboli_da_scaricare.csv (nessun prezzo)
    prova.py --controllo    # validita' degli eventi e copertura (nessun rendimento): scrive risultati/copertura.md ed eventi_validita.csv
    prova.py                # le 6 varianti, registrate in risultati/varianti.csv (solo aggiunta); solo se la copertura e' almeno 60%
    prova.py --prova        # come sopra senza registrare
Nessun caso casuale: nessun seme. Dati fino al 31/12/2024 (stock/VAULT.md; per i moduli conta la data di accettazione).
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import re
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

RADICE = Path("/home/user/agentic_trading_system")
if str(RADICE) not in sys.path:
    sys.path.insert(0, str(RADICE))

from stock.ricerca import vault  # noqa: E402
from stock.ricerca.contanti import contanti_giornalieri  # noqa: E402
from stock.ricerca.dati_comuni import DATI  # noqa: E402
from stock.ricerca.prova_001 import esame as E  # noqa: E402
from stock.ricerca.prova_018 import conto as C  # noqa: E402

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
SEC = DATI / "p70_sec"
COMMIT_REGOLE = "8ddff89"
INIZIO_CONTO = pd.Timestamp("2016-01-04")
EVENTI_DA, EVENTI_A = pd.Timestamp("2016-01-01"), pd.Timestamp("2023-12-31")
FORME_EVENTO = ("SC14D9C", "SC 14D9", "PREM14A", "DEFM14A")
COMM, SCARTO, SCARTO_ALTO = 0.0005, 0.0002, 0.0010
RICARGO_PRESTITO = 0.01
GIORNI = 252
ATTESA_EVENTI = 180          # giorni di borsa fra due eventi della stessa societa'
MIN_STORIA, FINESTRA_VUOTI, MAX_VUOTO = 60, 252, 20
DOPO_NSE = 30                # giorni di calendario
SOGLIA_SPLIT = 0.01
PREZZO_MIN = 3.0
TENUTA = 180
STOP = 0.85
MAX_CIK_PER_SIMBOLO = 5      # VERIFICA.md 4: un «simbolo» derivato da 5 o piu' societa' diverse e' il prefisso di un fornitore di documenti
INCH = (0.010, 0.020, 0.025)
COPERTURA_MIN = 0.60
N_PROVE, N_ALTRI = 15, {"6": 6, "75": 75}
SCALA = "eventi: decisione alla chiusura di D+5, ordine all'apertura di D+6, tenuta massima 180 giorni di borsa; conto sui giorni di borsa (252)"

VARIANTI = {
    1: {"nome": "V1_base_tetto10_L1", "L": 1.0, "tetto": 0.10, "stop": False, "filtro": True},
    2: {"nome": "V2_leva2_tetto20", "L": 2.0, "tetto": 0.20, "stop": False, "filtro": True},
    3: {"nome": "V3_tetto5", "L": 1.0, "tetto": 0.05, "stop": False, "filtro": True},
    4: {"nome": "V4_tetto20", "L": 1.0, "tetto": 0.20, "stop": False, "filtro": True},
    5: {"nome": "V5_stop15", "L": 1.0, "tetto": 0.10, "stop": True, "filtro": True},
    6: {"nome": "V6_controllo_senza_filtro", "L": 1.0, "tetto": 0.10, "stop": False, "filtro": False},
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "accordi",
           "sharpe_oltre_contanti", "annuo_conto_composto", "annuo_oltre_contanti", "discesa_max_conto", "t_robusto", "prob_sconto_N15", "prob_senza_sconto",
           "prob_battere_v6_stessi_pesi", "prob_battere_spy", "anni_non_positivi", "esposizione_media", "esposizione_max", "falliti", "costo_medio_per_accordo",
           "esito", "note"]


# ================================================================== il simbolo dal documento dei bilanci (REGOLE: Dato 3)
def simbolo_da_documento(doc: str) -> str | None:
    """Parte prima del primo «-», «_» o cifra del documento principale; solo 1-5 lettere e non il modello d + cifre (fornitore dei documenti)."""
    if not doc or re.match(r"(?i)^d\d", doc):
        return None
    m = re.match(r"[^-_0-9]*", doc)
    s = m.group(0) if m else ""
    return s.upper() if re.fullmatch(r"[A-Za-z]{1,5}", s) else None


# ================================================================== calendario, moduli, eventi
def calendario() -> pd.DatetimeIndex:
    s = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    return s.index[s.index >= pd.Timestamp("2015-01-01")]


def giorno_D(acc: str, cal: pd.DatetimeIndex) -> int | None:
    """Indice del giorno di borsa D: giorno del deposito in ora di New York; se accettato dalle 16:00 in poi, il giorno di borsa dopo."""
    t = pd.Timestamp(acc[:19], tz="UTC").tz_convert("America/New_York")
    g = t.tz_localize(None).normalize() + (pd.Timedelta(days=1 if t.hour >= 16 else 0))
    if g < cal[0]:
        return None
    i = int(cal.searchsorted(g))
    return i if i < len(cal) else None


def leggi_societa() -> list[dict]:
    out = []
    for f in sorted((SEC / "moduli").glob("*.json.gz")):
        with gzip.open(f, "rt", encoding="utf-8") as g:
            out.append(json.load(g))
    return out


def eventi_di(soc: dict, cal: pd.DatetimeIndex) -> list[dict]:
    """Primo deposito di uno fra i quattro moduli, se la societa' non ha avuto un altro EVENTO nei 180 giorni di borsa prima (VERIFICA.md 1)."""
    cand = sorted(((m[2], m[0], m[1], m[4]) for m in soc["moduli"] if m[0] in FORME_EVENTO))
    out, ultimo = [], None
    for acc, forma, dep, doc in cand:
        D = giorno_D(acc, cal)
        if D is None:
            continue
        if ultimo is not None and D - ultimo <= ATTESA_EVENTI:
            continue
        ultimo = D
        if EVENTI_DA <= cal[D] <= EVENTI_A:
            out.append({"cik": soc["cik"], "nome": soc["nome"], "forma": forma, "acc": acc, "deposito": dep, "D": D})
    return out


def simbolo_evento(soc: dict, acc_evento: str) -> tuple[str | None, str]:
    """Simbolo dall'ultimo 10-K o 10-Q accettato PRIMA dell'evento. Restituisce (simbolo, motivo se manca)."""
    prima = [m for m in soc["moduli"] if m[0] in ("10-K", "10-Q") and m[2] < acc_evento]
    if not prima:
        return None, "nessun 10-K o 10-Q prima dell'evento"
    doc = max(prima, key=lambda m: m[2])[4]
    s = simbolo_da_documento(doc)
    return (s, "") if s else (None, f"documento senza simbolo valido ({doc[:30]})")


def primo_nse(soc: dict, acc_evento: str) -> str | None:
    n = sorted(m[1] for m in soc["moduli"] if m[0] == "25-NSE" and m[2] >= acc_evento)
    return n[0] if n else None


# ================================================================== i prezzi di un simbolo
def percorso(s: str, tipo: str) -> Path:
    return DATI / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_{tipo}.csv.gz"


def ha_prezzi(s: str) -> bool:
    return percorso(s, "raw").exists() and percorso(s, "all").exists()


def carica(s: str, cal: pd.DatetimeIndex) -> dict | None:
    """Un simbolo sul calendario: raw (Close, High, Low) e aggiustati (Open, Close), volume. Righe con volume 0 o prezzo non positivo tolte."""
    if not ha_prezzi(s):
        return None
    r = pd.read_csv(percorso(s, "raw")); a = pd.read_csv(percorso(s, "all"))
    for d in (r, a):
        d["ora"] = pd.to_datetime(d["ora"].str[:10])
    r = vault.taglia(r.set_index("ora")); a = vault.taglia(a.set_index("ora"))
    if not len(r):
        return None
    primo_volume_0 = bool(r["Volume"].iloc[0] <= 0)
    j = r.join(a[["Open", "Close"]], rsuffix="_a", how="inner")
    j = j[(j["Volume"] > 0) & (j["Close"] > 0) & (j["Open_a"] > 0) & (j["Close_a"] > 0)]
    j = j[j.index.isin(cal)]
    if len(j) < 2:
        return None
    pos = cal.get_indexer(j.index)
    n = len(cal)

    def arr(c):
        x = np.full(n, np.nan); x[pos] = j[c].to_numpy(float); return x
    return {"s": s, "pos": pos, "Cr": arr("Close"), "H": arr("High"), "L": arr("Low"), "V": arr("Volume"), "O": arr("Open_a"), "C": arr("Close_a"),
            "primo_volume_0": primo_volume_0}


# ================================================================== validita' dell'evento (simboli riusati, REGOLE: Dato 15)
def validita(sym: dict, D: int, nse_data, cal: pd.DatetimeIndex, ignora: tuple = ()) -> str:
    """Vuoto = valido. Ordine dei motivi come VERIFICA.md 5. Usa SOLO i prezzi fino al giorno D, tranne il controllo (d) che per regola guarda i prezzi dopo il 25-NSE."""
    pos, C_, Cr = sym["pos"], sym["C"], sym["Cr"]
    if np.isnan(C_[D]):
        return "nessun prezzo nel giorno D"
    prima = pos[pos <= D]
    fin = prima[prima >= D - FINESTRA_VUOTI]
    if len(fin) > 1 and np.diff(fin).max() > MAX_VUOTO:
        return "(a) vuoto di prezzo oltre 20 giorni nei 252 prima"
    if "b" not in ignora and (pos < D).sum() < MIN_STORIA:
        return "(b) meno di 60 giorni di prezzo prima"
    if sym["primo_volume_0"]:
        return "(c) il primo giorno del simbolo senza volume"
    if nse_data is not None and cal[pos[-1]] > pd.Timestamp(nse_data) + pd.Timedelta(days=DOPO_NSE):
        return "(d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'"
    if "e" not in ignora and not Cr[D] >= PREZZO_MIN:
        return "(e) prezzo di chiusura non aggiustato sotto 3 dollari"
    return ""


def rapporto(sym: dict, k: int) -> float:
    """Rapporto raw/aggiustato all'ultima barra fino al giorno k."""
    p = sym["pos"][sym["pos"] <= k]
    return float(sym["Cr"][p[-1]] / sym["C"][p[-1]])


def frazionato(sym: dict, D: int) -> bool:
    return abs(rapporto(sym, D + 5) / rapporto(sym, D - 1) - 1) > SOGLIA_SPLIT


def inchiodato(sym: dict, D: int) -> bool:
    """Prezzo inchiodato (REGOLE): usa SOLO i giorni D..D+5."""
    C_, Cr = sym["C"], sym["Cr"]
    if D + 5 >= len(C_) or np.isnan(C_[D:D + 6]).any():
        return False
    c = C_[D:D + 6]
    rr = np.abs(c[1:] / c[:-1] - 1)
    rng = (sym["H"][D + 1:D + 6] - sym["L"][D + 1:D + 6]) / Cr[D + 1:D + 6]
    return bool((rr <= INCH[0]).all() and (rng <= INCH[1]).all() and abs(c[5] / c[0] - 1) <= INCH[2])


# ================================================================== piano delle posizioni
def uscita(sym: dict, E_: int, stop: bool, n: int) -> tuple[int, str, str]:
    """(giorno, 'chiusura'|'apertura', motivo). Uscita dalla borsa = ultimo prezzo prima degli ultimi 20 giorni dei dati (come la prova 66)."""
    U = int(sym["pos"][-1])
    fine = n - 1
    uscito_borsa = U < n - 20
    X = E_ + TENUTA
    limite = min(X, U if uscito_borsa else fine, fine)
    if stop:
        soglia = STOP * sym["O"][E_]
        for t in range(E_, limite):
            if not np.isnan(sym["C"][t]) and sym["C"][t] < soglia:
                return t + 1, "apertura", "stop"
    if X <= fine and (not uscito_borsa or X <= U):
        return X, "chiusura", "tenuta"
    if uscito_borsa and U < X:
        return U, "chiusura", "uscito dalla borsa"
    return min(U, fine), "chiusura", "fine del periodo di sviluppo"


def piano(v: int, eventi: list[dict], n: int, filtro: bool | None = None, stop: bool | None = None, tetto: float | None = None, L: float | None = None):
    """Accordi tenuti: ordine all'apertura di D+6; con piu' di L/tetto accordi aperti si saltano i piu' recenti (per sempre)."""
    p = dict(VARIANTI[v])
    if filtro is not None: p["filtro"] = filtro
    if stop is not None: p["stop"] = stop
    if tetto is not None: p["tetto"] = tetto
    if L is not None: p["L"] = L
    massimo = int(round(p["L"] / p["tetto"] + 1e-9))
    info = {"eventi_validi": 0, "non_inchiodati": 0, "senza_barra_D6": 0, "fine_dati": 0, "simbolo_aperto": 0, "posti_pieni": 0, "massimo_aperti": massimo}
    cand = []
    for e in eventi:
        if p["filtro"] and not e["inchiodato"]:
            info["non_inchiodati"] += 1; continue
        info["eventi_validi"] += 1
        sym, E_ = e["sym"], e["D"] + 6
        if E_ >= n or np.isnan(sym["O"][E_]):
            info["senza_barra_D6"] += 1; continue
        if E_ + 20 > n - 1:
            info["fine_dati"] += 1; continue
        X, modo, motivo = uscita(sym, E_, p["stop"], n)
        if X <= E_:
            info["fine_dati"] += 1; continue
        cand.append({"sym": sym, "simbolo": e["simbolo"], "cik": e["cik"], "forma": e["forma"], "D": e["D"], "E": E_, "X": X, "modo": modo, "motivo": motivo})
    cand.sort(key=lambda q: (q["E"], q["D"], q["simbolo"]))
    tenute = []
    for q in cand:
        aperte = [a for a in tenute if a["E"] <= q["E"] and ((a["X"] > q["E"]) if a["modo"] == "apertura" else (a["X"] >= q["E"]))]
        if any(a["simbolo"] == q["simbolo"] for a in aperte):
            info["simbolo_aperto"] += 1; continue
        if len(aperte) >= massimo:
            info["posti_pieni"] += 1; continue
        tenute.append(q)
    info["tenute"] = len(tenute)
    return tenute, info, p


def pesi(n_aperti: int, tetto: float, L: float) -> float:
    """Peso di ogni accordo aperto: min(tetto, L / n) (REGOLE: «Capitale diviso»)."""
    return min(tetto, L / n_aperti) if n_aperti > 0 else 0.0


# ================================================================== il conto
def riempi(sym: dict) -> dict:
    if "Cf" not in sym:
        cf = pd.Series(sym["C"]).ffill()
        of = pd.Series(sym["O"]).fillna(cf.shift(1))
        sym["Cf"] = cf.to_numpy(float); sym["Of"] = of.to_numpy(float)
    return sym


def tassi(cal: pd.DatetimeIndex, i0: int) -> tuple[np.ndarray, np.ndarray, pd.Series]:
    """(tasso giornaliero dei contanti, costo giornaliero del prestito, contanti per l'esame). Tasso del giorno prima: nessuno sguardo avanti."""
    idx = cal[i0:]
    cont = contanti_giornalieri(cal)
    d = vault.taglia(pd.read_csv(DATI / "p61_fred_DFF.csv", index_col=0, parse_dates=True)).sort_index()
    dff = pd.to_numeric(d["DFF"], errors="coerce")
    dff = dff.reindex(dff.index.union(cal)).ffill().shift(1).reindex(cal) / 100.0
    prestito = (dff / GIORNI + RICARGO_PRESTITO / GIORNI).fillna(RICARGO_PRESTITO / GIORNI)
    return cont.to_numpy(float), prestito.to_numpy(float), contanti_giornalieri(idx)


def simula(tenute: list[dict], cal: pd.DatetimeIndex, i0: int, cont: np.ndarray, prestito: np.ndarray, L: float, tetto: float,
           costo_incasso: bool = False, scarto: float = SCARTO) -> pd.DataFrame:
    """Capitale 1 il primo giorno. Ogni giorno: interessi sui contanti (o costo del prestito se negativi); all'apertura in cui un accordo entra, esce con stop,
    o il giorno dopo un'uscita alla chiusura: tutti gli accordi aperti tornano a min(tetto, L/n) del valore del conto; fra due eventi i pesi scorrono con i prezzi.
    Uscita alla chiusura: nessun costo se il titolo e' uscito dalla borsa (incasso), a meno di costo_incasso."""
    n = len(cal)
    cash, eq_prec = 1.0, 1.0
    quote: dict[int, float] = {}                  # indice dell'accordo -> numero di azioni
    entra = {}; esce_ap = {}; esce_ch = {}
    for k, q in enumerate(tenute):
        entra.setdefault(q["E"], []).append(k)
        (esce_ap if q["modo"] == "apertura" else esce_ch).setdefault(q["X"], []).append(k)
    righe, rebal_domani = [], False
    for t in range(i0, n):
        cash += cash * (cont[t] if cash >= 0 else prestito[t])
        costo = 0.0
        trig = rebal_domani or t in entra or t in esce_ap
        rebal_domani = False
        if trig:
            for k in esce_ap.get(t, []):
                q = tenute[k]; s = riempi(q["sym"])
                if k in quote:
                    v = quote[k] * s["Of"][t]; cash += v - v * (COMM + scarto); costo += v * (COMM + scarto); del quote[k]
            for k in entra.get(t, []):
                quote[k] = 0.0
            if quote:
                mv = sum(quote[k] * riempi(tenute[k]["sym"])["Of"][t] for k in quote)
                eq_ap = cash + mv
                w = pesi(len(quote), tetto, L)
                costo_stimato = 0.0
                for passo in (0, 1):                                   # secondo passo: i costi del movimentato escono dal valore da dividere
                    eq_eff = eq_ap - costo_stimato
                    mosse = {}
                    for k in quote:
                        s = tenute[k]["sym"]
                        mosse[k] = w * eq_eff / s["Of"][t] - quote[k]
                    costo_stimato = sum(abs(d) * tenute[k]["sym"]["Of"][t] * (COMM + scarto) for k, d in mosse.items())
                for k, d in mosse.items():
                    s = tenute[k]["sym"]
                    c = abs(d) * s["Of"][t] * (COMM + scarto)
                    cash -= d * s["Of"][t] + c; costo += c; quote[k] += d
        for k in esce_ch.get(t, []):
            if k in quote:
                q = tenute[k]; s = riempi(q["sym"])
                v = quote[k] * s["Cf"][t]
                c = v * (COMM + scarto) if (q["motivo"] != "uscito dalla borsa" or costo_incasso) and q["motivo"] != "fine del periodo di sviluppo" else 0.0
                if q["motivo"] == "fine del periodo di sviluppo":
                    continue                       # posizione aperta al 31/12/2024: valutata a quella chiusura, non venduta
                cash += v - c; costo += c; del quote[k]; rebal_domani = True
        mv_fine = sum(quote[k] * riempi(tenute[k]["sym"])["Cf"][t] for k in quote)
        eq = cash + mv_fine
        righe.append((cal[t], eq / eq_prec - 1, costo / eq_prec, len(quote), mv_fine / eq))
        eq_prec = eq
    return pd.DataFrame(righe, columns=["data", "netto", "costo", "posizioni", "esposizione"]).set_index("data")


# ================================================================== misure per accordo
def misure_accordi(tenute: list[dict], cal) -> dict:
    falliti = grandi_perdite = 0
    usciti, per_fonte = [], {"tender": [], "fusione": []}
    anni = {}
    for q in tenute:
        s = riempi(q["sym"])
        c = s["Cf"][q["E"]:q["X"] + 1]
        rr = c[1:] / c[:-1] - 1
        primo = c[0] / s["Of"][q["E"]] - 1
        if min(float(np.nanmin(rr)) if len(rr) else 0.0, primo) <= -0.15:
            falliti += 1
        q["rend"] = float((s["Of"][q["X"]] if q["modo"] == "apertura" else s["Cf"][q["X"]]) / s["Of"][q["E"]] - 1)
        q["minimo"] = float(np.nanmin(c) / s["Of"][q["E"]] - 1)
        if q["minimo"] <= -0.15:
            grandi_perdite += 1
        if q["motivo"] == "uscito dalla borsa":
            usciti.append(q["rend"])
        per_fonte["tender" if q["forma"] in ("SC14D9C", "SC 14D9") else "fusione"].append(q["rend"])
        a = cal[q["E"]].year; anni[a] = anni.get(a, 0) + 1
    m = lambda l: float(np.mean(l)) if l else float("nan")
    return {"n": len(tenute), "falliti": falliti, "perdita_oltre_15_in_tenuta": grandi_perdite, "n_usciti_borsa": len(usciti), "rend_medio_usciti": m(usciti),
            "quota_usciti_perdita_15": float(np.mean([r <= -0.15 for r in usciti])) if usciti else float("nan"),
            "rend_medio_accordo": m([q["rend"] for q in tenute]), "rend_medio_tender": m(per_fonte["tender"]), "n_tender": len(per_fonte["tender"]),
            "rend_medio_fusione": m(per_fonte["fusione"]), "n_fusione": len(per_fonte["fusione"]),
            "tenuta_media": m([q["X"] - q["E"] for q in tenute]), "accordi_per_anno": dict(sorted(anni.items()))}


# ================================================================== esame
def valuta(v: int, sim: pd.DataFrame, ctrl: pd.Series | None, spy_s: pd.Series, spy_pari: pd.Series, cont_s: pd.Series, v_lista: list, tenute, info, cal, sim_costo, sim_alto) -> dict:
    x = sim["netto"]
    ex = E.esame(x, spy_s, contanti=cont_s)
    m, iv, cs = ex["misure"], ex["in_vigore"], ex["confronto_spy"]
    pN = C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], v_lista, N_PROVE)
    pAlt = {k: C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], v_lista, n) for k, n in N_ALTRI.items()}
    conto = E.misure(x)
    ecc = x - cont_s.reindex(x.index).fillna(0.0)
    anno = lambda s, a, da=None, a_=None: float((1 + s[(s.index.year == a) & ((s.index >= da) if da else True) & ((s.index <= a_) if a_ else True)]).prod() - 1)
    em = misure_accordi(tenute, cal)
    pari = E.esame(x, spy_pari, contanti=cont_s)["confronto_spy"]
    r = {"variante": v, **VARIANTI[v], "giorni": len(x), "accordi": len(tenute), **info, **em,
         "sharpe": m["sharpe"], "annuo_oltre_contanti": m["annuo_somma"], "annuo_conto_composto": conto["annuo_composto"], "discesa_max_conto": conto["discesa_max"],
         "discesa_max_oltre_contanti": m["discesa_max"], "t_robusto": iv["t_robusto"], "t_semplice": iv["t_semplice"], "giorni_efficaci": iv["giorni_efficaci"],
         "t_controllo_65": ex["controllo_65_ritardi"]["t_robusto"], "prob_senza_sconto": iv["probabilita"], "prob_sconto": pN, "prob_altri_N": pAlt,
         "soglia_sharpe_sconto": C.soglia_sharpe(v_lista, N_PROVE), "sharpe_spy": cs["misure"]["sharpe"], "annuo_spy_oltre_contanti": cs["misure"]["annuo_somma"],
         "prob_battere_spy": cs["probabilita_di_battere_lo_spy"], "sharpe_spy_pari_esposizione": pari["misure"]["sharpe"], "prob_battere_spy_pari_esposizione": pari["probabilita_di_battere_lo_spy"],
         "per_anno_oltre_contanti": ex["per_anno_composto"], "per_anno_conto": {int(a): float((1 + g).prod() - 1) for a, g in x.groupby(x.index.year)},
         "anni_non_positivi": ex["esame"]["anni_non_positivi"],
         "anno_2018": anno(ecc, 2018), "anno_2020": anno(ecc, 2020), "febbraio_aprile_2020": anno(ecc, 2020, pd.Timestamp("2020-02-01"), pd.Timestamp("2020-04-30")),
         "marzo_2020": anno(ecc, 2020, pd.Timestamp("2020-03-01"), pd.Timestamp("2020-03-31")), "marzo_2020_conto": anno(x, 2020, pd.Timestamp("2020-03-01"), pd.Timestamp("2020-03-31")),
         "anno_2020_senza_feb_apr": float((1 + ecc[(ecc.index.year == 2020) & ((ecc.index.month < 2) | (ecc.index.month > 4))]).prod() - 1),
         "anno_2021": anno(ecc, 2021), "anno_2022": anno(ecc, 2022), "anno_2022_conto": anno(x, 2022),
         "correlazione_spy": float(np.corrcoef(x.values, spy_s.reindex(x.index).values)[0, 1]),
         "posizioni_in_media": float(sim["posizioni"].mean()), "quota_tempo_5_accordi": float((sim["posizioni"] >= 5).mean()),
         "esposizione_media": float(sim["esposizione"].mean()), "esposizione_max": float(sim["esposizione"].max()),
         "costo_annuo": float(sim["costo"].sum() / (len(x) / GIORNI)), "costo_medio_per_accordo": float(sim["costo"].sum() / max(len(tenute), 1)),
         "sharpe_con_costo_incasso": E.esame(sim_costo["netto"], None, contanti=cont_s)["misure"]["sharpe"],
         "sharpe_scarto010": E.esame(sim_alto["netto"], None, contanti=cont_s)["misure"]["sharpe"],
         "annuo_oltre_contanti_scarto010": E.esame(sim_alto["netto"], None, contanti=cont_s)["misure"]["annuo_somma"],
         "anni_con_meno_di_3_accordi": [a for a in range(2016, 2025) if em["accordi_per_anno"].get(a, 0) < 3]}
    if ctrl is not None:
        c6 = E.esame(x, ctrl, contanti=cont_s)["confronto_spy"]
        r["sharpe_controllo"] = c6["misure"]["sharpe"]; r["prob_battere_v6"] = c6["probabilita_di_battere_lo_spy"]
    else:
        r["sharpe_controllo"] = m["sharpe"]; r["prob_battere_v6"] = None
    motivi = []
    if not m["annuo_somma"] > 0: motivi.append("netto oltre i contanti non positivo")
    if r["anni_non_positivi"]: motivi.append("anni non positivi " + ",".join(map(str, r["anni_non_positivi"])))
    if iv["t_robusto"] < E.SOGLIA_T: motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if pN < E.SOGLIA_PROBABILITA: motivi.append(f"probabilita' con sconto N={N_PROVE} {pN:.2f} sotto 0,80")
    if ctrl is not None and r["prob_battere_v6"] < E.SOGLIA_PROBABILITA: motivi.append(f"non batte il controllo (probabilita' {r['prob_battere_v6']:.2f})")
    if r["prob_battere_spy"] < E.SOGLIA_PROBABILITA: motivi.append(f"non batte lo SPY (probabilita' {r['prob_battere_spy']:.2f})")
    r["motivi"] = motivi; r["promettente"] = not motivi
    return r


def impronta(v: dict) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True).encode()).hexdigest()[:10]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=str(QUI)).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def registra(riga: dict) -> None:
    RIS.mkdir(exist_ok=True)
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def riga_da(v: int, r: dict | None, errore: str | None = None, note: str = "") -> dict:
    par = VARIANTI[v]
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 70, "variante": par["nome"], "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    f = lambda x: "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)
    vals = {"giorni": r["giorni"], "accordi": r["accordi"], "sharpe_oltre_contanti": f(r["sharpe"]), "annuo_conto_composto": f(r["annuo_conto_composto"]),
            "annuo_oltre_contanti": f(r["annuo_oltre_contanti"]), "discesa_max_conto": f(r["discesa_max_conto"]), "t_robusto": f(r["t_robusto"]), "prob_sconto_N15": f(r["prob_sconto"]),
            "prob_senza_sconto": f(r["prob_senza_sconto"]), "prob_battere_v6_stessi_pesi": f(r["prob_battere_v6"]), "prob_battere_spy": f(r["prob_battere_spy"]),
            "esposizione_media": f(r["esposizione_media"]), "esposizione_max": f(r["esposizione_max"]), "falliti": r["falliti"], "costo_medio_per_accordo": f(r["costo_medio_per_accordo"])}
    return {**base, **vals, "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"])), "esito": "promettente" if r["promettente"] else "non promettente",
            "note": note + "; ".join(r["motivi"])}


# ================================================================== simboli, controllo, corsa
def tutti_gli_eventi(cal, riserva: bool = False):
    """Eventi di tutte le societa' con simbolo derivato (nessun prezzo). Restituisce (eventi, societa' per CIK)."""
    societa = leggi_societa()
    per_simbolo: dict[str, set] = {}
    for soc in societa:
        for m in soc["moduli"]:
            if m[0] in ("10-K", "10-Q"):
                s = simbolo_da_documento(m[4])
                if s:
                    per_simbolo.setdefault(s, set()).add(soc["cik"])
    prefissi = {s for s, c in per_simbolo.items() if len(c) >= MAX_CIK_PER_SIMBOLO}
    ev = []
    for soc in societa:
        for e in eventi_di(soc, cal):
            s, mot = simbolo_evento(soc, e["acc"])
            if s in prefissi:
                s, mot = None, f"simbolo «{s}» derivato da {len(per_simbolo[s])} societa' diverse: prefisso di un fornitore di documenti"
            e["via_riserva"] = False
            if s is None and riserva:
                # SOLO DIAGNOSTICA (VERIFICA.md 22): simbolo dal 10-K o 10-Q piu' recente prima dell'evento con un prefisso che sembra un simbolo
                for m in sorted((m for m in soc["moduli"] if m[0] in ("10-K", "10-Q") and m[2] < e["acc"]), key=lambda m: m[2], reverse=True):
                    x = simbolo_da_documento(m[4])
                    if x and x not in prefissi:
                        s, mot, e["via_riserva"] = x, "", True
                        break
            e["simbolo"], e["motivo_simbolo"] = s, mot
            e["nse"] = primo_nse(soc, e["acc"]); e["tickers_oggi"] = ",".join(soc.get("tickers_oggi", []))
            ev.append(e)
    return ev, {s["cik"]: s for s in societa}, prefissi


def cmd_simboli() -> None:
    cal = calendario()
    ev, _, prefissi = tutti_gli_eventi(cal, riserva=True)
    d = pd.DataFrame([{k: v for k, v in e.items()} for e in ev])
    d["data_D"] = [cal[i].date() for i in d["D"]]
    d.to_csv(SEC / "eventi_simboli.csv", index=False)
    serve = sorted({s for s in d["simbolo"].dropna() if not ha_prezzi(s)})
    pd.DataFrame({"simbolo": serve}).to_csv(SEC / "simboli_da_scaricare.csv", index=False)
    print(f"eventi {len(d)}; con simbolo {d['simbolo'].notna().sum()}; simboli {d['simbolo'].nunique()}; prefissi di fornitori scartati {len(prefissi)}; prezzi da scaricare {len(serve)}")


def prepara_eventi(cal, riserva: bool = False):
    """Per ogni evento: validita' (con i prezzi), frazionamento. Nessun rendimento di strategia."""
    ev, soc, _ = tutti_gli_eventi(cal, riserva)
    cache: dict[str, dict | None] = {}
    n = len(cal)
    for e in ev:
        e["sym"] = None; e["scartato"] = ""; e["larga"] = False
        if not e["simbolo"]:
            e["scartato"] = "senza simbolo: " + e["motivo_simbolo"]; continue
        s = e["simbolo"]
        if s not in cache:
            cache[s] = carica(s, cal)
        sym = cache[s]
        if sym is None:
            e["scartato"] = "senza prezzi Alpaca"; continue
        nse = e["nse"] or None
        e["larga"] = validita(sym, e["D"], nse, cal, ignora=("b", "e")) == "" and not frazionato(sym, e["D"])
        mot = validita(sym, e["D"], nse, cal)
        if mot:
            e["scartato"] = mot; continue
        if frazionato(sym, e["D"]):
            e["scartato"] = "frazionamento o dividendo straordinario fra D-1 e D+5"; continue
        e["sym"] = sym
    return ev


def controllo(ev=None, cal=None, riserva_righe=None) -> bool:
    RIS.mkdir(exist_ok=True)
    cal = calendario() if cal is None else cal
    ev = prepara_eventi(cal) if ev is None else ev
    tot = len(ev)
    validi = [e for e in ev if e["sym"] is not None]
    def categoria(m):
        if m.startswith("senza simbolo: simbolo"): return "senza simbolo: prefisso di un fornitore di documenti"
        if m.startswith("senza simbolo: documento"): return "senza simbolo: documento principale senza simbolo valido"
        return m
    mot = pd.Series([categoria(e["scartato"]) for e in ev if e["scartato"]], dtype=str)
    motivi = mot.value_counts()
    d = pd.DataFrame([{"societa": e["nome"], "cik": e["cik"], "simbolo": e["simbolo"], "modulo": e["forma"], "deposito": e["deposito"], "D": cal[e["D"]].date(), "scartato": e["scartato"]} for e in ev])
    d.to_csv(RIS / "eventi_validita.csv", index=False)
    a_pari = [e for e in ev if e["simbolo"] and e["tickers_oggi"]]
    coincide = sum(e["simbolo"] in e["tickers_oggi"].split(",") for e in a_pari)
    quota = len(validi) / tot if tot else 0.0
    righe = ["# Prova 70: copertura dei simboli (nessun rendimento calcolato)", "",
             f"Societa' con moduli scaricati: {len(set(e['cik'] for e in ev))} con almeno un evento; eventi trovati 2016-2023 (regola dei 180 giorni di borsa applicata): **{tot}**.",
             f"Eventi con simbolo valido (tutti i controlli a-e, prezzi presenti, nessun frazionamento): **{len(validi)} = {quota*100:.1f}%** (soglia 60%).",
             f"Lettura piu' larga (solo simbolo, prezzi e controlli a, c, d; senza b ed e): {sum(e['larga'] for e in ev)} eventi.",
             f"Per forma del modulo (eventi trovati / validi): " + ", ".join(f"{f} {sum(e['forma']==f for e in ev)}/{sum(e['forma']==f and e['sym'] is not None for e in ev)}" for f in FORME_EVENTO),
             f"Senza il rifiuto dei prefissi dei fornitori (simbolo accettato com'e' se 1-5 lettere e non d + cifre): {sum(1 for e in ev if e['sym'] is not None) + sum(1 for e in ev if e['scartato'].startswith('senza simbolo: simbolo'))} eventi al massimo (alcuni cadrebbero ai controlli successivi; i simboli sarebbero di societa' sbagliate).",
             *(riserva_righe or []),
             "Per anno (trovati / validi): " + ", ".join(f"{a} {sum(cal[e['D']].year==a for e in ev)}/{sum(cal[e['D']].year==a and e['sym'] is not None for e in ev)}" for a in range(2016, 2024)), "",
             "Scartati per motivo (primo motivo che scatta):"] + [f"* {k}: {v}" for k, v in motivi.items()] + [
             "", f"Diagnostica (non usata per scegliere): per le societa' ancora quotate oggi il simbolo dal documento coincide con un simbolo di oggi in {coincide} casi su {len(a_pari)}.",
             "", "## Scartati per simbolo riusato (a, c, d) con il simbolo, la societa' e il giorno D"]
    for e in ev:
        if e["scartato"].startswith(("(a)", "(c)", "(d)")):
            righe.append(f"* {e['simbolo']} | {e['nome'][:40]} | {cal[e['D']].date()} | {e['scartato']}")
    righe += ["", "## Scartati perche' il simbolo non si ricava o e' il prefisso di un fornitore (primi 60)"]
    righe += [f"* {e['nome'][:40]} | {cal[e['D']].date()} | {e['scartato']}" for e in ev if e["scartato"].startswith("senza simbolo")][:60]
    righe += ["", ("**MISURABILE**: la copertura e' almeno il 60%." if quota >= COPERTURA_MIN else "**NON MISURABILE**: la copertura e' sotto il 60% (REGOLE): nessun rendimento calcolato.")]
    (RIS / "copertura.md").write_text("\n".join(righe) + "\n", encoding="utf-8")
    print("\n".join(righe[:16]))
    return quota >= COPERTURA_MIN


def righe_riserva(cal, ev_main) -> list[str]:
    """DIAGNOSTICA (non decide): copertura se, quando il documento piu' recente non da' un simbolo, si risale ai 10-K e 10-Q precedenti. Nessun rendimento."""
    ev = prepara_eventi(cal, riserva=True)
    v = [e for e in ev if e["sym"] is not None]
    return [f"Diagnostica di riserva (non scritta nelle regole, non usata per decidere): risalendo ai 10-K e 10-Q precedenti per il simbolo, eventi con simbolo valido {len(v)} su {len(ev)} = "
            f"{len(v)/max(len(ev),1)*100:.1f}% (di cui {sum(e['via_riserva'] for e in v)} dal simbolo di riserva)."]


def pari_esposizione(spy_r: pd.Series, cont_s: pd.Series, e: float) -> pd.Series:
    return e * spy_r + (1 - e) * cont_s.reindex(spy_r.index).fillna(0.0)


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    cal = calendario()
    ev = prepara_eventi(cal)
    if not controllo(ev, cal, righe_riserva(cal, ev)):
        print("NON MISURABILE: nessun rendimento calcolato.")
        if registrare:
            for v in VARIANTI:
                r = riga_da(v, None, "NON MISURABILE: copertura dei simboli sotto il 60% (RISULTATI e copertura.md); nessun rendimento calcolato")
                r["esito"] = "NON MISURABILE"; registra(r)
        return None
    n = len(cal)
    i0 = int(cal.searchsorted(INIZIO_CONTO))
    for e in ev:
        if e["sym"] is not None:
            e["inchiodato"] = inchiodato(e["sym"], e["D"])
    validi = [e for e in ev if e["sym"] is not None]
    cont, prestito, cont_s = tassi(cal, i0)
    s = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    spy_r = s["Adj Close"].reindex(cal).pct_change().iloc[i0:].fillna(0.0)
    sim, piani, falliti, ctrl = {}, {}, {}, {}
    for v in VARIANTI:
        try:
            ten, info, p = piano(v, validi, n)
            piani[v] = (ten, info, p)
            sim[v] = (simula(ten, cal, i0, cont, prestito, p["L"], p["tetto"]), simula(ten, cal, i0, cont, prestito, p["L"], p["tetto"], costo_incasso=True),
                      simula(ten, cal, i0, cont, prestito, p["L"], p["tetto"], scarto=SCARTO_ALTO))
            vault.controlla_serie(sim[v][0])
            if v != 6:
                tc, _, pc = piano(v, validi, n, filtro=False)
                ctrl[v] = simula(tc, cal, i0, cont, prestito, pc["L"], pc["tetto"])["netto"]
        except Exception as e:
            falliti[v] = f"{e!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
    ok = [v for v in sim]
    exc = {f"V{v}": sim[v][0]["netto"] - cont_s for v in ok}
    gr = C.gruppi(exc) if len(exc) > 1 else []
    tutti = [{"sharpe": E.sharpe(x), "giorni": len(x)} for x in exc.values()]
    v_lista = C.v_simmetrica(gr if gr else tutti)
    if len(v_lista) < 2:
        v_lista = [g["sharpe"] for g in (gr or tutti)]
    out = []
    for v in VARIANTI:
        r = None
        if v not in falliti:
            try:
                ten, info, p = piani[v]
                spy_pari = pari_esposizione(spy_r, cont_s, float(sim[v][0]["esposizione"].mean()))
                r = valuta(v, sim[v][0], ctrl.get(v), spy_r, spy_pari, cont_s, v_lista, ten, info, cal, sim[v][1], sim[v][2])
                r["n_gruppi"] = len(gr)
            except Exception as e:
                falliti[v] = f"{e!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
        if r is None:
            out.append({"variante": v, "errore": falliti[v]})
            if registrare: registra(riga_da(v, None, falliti[v]))
            continue
        out.append(r)
        if registrare: registra(riga_da(v, r, note=f"CORSA VALIDA; N={N_PROVE}; controllo = stessa variante senza filtro (stessi pesi, tetto, stop); "))
    scrivi_eventi(ev, piani, cal)
    (RIS / "varianti.json").write_text(json.dumps({"varianti": out, "gruppi_per_correlazione": len(gr), "sharpe_v": v_lista}, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    d = pd.DataFrame({f"V{v}": sim[v][0]["netto"] for v in ok} | {f"controllo_V{v}": c for v, c in ctrl.items()} | {"SPY": spy_r})
    d.to_csv(RIS / "rendimenti_giornalieri.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    for r in out:
        if "errore" in r:
            print(r["variante"], r["errore"][:100]); continue
        print(f"{r['nome']}: acc {r['accordi']} sh {r['sharpe']:.2f} ann.conto {r['annuo_conto_composto']*100:.1f}% t {r['t_robusto']:.2f} pN {r['prob_sconto']:.2f} "
              f"vsV6 {r['prob_battere_v6']} vsSPY {r['prob_battere_spy']:.2f} anni neg {r['anni_non_positivi']} esp {r['esposizione_media']*100:.0f}% -> {'PROMETTENTE' if r['promettente'] else 'no'}")
    return out


def scrivi_eventi(ev, piani, cal) -> None:
    ten1 = {(q["cik"], q["D"]): q for q in piani.get(1, ([], {}, {}))[0]}
    righe = []
    for e in ev:
        q = ten1.get((e["cik"], e["D"]))
        righe.append({"societa": e["nome"], "cik": e["cik"], "simbolo": e["simbolo"], "modulo": e["forma"], "D": cal[e["D"]].date(), "inchiodato": e.get("inchiodato", ""),
                      "ingresso_V1": cal[q["E"]].date() if q else "", "uscita_V1": cal[q["X"]].date() if q else "", "motivo_uscita_V1": q["motivo"] if q else "",
                      "scartato": e["scartato"]})
    pd.DataFrame(righe).to_csv(RIS / "eventi.csv", index=False)


if __name__ == "__main__":
    if "--simboli" in sys.argv:
        cmd_simboli()
    elif "--controllo" in sys.argv:
        _cal = calendario(); _ev = prepara_eventi(_cal)
        controllo(_ev, _cal, righe_riserva(_cal, _ev))
    else:
        principale(registrare="--prova" not in sys.argv)
