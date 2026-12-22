"""Prova 142: «TQQQ for the long term». Regole: REGOLE.md; letture: AMBIGUITA.md. Sviluppo: nessun dato dal 2025.
Lancio dalla radice (dopo scarica.py): PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_142.prova"""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
SEME, GIORNI, SEC = 142, 252, 20.6e-6
FONDI = ["SPY", "QQQ", "TQQQ", "SPXL", "TECL", "SQQQ", "UVXY", "TLT", "XLK", "PSQ"]
BASSO = {"SPY": 0.0002, "QQQ": 0.0002}          # gli altri 0,05% per lato
CASSA = "CASSA"
PROMOSSE = [13, 20, 50, 56, 88, 96, 116]
CASI = 500
# nome: (quota SPY, regole, al 15:45)
VARIANTI = {"V1": (0.0, "base", False), "V2": (0.0, "base", True), "V3": (0.5, "base", False), "V4": (0.0, "senza_uvxy", False),
            "V5": (0.75, "base", False), "V6": (0.0, "senza_leva", False)}
SCALA = "giorni di borsa; segnale alla chiusura, scambio all'apertura dopo (V2: 15:45 e chiusura); conto su 252 giorni"


# ---------------- dati e indicatori
def carica(cartella=DATI):
    d = {s: pd.read_csv(cartella / f"yahoo_{s}.csv", index_col=0, parse_dates=True) for s in FONDI}
    cal = d["SPY"].index
    C = pd.DataFrame({s: d[s]["AdjClose"].reindex(cal) for s in FONDI})
    O = pd.DataFrame({s: (d[s]["Open"] * d[s]["AdjClose"] / d[s]["Close"]).reindex(cal) for s in FONDI})
    grezzo = pd.DataFrame({s: d[s]["Close"].reindex(cal) for s in FONDI})
    return C, O, grezzo


def wilder(x: np.ndarray, n: int = 10):
    """Medie di Wilder di salite e discese: (su, giu) per ogni giorno; il primo valore è la media semplice delle prime n variazioni."""
    su, giu = np.full(len(x), np.nan), np.full(len(x), np.nan)
    validi = np.flatnonzero(~np.isnan(x))
    i0 = int(validi[0])
    d = np.diff(x[i0:])
    a, b = np.maximum(d, 0), np.maximum(-d, 0)
    s, g = a[:n].mean(), b[:n].mean()
    su[i0 + n], giu[i0 + n] = s, g
    for k in range(n, len(d)):
        s, g = (s * (n - 1) + a[k]) / n, (g * (n - 1) + b[k]) / n
        su[i0 + k + 1], giu[i0 + k + 1] = s, g
    return su, giu


def da_medie(su, giu):
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(su + giu > 0, 100.0 * su / (su + giu), np.where(np.isnan(su), np.nan, 50.0))


def indicatori(C: pd.DataFrame, oggi: pd.DataFrame | None = None, n: int = 10):
    """oggi = prezzo da usare al posto della chiusura di oggi (V2); la storia resta di chiusure. Torna (prezzo, rsi, sma200, sma20)."""
    p = C if oggi is None else oggi.reindex(C.index)
    if oggi is not None:
        p = p.reindex(columns=C.columns)
        p = p.fillna(C.shift(1))
    rsi = {}
    for s in C.columns:
        su, giu = wilder(C[s].to_numpy(float), n)
        if oggi is not None:
            delta = (p[s] - C[s].shift(1)).to_numpy(float)
            su = (np.r_[np.nan, su[:-1]] * (n - 1) + np.maximum(delta, 0)) / n
            giu = (np.r_[np.nan, giu[:-1]] * (n - 1) + np.maximum(-delta, 0)) / n
        rsi[s] = da_medie(su, giu)
    sma = lambda m: (C.shift(1).rolling(m - 1).sum() + p) / m
    return p, pd.DataFrame(rsi, index=C.index), sma(200), sma(20)


def segnali(ind, regole="base"):
    """Fondo scelto alla fine di ogni giorno (None dove gli indicatori non ci sono)."""
    p, rsi, s200, s20 = ind
    lev = regole != "senza_leva"
    T, S, L = ("TQQQ", "SPXL", "TECL") if lev else ("QQQ", "SPY", "XLK")
    corto = "SQQQ" if lev else "PSQ"
    paura = "UVXY" if regole == "base" else CASSA
    A = {k: v.to_numpy(float) for k, v in (("spy", p["SPY"]), ("s200", s200["SPY"]), ("t", p[T]), ("t20", s20[T]), ("rt", rsi[T]),
                                            ("rs", rsi[S]), ("rspy", rsi["SPY"]), ("rc", rsi[corto]), ("rtlt", rsi["TLT"]))}
    out = []
    for i in range(len(p)):
        v = {k: a[i] for k, a in A.items()}
        if any(np.isnan(x) for x in v.values()):
            out.append(None)
        elif v["spy"] > v["s200"]:
            out.append(paura if (v["rt"] > 79 or v["rs"] > 80) else T)
        elif v["rt"] < 31:
            out.append(L)
        elif v["rspy"] < 30:
            out.append(S)
        elif v["t"] < v["t20"]:
            out.append(corto if v["rc"] >= v["rtlt"] else "TLT")
        else:
            out.append(T)
    return np.array(out, dtype=object)


# ---------------- conto
def rendimenti(C, O):
    notte = (O / C.shift(1) - 1)
    giorno = (C / O - 1)
    return {s: notte[s].to_numpy(float) for s in C}, {s: giorno[s].to_numpy(float) for s in C}


def scambia(S, B, f, nuovo, w, ribilancia, costi):
    """Porta la base sul fondo `nuovo` (e, se `ribilancia`, le parti a w e 1-w). Torna S, B, costo, volume scambiato, ordini."""
    tot = S + B
    if nuovo == f and not (ribilancia and w > 0):
        return S, B, 0.0, 0.0, 0
    k = 0.0
    for _ in range(8):
        ds = (w * (tot - k) - S) if (ribilancia and w > 0) else 0.0
        bn = tot - k - (S + ds)                       # valore della base dopo
        movimenti = [("SPY", ds)]
        if nuovo == f:
            movimenti.append((f, bn - B))
        else:
            movimenti += [(f, -B), (nuovo, bn)]
        kn = sum(abs(d) * BASSO.get(s, 0.0005) + max(0.0, -d) * SEC for s, d in movimenti if s != CASSA) if costi else 0.0
        fatto = abs(kn - k) < 1e-15
        k = kn
        if fatto:
            break
    vol = sum(abs(d) for s, d in movimenti if s != CASSA)
    n = sum(abs(d) > 1e-9 for s, d in movimenti if s != CASSA)
    return S + ds, tot - k - (S + ds), k, vol, n


def simula(cal, notte, giorno, c, scelti, start, w=0.0, al_1545=False, costi=True):
    """scelti[t] = fondo deciso il giorno t. Apertura: ordine al giorno start con scelti[start-1]. Al 15:45: ordine in chiusura di start."""
    n = len(cal)
    S, B, f = w, 1.0 - w, CASSA
    x, costo, scambi, tenuto, ordini = np.full(n, np.nan), np.zeros(n), np.zeros(n), np.full(n, "", dtype=object), np.zeros(n)
    for t in range(start, n):
        e0 = S + B
        if t == start:                                # primo acquisto della parte SPY
            k = S * BASSO["SPY"] if costi else 0.0
            S -= k
            costo[t] += k / e0
        else:
            S *= 1 + notte["SPY"][t] + giorno["SPY"][t] + notte["SPY"][t] * giorno["SPY"][t] if al_1545 else 1 + notte["SPY"][t]
        B *= 1 + (c[t] if f == CASSA else (0.0 if t == start else notte[f][t]))
        if not al_1545:
            nuovo = scelti[t - 1]
            mese = t == start or cal[t].month != cal[t - 1].month
            S, B, k, vol, o = scambia(S, B, f, nuovo, w, mese and t > start, costi)
            f = nuovo
            costo[t] += k / e0
            scambi[t], ordini[t] = vol / e0, o
            S *= 1 + giorno["SPY"][t]
            if f != CASSA:
                B *= 1 + giorno[f][t]
            tenuto[t] = f
        else:
            tenuto[t] = f
            if f != CASSA and t > start:
                B *= 1 + giorno[f][t]
            nuovo = scelti[t]
            mese = t == start or cal[t].month != cal[t - 1].month
            S, B, k, vol, o = scambia(S, B, f, nuovo, w, mese and t > start, costi)
            f = nuovo
            costo[t] += k / e0
            scambi[t], ordini[t] = vol / e0, o
        x[t] = (S + B) / e0 - 1
        assert not np.isnan(x[t]), (cal[t], f, nuovo)
    i = cal[start:]
    return (pd.Series(x[start:], index=i), pd.Series(costo[start:], index=i), pd.Series(scambi[start:], index=i),
            pd.Series(tenuto[start:], index=i), pd.Series(ordini[start:], index=i))


# ---------------- misure
def annuo(x):
    return float(np.prod(1 + np.asarray(x)) ** (GIORNI / len(x)) - 1)


def discesa(x):
    eq = np.r_[1.0, np.cumprod(1 + np.asarray(x))]
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def misure(x, spy, c):
    e = E.esame(x, spy, contanti=c)
    iv = e["in_vigore"]
    brutti = spy < -0.02
    return {"giorni": len(x), "annuo": annuo(x), "discesa": discesa(x), "annuo_spy": annuo(spy), "discesa_spy": discesa(spy),
            "sharpe": e["misure"]["sharpe"], "t": iv["t_robusto"], "p_fortuna": iv["probabilita"],
            "p_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"], "sharpe_spy": e["confronto_spy"]["misure"]["sharpe"],
            "anni_neg": ",".join(map(str, e["esame"]["anni_non_positivi"])), "esame": e["esame"]["passa_esame_e_confronto"],
            "motivi": "; ".join(e["esame"]["motivi"]), "criterio": bool(annuo(x) > annuo(spy) and discesa(x) >= discesa(spy)),
            "beta": float(np.cov(x, spy)[0, 1] / np.var(spy, ddof=1)), "giorni_spy_sotto_2": int(brutti.sum()),
            "media_quei_giorni": float(x[brutti].mean()) if brutti.any() else np.nan,
            "media_spy_quei_giorni": float(spy[brutti].mean()) if brutti.any() else np.nan}


def per_anno(x):
    return {int(a): float((1 + g).prod() - 1) for a, g in x.groupby(x.index.year)}


COL = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "periodo", "giorni",
       "operazioni_anno", "annuo_conto", "discesa", "annuo_spy", "discesa_spy", "sharpe_oltre_contanti", "t_robusto", "anni_non_positivi",
       "costi_anno", "prob_batte_spy", "criterio_proprietario", "esame", "esito", "note"]


def registra(nome, par, m=None, periodo="2016-2024", note="", esito="ok"):
    par_s = json.dumps(par, sort_keys=True)
    r = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 142, "variante": nome, "parametri": par_s,
         "impronta_parametri": hashlib.sha1(par_s.encode()).hexdigest()[:10], "scala_di_tempo": SCALA,
         "commit": "codice non committato (regole committate dalla sessione principale)", "seme": SEME, "periodo": periodo,
         "esito": esito, "note": note}
    if m:
        r.update({"giorni": m["giorni"], "operazioni_anno": m.get("operazioni_anno", ""), "annuo_conto": round(m["annuo"], 5),
                  "discesa": round(m["discesa"], 5), "annuo_spy": round(m["annuo_spy"], 5), "discesa_spy": round(m["discesa_spy"], 5),
                  "sharpe_oltre_contanti": round(m["sharpe"], 3), "t_robusto": round(m["t"], 2), "anni_non_positivi": m["anni_neg"],
                  "costi_anno": round(m.get("costi_anno", float("nan")), 5), "prob_batte_spy": round(m["p_spy"], 3),
                  "criterio_proprietario": m["criterio"], "esame": m["esame"]})
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COL)
        if nuovo:
            w.writeheader()
        w.writerow({k: r.get(k, "") for k in COL})


def prezzi_1545(C, grezzo, cartella=DATI):
    m = pd.read_csv(cartella / "alpaca_1545.csv", parse_dates=["data"])
    p = m.pivot(index="data", columns="simbolo", values="prezzo").reindex(C.index)
    return C[p.columns] * p / grezzo[p.columns]


def prepara(cartella=DATI, al_1545=True):
    C, O, grezzo = carica(cartella)
    ind = indicatori(C)
    sc = {r: segnali(ind, r) for r in ("base", "senza_uvxy", "senza_leva")}
    if al_1545:
        p = prezzi_1545(C, grezzo, cartella)
        sc["1545"] = segnali(indicatori(C, p), "base")
    return C, O, sc


def mescola(seq: np.ndarray, rng, lungo=10):
    blocchi = [seq[i:i + lungo] for i in range(0, len(seq), lungo)]
    return np.concatenate([blocchi[i] for i in rng.permutation(len(blocchi))])


def principale():
    RIS.mkdir(exist_ok=True)
    C, O, sc = prepara()
    cal = C.index
    notte, giorno = rendimenti(C, O)
    c = contanti_giornalieri(cal)
    spy_t = C["SPY"].pct_change()
    i2012, i2016 = int(cal.searchsorted(pd.Timestamp("2012-01-01"))), int(cal.searchsorted(pd.Timestamp("2016-01-01")))
    fette = {"2016-2024": (2016, 2024), "2012-2015": (2012, 2015), "2016-2021": (2016, 2021), "2022-2024": (2022, 2024)}
    righe, serie, anni, quote = [], {}, [], []
    for nome, (w, regole, tardi) in VARIANTI.items():
        par = {"v": nome, "quota_spy": w, "regole": regole, "ora": "15:45" if tardi else "apertura dopo"}
        try:
            x, costo, scambi, tenuto, ordini = simula(cal, notte, giorno, c.to_numpy(), sc["1545" if tardi else regole],
                                                      i2016 if tardi else i2012, w, tardi)
            vault.controlla_serie(x, prova=142)
        except Exception as ex:
            registra(nome, par, note=repr(ex)[:200], esito="errore")
            raise
        serie[nome] = x
        for periodo, (a, b) in fette.items():
            j = (x.index.year >= a) & (x.index.year <= b)
            if not j.any():
                continue
            y = x[j]
            m = misure(y, spy_t.reindex(y.index), c.reindex(y.index))
            n_anni = len(y) / GIORNI
            m.update({"operazioni_anno": round(float(ordini[j].sum()) / n_anni, 1), "costi_anno": float(costo[j].sum() / n_anni),
                      "rotazione_anno": float(scambi[j].sum() / n_anni),
                      "cambi_base_anno": round(float((tenuto[j] != tenuto[j].shift(1)).iloc[1:].sum()) / n_anni, 1)})
            righe.append({"nome": nome, "periodo": periodo, **m})
            registra(nome, par, m, periodo, "variante dichiarata" + ("" if periodo == "2016-2024" else "; fetta a parte"))
        sp = per_anno(spy_t.reindex(x.index))
        anni += [{"nome": nome, "anno": a, "conto": v, "spy": sp[a]} for a, v in per_anno(x).items()]
        for periodo, (a, b) in fette.items():
            t = tenuto[(tenuto.index.year >= a) & (tenuto.index.year <= b)]
            if len(t):
                for f, q in t.value_counts().items():
                    y = x.reindex(t.index)[t == f]
                    quote.append({"nome": nome, "periodo": periodo, "fondo": f, "giorni": int(q), "quota": q / len(t),
                                  "somma_rendimenti": float(y.sum())})
    pd.DataFrame(righe).to_csv(RIS / "riepilogo.csv", index=False)
    pd.DataFrame(anni).to_csv(RIS / "per_anno.csv", index=False)
    pd.DataFrame(quote).to_csv(RIS / "quote_fondi.csv", index=False)
    base = cal[i2012:]
    pd.DataFrame({**{k: s.reindex(base) for k, s in serie.items()}, "SPY": spy_t.reindex(base), "contanti": c.reindex(base)}).to_csv(
        RIS / "rendimenti_giornalieri.csv", index_label="Date", float_format="%.8f")
    pd.DataFrame(sc, index=cal).loc[base[0]:].to_csv(RIS / "segnali.csv", index_label="Date")
    # correlazione con le promosse, oltre i contanti, giorni comuni 2016-2024
    from stock.ricerca.prova_120.serie import S20, leggi
    corr = {}
    for n in PROMOSSE:
        f, col, tipo = S20[n]
        s = vault.taglia(leggi(f, col)).dropna()
        if tipo != "E":
            s = s - contanti_giornalieri(s.index)
        for v in VARIANTI:
            a = serie[v][serie[v].index.year >= 2016]
            a = a - contanti_giornalieri(a.index)
            com = a.index.intersection(s.index)
            corr.setdefault(v, {})[n] = float(np.corrcoef(a.loc[com], s.loc[com])[0, 1])
    pd.DataFrame(corr).to_csv(RIS / "correlazioni.csv", index_label="promossa")
    controllo_a_caso(cal, notte, giorno, c, spy_t, sc["base"], i2016)
    return pd.DataFrame(righe)


def controllo_a_caso(cal, notte, giorno, c, spy_t, base, i2016):
    rng = np.random.default_rng(SEME)
    veri = base[i2016 - 1:-1].copy()                  # fondi ordinati nei giorni 2016-2024
    righe = []
    for nome, w in (("V1", 0.0), ("V3", 0.5)):
        def uno(seq):
            s = base.copy()
            s[i2016 - 1:-1] = seq
            x = simula(cal, notte, giorno, c.to_numpy(), s, i2016, w)[0]
            z = x - c.reindex(x.index)
            return {"annuo": annuo(x), "discesa": discesa(x), "sharpe": E.sharpe(z)}
        rng = np.random.default_rng(SEME)             # stessi rimescolamenti per V1 e V3
        vero = uno(veri)
        caso = pd.DataFrame([uno(mescola(veri, rng)) for _ in range(CASI)])
        caso.to_csv(RIS / f"controllo_a_caso_{nome}.csv", index=False, float_format="%.6f")
        for k in ("annuo", "discesa", "sharpe"):
            righe.append({"variante": nome, "misura": k, "vero": vero[k], "mediana_caso": float(caso[k].median()),
                          "p95_caso": float(caso[k].quantile(0.95)), "percentile_vero": float((caso[k] < vero[k]).mean())})
        r = righe[-3:]
        registra(f"C_{nome}", {"v": f"controllo a blocchi di 10 giorni su {nome}", "casi": CASI}, note="; ".join(
            f"{q['misura']}: vero {q['vero']:.3f}, mediana a caso {q['mediana_caso']:.3f}, percentile {q['percentile_vero']:.3f}" for q in r),
            esito="controllo")
    pd.DataFrame(righe).to_csv(RIS / "controllo_a_caso.csv", index=False)


if __name__ == "__main__":
    r = principale()
    print(r[r["periodo"] == "2016-2024"][["nome", "annuo", "discesa", "annuo_spy", "discesa_spy", "sharpe", "t", "p_spy", "anni_neg",
                                        "criterio", "esame"]].round(3).to_string(index=False))
