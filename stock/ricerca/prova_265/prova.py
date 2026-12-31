"""Prova 265: la paura a breve con i titoli di Stato al posto dei contanti. Regole: REGOLE.md, letture: AMBIGUITA.md.
Lancio: python3 -m stock.ricerca.prova_265.prova controllo   (solo il controllo sull'originale)
        python3 -m stock.ricerca.prova_265.prova             (controllo e prova; varianti.csv in sola aggiunta)"""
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
from stock.ricerca.prova_050 import prova as p50

QUI = Path(__file__).parent
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
BASE = 10000.0
SCARTO, SEC, TAF, TAF_MAX, CAT, ASTA = 0.0002, 0.0000206, 0.000166, 8.30, 0.000003, 0.0043
DEBITO, MARGINE = 0.0675, 0.30
INIZIO, FINE = pd.Timestamp("2016-01-04"), pd.Timestamp("2024-12-31")
SEME, GIRI, MINIMO = 265, 100, 63
SEGNALE = {"segnale": "VIX9D/VIX"}
VERSIONI = {"V0": ("IEF", 1.5), "V1": ("IEF", 1.0), "V2": ("TLT", 1.5)}
ORIGINALI = {"originale_leva_1,5": (None, 1.5), "originale_leva_1": (None, 1.0)}
CAMPI = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "inizio", "annuo_composto",
         "discesa_max", "sharpe_oltre_contanti", "t_robusto", "probabilita_sconto", "anni_in_perdita", "operazioni", "esito", "note"]


def registra(riga: dict) -> None:
    nuovo = not CSV.exists()
    with CSV.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in CAMPI})


def base_riga(nome: str, rifugio, leva) -> dict:
    par = {"dentro": "SPY", "fuori": rifugio or "contanti", "leva": leva, "segnale": "VIX9D<=VIX", "attesa": "ordine chiusura t+1"}
    return {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 265, "variante": nome, "parametri": json.dumps(par),
            "impronta_parametri": hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10],
            "scala_di_tempo": "giorni di borsa", "commit": "non letto (incarico: niente git)", "seme": SEME}


def carica() -> dict:
    d = p50.carica()
    cal = d["cal"]
    adj, raw, buchi = {"SPY": d["spy"]}, {}, {}
    spy = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True))
    raw["SPY"] = spy["Close"].astype(float)
    for n in ("IEF", "TLT"):
        f = vault.taglia(pd.read_csv(DATI / f"p28_yahoo_{n}.csv", index_col=0, parse_dates=True))
        vault.controlla_serie(f)
        dopo = cal[cal >= f.index[0]]
        buchi[n] = int(len(dopo.difference(f.index)))
        adj[n] = f["AdjClose"].astype(float).reindex(cal).ffill(limit=5)
        raw[n] = f["Close"].astype(float).reindex(cal).ffill(limit=5)
    sig = p50.segnale(d, SEGNALE)
    # posizione da avere alla chiusura di d = segnale della chiusura precedente (ordine a t+1)
    bersaglio = sig.shift(1)
    return {"d": d, "cal": cal, "adj": adj, "raw": raw, "buchi": buchi, "sig": sig, "bersaglio": bersaglio,
            "cash": contanti_giornalieri(cal), "ret": d["spy"].pct_change(fill_method=None)}


def spese(valore: float, quote: float, vendita: bool, scarto: float) -> float:
    c = scarto * valore + (CAT + ASTA) * quote
    if vendita:
        c += SEC * valore + min(TAF * quote, TAF_MAX)
    return c


def conto(dati: dict, giorni: pd.DatetimeIndex, bers: np.ndarray, rifugio, leva: float, scarto: float = SCARTO,
          intere: bool = True, gratis: bool = False, rendi_contanti: bool = True) -> dict:
    """giorni[0] = chiusura di partenza; bers[i] = 1 (SPY) o 0 (fuori) da avere alla chiusura di giorni[i]."""
    n = len(giorni)
    adj = {k: v.reindex(giorni).to_numpy(float) for k, v in dati["adj"].items()}
    raw = {k: v.reindex(giorni).to_numpy(float) for k, v in dati["raw"].items()}
    cash_r = dati["cash"].reindex(giorni).to_numpy(float)
    cassa, tit, quote, v0, a0 = BASE, None, 0.0, 0.0, 1.0
    stato, liquidato = None, None
    eq = np.empty(n)
    tenuto = []                         # fondo tenuto DOPO la chiusura
    ordini = cambi = chiusure_forzate = 0
    costi = interessi = 0.0
    for i in range(n):
        valore = v0 * adj[tit][i] / a0 if tit else 0.0
        if i:
            if cassa < 0:
                x = -cassa * DEBITO * (giorni[i] - giorni[i - 1]).days / 360.0
                cassa -= x; interessi += x
            elif rendi_contanti:
                cassa += cassa * cash_r[i]
        b = int(bers[i])
        if liquidato is not None and b != liquidato:
            liquidato = None
        if liquidato is None and b != stato:
            if stato is not None:
                cambi += 1
            if tit:
                c = 0.0 if gratis else spese(valore, quote, True, scarto)
                cassa += valore - c; costi += c; ordini += 1
                tit, quote, valore = None, 0.0, 0.0
            nuovo = "SPY" if b == 1 else rifugio
            if nuovo:
                p = raw[nuovo][i]
                if not (p > 0 and adj[nuovo][i] > 0):
                    raise RuntimeError(f"prezzo mancante {nuovo} {giorni[i].date()}")
                q = leva * cassa / p
                q = math.floor(q) if intere else q
                v0 = q * p; a0 = adj[nuovo][i]; tit, quote, valore = nuovo, q, v0
                c = 0.0 if gratis else spese(v0, q, False, scarto)
                cassa -= v0 + c; costi += c; ordini += 1
            stato = b
        if tit and cassa + valore < MARGINE * valore:
            c = spese(valore, quote, True, scarto)
            cassa += valore - c; costi += c; ordini += 1; chiusure_forzate += 1
            tit, quote, valore, liquidato = None, 0.0, 0.0, b
            stato = None
        eq[i] = cassa + valore
        tenuto.append(tit)
    e = pd.Series(eq, index=giorni)
    prev = e.shift(1); prev.iloc[1] = BASE          # le spese d'ingresso cadono sul primo giorno
    return {"x": (e / prev - 1).iloc[1:], "tenuto": pd.Series(tenuto, index=giorni), "cambi": cambi, "ordini": ordini,
            "forzate": chiusure_forzate, "costi": costi, "interessi": interessi, "finale": float(e.iloc[-1])}


def controllo(dati: dict) -> dict:
    salvata = pd.read_csv(p50.RIS / "serie_nette.csv.gz", usecols=["Date", "B3_VIX9D_sopra_VIX_fuori"], index_col=0, parse_dates=True).iloc[:, 0]
    salvata = vault.taglia(salvata).dropna()
    cal = dati["cal"]
    i0 = cal.get_loc(salvata.index[0])
    giorni = cal[i0 - 1:cal.get_loc(salvata.index[-1]) + 1]
    bers = dati["bersaglio"].reindex(giorni)
    if bers.isna().any():
        raise RuntimeError(f"segnale mancante nel controllo: {int(bers.isna().sum())} giorni")
    r = conto(dati, giorni, bers.to_numpy(), None, 1.0, intere=False, gratis=True, rendi_contanti=False)
    ret = dati["ret"].reindex(giorni)
    pos = r["tenuto"].eq("SPY").astype(float).shift(1).iloc[1:]
    a = float((r["x"] - pos * ret.iloc[1:]).abs().max())
    # formula delle spese della prova 50 sulle posizioni del motore
    x50 = p50.simula_b(pos, ret.iloc[1:])
    diff = (x50 - salvata.reindex(x50.index)).abs().iloc[:-1]
    stessi = x50.index.equals(salvata.index)
    b = float(diff.max())
    out = {"giorni": len(x50), "stessi_giorni": bool(stessi), "diff_motore": a, "diff_serie_salvata": b,
           "passa": bool(stessi and a <= 1e-12 and b <= 1e-12 and not diff.isna().any())}
    return out


def composto(x: pd.Series) -> float:
    return float((1 + x).prod() ** (252 / len(x)) - 1)


def discesa(x: pd.Series) -> float:
    eq = np.r_[1.0, np.cumprod(1 + x.to_numpy(float))]
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def anni_comp(x: pd.Series) -> dict:
    return {int(a): float((1 + s).prod() - 1) for a, s in x.groupby(x.index.year)}


def periodo(dati: dict, primo: pd.Timestamp, ultimo: pd.Timestamp):
    cal = dati["cal"]
    g = cal[(cal >= primo) & (cal <= ultimo)]
    giorni = cal[cal.get_loc(g[0]) - 1:cal.get_loc(g[-1]) + 1]
    bers = dati["bersaglio"].reindex(giorni)
    mancanti = int(bers.isna().sum())
    bers = bers.ffill()
    if bers.isna().any():
        raise RuntimeError("segnale mancante alla partenza")
    return giorni, bers.to_numpy(), mancanti


def informativo(dati: dict) -> dict:
    """Dalla partenza del VIX9D al 2015, fuori dall'esame."""
    primo_sig = dati["bersaglio"].dropna().index[0]
    primo = dati["cal"][dati["cal"].get_loc(primo_sig) + 1]
    giorni, bers, _ = periodo(dati, primo, INIZIO - pd.Timedelta(days=1))
    out = {"inizio": str(giorni[1].date()), "giorni": len(giorni) - 1,
           "SPY": {"annuo": composto(dati["ret"].reindex(giorni[1:])), "discesa": discesa(dati["ret"].reindex(giorni[1:]))}}
    for nome, (rif, leva) in {**VERSIONI, **ORIGINALI}.items():
        x = conto(dati, giorni, bers, rif, leva)["x"]
        out[nome] = {"annuo": composto(x), "discesa": discesa(x)}
    return out


def esegui() -> dict:
    if CSV.exists():
        raise SystemExit("varianti.csv esiste già: registro in sola aggiunta")
    RIS.mkdir(exist_ok=True)
    dati = carica()
    ctr = controllo(dati)
    if not ctr["passa"]:
        registra({**base_riga("CONTROLLO", None, 1.0), "esito": "FALLITA", "note": json.dumps(ctr)})
        raise SystemExit("controllo fallito: " + json.dumps(ctr))
    giorni, bers, mancanti = periodo(dati, INIZIO, FINE)
    test = giorni[1:]
    spy = dati["ret"].reindex(test)
    cash = dati["cash"].reindex(test)
    conti, serie = {}, {}
    for nome, (rif, leva) in {**VERSIONI, **ORIGINALI}.items():
        try:
            conti[nome] = conto(dati, giorni, bers, rif, leva)
            serie[nome] = conti[nome]["x"]
            if serie[nome].isna().any():
                raise RuntimeError("serie con NaN")
            vault.controlla_serie(serie[nome])
        except Exception as ex:
            registra({**base_riga(nome, rif, leva), "esito": "FALLITA", "note": (str(ex) + " | " + traceback.format_exc(limit=2)).replace("\n", " | ")[:300]})
            raise

    sh = [es.sharpe(serie[v] - cash) for v in VERSIONI]
    sh_diff = [es.sharpe(serie[v] - spy) for v in VERSIONI]
    o = {"controllo": ctr, "segnali_mancanti_2016_2024": mancanti, "giorni_senza_prezzo_rifugio": dati["buchi"], "versioni": {},
         "SPY": {"annuo": composto(spy), "discesa": discesa(spy), "sharpe": es.sharpe(spy - cash), "anni": anni_comp(spy)}}
    for nome, x in serie.items():
        c = conti[nome]
        e = es.esame(x, spy, contanti=cash, sharpe_versioni=sh, n_versioni=3)
        ed = es.esame(x - spy, sharpe_versioni=sh_diff, n_versioni=3)
        g = giudizio(e)
        iv, m = e["in_vigore"], e["confronto_spy"]["misure"]
        n_cap = min(iv["giorni_efficaci"], len(x))
        ms = e["misure"]
        t_cap = ms["sharpe"] * math.sqrt(n_cap / 252)
        p_spy_cap = es.prob_non_fortuna(ms["sharpe"], n_cap, ms["asimmetria"], ms["curtosi"], soglia_annua=m["sharpe"])
        md = ed["misure"]
        p_diff_cap = ed["esame"]["sconto"]["probabilita"]          # `esame` limita già i giorni nello sconto
        anno = anni_comp(x)
        ac = anni_comp(cash)
        perdita = [a for a in anno if anno[a] - ac[a] <= 0]
        ten = c["tenuto"].shift(1).iloc[1:]
        rif = ({**VERSIONI, **ORIGINALI}[nome])[0]
        fuori = ten[ten != "SPY"].index
        r = {"annuo": composto(x), "discesa": discesa(x), "sharpe": ms["sharpe"], "anni": anno, "anni_in_perdita_composto": perdita,
             "anni_in_perdita_somma": e["esame"]["anni_non_positivi"], "giudizio": g, "giorni_efficaci": iv["giorni_efficaci"], "giorni": len(x),
             "t_robusto": iv["t_robusto"], "t_robusto_limitato": t_cap, "probabilita_sconto": e["esame"]["sconto"]["probabilita"],
             "p_batte_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"], "p_batte_spy_limitata": p_spy_cap,
             "p_differenza_sconto": p_diff_cap, "p_differenza_senza_sconto": ed["esame"]["sconto"]["probabilita_senza"],
             "sharpe_differenza": md["sharpe"], "cambi_anno": c["cambi"] / (len(x) / 252), "ordini": c["ordini"], "chiusure_forzate": c["forzate"],
             "costi_dollari": c["costi"], "interessi_debito": c["interessi"], "finale": c["finale"], "giorni_fuori": int(len(fuori)),
             "2022": anno.get(2022)}
        if rif:
            rr = dati["adj"][rif].pct_change(fill_method=None).reindex(fuori)
            r["rifugio_media_annua_fuori"] = float(rr.mean() * 252)
            r["rifugio_media_annua_fuori_oltre_contanti"] = float((rr - cash.reindex(fuori)).mean() * 252)
        r["annuo_scarto_zero"] = composto(conto(dati, giorni, bers, *({**VERSIONI, **ORIGINALI}[nome]), scarto=0.0)["x"])
        o["versioni"][nome] = r

    v0, orig = o["versioni"]["V0"], o["versioni"]["originale_leva_1,5"]
    anni_diff = {a: v0["anni"][a] - orig["anni"][a] for a in v0["anni"]}
    top = max(anni_diff, key=anni_diff.get)
    resto = test[test.year != top]
    d_resto = composto(serie["V0"][resto]) - composto(serie["originale_leva_1,5"][resto])
    rng = np.random.default_rng(SEME)
    n = len(giorni)
    nt = len(test)
    rimescolati = []
    for _ in range(GIRI):
        k = int(rng.integers(MINIMO, nt - MINIMO + 1))
        b = np.r_[bers[0], np.roll(bers[1:], k)]
        b[0] = b[-1]                                   # in tondo: la partenza segue la serie spostata
        rimescolati.append(composto(conto(dati, giorni, b, "IEF", 1.5)["x"]))
    quanti = int(sum(z >= v0["annuo"] for z in rimescolati))
    o["differenze_V0_originale_per_anno"] = anni_diff
    o["anno_tolto"], o["differenza_senza_anno"] = int(top), d_resto
    o["rimescolato"] = {"quanti_almeno_V0": quanti, "mediana": float(np.median(rimescolati)), "massimo": float(max(rimescolati)), "tutti": rimescolati}
    cond = {
        "1_batte_SPY_senza_discesa_peggiore": bool(v0["annuo"] > o["SPY"]["annuo"] and v0["discesa"] >= o["SPY"]["discesa"]),
        "2_batte_originale_stessa_leva": bool(v0["annuo"] > orig["annuo"] and v0["sharpe"] > orig["sharpe"] and v0["discesa"] >= orig["discesa"] - 0.01),
        "3_non_un_anno_solo": bool(d_resto > 0),
        "4_due_probabilita": bool(v0["p_batte_spy"] >= 0.80 and v0["p_differenza_sconto"] >= 0.80),
        "5_segnale_rimescolato": bool(quanti <= 5),
        "6_esame_intero": bool(v0["giudizio"]["passa"] and len(v0["anni_in_perdita_composto"]) <= 1),
    }
    o["condizioni"] = cond
    o["passa_tutte"] = all(cond.values())
    o["prima_del_2016"] = informativo(dati)

    for nome, (rif, leva) in {**VERSIONI, **ORIGINALI}.items():
        r = o["versioni"][nome]
        nota = ("fissata; " + ("passa tutte le condizioni" if o["passa_tutte"] else "fallisce: " + ", ".join(k for k, v in cond.items() if not v))) if nome == "V0" \
            else ("accanto, non decide" if nome in VERSIONI else "originale ricalcolato, riferimento")
        registra({**base_riga(nome, rif, leva), "giorni": r["giorni"], "inizio": str(test[0].date()), "annuo_composto": r["annuo"], "discesa_max": r["discesa"],
                  "sharpe_oltre_contanti": r["sharpe"], "t_robusto": r["t_robusto"], "probabilita_sconto": r["probabilita_sconto"],
                  "anni_in_perdita": " ".join(map(str, r["anni_in_perdita_composto"])), "operazioni": r["ordini"], "esito": "calcolata",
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
    p = lambda v: f"{v * 100:.1f}%"
    print("controllo", o["controllo"])
    print("mancanti", o["segnali_mancanti_2016_2024"], o["giorni_senza_prezzo_rifugio"], "SPY", p(o["SPY"]["annuo"]), p(o["SPY"]["discesa"]), round(o["SPY"]["sharpe"], 2))
    for n, r in o["versioni"].items():
        print(n, p(r["annuo"]), p(r["discesa"]), f"sh {r['sharpe']:.2f} t {r['t_robusto']:.2f}/{r['t_robusto_limitato']:.2f} eff {r['giorni_efficaci']}/{r['giorni']} "
              f"psc {r['probabilita_sconto']:.2f} pspy {r['p_batte_spy']:.2f}/{r['p_batte_spy_limitata']:.2f} pdiff {r['p_differenza_sconto']:.2f} "
              f"perd {r['anni_in_perdita_somma']}/{r['anni_in_perdita_composto']}", r["giudizio"]["passa"])
    print("anno tolto", o["anno_tolto"], p(o["differenza_senza_anno"]), "rimescolati", o["rimescolato"]["quanti_almeno_V0"])
    print(o["condizioni"])
