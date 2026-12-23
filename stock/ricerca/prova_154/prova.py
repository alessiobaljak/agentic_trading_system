"""Prova 154: contro i soldi che entrano ed escono dai fondi quotati. Regole: REGOLE.md; letture: AMBIGUITA.md.

    python3 -W ignore -m stock.ricerca.prova_154.prova
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import subprocess
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_154.scarica import DATI, FONDI, YAHOO

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
SEME, ESTRAZIONI = 154, 1000
SEC, FINRA = 0.0000206, 0.000166  # FINRA in dollari per azione venduta
DEBITO, PRESTITO, BASE360 = 0.0675, 0.03, 360.0
COSTO_SPY, COSTO_FONDI = 0.0002, 0.0005
PATRIMONIO_MIN, SCAMBI_MIN, STORIA_MIN, FINESTRA_SCAMBI = 50e6, 5e6, 252, 63
NON_FRAZIONAMENTI = {("XLF", "2016-09-19")}  # scorporo di XLRE: le quote non cambiano
# variante: (base, peso base, peso lunghi, peso corti, cadenza, ritardo del flusso in mesi)
VAR = {"V1": ("SSO", 0.5, 0.5, 0.5, "M", 0), "V2": ("SPY", 1.0, 0.5, 0.5, "M", 0), "V3": (None, 0.0, 1.0, 1.0, "M", 0),
       "V4": ("SPY", 0.5, 0.5, 0.0, "M", 0), "V5": ("SSO", 0.5, 0.5, 0.5, "S", 0), "V6": ("SSO", 0.5, 0.5, 0.5, "M", 12)}
PERIODI = {"2016-2024": ("2016-01-01", "2024-12-31"), "2017-2024": ("2017-01-01", "2024-12-31"),
           "2007-2015": ("2007-01-01", "2015-12-31")}
NOMI = FONDI + ["SPY", "SSO"]
ISPY, ISSO, N = len(FONDI), len(FONDI) + 1, len(FONDI)


# ------------------------------------------------------------------ dati
def fattore(indice: pd.DatetimeIndex, splits: dict, simbolo: str) -> pd.Series:
    """Fattore che porta le quote grezze alla base di oggi: si moltiplica per r tutto ciò che viene prima del frazionamento."""
    f = pd.Series(1.0, indice)
    for g, r in splits.items():
        if (simbolo, g) not in NON_FRAZIONAMENTI:
            f[indice < pd.Timestamp(g)] *= r
    return f


def serie_quote(grezzo: pd.DataFrame, cal: pd.DatetimeIndex, splits: dict, simbolo: str) -> dict:
    """Sul calendario di borsa: quote rettificate (ultimo valore noto), patrimonio, giorni di storia."""
    q = grezzo.reindex(cal)
    valido = (q["quote"] > 0) & (q["nav"] > 0)
    qv, nv = q["quote"].where(valido).ffill(), q["nav"].where(valido).ffill()
    return {"rett": qv * fattore(cal, splits, simbolo), "patrimonio": qv * nv, "storia": valido.cumsum()}


def carica() -> dict:
    spy = pd.read_csv(DATI / "yahoo_SPY.csv", index_col=0, parse_dates=True)
    cal = pd.DatetimeIndex(vault.taglia(spy).index)
    splits = json.loads((DATI / "splits.json").read_text())
    T = len(cal)
    rend, chiusa = np.zeros((T, N + 2)), np.full((T, N + 2), np.nan)
    rett, patr, scambi = np.full((T, N), np.nan), np.full((T, N), np.nan), np.full((T, N), np.nan)
    storia = np.zeros((T, N))
    for i, s in enumerate(NOMI):
        p = vault.taglia(pd.read_csv(DATI / f"yahoo_{YAHOO.get(s, s)}.csv", index_col=0, parse_dates=True))
        adj = p["AdjClose"].reindex(cal).ffill()
        rend[:, i] = (adj / adj.shift(1) - 1).fillna(0.0).to_numpy()
        chiusa[:, i] = p["Close"].reindex(cal).ffill().to_numpy()
        if i < N:
            d = (p["Close"] * p["Volume"]).reindex(cal)
            scambi[:, i] = d.rolling(FINESTRA_SCAMBI, min_periods=FINESTRA_SCAMBI).median().to_numpy()
            q = vault.taglia(pd.read_csv(DATI / f"quote_{s}.csv", index_col=0, parse_dates=True))
            x = serie_quote(q, cal, splits.get(s, {}), s)
            rett[:, i], patr[:, i], storia[:, i] = x["rett"], x["patrimonio"], x["storia"]
    pre = pd.read_csv(DATI / "prestabili.csv").set_index("simbolo")
    presta = np.array([bool(pre.loc[s, "easy_to_borrow"]) for s in FONDI])
    return {"cal": cal, "rend": rend, "chiusa": chiusa, "rett": rett, "patr": patr, "scambi": scambi, "storia": storia,
            "presta": presta, "spy": pd.Series(rend[:, ISPY], cal),
            "gg": np.r_[0, np.diff(cal.values).astype("timedelta64[D]").astype(int)]}


# ------------------------------------------------------------------ segnale
def fine_periodo(cal: pd.DatetimeIndex, cadenza: str) -> list[int]:
    """Indice dell'ultimo giorno di borsa di ogni mese (M) o settimana (S)."""
    chiave = cal.to_period("M" if cadenza == "M" else "W-SUN").asi8
    return [i for i in range(len(cal) - 1) if chiave[i] != chiave[i + 1]] + [len(cal) - 1]


def segnali(D: dict, cadenza: str = "M", ritardo: int = 0) -> list[dict]:
    """Per ogni T0: ammessi, F, lunghi e corti. Delle quote usa solo i giorni fino a P = T0 − 1."""
    fp = fine_periodo(D["cal"], cadenza)
    out = []
    for k, t0 in enumerate(fp):
        p = t0 - 1
        if cadenza == "M":
            j = k - ritardo
            if j < 1:
                continue
            a, b = fp[j] - 1, fp[j - 1] - 1
        else:
            a, b = p, p - 5
        if b < 0 or p < 1:
            continue
        F = D["rett"][a] / D["rett"][b] - 1
        ok = ((D["storia"][p - 1] >= STORIA_MIN) & (D["patr"][p] >= PATRIMONIO_MIN) & (D["scambi"][t0] >= SCAMBI_MIN)
              & np.isfinite(F))
        amm = [i for i in range(N) if ok[i]]
        n = max(5, int(math.floor(0.2 * len(amm) + 0.5)))
        if len(amm) < 2 * n:
            out.append({"t0": t0, "ammessi": amm, "n": n, "F": F, "lunghi": [], "corti_tutti": [], "corti": []})
            continue
        su = sorted(amm, key=lambda i: (round(float(F[i]), 12), FONDI[i]))
        giu = sorted(amm, key=lambda i: (-round(float(F[i]), 12), FONDI[i]))
        lunghi = su[:n]
        corti = [i for i in giu if i not in lunghi][:n]
        out.append({"t0": t0, "ammessi": amm, "n": n, "F": F, "lunghi": lunghi, "corti_tutti": corti,
                    "corti": [i for i in corti if D["presta"][i]]})
    return out


def pesi(seg: dict, base, wb: float, wl: float, wc: float, chiave_l="lunghi", chiave_c="corti") -> np.ndarray:
    w = np.zeros(N + 2)
    if base:
        w[NOMI.index(base)] += wb
    if wl and seg[chiave_l]:
        for i in seg[chiave_l]:
            w[i] += wl / len(seg[chiave_l])
    if wc and seg[chiave_c]:
        for i in seg[chiave_c]:
            w[i] -= wc / len(seg[chiave_c])
    return w


# ------------------------------------------------------------------ conto
def simula(D: dict, ordini: dict[int, np.ndarray], dal: str, al: str, costo_fondi: float = COSTO_FONDI,
           senza_costi: bool = False, compensa: bool = False) -> pd.DataFrame:
    """ordini = {indice del giorno di chiusura: pesi obiettivo}. Il primo giorno della serie è il primo di borsa da `dal`;
    le posizioni di partenza sono quelle dell'ultimo ordine precedente, pagate quel primo giorno."""
    cal, rend, chiusa, gg = D["cal"], D["rend"], D["chiusa"], D["gg"]
    i0 = int(cal.searchsorted(pd.Timestamp(dal)))
    i1 = int(cal.searchsorted(pd.Timestamp(al), side="right")) - 1
    costo = np.full(N + 2, costo_fondi)
    costo[ISPY] = COSTO_SPY
    prima = [t for t in ordini if t < i0]
    giorni_ordine = sorted(t for t in ordini if i0 <= t < i1)

    def spese(scambio, t, valore):
        if senza_costi:
            return 0.0
        v = -np.minimum(scambio, 0.0)
        idx = np.nonzero(v)[0]
        tasse = float((v[idx] * (SEC + FINRA / chiusa[t, idx])).sum())
        return float(np.nansum(np.abs(scambio) * costo)) + tasse

    E_prima, pos = 1.0, np.zeros(N + 2)
    costo_iniziale = 0.0
    if prima:
        t = max(prima)
        pos = ordini[t] * E_prima
        costo_iniziale = spese(pos, t, E_prima)
    righe = []
    prossimo, k = (giorni_ordine[0] if giorni_ordine else None), 0
    valore = E_prima
    for t in range(i0, i1 + 1):
        lunghi = float(pos[pos > 0].sum())
        corti = float(-pos[pos < 0].sum())
        debito = 0.0 if senza_costi else max(0.0, lunghi - valore - (corti if compensa else 0.0)) * DEBITO / BASE360 * gg[t]
        prestito = 0.0 if senza_costi else corti * PRESTITO / BASE360 * gg[t]
        nuovo = pos * (1.0 + rend[t])
        utile = float((nuovo - pos).sum())
        pos = nuovo
        v1 = valore + utile - debito - prestito
        c = 0.0
        if t == i0:
            c += costo_iniziale
        # margine di mantenimento alla chiusura, prima degli ordini
        idx = np.nonzero(pos < 0)[0]
        richiesto = 0.25 * float(pos[pos > 0].sum())
        if len(idx):
            px = chiusa[t, idx]
            perc = np.where(px < 5, np.maximum(2.5 / px, 1.0), np.maximum(5.0 / px, 0.30))
            richiesto += float((-pos[idx] * perc).sum())
        esposto = float(np.abs(pos).sum()) / v1
        violato = v1 < richiesto
        if t == prossimo:
            obiettivo = ordini[t] * v1
            c += spese(obiettivo - pos, t, v1)
            pos = obiettivo
            k += 1
            prossimo = giorni_ordine[k] if k < len(giorni_ordine) else None
        v_fine = v1 - c
        righe.append((v_fine / valore - 1, c / valore, debito / valore, prestito / valore, esposto, violato))
        valore = v_fine
    return pd.DataFrame(righe, index=cal[i0:i1 + 1],
                        columns=["netto", "costi", "debito", "prestito", "esposto", "violato"])


def ordini_di(seg: list[dict], v: str, sposta: int = 0, T: int | None = None, **chiavi) -> dict[int, np.ndarray]:
    base, wb, wl, wc, _, _ = VAR[v]
    return {s["t0"] + sposta: pesi(s, base, wb, wl, wc, **chiavi) for s in seg if T is None or s["t0"] + sposta < T}


# ------------------------------------------------------------------ misure
def composto(x: pd.Series) -> float:
    return float(np.prod(1 + x.to_numpy()) ** (252 / len(x)) - 1)


def discesa(x: pd.Series) -> float:
    eq = np.r_[1.0, np.cumprod(1 + x.to_numpy())]
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def misura(D: dict, d: pd.DataFrame, v: str) -> dict:
    x = d["netto"]
    spy = D["spy"].reindex(x.index)
    cont = contanti_giornalieri(x.index)
    contro = None if v == "V3" else spy
    r = E.esame(x, confronto=contro, contanti=cont)
    iv = r["in_vigore"]
    m = r["misure"]
    ms = E.misure(spy - cont)
    n_t = min(iv["giorni_efficaci"], m["giorni"])
    pb = E.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=ms["sharpe"])
    pbt = E.prob_non_fortuna(m["sharpe"], n_t, m["asimmetria"], m["curtosi"], soglia_annua=ms["sharpe"])
    an = len(x) / 252
    out = {"giorni": len(x), "annuo_conto": composto(x), "annuo_spy": composto(spy), "annuo_contanti": composto(cont),
           "discesa_conto": discesa(x), "discesa_spy": discesa(spy), "sharpe_oltre_contanti": m["sharpe"],
           "sharpe_spy": ms["sharpe"], "t_robusto": iv["t_robusto"],
           "t_tetto": m["sharpe"] * math.sqrt(n_t / 252), "probabilita_non_fortuna": iv["probabilita"],
           "t_65_ritardi": r["controllo_65_ritardi"]["t_robusto"], "giorni_efficaci": iv["giorni_efficaci"],
           "prob_battere_spy": pb, "prob_battere_spy_tetto": pbt,
           "anni_non_positivi": ",".join(map(str, r["esame"]["anni_non_positivi"])),
           "costi_annui": float(d["costi"].sum() / an), "debito_annuo": float(d["debito"].sum() / an),
           "prestito_annuo": float(d["prestito"].sum() / an), "esposto_massimo": float(d["esposto"].max()),
           "giorni_sotto_margine": int(d["violato"].sum()),
           "passa_esame": bool(r["esame"]["passa_esame_e_confronto"]),
           "motivi": "; ".join(r["esame"]["motivi"]),
           "per_anno": {int(a): float((1 + s).prod() - 1) for a, s in x.groupby(x.index.year)},
           "per_anno_spy": {int(a): float((1 + s).prod() - 1) for a, s in spy.groupby(spy.index.year)}}
    out["criterio_proprietario"] = bool(out["annuo_conto"] > out["annuo_spy"] and out["discesa_conto"] >= out["discesa_spy"])
    return out


def registra(riga: dict) -> None:
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


COLONNE = ["ora_utc", "prova", "variante", "periodo", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme",
           "giorni", "annuo_conto", "annuo_spy", "discesa_conto", "discesa_spy", "sharpe_oltre_contanti", "t_robusto", "t_tetto",
           "prob_battere_spy", "costi_annui", "debito_annuo", "prestito_annuo", "anni_non_positivi", "esito", "note"]


def base_riga(v: str, periodo: str) -> dict:
    base, wb, wl, wc, cad, rit = VAR[v]
    par = {"base": base, "peso_base": wb, "lunghi": wl, "corti": wc, "cadenza": cad, "ritardo_flusso_mesi": rit,
           "costo_spy": COSTO_SPY, "costo_fondi": COSTO_FONDI, "debito": DEBITO, "prestito": PRESTITO, "sec": SEC, "finra": FINRA}
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 154, "variante": v, "periodo": periodo,
            "parametri": json.dumps(par), "impronta_parametri": hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10],
            "scala_di_tempo": "giorni di borsa; ordini alla chiusura a fine " + ("mese" if cad == "M" else "settimana"),
            "commit": f"{c or '?'} (codice della prova non committato)", "seme": "nessuno"}


# ------------------------------------------------------------------ misure accanto
def sorteggi(D: dict, seg: list[dict], quante: int = ESTRAZIONI) -> pd.DataFrame:
    rng = np.random.default_rng(SEME)
    T = len(D["cal"])
    righe = []
    for k in range(quante):
        casuali = []
        for s in seg:
            if s["lunghi"]:
                m = rng.permutation(s["ammessi"])[: 2 * s["n"]]
                lung, cor = [int(i) for i in m[: s["n"]]], [int(i) for i in m[s["n"]:]]
                casuali.append({"t0": s["t0"], "lunghi": lung, "corti": [i for i in cor if D["presta"][i]]})
            else:
                casuali.append({"t0": s["t0"], "lunghi": [], "corti": []})
        riga = {"estrazione": k}
        for v in ("V1", "V3"):
            d = simula(D, ordini_di(casuali, v, T=T), "2016-01-01", "2024-12-31")
            for per in ("2016-2024", "2017-2024"):
                riga[f"{v}_{per}"] = composto(d["netto"].loc[PERIODI[per][0]:PERIODI[per][1]])
        righe.append(riga)
    return pd.DataFrame(righe)


def lati(D: dict, seg: list[dict]) -> dict:
    """Rendimento lordo (senza costi) dei panieri tenuti comprati: riscatti, creazioni, tutti gli ammessi."""
    T = len(D["cal"])
    out = {}
    for nome, chiave in (("lunghi_riscatti", "lunghi"), ("corti_creazioni_prestabili", "corti"),
                         ("corti_creazioni_tutti", "corti_tutti"), ("tutti_gli_ammessi", "ammessi")):
        ordini = {s["t0"]: pesi(s, None, 0, 1.0, 0, chiave_l=chiave) for s in seg if s["t0"] < T}
        for per, (a, b) in PERIODI.items():
            d = simula(D, ordini, a, b, senza_costi=True)
            spy = D["spy"].reindex(d.index)
            out[f"{nome} {per}"] = {"annuo": composto(d["netto"]), "annuo_spy": composto(spy),
                                    "media_annua_meno_spy": float((d["netto"] - spy).mean() * 252)}
    return out


def legame_spy(D: dict, x: pd.Series) -> dict:
    spy = D["spy"].reindex(x.index)
    giu = spy < -0.02
    return {"beta": float(np.cov(x, spy)[0, 1] / np.var(spy, ddof=1)), "correlazione": float(np.corrcoef(x, spy)[0, 1]),
            "giorni_spy_sotto_-2%": int(giu.sum()), "media_in_quei_giorni": float(x[giu].mean()),
            "media_spy_in_quei_giorni": float(spy[giu].mean()),
            "correlazione_in_quei_giorni": float(np.corrcoef(x[giu], spy[giu])[0, 1])}


def main(registrare: bool = True) -> None:
    RIS.mkdir(exist_ok=True)
    D = carica()
    T = len(D["cal"])
    SEG = {("M", 0): segnali(D, "M", 0), ("S", 0): segnali(D, "S", 0), ("M", 12): segnali(D, "M", 12)}
    ris, serie = {}, {}
    for v, spec in VAR.items():
        seg = SEG[(spec[4], spec[5])]
        for per, (a, b) in PERIODI.items():
            try:
                d = simula(D, ordini_di(seg, v, T=T), a, b)
                vault.controlla_serie(d, prova=154)
                m = misura(D, d, v)
                ris[f"{v} {per}"] = m
                serie[f"{v} {per}"] = d["netto"]
                if registrare and per != "2007-2015":
                    esito = ("passa esame" if m["passa_esame"] else "non passa esame") + (
                        ", passa criterio" if m["criterio_proprietario"] else ", non passa criterio")
                    if v == "V3":
                        esito = ("sopra i contanti" if m["annuo_conto"] > m["annuo_contanti"] else "sotto i contanti") + (
                            "; esame contro i contanti " + ("passa" if m["passa_esame"] else "non passa"))
                    registra({**base_riga(v, per), **{k: (round(m[k], 4) if isinstance(m[k], float) else m[k])
                                                     for k in COLONNE if k in m}, "esito": esito, "note": m["motivi"]})
            except Exception as ex:  # anche le fallite si registrano
                if registrare:
                    registra({**base_riga(v, per), "esito": "errore", "note": repr(ex)[:300]})
                traceback.print_exc()
                raise

    accanto = {}
    accanto["lati"] = lati(D, SEG[("M", 0)])
    accanto["legame_spy"] = {f"{v} {p}": legame_spy(D, serie[f"{v} {p}"]) for v in ("V1", "V3") for p in ("2016-2024", "2017-2024")}
    accanto["costo_002"] = {}
    accanto["chiusura_dopo"] = {}
    for per, (a, b) in PERIODI.items():
        for v in VAR:
            seg = SEG[(VAR[v][4], VAR[v][5])]
            m = misura(D, simula(D, ordini_di(seg, v, T=T), a, b, costo_fondi=0.0002), v)
            accanto["costo_002"][f"{v} {per}"] = {k: m[k] for k in ("annuo_conto", "discesa_conto", "sharpe_oltre_contanti")}
        m = misura(D, simula(D, ordini_di(SEG[("M", 0)], "V1", sposta=1, T=T), a, b), "V1")
        accanto["chiusura_dopo"][f"V1 {per}"] = m
        # debito compensato dal ricavato dei corti (informazione, README): solo V2 e V3 lo pagano in modo sistematico
    ss = sorteggi(D, SEG[("M", 0)])
    ss.to_csv(RIS / "sorteggi.csv", index=False)
    accanto["sorteggi"] = {}
    for v in ("V1", "V3"):
        for per in ("2016-2024", "2017-2024"):
            c = ss[f"{v}_{per}"]
            vero = ris[f"{v} {per}"]["annuo_conto"]
            accanto["sorteggi"][f"{v} {per}"] = {"vero": vero, "mediana_caso": float(c.median()), "q05": float(c.quantile(0.05)),
                                                 "q95": float(c.quantile(0.95)), "quota_caso_sotto_il_vero": float((c < vero).mean())}

    # copertura, ammessi, corti non prestabili, scelte mese per mese
    cop = {}
    for per, (a, b) in PERIODI.items():
        i0 = int(D["cal"].searchsorted(pd.Timestamp(a)))
        i1 = int(D["cal"].searchsorted(pd.Timestamp(b), side="right")) - 1
        sel = [s for s in SEG[("M", 0)] if i0 - 1 <= s["t0"] < i1]
        con = [s for s in sel if s["lunghi"]]
        tot = sum(len(s["corti_tutti"]) for s in con)
        fuori = sum(len(s["corti_tutti"]) - len(s["corti"]) for s in con)
        cop[per] = {"mesi": len(sel), "mesi_con_coppia": len(con), "ammessi_min": min(len(s["ammessi"]) for s in sel),
                    "ammessi_mediana": float(np.median([len(s["ammessi"]) for s in sel])),
                    "ammessi_max": max(len(s["ammessi"]) for s in sel), "quota_corti_non_prestabili": fuori / tot if tot else 0,
                    "mesi_senza_corti": sum(1 for s in con if not s["corti"]),
                    "corti_rimasti_mediana": float(np.median([len(s["corti"]) for s in con])) if con else 0,
                    "quota_scelti_con_flusso_zero": float(np.mean([abs(s["F"][i]) < 1e-12 for s in con
                                                                  for i in s["lunghi"] + s["corti_tutti"]])) if con else 0}
    accanto["copertura"] = cop
    righe = []
    for s in SEG[("M", 0)]:
        for lato in ("lunghi", "corti_tutti"):
            for i in s[lato]:
                righe.append({"T0": D["cal"][s["t0"]].date(), "lato": lato, "fondo": FONDI[i], "F": float(s["F"][i]),
                              "prestabile": bool(D["presta"][i])})
    pd.DataFrame(righe).to_csv(RIS / "scelte.csv", index=False)

    tab = pd.DataFrame(serie)
    vault.controlla_serie(tab, prova=154)
    tab.to_csv(RIS / "serie.csv")
    (RIS / "riassunto.json").write_text(json.dumps({"varianti": ris, "accanto": accanto}, indent=1, default=float), encoding="utf-8")

    for k, m in ris.items():
        if not k.endswith("2007-2015"):
            print(f"{k} conto {m['annuo_conto']:+.4f} spy {m['annuo_spy']:+.4f} dd {m['discesa_conto']:.3f}/{m['discesa_spy']:.3f} "
                  f"sh {m['sharpe_oltre_contanti']:.2f} t {m['t_robusto']:.2f}/{m['t_tetto']:.2f} p {m['prob_battere_spy']:.2f} "
                  f"anni- {m['anni_non_positivi']} crit {int(m['criterio_proprietario'])} esame {int(m['passa_esame'])}")


if __name__ == "__main__":
    main()
