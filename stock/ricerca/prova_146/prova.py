"""Prova 146: mettersi davanti al ribilanciamento dei fondi 60/40. Regole: REGOLE.md; letture: AMBIGUITA.md. Nessun dato dal 2025.
Lancio dalla radice (dopo scarica.py): PYTHONDONTWRITEBYTECODE=1 python3 -W ignore -m stock.ricerca.prova_146.prova"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_120.serie import S20, leggi

QUI = Path(__file__).resolve().parent
DATI, RIS, COMUNI = QUI / "dati", QUI / "risultati", QUI.parent / "dati"
REGISTRO = QUI / "varianti.csv"
SEME, GIORNI = 146, 252          # niente di casuale: il seme è scritto solo per il registro
DELTE = np.arange(26) / 1000.0
SEC, DEBITO, PRESTITO = 20.6e-6, 0.0675, 0.03
C_SPY, C_IEF = 0.0002, 0.0005
PROMOSSE = [13, 20, 50, 56, 88, 96, 116]
SCALA = "giorni di borsa; segnale ogni giorno, ribilancio ogni giorno (15:45 e asta di chiusura; V4 e 2003-2015 apertura dopo)"
VARIANTI = ["V1", "V2", "V3", "V4", "V5", "V6"]


# ------------------------------------------------------------------ dati e segnali
def carica(cartella=DATI):
    s = pd.read_csv(COMUNI / "SPY.csv", index_col=0, parse_dates=True).rename(columns={"Adj Close": "AdjClose"})
    i = pd.read_csv(COMUNI / "p28_yahoo_IEF.csv", index_col=0, parse_dates=True)
    s, i = vault.taglia(s), vault.taglia(i)
    cal = s.index[s.index >= i.index[0]]
    d = pd.DataFrame(index=cal)
    p = pd.read_csv(cartella / "alpaca_1545.csv", parse_dates=["data"])
    mancanti = {}
    for n, y in (("spy", s.reindex(cal)), ("ief", i.reindex(cal))):
        assert not y[["AdjClose", "Close", "Open"]].isna().any().any(), n
        d[n + "_c"] = y["AdjClose"]
        d[n + "_o"] = y["Open"] * y["AdjClose"] / y["Close"]
        q = p[p.simbolo == n.upper()].set_index("data")["prezzo"].reindex(cal)
        d[n + "_1545"] = y["AdjClose"] * q / y["Close"]
        dal = cal >= "2016-01-01"
        mancanti[n] = int(q[dal].isna().sum())
        d.loc[dal & q.isna().to_numpy(), n + "_1545"] = y["AdjClose"].shift(1)[dal & q.isna().to_numpy()]
        d.loc[~dal, n + "_1545"] = y["AdjClose"][~dal]        # prima del 2016: la chiusura
    return d, mancanti


def calendario_mese(cal):
    """(posizione dalla fine del mese: 0 = ultimo; primo giorno del mese sì/no), dal calendario di borsa."""
    m = pd.Series(cal.year * 12 + cal.month, index=cal)
    dalla_fine = m.groupby(m).cumcount(ascending=False).to_numpy()
    primo = (m.groupby(m).cumcount() == 0).to_numpy()
    return dalla_fine, primo


def segnali(d, dalla_fine=None, primo=None):
    """Torna un DataFrame: S e C con la chiusura e con il prezzo delle 15:45 di t, e i pesi. Lo stato è fatto di chiusure."""
    if dalla_fine is None:
        dalla_fine, primo = calendario_mese(d.index)
    n = len(d)
    cs, ci = d["spy_c"].to_numpy(), d["ief_c"].to_numpy()
    ps, pi = d["spy_1545"].to_numpy(), d["ief_1545"].to_numpy()

    def muovi(w, rs, ri):
        a, b = w * (1 + rs), (1 - w) * (1 + ri)
        return a / (a + b)

    st = np.full(len(DELTE), 0.6)
    stc = 0.6
    S, Sp, C, Cp = (np.zeros(n) for _ in range(4))
    for t in range(1, n):
        rs, ri = cs[t] / cs[t - 1] - 1, ci[t] / ci[t - 1] - 1
        qs, qi = ps[t] / cs[t - 1] - 1, pi[t] / ci[t - 1] - 1
        nuovi = muovi(st, rs, ri)
        S[t] = np.mean(nuovi - 0.6)
        Sp[t] = np.mean(muovi(st, qs, qi) - 0.6)
        st = np.where(np.abs(nuovi - 0.6) >= DELTE - 1e-12, 0.6, nuovi)
        nc = muovi(stc, rs, ri)
        C[t] = nc - 0.6
        Cp[t] = muovi(stc, qs, qi) - 0.6
        stc = 0.6 if dalla_fine[t] == 0 else nc
    out = pd.DataFrame({"S": S, "S_1545": Sp, "C": C, "C_1545": Cp}, index=d.index)
    for suf, s, c in (("", S, C), ("_1545", Sp, Cp)):
        cal_w = np.zeros(n)
        c4 = 0.0                  # C del quart'ultimo giorno del mese (chiusura)
        for t in range(n):
            if dalla_fine[t] <= 4:
                cal_w[t] = -np.sign(c[t])
            elif primo[t]:
                cal_w[t] = np.sign(c4)
            if dalla_fine[t] == 3:
                c4 = C[t]
        soglia = -s / 0.015
        out["soglia" + suf] = soglia
        out["calendario" + suf] = cal_w
        out["w" + suf] = np.clip((soglia + cal_w) / 2, -1, 1)
        out["w5" + suf] = np.clip(soglia, -1, 1)
    return out


def pesi(nome, sg, suf):
    """(quota SPY, quota IEF) decise il giorno t."""
    w = sg["w5" + suf] if nome == "V5" else sg["w" + suf]
    if nome == "V6":
        w = sg["w" + suf].shift(63).fillna(0.0)
    w = w.to_numpy()
    if nome == "V2":
        return 1 + 0.5 * w, np.maximum(0.0, -0.5 * w)
    if nome == "V3":
        return w, -w
    return 1 + 0.5 * w, -0.5 * w


# ------------------------------------------------------------------ conto
def simula(d, qs, qi, c, start, stop, apertura=False, netto_debito=False, costi=True):
    """Conto giornaliero. Chiusura: primo ordine in chiusura di `start` (indice). Apertura: all'apertura di start+1 con i pesi di start.
    Torna un DataFrame con un rigo per ogni giorno start+1..stop."""
    cs, ci = d["spy_c"].to_numpy(), d["ief_c"].to_numpy()
    os_, oi = d["spy_o"].to_numpy(), d["ief_o"].to_numpy()
    gc = np.r_[1, np.diff(d.index.values).astype("timedelta64[D]").astype(int)]
    E_, vs, vi = 1.0, 0.0, 0.0
    righe = []

    def scambia(E_, vs, vi, ws, wi):
        k = 0.0
        for _ in range(8):
            ds, di = ws * (E_ - k) - vs, wi * (E_ - k) - vi
            k = (abs(ds) * C_SPY + abs(di) * C_IEF + (max(0.0, -ds) + max(0.0, -di)) * SEC) if costi else 0.0
        giro = (abs(ds) + abs(di)) / E_
        E2 = E_ - k
        return E2, ws * E2, wi * E2, k, giro

    def margine(E_, vs, vi):
        lun = max(vs, 0) + max(vi, 0)
        cor = -min(vs, 0) - min(vi, 0)
        return E_ < 0.25 * lun + 0.30 * cor

    if not apertura:
        E_, vs, vi, k0, _ = scambia(E_, 0.0, 0.0, qs[start], qi[start])
    prec = 1.0
    for t in range(start + 1, stop + 1):
        e0 = E_
        lun = max(vs, 0) + max(vi, 0)
        cor = -min(vs, 0) - min(vi, 0)
        base_debito = lun - e0 - (cor if netto_debito else 0.0)
        debito = max(base_debito, 0.0) * DEBITO * gc[t] / 360
        contanti = max(e0 - lun, 0.0) * c[t]
        prestito = cor * PRESTITO * gc[t] / 360
        forzata = 0
        costo, giro = 0.0, 0.0
        a, b = (os_[t], oi[t]) if apertura else (cs[t], ci[t])
        r_s, r_i = a / cs[t - 1] - 1, b / ci[t - 1] - 1
        E_ += vs * r_s + vi * r_i + contanti - debito - prestito
        vs *= 1 + r_s
        vi *= 1 + r_i
        if margine(E_, vs, vi):
            forzata = 1
            E_, vs, vi, k, g = scambia(E_, vs, vi, 0.0, 0.0)
            costo += k
            giro += g
        if apertura:
            if E_ > 0:
                E_, vs, vi, k, g = scambia(E_, vs, vi, qs[t - 1], qi[t - 1])
                costo += k
                giro += g
            r_s, r_i = cs[t] / os_[t] - 1, ci[t] / oi[t] - 1
            E_ += vs * r_s + vi * r_i
            vs *= 1 + r_s
            vi *= 1 + r_i
            lorda = (abs(vs) + abs(vi)) / E_
            if margine(E_, vs, vi):
                forzata = 1
                E_, vs, vi, k, g = scambia(E_, vs, vi, 0.0, 0.0)
                costo += k
                giro += g
        else:
            lorda = (abs(vs) + abs(vi)) / E_        # prima del ribilancio (deriva)
            if E_ > 0:
                E_, vs, vi, k, g = scambia(E_, vs, vi, qs[t], qi[t])
                costo += k
                giro += g
        E_ = max(E_, 0.0)
        righe.append((d.index[t], E_ / prec - 1, costo / e0, debito / e0, prestito / e0, contanti / e0, giro, lorda, forzata))
        prec = E_
    r = pd.DataFrame(righe, columns=["data", "x", "costo", "debito", "prestito", "contanti_presi", "giro", "lorda", "forzata"])
    return r.set_index("data")


# ------------------------------------------------------------------ misure
def annuo(x):
    return float(np.prod(1 + np.asarray(x)) ** (GIORNI / len(x)) - 1)


def discesa(x):
    eq = np.r_[1.0, np.cumprod(1 + np.asarray(x))]
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def misure(x, spy, c):
    e = E.esame(x, spy, contanti=c)
    iv = e["in_vigore"]
    brutti = spy < -0.02
    anni = len(x) / GIORNI
    t_tetto = iv["t_robusto"] if iv["rapporto"] <= 1 else iv["t_semplice"]
    return {"giorni": len(x), "annuo": annuo(x), "discesa": discesa(x), "annuo_spy": annuo(spy), "discesa_spy": discesa(spy),
            "sharpe": e["misure"]["sharpe"], "sharpe_spy": e["confronto_spy"]["misure"]["sharpe"], "t": iv["t_robusto"],
            "rapporto_giorni": iv["rapporto"], "t_con_tetto": t_tetto, "t_65": e["controllo_65_ritardi"]["t_robusto"],
            "p_fortuna": iv["probabilita"], "p_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "anni_neg": ",".join(map(str, e["esame"]["anni_non_positivi"])), "esame": e["esame"]["passa_esame_e_confronto"],
            "motivi": "; ".join(e["esame"]["motivi"]),
            "criterio": bool(annuo(x) > annuo(spy) and discesa(x) >= discesa(spy)),
            "beta": float(np.cov(x, spy)[0, 1] / np.var(spy, ddof=1)), "volatilita": float(x.std(ddof=1) * np.sqrt(GIORNI)),
            "giorni_spy_sotto_2": int(brutti.sum()), "media_quei_giorni": float(x[brutti].mean()) if brutti.any() else np.nan,
            "media_spy_quei_giorni": float(spy[brutti].mean()) if brutti.any() else np.nan, "anni": anni}


def extra(r):
    a = len(r) / GIORNI
    return {"costi_anno": float(r.costo.sum() / a), "debito_anno": float(r.debito.sum() / a), "prestito_anno": float(r.prestito.sum() / a),
            "interessi_contanti_anno": float(r.contanti_presi.sum() / a), "giro_anno": float(r.giro.sum() / a),
            "lorda_max": float(r.lorda.max()), "chiusure_forzate": int(r.forzata.sum())}


def per_anno(x, spy, c):
    out = []
    for a, g in x.groupby(x.index.year):
        ex = g - c.reindex(g.index)
        out.append({"anno": int(a), "conto": float((1 + g).prod() - 1), "spy": float((1 + spy.reindex(g.index)).prod() - 1),
                    "composto_oltre_contanti": float((1 + ex).prod() - 1), "somma_oltre_contanti": float(ex.mean() * GIORNI)})
    return out


# ------------------------------------------------------------------ registro
COL = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "giro_anno",
       "annuo_conto", "discesa", "annuo_spy", "discesa_spy", "sharpe_oltre_contanti", "t_robusto", "anni_non_positivi",
       "prob_batte_spy", "costi_anno", "criterio_proprietario", "esame", "esito", "note"]


def commit():
    try:
        h = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    except OSError:
        h = ""
    return f"HEAD {h}; codice non committato"


def registra(nome, par, m=None, note="", esito="ok"):
    par_s = json.dumps(par, sort_keys=True)
    r = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 146, "variante": nome, "parametri": par_s,
         "impronta_parametri": hashlib.sha1(par_s.encode()).hexdigest()[:10], "scala_di_tempo": SCALA, "commit": commit(),
         "seme": SEME, "esito": esito, "note": note}
    if m:
        r.update({"giorni": m["giorni"], "giro_anno": round(m.get("giro_anno", 0), 2), "annuo_conto": round(m["annuo"], 5),
                  "discesa": round(m["discesa"], 5), "annuo_spy": round(m["annuo_spy"], 5), "discesa_spy": round(m["discesa_spy"], 5),
                  "sharpe_oltre_contanti": round(m["sharpe"], 3), "t_robusto": round(m["t"], 2), "anni_non_positivi": m["anni_neg"],
                  "prob_batte_spy": round(m["p_spy"], 3), "costi_anno": round(m.get("costi_anno", 0), 5),
                  "criterio_proprietario": m["criterio"], "esame": m["esame"]})
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COL)
        if nuovo:
            w.writeheader()
        w.writerow({k: r.get(k, "") for k in COL})


# ------------------------------------------------------------------ giro
def giro(nome, d, sg, c, periodo="sviluppo", netto_debito=False):
    """periodo 'sviluppo' (2016-2024) o 'lungo' (2003-2015, tutto con l'ordine all'apertura dopo)."""
    cal = d.index
    if periodo == "sviluppo":
        start = int(cal.searchsorted(pd.Timestamp("2016-01-04")))
        assert cal[start] == pd.Timestamp("2016-01-04")
        stop = len(cal) - 1
        apertura = nome == "V4"
        suf = "" if nome == "V4" else "_1545"
    else:
        start = int(cal.searchsorted(pd.Timestamp("2003-01-01"))) - 1
        stop = int(cal.searchsorted(pd.Timestamp("2016-01-01"))) - 1
        apertura, suf = True, ""
    qs, qi = pesi(nome, sg, suf)
    r = simula(d, qs, qi, c.to_numpy(), start, stop, apertura=apertura, netto_debito=netto_debito)
    vault.controlla_serie(r, prova=146)
    spy = d["spy_c"].pct_change().reindex(r.index)
    cc = c.reindex(r.index)
    m = misure(r.x, spy, cc)
    m.update(extra(r))
    return r, spy, cc, m


def principale():
    RIS.mkdir(exist_ok=True)
    d, mancanti = carica()
    c = contanti_giornalieri(d.index)
    sg = segnali(d)
    sg.to_csv(RIS / "segnali.csv", index_label="data", float_format="%.8f")
    righe, anni, serie = [], [], {}
    giri = [(n, "sviluppo", False, "variante dichiarata") for n in VARIANTI]
    giri += [(n, "sviluppo", True, "solo informazione: debito ridotto dal ricavato dei corti") for n in VARIANTI]
    giri += [(n, "lungo", False, "solo informazione: 2003-2015, ordine all'apertura dopo") for n in VARIANTI]
    for nome, periodo, netto, nota in giri:
        chiave = nome + ("_debito_netto" if netto else "") + ("_2003_2015" if periodo == "lungo" else "")
        par = {"v": nome, "periodo": periodo, "debito_netto_dal_ricavato": netto, "delte": "0.0-2.5% passo 0.1", "divisore": 0.015,
               "costo_spy": C_SPY, "costo_ief": C_IEF, "debito": DEBITO, "prestito": PRESTITO}
        try:
            r, spy, cc, m = giro(nome, d, sg, c, periodo, netto)
        except Exception as ex:
            registra(chiave, par, note=repr(ex)[:200], esito="errore")
            raise
        registra(chiave, par, m, nota)
        righe.append({"nome": chiave, **m})
        anni += [{"nome": chiave, **a} for a in per_anno(r.x, spy, cc)]
        serie[chiave] = r.x
        if periodo == "sviluppo" and not netto:
            r.to_csv(RIS / f"dettaglio_{nome}.csv", index_label="data", float_format="%.8f")
            for eti, dal in (("aprile2023_2024", "2023-04-01"),):
                k = r.index >= dal
                mm = misure(r.x[k], spy[k], cc[k])
                mm.update(extra(r[k]))
                righe.append({"nome": nome + "_" + eti, **mm})
        if periodo == "lungo":
            k = r.index >= "2006-01-01"
            mm = misure(r.x[k], spy[k], cc[k])
            mm.update(extra(r[k]))
            righe.append({"nome": nome + "_2006_2015", **mm})
    pd.DataFrame(righe).to_csv(RIS / "riepilogo.csv", index=False)
    pd.DataFrame(anni).to_csv(RIS / "per_anno.csv", index=False)

    # correlazioni, oltre i contanti, giorni comuni 2016-2024
    altre = {}
    for n in PROMOSSE:
        f, col, tipo = S20[n]
        s = vault.taglia(leggi(f, col)).dropna()
        altre[str(n) + ("_V3" if n == 88 else "")] = s if tipo == "E" else s - contanti_giornalieri(s.index)
    p45 = vault.taglia(pd.read_csv(QUI.parent / "prova_045" / "risultati" / "serie_nette.csv.gz", index_col=0, parse_dates=True))
    for col in p45.columns:
        altre["45 " + col] = p45[col].dropna()       # senza interessi: già oltre i contanti
    corr = {}
    for v in VARIANTI:
        a = serie[v] - contanti_giornalieri(serie[v].index)
        for n, s in altre.items():
            com = a.index.intersection(s.index)
            corr.setdefault(v, {})[n] = float(np.corrcoef(a.loc[com], s.loc[com])[0, 1])
    pd.DataFrame(corr).to_csv(RIS / "correlazioni.csv", index_label="altra")

    tutte = serie["V1"].index
    pd.DataFrame({**{k: serie[k].reindex(tutte) for k in VARIANTI}, "SPY": d["spy_c"].pct_change().reindex(tutte),
                  "contanti": c.reindex(tutte)}).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="Date", float_format="%.8f")
    j = sg.loc["2016-01-01":]
    info = {"prezzi_1545_mancanti": mancanti,
            "w_medio_2016_2024": float(j["w_1545"].mean()), "w_assoluto_medio": float(j["w_1545"].abs().mean()),
            "giorni_al_taglio": float((j["w_1545"].abs() >= 1 - 1e-12).mean()), "giorni_w_positivo": float((j["w_1545"] > 0).mean()),
            "segno_diverso_15_45_contro_chiusura": float((np.sign(j["w_1545"]) != np.sign(j["w"])).mean()),
            "S_vol_annua": float(j["S"].std() * np.sqrt(GIORNI)), "C_vol_annua": float(j["C"].std() * np.sqrt(GIORNI))}
    (RIS / "info.json").write_text(json.dumps(info, indent=1))
    return pd.DataFrame(righe), info


if __name__ == "__main__":
    r, info = principale()
    col = ["nome", "annuo", "discesa", "annuo_spy", "discesa_spy", "sharpe", "t", "p_spy", "anni_neg", "criterio", "esame"]
    print(r[r.nome.str.len() == 2][col].round(3).to_string(index=False))
    print(info)
