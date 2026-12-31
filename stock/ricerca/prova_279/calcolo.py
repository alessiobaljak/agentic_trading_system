"""Prova 279: notizie di 14 paesi (GDELT) per decidere lo SPY ogni giorno. Regole in REGOLE.md, letture in AMBIGUITA.md.
Uso: python3 calcolo.py dati   (solo controlli dei dati)      python3 calcolo.py   (tutto)"""
from __future__ import annotations
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI.parents[2]))
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E

GKG = QUI.parent / "dati" / "p279" / "giornaliero.csv"
SPY = QUI.parent / "dati" / "SPY.csv"
PAESI = ["US", "UK", "CA", "GM", "FR", "JA", "AS", "IT", "SP", "NL", "SZ", "SW", "HK", "SN"]
SEMI = (1, 2, 3, 4, 5)
SOGLIA = 0.0001
CAPITALE = 10_000.0
PER_AZIONE_ASTA, SEC, FINRA, FINRA_MAX = 0.0043, 20.60e-6, 0.000166, 8.30
PRESTITO, DEBITO = 0.03, 0.0675
INIZIO_GIUDIZIO = "2016-01-01"


# ---------- dati ----------
def leggi_spy():
    d = pd.read_csv(SPY, parse_dates=["Date"]).set_index("Date").sort_index()
    d = d[d.index <= "2024-12-31"]
    rapporto = d["Adj Close"] / d["Close"]
    div = d["Close"].shift(1) * (1 - rapporto.shift(1) / rapporto)
    d["div"] = div.where(div > 0.02, 0.0).fillna(0.0)
    return d


def in_ritardo(date_file: pd.Series, modifiche: pd.Series) -> np.ndarray:
    """Vero se il file di D risulta pubblicato dopo le 9:00 di New York di D+1."""
    limite = (date_file + pd.Timedelta(days=1, hours=9)).dt.tz_localize("America/New_York")
    return (pd.to_datetime(modifiche, utc=True) > limite.dt.tz_convert("UTC")).to_numpy()


def seduta_di(date_file, ritardo, sedute: pd.DatetimeIndex) -> np.ndarray:
    """Posizione della prima seduta con data >= D+1 (>= D+2 se il file e' in ritardo)."""
    minimo = pd.DatetimeIndex(date_file) + pd.to_timedelta(np.where(ritardo, 2, 1), unit="D")
    return sedute.searchsorted(minimo, side="left")


def variabili(letti: pd.DataFrame, sedute: pd.DatetimeIndex):
    """letti = una riga per file letto, ordinata per data. Rende la tabella seduta x 28 (NaN = nessun segnale)."""
    nomi = [f"{p}_{t}" for p in PAESI for t in ("tutte", "econ")]
    somme = np.column_stack([letti[f"{k}_{p}"].to_numpy(float) for p in PAESI for k in ("s", "se")])
    pesi = np.column_stack([letti[f"{k}_{p}"].to_numpy(float) for p in PAESI for k in ("n", "ne")])
    with np.errstate(invalid="ignore", divide="ignore"):
        giorno = pd.DataFrame(somme / pesi)
    media_prima = giorno.rolling(30, min_periods=20).mean().shift(1).to_numpy()
    media_prima[:30] = np.nan
    seduta = seduta_di(letti["data"], letti["ritardo"].to_numpy(bool), sedute)
    X = np.full((len(sedute), len(nomi)), np.nan)
    vuoti = 0
    for s in np.unique(seduta):
        if s >= len(sedute):
            continue
        righe = np.flatnonzero(seduta == s)
        primo = righe.min()
        if primo < 30:
            continue
        with np.errstate(invalid="ignore", divide="ignore"):
            tono = somme[righe].sum(0) / pesi[righe].sum(0)
        v = tono - media_prima[primo]
        vuoti += int(np.isnan(v).sum())
        X[s] = np.nan_to_num(v, nan=0.0)
    return pd.DataFrame(X, index=sedute, columns=nomi), vuoti


# ---------- stima ----------
def righe_di_stima(i: int, X: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Alla mattina della seduta i: solo le sedute j <= i-2, il cui bersaglio si e' chiuso all'apertura di i-1 o prima."""
    j = np.arange(max(0, i - 1))
    return j[~np.isnan(X[j]).any(1) & ~np.isnan(y[j])]


def previsioni(X: np.ndarray, y: np.ndarray, primo: int, ultimo: int, alberi=500, semi=SEMI, foglia=20):
    """Previsione per le sedute da primo a ultimo compresi; foresta rifatta ogni 20 sedute."""
    pred = np.full(len(y), np.nan)
    stime = []
    for i0 in range(primo, ultimo + 1, 20):
        usate = righe_di_stima(i0, X, y)
        fette = np.arange(i0, min(i0 + 20, ultimo + 1))
        fette = fette[~np.isnan(X[fette]).any(1)]
        somma = np.zeros(len(fette))
        for seme in semi:
            m = RandomForestRegressor(n_estimators=alberi, max_depth=5, min_samples_leaf=foglia, max_features="sqrt",
                                      random_state=seme, n_jobs=4)
            m.fit(X[usate], y[usate])
            if len(fette):
                m.set_params(n_jobs=1)
                somma += m.predict(X[fette])
        pred[fette] = somma / len(semi)
        stime.append((i0, len(usate), int(usate.max())))
    return pred, stime


def posizioni(pred: np.ndarray, negativa: int) -> np.ndarray:
    p, out = 1, []
    for v in pred:
        if v > SOGLIA:
            p = 1
        elif v < -SOGLIA:
            p = negativa
        out.append(p)
    return np.array(out)


# ---------- conto ----------
def conto(pos: np.ndarray, spy: pd.DataFrame, contanti: np.ndarray, primo: int, scarto=0.0, prestito=PRESTITO):
    """pos[k] = posizione voluta alla seduta primo+k. Rendimento k = valore all'apertura dopo / valore all'apertura - 1."""
    o, c, div = spy["Open"].to_numpy(float), spy["Close"].to_numpy(float), spy["div"].to_numpy(float)
    date = spy.index
    cassa, quote, ora, valore = CAPITALE, 0, 0, CAPITALE
    r = np.zeros(len(pos))
    info = {"cambi": np.zeros(len(pos), bool), "chiusure_forzate": 0, "margine_minimo": math.inf, "spese": 0.0, "prestito": 0.0,
            "interessi_debito": 0.0}

    def ordine(nuove, prezzo):
        nonlocal cassa, quote
        delta = nuove - quote
        if delta == 0:
            return
        spese = abs(delta) * (PER_AZIONE_ASTA + scarto * prezzo)
        if delta < 0:
            spese += SEC * (-delta) * prezzo + min(FINRA_MAX, FINRA * (-delta))
        cassa -= delta * prezzo + spese
        quote = nuove
        info["spese"] += spese

    for k in range(len(pos)):
        i = primo + k
        if pos[k] != ora:
            base = cassa + quote * c[i - 1]
            ordine(int(max(base, 0.0) // c[i - 1]) * int(pos[k]), o[i])
            info["cambi"][k] = ora != 0 or k > 0
            ora = int(pos[k])
        giorni = (date[i + 1] - date[i]).days
        proprio = cassa + quote * o[i] if quote < 0 else cassa
        if proprio > 0:
            cassa += proprio * contanti[i]
        elif quote >= 0:
            costo = -proprio * DEBITO * giorni / 360
            cassa -= costo
            info["interessi_debito"] += costo
        if quote < 0:
            costo = -quote * c[i] * prestito * giorni / 360
            cassa -= costo
            info["prestito"] += costo
        patrimonio = cassa + quote * c[i]
        if quote:
            info["margine_minimo"] = min(info["margine_minimo"], patrimonio / (abs(quote) * c[i]))
            minimo = max(5.0 * abs(quote), 0.30 * abs(quote) * c[i]) if quote < 0 else 0.30 * quote * c[i]
            if patrimonio < minimo:
                ordine(0, c[i])
                info["chiusure_forzate"] += 1
                ora = 0
        cassa += quote * div[i + 1]
        dopo = cassa + quote * o[i + 1]
        r[k] = dopo / valore - 1
        valore = dopo
    return pd.Series(r, index=date[primo:primo + len(pos)]), info


# ---------- misure ----------
def composto(r):
    return float(np.prod(1 + np.asarray(r)) - 1)


def annuo(r):
    return float((1 + composto(r)) ** (252 / len(r)) - 1)


def discesa(r):
    eq = np.concatenate([[1.0], np.cumprod(1 + np.asarray(r))])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def batte(r, m):
    return composto(r) > composto(m) and discesa(r) >= discesa(m)


def controlli_dati(spy):
    g = pd.read_csv(GKG, parse_dates=["data"]).drop_duplicates("data").sort_values("data").reset_index(drop=True)
    attesi = pd.date_range("2013-04-01", "2024-12-30")
    non_letti = attesi.difference(pd.DatetimeIndex(g["data"]))
    mancanti = pd.DatetimeIndex(g.loc[g["stato"] != "letto", "data"])
    quota = pd.Series(1.0, index=mancanti).groupby(mancanti.year).sum() / pd.Series(1.0, index=attesi).groupby(attesi.year).sum()
    letti = g[g["stato"] == "letto"].reset_index(drop=True)
    letti["ritardo"] = in_ritardo(letti["data"], letti["ultima_modifica_utc"])
    s = spy[spy.index >= "2013-04-01"]
    buchi = s.index.to_series().diff().dt.days
    fuori = ((s["Open"] > s["High"] + 0.011) | (s["Open"] < s["Low"] - 0.011) | s[["Open", "Close", "Adj Close"]].isna().any(axis=1))
    dv = s.loc[s["div"] > 0, "div"]
    rapporto = {
        "file_attesi": len(attesi), "file_non_ancora_letti": len(non_letti), "file_mancanti_o_rotti": len(mancanti),
        "quota_mancante_massima": float(quota.max()) if len(quota) else 0.0,
        "mancanti_per_anno": {int(a): int(n) for a, n in pd.Series(mancanti.year).value_counts().sort_index().items()},
        "gigabyte_letti": round(float(g["byte"].sum()) / 1e9, 1), "righe": int(letti["righe"].sum()),
        "righe_scartate": int(letti["righe_scartate"].sum()), "righe_di_altra_data": int(letti["righe_altra_data"].sum()),
        "file_in_ritardo_per_anno": {int(a): int(n) for a, n in letti.loc[letti["ritardo"], "data"].dt.year.value_counts().sort_index().items()},
        "file_con_meno_di_1000_righe": int((letti["righe"] < 1000).sum()),
        "spy_sedute": len(s), "spy_sedute_per_anno": {int(a): int(n) for a, n in s.index.year.value_counts().sort_index().items()},
        "spy_buco_massimo_giorni": int(buchi.max()), "spy_righe_sbagliate": int(fuori.sum()),
        "spy_dividendi_per_anno": {int(a): int(n) for a, n in dv.index.year.value_counts().sort_index().items()},
        "spy_dividendi_min_max": [round(float(dv.min()), 3), round(float(dv.max()), 3)],
    }
    return letti, rapporto


def main(solo_dati=False):
    spy = leggi_spy()
    letti, rapporto = controlli_dati(spy)
    (QUI / "controlli_dati.json").write_text(json.dumps(rapporto, indent=1))
    if rapporto["file_non_ancora_letti"] or rapporto["quota_mancante_massima"] > 0.03 or rapporto["spy_righe_sbagliate"]:
        print(json.dumps(rapporto))
        raise SystemExit("FERMO: un controllo dei dati fallisce")
    if solo_dati:
        print(json.dumps(rapporto)); return

    sedute = spy.index
    X, vuoti = variabili(letti, sedute)
    contanti = contanti_giornalieri(sedute).to_numpy()
    o, div = spy["Open"].to_numpy(float), spy["div"].to_numpy(float)
    y = np.full(len(sedute), np.nan)
    y[:-1] = (o[1:] + div[1:]) / o[:-1] - 1 - contanti[:-1]
    primo = sedute.searchsorted(pd.Timestamp(INIZIO_GIUDIZIO))
    ultimo = len(sedute) - 2
    date = sedute[primo:ultimo + 1]
    spy_r = pd.Series((o[primo + 1:ultimo + 2] + div[primo + 1:ultimo + 2]) / o[primo:ultimo + 1] - 1, index=date)
    cash = pd.Series(contanti[primo:ultimo + 1], index=date)

    colonne_a = [n for n in X.columns if n.startswith("US_")]
    pred_a, _ = previsioni(X[colonne_a].to_numpy(), y, primo, ultimo)
    pred_b, stime = previsioni(X.to_numpy(), y, primo, ultimo)
    pred_a, pred_b = pred_a[primo:ultimo + 1], pred_b[primo:ultimo + 1]
    pos = {"A": posizioni(pred_a, -1), "B": posizioni(pred_b, -1), "C": posizioni(pred_b, 0)}

    serie, info = {}, {}
    for v, p in pos.items():
        serie[v], info[v] = conto(p, spy, contanti, primo)
    senza_prestito = {v: conto(p, spy, contanti, primo, prestito=0.0)[0] for v, p in pos.items()}
    con_scarto = {v: conto(p, spy, contanti, primo, scarto=0.0002)[0] for v, p in pos.items()}

    sh = [E.sharpe(serie[v] - cash) for v in "ABC"]
    sh_d = [E.sharpe(serie[v] - spy_r) for v in "ABC"]
    risultati = {}
    for v in "ABC":
        r = serie[v]
        es = E.esame(r, confronto=spy_r, contanti=cash, sharpe_versioni=sh, n_versioni=3)
        ed = E.esame(r - spy_r + cash, contanti=cash, sharpe_versioni=sh_d, n_versioni=3)
        g = giudizio(es)
        m, iv = es["misure"], es["in_vigore"]
        n_veri = min(iv["giorni_efficaci"], len(r))
        anni_composti = {int(a): composto(x) - composto(cash[x.index]) for a, x in r.groupby(r.index.year)}
        cambi = pd.Series(info[v]["cambi"], index=date).groupby(date.year).sum()
        periodi = {}
        for nome, (da, a) in {"2016-2019": ("2016", "2019"), "2020-2024": ("2020", "2024"), "2024": ("2024", "2024")}.items():
            x, mm, cc = r[da:a], spy_r[da:a], cash[da:a]
            periodi[nome] = {"annuo": annuo(x), "spy_annuo": annuo(mm), "discesa": discesa(x), "spy_discesa": discesa(mm),
                             "sharpe": E.sharpe(x - cc), "spy_sharpe": E.sharpe(mm - cc)}
        risultati[v] = {
            "giorni": len(r), "composto": composto(r), "annuo": annuo(r), "discesa": discesa(r), "sharpe": E.sharpe(r - cash),
            "batte_lo_spy": bool(batte(r, spy_r)), "conto_finale": CAPITALE * (1 + composto(r)),
            "sharpe_sopra_spy": es["confronto_spy"]["sharpe_piu_alto"],
            "prob_battere_spy": es["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "prob_battere_spy_giorni_veri": E.prob_non_fortuna(m["sharpe"], n_veri, m["asimmetria"], m["curtosi"],
                                                              soglia_annua=es["confronto_spy"]["misure"]["sharpe"]),
            "differenza_sharpe": E.sharpe(r - spy_r), "differenza_prob_con_sconto": ed["esame"]["sconto"]["probabilita"],
            "rapporto_giorni_efficaci": iv["rapporto"], "giorni_efficaci": iv["giorni_efficaci"], "t_robusto": iv["t_robusto"],
            "t_giorni_veri": m["sharpe"] * math.sqrt(n_veri / 252), "prob_con_sconto": es["esame"]["sconto"]["probabilita"],
            "prob_senza_sconto": iv["probabilita"],
            "prob_senza_sconto_giorni_veri": E.prob_non_fortuna(m["sharpe"], n_veri, m["asimmetria"], m["curtosi"]),
            "controllo_65_t": es["controllo_65_ritardi"]["t_robusto"],
            "esame": g["scritta"], "esame_passa": g["passa"], "anni_in_perdita": g["anni_in_perdita"],
            "anni_in_perdita_composti": [a for a, x in anni_composti.items() if not x > 0],
            "per_anno": {int(a): composto(x) for a, x in r.groupby(r.index.year)},
            "per_anno_oltre_contanti_composto": anni_composti,
            "cambi_per_anno": {int(a): int(n) for a, n in cambi.items()},
            "quota_comprati": float((pos[v] == 1).mean()), "quota_venduti": float((pos[v] == -1).mean()),
            "spese_dollari": info[v]["spese"], "prestito_dollari": info[v]["prestito"],
            "debito_dollari": info[v]["interessi_debito"], "chiusure_forzate": info[v]["chiusure_forzate"],
            "margine_minimo": info[v]["margine_minimo"],
            "spese_punti_anno": float(info[v]["spese"] / (CAPITALE * np.cumprod(1 + r.to_numpy())).mean() * 252 / len(r)),
            "annuo_prestito_zero": annuo(senza_prestito[v]), "discesa_prestito_zero": discesa(senza_prestito[v]),
            "sharpe_prestito_zero": E.sharpe(senza_prestito[v] - cash),
            "annuo_scarto_002": annuo(con_scarto[v]), "discesa_scarto_002": discesa(con_scarto[v]),
            "sharpe_scarto_002": E.sharpe(con_scarto[v] - cash), "periodi": periodi,
        }

    caso = np.random.default_rng(279)
    giri = []
    for _ in range(100):
        k = int(caso.integers(60, len(date) - 60 + 1))
        r, _i = conto(np.roll(pos["B"], k), spy, contanti, primo)
        giri.append((k, annuo(r), discesa(r), bool(batte(r, spy_r))))
    pd.DataFrame(giri, columns=["spostamento", "annuo", "discesa", "batte_spy"]).to_csv(QUI / "rimescolato.csv", index=False)

    b = risultati["B"]
    diff_ba = serie["B"] - serie["A"]
    lettura = {
        "1_batte_spy_con_discesa_non_peggiore": b["batte_lo_spy"],
        "2a_prob_sharpe": b["prob_battere_spy"], "2b_prob_differenza": b["differenza_prob_con_sconto"],
        "2_passa": bool(b["sharpe_sopra_spy"] and b["prob_battere_spy"] >= 0.8 and b["differenza_prob_con_sconto"] >= 0.8),
        "3_giri_che_passano": int(sum(g[3] for g in giri)), "3_passa": bool(sum(g[3] for g in giri) <= 5),
        "4_esame": b["esame"], "4_passa": b["esame_passa"],
    }
    lettura["passa_tutto"] = bool(lettura["1_batte_spy_con_discesa_non_peggiore"] and lettura["2_passa"] and lettura["3_passa"] and lettura["4_passa"])
    tutto = {
        "lettura": lettura, "versioni": risultati,
        "spy": {"giorni": len(spy_r), "composto": composto(spy_r), "annuo": annuo(spy_r), "discesa": discesa(spy_r),
                "sharpe": E.sharpe(spy_r - cash), "conto_finale": CAPITALE * (1 + composto(spy_r)),
                "per_anno": {int(a): composto(x) for a, x in spy_r.groupby(spy_r.index.year)}},
        "B_meno_A": {"annuo": annuo(serie["B"]) - annuo(serie["A"]), "sharpe_serie_differenza": E.sharpe(diff_ba),
                     "t": float(E.sharpe(diff_ba) * math.sqrt(len(diff_ba) * min(1.0, E.rapporto_robusto(diff_ba, 20)) / 252))},
        "previsioni_B": {"sopra": float((pred_b > SOGLIA).mean()), "sotto": float((pred_b < -SOGLIA).mean()),
                         "in_mezzo": float((np.abs(pred_b) <= SOGLIA).mean()), "senza_segnale": int(np.isnan(pred_b).sum()),
                         "senza_segnale_A": int(np.isnan(pred_a).sum()),
                         "correlazione_col_bersaglio": float(pd.Series(pred_b).corr(pd.Series(y[primo:ultimo + 1]))),
                         "segno_giusto": float((np.sign(pred_b) == np.sign(y[primo:ultimo + 1])).mean())},
        "stime": {"numero": len(stime), "prima_righe": stime[0][1], "ultima_righe": stime[-1][1],
                  "prima_ultima_data_usata": str(sedute[stime[0][2]].date()), "prima_seduta": str(date[0].date())},
        "variabili_vuote_messe_a_zero": vuoti,
    }
    (QUI / "risultati.json").write_text(json.dumps(tutto, indent=1, default=float))
    pd.DataFrame({"previsione_A": pred_a, "previsione_B": pred_b, "pos_A": pos["A"], "pos_B": pos["B"], "pos_C": pos["C"],
                  "A": serie["A"], "B": serie["B"], "C": serie["C"], "spy": spy_r, "contanti": cash},
                 index=date).rename_axis("data").to_csv(QUI / "serie.csv")
    registra(risultati)
    print(json.dumps(lettura))
    for v in "ABC":
        x = risultati[v]
        print(v, f"annuo {x['annuo']:.2%} discesa {x['discesa']:.1%} sharpe {x['sharpe']:.2f} t {x['t_robusto']:.2f} p {x['prob_con_sconto']:.2f}")
    print("SPY", f"annuo {tutto['spy']['annuo']:.2%} discesa {tutto['spy']['discesa']:.1%} sharpe {tutto['spy']['sharpe']:.2f}")


def registra(risultati):
    """Sola aggiunta in varianti.csv."""
    righe = []
    for v, x in risultati.items():
        parametri = {"versione": v, "paesi": "US" if v == "A" else "14", "variabili": 2 if v == "A" else 28,
                     "negativa": "contanti" if v == "C" else "venduti", "alberi": 500, "profondita": 5, "foglia": 20,
                     "semi": "1-5", "rifatta_ogni": 20, "soglia": SOGLIA, "capitale": CAPITALE, "prestito": PRESTITO}
        testo = json.dumps(parametri, sort_keys=True)
        righe.append({"ora_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), "prova": 279, "versione": v,
                      "parametri": testo, "impronta": hashlib.sha256(testo.encode()).hexdigest()[:12], "scala": "giornaliera",
                      "commit": "non letto", "seme": "1,2,3,4,5", "giorni": x["giorni"], "annuo": round(x["annuo"], 5),
                      "discesa": round(x["discesa"], 5), "sharpe_oltre_contanti": round(x["sharpe"], 3),
                      "t_robusto": round(x["t_robusto"], 3), "prob_con_sconto": round(x["prob_con_sconto"], 3),
                      "annuo_prestito_zero": round(x["annuo_prestito_zero"], 5), "annuo_scarto_002": round(x["annuo_scarto_002"], 5),
                      "esito": x["esame"], "note": "fissata" if v == "B" else "informazione"})
    f = QUI / "varianti.csv"
    pd.DataFrame(righe).to_csv(f, mode="a", header=not f.exists(), index=False)


if __name__ == "__main__":
    main(solo_dati=len(sys.argv) > 1 and sys.argv[1] == "dati")
