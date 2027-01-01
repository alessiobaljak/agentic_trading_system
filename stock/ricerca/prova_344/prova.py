"""Prova 344: la regola sul VIX con la quantità decisa dalla variabilità. Regole: REGOLE.md, letture: AMBIGUITA.md.
Lancio: python3 -W ignore -m stock.ricerca.prova_344.prova controllo   (solo il controllo sull'originale)
        python3 -W ignore -m stock.ricerca.prova_344.prova             (controllo e prova; varianti.csv in sola aggiunta)"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_034 import prova as p34

QUI = Path(__file__).parent
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
ORIG = QUI.parent / "prova_034" / "risultati" / "serie_nette.csv.gz"
COLONNA = "B premio|R=10|positivo|lungo_o_fuori"
BASE = 10000.0
SEC, TAF, TAF_MAX, ASTA = 0.0000206, 0.000166, 8.30, 0.0043
DEBITO, MARGINE, LIMITE = 0.0675, 0.30, 2.0
INIZIO, FINE = pd.Timestamp("2016-01-04"), pd.Timestamp("2024-12-31")
SEME, GIRI, MINIMO, BANDA, R, FINESTRA = 344, 1000, 63, 0.10, 10, 252
VERSIONI = {"V1": 1.5, "V2": 2.0, "V3": 1.0}
CAMPI = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "inizio", "annuo_composto",
         "discesa_max", "sharpe_oltre_contanti", "t_robusto", "probabilita_sconto", "anni_in_perdita", "operazioni", "esito", "note"]


def registra(riga: dict) -> None:
    nuovo = not CSV.exists()
    with CSV.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in CAMPI})


def base_riga(nome: str, par: dict) -> dict:
    return {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 344, "variante": nome, "parametri": json.dumps(par),
            "impronta_parametri": hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10],
            "scala_di_tempo": "giorni di borsa, segnale a chiusura t, ordine a chiusura t+1", "commit": "non letto (incarico: niente git)", "seme": SEME}


def carica() -> dict:
    spy = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True))
    vix = vault.taglia(pd.read_csv(DATI / "p34_yahoo_VIX.csv", index_col=0, parse_dates=True))["Close"].astype(float)
    adj, raw = spy["Adj Close"].astype(float), spy["Close"].astype(float)
    vault.controlla_serie(adj)
    cal = adj.index
    vix = vix.reindex(cal)
    ret = adj.pct_change()
    v = (ret.rolling(R).std(ddof=1) * np.sqrt(252) * 100) ** 2
    pv = vix ** 2 - v
    m = v.shift(1).rolling(FINESTRA).median()
    return {"cal": cal, "adj": adj, "raw": raw, "ret": ret, "v": v, "pv": pv, "m": m, "vix": vix, "cash": contanti_giornalieri(cal)}


def quote_versione(d: dict, tetto: float) -> pd.Series:
    """q(t): 0 se il premio non è positivo, altrimenti min(tetto, M/V)."""
    rapporto = (d["m"] / d["v"].where(d["v"] > 0)).where(d["v"] > 0, tetto)
    return rapporto.clip(upper=tetto).where(d["pv"] > 0, 0.0)


def finestra(d: dict, primo, ultimo) -> pd.DatetimeIndex:
    cal = d["cal"]
    g = cal[(cal >= primo) & (cal <= ultimo)]
    return cal[cal.get_loc(g[0]) - 2: cal.get_loc(g[-1]) + 1]          # [decisione di partenza, partenza del conto, giorni...]


def conto(d: dict, cal: pd.DatetimeIndex, q: np.ndarray, sempre: bool, scarto: float = 0.0, cassa_rende: bool = True, alla_34: bool = False) -> dict:
    """cal come da finestra(); q[i] = quota decisa alla chiusura di cal[i]. sempre=True: si ritocca anche dentro (banda 0,10)."""
    adj = d["adj"].reindex(cal).to_numpy(float)
    raw = d["raw"].reindex(cal).to_numpy(float)
    rende = d["cash"].reindex(cal).to_numpy(float)
    gg = np.r_[0, np.diff(cal.values).astype("timedelta64[D]").astype(int)]
    n = len(cal)
    cassa, valore, eq_prima = BASE, 0.0, BASE
    # ordine deciso il giorno prima della partenza
    ordine = (float(q[0]) if alla_34 else math.floor(q[0] * BASE / raw[0])) if q[0] > 0 else None
    eq = np.empty(n - 1)
    tenuta = np.empty(n - 1)
    ordini = forzate = al_tetto = 0
    spese_tot = debito_tot = 0.0

    def scambia(nuovo: float, i: int) -> None:
        nonlocal cassa, valore, ordini, spese_tot
        diff = nuovo - valore
        if abs(diff) < 1e-9:
            return
        quante = abs(diff) / raw[i]
        c = scarto * abs(diff)
        if not alla_34:
            c += ASTA * quante
        if diff < 0:
            c += SEC * (-diff)
            if not alla_34:
                c += min(TAF * quante, TAF_MAX)
        cassa -= diff + c
        valore = nuovo
        ordini += 1
        spese_tot += c

    for j in range(n - 1):
        i = j + 1                                   # j = 0 è la partenza del conto
        if j:
            if valore:
                valore *= adj[i] / adj[i - 1]
            if not alla_34:
                if cassa < 0:
                    x = -cassa * DEBITO * gg[i] / 360.0
                    cassa -= x
                    debito_tot += x
                elif cassa_rende:
                    cassa += cassa * rende[i]
        if ordine is not None:
            prima = cassa + valore
            nuovo = ordine * prima if alla_34 else ordine * raw[i]
            if nuovo > LIMITE * prima:
                nuovo = LIMITE * prima
                al_tetto += 1
            scambia(nuovo, i)
            ordine = None
        if valore and MARGINE * valore > cassa + valore:
            scambia(0.0, i)
            forzate += 1
        e = cassa + valore
        eq[j] = e
        tenuta[j] = valore / e
        if j == n - 2:
            break
        dentro, vuole = valore > 0, q[i] > 0
        if dentro != vuole or (sempre and dentro and vuole and abs(q[i] - tenuta[j]) >= BANDA):
            ordine = (float(q[i]) if alla_34 else math.floor(q[i] * e / raw[i])) if vuole else 0.0
    # il primo rendimento comprende le spese d'ingresso
    serie = np.empty(n - 2)
    serie[0] = eq[1] / eq_prima - 1
    serie[1:] = eq[2:] / eq[1:-1] - 1
    x = pd.Series(serie, index=cal[2:])
    return {"x": x, "tenuta": pd.Series(tenuta, index=cal[1:]), "ordini": ordini, "forzate": forzate, "al_tetto_200": al_tetto,
            "costi": spese_tot, "interessi_debito": debito_tot, "finale": float(eq[-1])}


def controllo(d: dict) -> dict:
    salvata = pd.read_csv(ORIG, index_col=0, parse_dates=True)[COLONNA]
    cal = finestra(d, salvata.index[0], salvata.index[-1])
    q = (d["pv"] > 0).astype(float).reindex(cal).to_numpy()
    c = conto(d, cal, q, sempre=False, scarto=0.0001, cassa_rende=False, alla_34=True)
    x = c["x"]
    # (a) le posizioni del motore con la formula delle spese della 34
    pos = (c["tenuta"].shift(1).reindex(salvata.index) > 0.5).astype(float)
    cc = pd.Series(salvata.index.to_series().diff().dt.days.fillna(1).values, index=salvata.index)
    formula = float((p34.simula(pos, d["ret"].reindex(salvata.index), cc) - salvata).abs().iloc[1:-1].max())
    stessi = bool(x.index.equals(salvata.index))
    diff = (x - salvata.reindex(x.index)).abs().iloc[1:-1]
    return {"giorni": len(x), "stessi_giorni": stessi, "diff_formula_34": formula, "diff_massima": float(diff.max()),
            "annuo_rifatto": composto(x.iloc[1:-1]), "annuo_salvato": composto(salvata.iloc[1:-1]),
            "passa": bool(stessi and formula <= 1e-12 and not diff.isna().any())}


def composto(x: pd.Series) -> float:
    return float((1 + x).prod() ** (252 / len(x)) - 1)


def discesa(x: pd.Series) -> float:
    eq = np.r_[1.0, np.cumprod(1 + x.to_numpy(float))]
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def anni_comp(x: pd.Series) -> dict:
    return {int(a): float((1 + s).prod() - 1) for a, s in x.groupby(x.index.year)}


def mesi(x: pd.Series) -> dict:
    m = [float((1 + s).prod() - 1) for _, s in x.groupby([x.index.year, x.index.month]) if len(s) >= 10]
    return {"su_cento": 100 * sum(v > 0 for v in m) / len(m), "mesi": len(m)}


def perdita_comp(x: pd.Series, cash: pd.Series) -> list:
    a, c = anni_comp(x), anni_comp(cash)
    return [k for k in a if a[k] - c[k] <= 0]


def riassunto(x: pd.Series, spy: pd.Series, cash: pd.Series, sh: list, sh_diff: list) -> dict:
    e = es.esame(x, spy, contanti=cash, sharpe_versioni=sh, n_versioni=3)
    ed = es.esame(x - spy, sharpe_versioni=sh_diff, n_versioni=3)
    iv, ms, m = e["in_vigore"], e["misure"], e["confronto_spy"]["misure"]
    n_cap = min(iv["giorni_efficaci"], len(x))
    return {"annuo": composto(x), "discesa": discesa(x), "sharpe": ms["sharpe"], "anni": anni_comp(x), "mesi": mesi(x),
            "perdita_composto": perdita_comp(x, cash), "perdita_somma": e["esame"]["anni_non_positivi"], "giudizio": giudizio(e),
            "t_robusto": iv["t_robusto"], "t_limitato": ms["sharpe"] * math.sqrt(n_cap / 252), "giorni_efficaci": iv["giorni_efficaci"],
            "probabilita_sconto": e["esame"]["sconto"]["probabilita"], "probabilita_senza": iv["probabilita"],
            "probabilita_limitata": es.prob_non_fortuna(ms["sharpe"], n_cap, ms["asimmetria"], ms["curtosi"]),
            "p_batte_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "p_batte_spy_limitata": es.prob_non_fortuna(ms["sharpe"], n_cap, ms["asimmetria"], ms["curtosi"], soglia_annua=m["sharpe"]),
            "p_differenza_sconto": ed["esame"]["sconto"]["probabilita"], "giorni": len(x)}


def extra(c: dict) -> dict:
    t = c["tenuta"]
    return {"quota_media": float(t.mean()), "quota_media_dentro": float(t[t > 0].mean()), "quota_massima": float(t.max()),
            "giorni_dentro": int((t > 0).sum()), "decisioni_al_tetto": None, "ordini": c["ordini"], "forzate": c["forzate"],
            "al_tetto_200": c["al_tetto_200"], "costi_dollari": c["costi"], "interessi_debito": c["interessi_debito"], "finale": c["finale"]}


def periodo(d: dict, primo, ultimo, k: float | None = None) -> tuple[dict, dict, float, pd.DatetimeIndex]:
    cal = finestra(d, primo, ultimo)
    on = (d["pv"] > 0).astype(float).reindex(cal).to_numpy()
    conti, q = {}, {}
    for nome, tetto in VERSIONI.items():
        q[nome] = quote_versione(d, tetto).reindex(cal)
        if d["m"].reindex(cal).isna().any() or d["pv"].reindex(cal).isna().any():
            raise RuntimeError("segnale mancante nel periodo")
        conti[nome] = conto(d, cal, q[nome].to_numpy(), sempre=True)
    conti["O"] = conto(d, cal, on, sempre=False)
    if k is None:
        k = float(conti["V1"]["tenuta"].mean() / conti["O"]["tenuta"].mean())
    conti["Ok"] = conto(d, cal, on * k, sempre=False)
    for nome, tetto in VERSIONI.items():
        conti[nome]["decisioni_al_tetto"] = int((q[nome] >= tetto - 1e-12).sum())
    return conti, q, k, cal


def esegui() -> dict:
    if CSV.exists():
        raise SystemExit("varianti.csv esiste già: registro in sola aggiunta")
    RIS.mkdir(exist_ok=True)
    d = carica()
    ctr = controllo(d)
    if not ctr["passa"]:
        registra({**base_riga("CONTROLLO", {}), "esito": "FALLITA", "note": json.dumps(ctr)})
        raise SystemExit("controllo fallito: " + json.dumps(ctr))
    try:
        conti, q, k, cal = periodo(d, INIZIO, FINE)
        test = cal[2:]
        spy, cash = d["ret"].reindex(test), d["cash"].reindex(test)
        serie = {n: c["x"] for n, c in conti.items()}
        for x in serie.values():
            if x.isna().any():
                raise RuntimeError("serie con NaN")
            vault.controlla_serie(x)
        sh = [es.sharpe(serie[v] - cash) for v in VERSIONI]
        sh_diff = [es.sharpe(serie[v] - spy) for v in VERSIONI]
        o = {"controllo": ctr, "k": k, "versioni": {}, "SPY": {"annuo": composto(spy), "discesa": discesa(spy), "sharpe": es.sharpe(spy - cash),
             "anni": anni_comp(spy), "mesi": mesi(spy), "perdita_composto": perdita_comp(spy, cash)}}
        for nome, x in serie.items():
            r = riassunto(x, spy, cash, sh, sh_diff)
            r.update(extra(conti[nome]))
            r["decisioni_al_tetto"] = conti[nome].get("decisioni_al_tetto")
            o["versioni"][nome] = r
        # accanto: 0,02% di scarto; soldi fermi a zero
        for nome in serie:
            tetto = VERSIONI.get(nome)
            base_q = q[nome].to_numpy() if tetto else (d["pv"] > 0).astype(float).reindex(cal).to_numpy() * (k if nome == "Ok" else 1.0)
            for chiave, kw in (("scarto_002", {"scarto": 0.0002}), ("fermi_zero", {"cassa_rende": False})):
                x = conto(d, cal, base_q, sempre=bool(tetto), **kw)["x"]
                o["versioni"][nome][chiave] = {"annuo": composto(x), "discesa": discesa(x), "perdita_composto": perdita_comp(x, cash)}
        # 4: segnale rimescolato
        rng = np.random.default_rng(SEME)
        q1 = q["V1"].to_numpy()
        dec = q1[:-1]
        n = len(dec)
        passa, annui = 0, []
        for _ in range(GIRI):
            s = int(rng.integers(MINIMO, n - MINIMO + 1))
            x = conto(d, cal, np.r_[np.roll(dec, s), q1[-1]], sempre=True)["x"]
            a, dd = composto(x), discesa(x)
            annui.append(a)
            passa += bool(a > o["SPY"]["annuo"] and dd >= o["SPY"]["discesa"])
        o["rimescolato_segnale"] = {"passa_il_punto_1": int(passa), "annuo_mediano": float(np.median(annui))}
        # 5: dose rimescolata
        rng = np.random.default_rng(SEME)
        acc = np.flatnonzero(dec > 0)
        vero = o["versioni"]["V1"]["sharpe"]
        sotto, shr = 0, []
        for _ in range(GIRI):
            s = int(rng.integers(MINIMO, len(acc) - MINIMO + 1))
            nuovo = q1.copy()
            nuovo[acc] = np.roll(q1[acc], s)
            x = conto(d, cal, nuovo, sempre=True)["x"]
            z = es.sharpe(x - cash)
            shr.append(z)
            sotto += bool(vero > z)
        o["rimescolata_dose"] = {"giri_superati": int(sotto), "sharpe_mediano": float(np.median(shr)), "sharpe_95": float(np.quantile(shr, 0.95))}
        v1, org, okk, s = o["versioni"]["V1"], o["versioni"]["O"], o["versioni"]["Ok"], o["SPY"]
        cond = {
            "1_batte_SPY_senza_discesa_peggiore": v1["annuo"] > s["annuo"] and v1["discesa"] >= s["discesa"],
            "2a_p_sharpe_sopra_SPY": v1["p_batte_spy"] >= 0.80 and v1["sharpe"] > s["sharpe"],
            "2b_p_differenza_sconto": v1["p_differenza_sconto"] >= 0.80,
            "3a_rende_piu_di_O": v1["annuo"] > org["annuo"],
            "3b_sharpe_sopra_O": v1["sharpe"] > org["sharpe"],
            "3c_meglio_di_Ok": v1["annuo"] > okk["annuo"] and v1["discesa"] >= okk["discesa"],
            "3d_non_piu_anni_in_perdita_di_O": len(v1["perdita_composto"]) <= len(org["perdita_composto"]) and len(v1["perdita_somma"]) <= len(org["perdita_somma"]),
            "4_segnale_rimescolato": passa <= 50,
            "5_dose_rimescolata": sotto >= 950,
            "esame_intero": v1["giudizio"]["passa"],
        }
        o["condizioni"] = {a: bool(b) for a, b in cond.items()}
        o["passa_tutte"] = all(o["condizioni"].values())
        # informazione: 2008-2015
        ci, _, _, cali = periodo(d, pd.Timestamp("2008-01-02"), INIZIO - pd.Timedelta(days=1), k=k)
        ti = cali[2:]
        spi, ci_cash = d["ret"].reindex(ti), d["cash"].reindex(ti)
        o["prima_del_2016"] = {"SPY": {"annuo": composto(spi), "discesa": discesa(spi), "perdita_composto": perdita_comp(spi, ci_cash), "mesi": mesi(spi)},
                               **{a: {"annuo": composto(c["x"]), "discesa": discesa(c["x"]), "perdita_composto": perdita_comp(c["x"], ci_cash), "mesi": mesi(c["x"])}
                                  for a, c in ci.items()}}
    except Exception as ex:
        registra({**base_riga("LANCIO", {}), "esito": "FALLITA", "note": (str(ex) + " | " + traceback.format_exc(limit=3)).replace("\n", " | ")[:300]})
        raise
    for nome in ("V1", "V2", "V3", "O", "Ok"):
        r = o["versioni"][nome]
        if nome == "V1":
            nota = "fissata; " + ("passa tutto" if o["passa_tutte"] else "fallisce: " + ", ".join(a for a, b in o["condizioni"].items() if not b))
        else:
            nota = "accanto, non decide" if nome in VERSIONI else "originale di confronto"
        par = {"tetto": VERSIONI[nome], "dose": "M/V", "R": R, "finestra": FINESTRA, "banda": BANDA} if nome in VERSIONI else {"quota": 1.0 if nome == "O" else round(o["k"], 4), "R": R}
        registra({**base_riga(nome, par), "giorni": r["giorni"], "inizio": str(test[0].date()), "annuo_composto": r["annuo"], "discesa_max": r["discesa"],
                  "sharpe_oltre_contanti": r["sharpe"], "t_robusto": r["t_robusto"], "probabilita_sconto": r["probabilita_sconto"],
                  "anni_in_perdita": " ".join(map(str, r["perdita_composto"])), "operazioni": r["ordini"], "esito": "calcolata",
                  "note": nota + " | " + r["giudizio"]["scritta"]})
    tab = pd.DataFrame({**serie, "SPY": spy, "contanti": cash})
    vault.controlla_serie(tab)
    tab.to_csv(RIS / "serie_nette.csv.gz")
    (RIS / "risultati.json").write_text(json.dumps(o, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    return o


if __name__ == "__main__":
    if "controllo" in sys.argv:
        print(json.dumps(controllo(carica())))
        raise SystemExit
    o = esegui()
    p = lambda v: f"{v * 100:.1f}"
    s = o["SPY"]
    print("ctr", o["controllo"]["diff_massima"], "k", round(o["k"], 3), "| SPY", p(s["annuo"]), p(s["discesa"]), round(s["sharpe"], 2), round(s["mesi"]["su_cento"]), s["perdita_composto"])
    for n, r in o["versioni"].items():
        print(n, p(r["annuo"]), p(r["discesa"]), f"sh {r['sharpe']:.2f} t {r['t_robusto']:.2f}/{r['t_limitato']:.2f} eff {r['giorni_efficaci']}/{r['giorni']} "
              f"ps {r['probabilita_sconto']:.2f}/{r['probabilita_limitata']:.2f} pspy {r['p_batte_spy']:.2f}/{r['p_batte_spy_limitata']:.2f} pdif {r['p_differenza_sconto']:.2f} "
              f"mesi {r['mesi']['su_cento']:.0f} perd {r['perdita_somma']}{r['perdita_composto']} q {r['quota_media']:.2f}/{r['quota_massima']:.2f}")
    print(o["rimescolato_segnale"], o["rimescolata_dose"])
    print([a for a, b in o["condizioni"].items() if b], "NO", [a for a, b in o["condizioni"].items() if not b])
