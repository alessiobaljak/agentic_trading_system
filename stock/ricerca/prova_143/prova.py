"""Prova 143: offerte di riacquisto con la precedenza ai pacchetti sotto 100 azioni. Regole in REGOLE.md, letture in AMBIGUITA.md.
Uso, dalla radice: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_143.prova [--chiuso]
(prima: scarica.py indice|originali|modifiche, leggi.py, offerte.py)"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from stock.ricerca import contanti, dati_comuni as dc, vault
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_143 import offerte as O

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati"
CONTO = 40_000.0
QUOTE = 99
SPESA = 100.0
TASSA_SEC = 20.60e-6
DEBITO = 0.0675
ATTESA = 5
SPOSTAMENTO = 120
PROMOSSE = {13: ("serie_1.csv", "netto"), 20: ("chiuso_serie_CAL_vigilia_di_festa_SPY_lungo_completa.csv", "netto"),
            50: ("serie_nette.csv.gz", "B3_VIX9D_sopra_VIX_fuori"), 56: ("rendimenti_giornalieri.csv", "4"),
            88: ("rendimenti_giornalieri.csv", "V3_sul_conto"), 96: ("rendimenti_giornalieri.csv", "V4"),
            116: ("rendimenti_giornalieri.csv", "V5")}


# ------------------------------------------------------------------ dati
def mercato():
    px = dc.giornalieri_yahoo(["SPY", "SSO"], inizio="1999-01-04")
    out = {}
    for s, d in px.items():
        d = d[d.index >= "2016-01-01"]
        out[s] = pd.DataFrame({"o": d.AdjOpen, "c": d.AdjClose})
    return out


def le_cento() -> set:
    u = dc.universo_mensile(100)
    return {(pd.Timestamp(m).strftime("%Y-%m"), s) for m, s in zip(u.mese, u.simbolo)}


def dividendi(simbolo, inizio, fine) -> pd.Series:
    fine = min(pd.Timestamp(fine), vault.FINE_SVILUPPO)
    (O.D / "dividendi").mkdir(exist_ok=True)
    f = O.D / "dividendi" / f"{simbolo}_{pd.Timestamp(inizio):%Y%m%d}_{fine:%Y%m%d}.json"
    if f.exists():
        righe = json.loads(f.read_text())
    else:
        for t in range(30):
            r = requests.get("https://data.alpaca.markets/v1/corporate-actions", timeout=60,
                             params={"symbols": simbolo, "types": "cash_dividend", "start": f"{pd.Timestamp(inizio):%Y-%m-%d}",
                                     "end": f"{fine:%Y-%m-%d}"})
            if r.status_code != 429:
                break
            time.sleep(10)
        r.raise_for_status()
        righe = r.json().get("corporate_actions", {}).get("cash_dividends", [])
        f.write_text(json.dumps(righe))
    s = {}
    for x in righe:
        g = pd.Timestamp(x["ex_date"])
        s[g] = s.get(g, 0.0) + float(x["rate"])
    # dividendi che Alpaca non ha (trappola 48), trovati confrontando con Yahoo
    for x in pd.read_csv(QUI / "dividendi_mancanti.csv").itertuples():
        g = pd.Timestamp(x.data_stacco)
        if x.simbolo == simbolo and pd.Timestamp(inizio) <= g <= fine and g not in s:
            s[g] = float(x.importo)
    return pd.Series(list(s.values()), index=pd.DatetimeIndex(list(s.keys())), dtype=float)


def operazioni(giorni: pd.DatetimeIndex) -> list[dict]:
    """Tutte le offerte che possono diventare operazioni, con le barre; la scelta per variante sta in scegli()."""
    fuori = []
    t = pd.read_csv(O.D / "offerte_prezzi.csv")
    esiti = pd.read_csv(QUI / "esiti.csv", dtype={"id_finale": str})
    fx = O.cambio()
    for r in t.itertuples():
        if not (r.sconto >= 0.01 and r.guadagno_al_minimo > SPESA):
            continue
        e = esiti[[r.id.endswith(x) for x in esiti.id_finale]]
        if len(e) != 1:
            raise RuntimeError(f"manca l'esito letto a mano di {r.id} {r.simbolo}")
        e = e.iloc[0]
        b = O.barre(r.simbolo, pd.Timestamp(r.data) - pd.Timedelta(days=260), pd.Timestamp(r.data) + pd.Timedelta(days=200), asof=r.data)
        dopo = giorni[giorni > pd.Timestamp(e.scadenza)]
        incasso = dopo[ATTESA - 1] if len(dopo) >= ATTESA else None
        finale = float(e.prezzo_finale)
        if r.valuta == "CAD" and incasso is not None:
            finale /= float(fx[fx.index <= incasso].iloc[-1])
        fuori.append({"tipo": "contanti", "simbolo": r.simbolo, "nome": r.nome, "data": pd.Timestamp(r.data),
                      "ingresso": pd.Timestamp(r.giorno_d1), "prezzo": float(r.apertura_d1), "sconto": float(r.sconto),
                      "scadenza": pd.Timestamp(e.scadenza), "uscita": incasso, "finale": finale, "b": b,
                      "ricevuto": None, "br": None, "rapporto": None})
    for r in pd.read_csv(QUI / "scambi.csv").itertuples():
        d = pd.Timestamp(r.data)
        b = O.barre(r.simbolo_madre, d - pd.Timedelta(days=260), d + pd.Timedelta(days=200), asof=r.data)
        prossime = giorni[giorni > d]
        ing = prossime[0]
        dopo = giorni[giorni > pd.Timestamp(r.scadenza)]
        usc = dopo[ATTESA - 1]
        br = O.barre(r.simbolo_ricevuto, pd.Timestamp(r.scadenza) - pd.Timedelta(days=20), usc + pd.Timedelta(days=20),
                     asof=f"{usc:%Y-%m-%d}")
        if ing not in b.index or usc not in br.index:
            raise RuntimeError(f"scambio senza barre: {r.simbolo_madre} {r.data} ({ing in b.index}, {usc in br.index})")
        p = float(b.o.loc[ing])
        if not QUOTE * p * r.sconto / (1 - r.sconto) > SPESA:
            continue
        fuori.append({"tipo": "scambio", "simbolo": r.simbolo_madre, "nome": r.simbolo_madre + " -> " + r.simbolo_ricevuto, "data": d,
                      "ingresso": ing, "prezzo": p, "sconto": float(r.sconto), "scadenza": pd.Timestamp(r.scadenza), "uscita": usc,
                      "finale": None, "b": b, "ricevuto": r.simbolo_ricevuto, "br": br, "rapporto": float(r.rapporto)})
    for o in fuori:
        o["div"] = dividendi(o["simbolo"], o["ingresso"], o["scadenza"])
        o["div"] = o["div"][(o["div"].index > o["ingresso"]) & (o["div"].index <= o["scadenza"])]
    return sorted(fuori, key=lambda o: (o["ingresso"], o["simbolo"]))


def scegli(ops, v):
    if v == "V1":
        return [o for o in ops if o["tipo"] == "contanti" and o["sconto"] >= 0.01]
    if v == "V2":
        return [o for o in ops if o["tipo"] == "contanti" and o["sconto"] >= 0.03]
    if v == "V3":
        return [o for o in ops if o["tipo"] == "scambio"]
    return [o for o in ops if o["tipo"] == "scambio" or o["sconto"] >= 0.01]


def spostate(ops, giorni):
    """Controllo: stessa società, comprata 120 sedute prima, stesso numero di sedute, venduta in borsa all'apertura."""
    fuori, saltate = [], []
    for o in ops:
        i = giorni.get_loc(o["ingresso"])
        fine = o["uscita"] if o["uscita"] is not None else giorni[-1]
        n = giorni.get_loc(fine) - i
        j = i - SPOSTAMENTO
        if j < 0 or giorni[j] not in o["b"].index or giorni[j + n] not in o["b"].index:
            saltate.append(o["simbolo"])
            continue
        g0, g1 = giorni[j], giorni[j + n]
        dv = dividendi(o["simbolo"], g0, g1)
        fuori.append({**o, "tipo": "mercato", "ingresso": g0, "prezzo": float(o["b"].o.loc[g0]), "scadenza": g1, "uscita": g1,
                      "div": dv[(dv.index > g0) & (dv.index <= g1)]})
    return sorted(fuori, key=lambda o: o["ingresso"]), saltate


# ------------------------------------------------------------------ conto
def ultimo(serie: pd.Series, g):
    s = serie[serie.index <= g]
    return float(s.iloc[-1])


def conto(ops, mk, giorni, cento, pesi: dict, iniziale=CONTO, spesa=SPESA):
    """pesi = {} per V1-V4 (solo offerte e contanti, niente debito); {"SPY":1} V5; {"SSO":0.4,"SPY":0.2} V6."""
    tasso = contanti.contanti_giornalieri(giorni)
    cassa, q_etf = iniziale, {s: 0.0 for s in pesi}
    aperte, chiuse, saltate = [], [], []
    valori, lunghi = [], []
    costi_tot, mese, prima = 0.0, None, None
    per_giorno = {}
    for o in ops:
        per_giorno.setdefault(o["ingresso"], []).append(o)

    def costo(sim, g, valore, vendita):
        c = 0.0002 if sim in ("SPY", "QQQ", "IWM") or (f"{g:%Y-%m}", sim) in cento else 0.0005
        return valore * (c + (TASSA_SEC if vendita else 0.0))

    for g in giorni:
        # interessi della notte sul saldo di ieri
        if prima is not None:
            if cassa >= 0:
                cassa += cassa * float(tasso.loc[g])
            else:
                i = cassa * DEBITO * (g - prima).days / 360.0
                cassa += i
                costi_tot -= i
        prima = g
        # apertura: vendite delle azioni (ricevute o di mercato)
        for p in list(aperte):
            o = p["o"]
            if o["tipo"] != "contanti" and o["uscita"] == g:
                if o["tipo"] == "scambio":
                    v = p["q"] * o["rapporto"] * float(o["br"].o.loc[g])
                    sim = o["ricevuto"]
                else:
                    v = p["q"] * float(o["b"].o.loc[g])
                    sim = o["simbolo"]
                c = costo(sim, g, v, True)
                cassa += v - c - spesa * (o["tipo"] == "scambio")
                costi_tot += c + spesa * (o["tipo"] == "scambio")
                chiuse.append({**p, "incassato": v - c, "uscita": g})
                aperte.remove(p)
        # apertura: ribilanciamento delle parti in fondi il primo giorno del mese
        if pesi and (g.year, g.month) != mese:
            mese = (g.year, g.month)
            val = cassa + sum(q_etf[s] * float(mk[s].o.loc[g]) for s in pesi) + sum(
                p["q"] * (float(p["o"]["b"].o.loc[g]) if g in p["o"]["b"].index else p["ultimo"]) for p in aperte)
            for s, w in pesi.items():
                po = float(mk[s].o.loc[g])
                d = w * val / po - q_etf[s]
                v = abs(d) * po
                c = costo(s, g, v, d < 0)
                cassa -= d * po + c
                costi_tot += c
                q_etf[s] += d
        # apertura: acquisti delle offerte
        for o in per_giorno.get(g, []):
            v = QUOTE * o["prezzo"]
            c = costo(o["simbolo"], g, v, False)
            lunghi_ora = sum(p["q"] * p["ultimo"] for p in aperte) + sum(q_etf[s] * float(mk[s].o.loc[g]) for s in pesi)
            # senza debito in V1-V4; negli altri casi i lunghi mai oltre 2 volte il conto
            if (not pesi and v + c > cassa) or lunghi_ora + v > 2 * (cassa + lunghi_ora):
                saltate.append(o)
                continue
            cassa -= v + c
            costi_tot += c
            aperte.append({"o": o, "q": QUOTE, "costo": v + c, "divid": 0.0, "ultimo": o["prezzo"]})
        # chiusura: dividendi, incassi dalle offerte, valore
        val_pos = 0.0
        for p in list(aperte):
            o = p["o"]
            if g in o["div"].index and g > o["ingresso"]:
                d = p["q"] * float(o["div"].loc[g])
                cassa += d
                p["divid"] += d
            if o["tipo"] == "contanti" and o["uscita"] == g:
                v = p["q"] * o["finale"]
                cassa += v - spesa
                costi_tot += spesa
                chiuse.append({**p, "incassato": v, "uscita": g})
                aperte.remove(p)
                continue
            if o["tipo"] == "contanti" and g > o["scadenza"]:
                px = o["finale"]
            elif o["tipo"] == "scambio" and g > o["scadenza"] and g in o["br"].index:
                px = o["rapporto"] * float(o["br"].c.loc[g])
            else:
                px = ultimo(o["b"].c, g) if (o["b"].index <= g).any() else o["prezzo"]
            p["ultimo"] = px
            val_pos += p["q"] * px
        v_etf = sum(q_etf[s] * float(mk[s].c.loc[g]) for s in pesi)
        e = cassa + val_pos + v_etf
        if e <= 0:
            raise RuntimeError(f"conto sotto zero il {g.date()}")
        valori.append(e)
        lunghi.append((val_pos + v_etf) / e)
    eq = pd.Series(valori, index=giorni)
    r = eq / eq.shift(1).fillna(iniziale) - 1
    return {"r": r, "eq": eq, "chiuse": chiuse, "aperte": aperte, "saltate": saltate, "costi": costi_tot,
            "esposizione_max": float(max(lunghi)), "esposizione_media": float(np.mean(lunghi))}


def per_offerta(o, cento=frozenset()) -> dict:
    """Guadagno di una singola offerta su 99 azioni, con costi di borsa, senza e con i 100 $."""
    liquide = ("SPY", "QQQ", "IWM")
    cs = lambda sim, g: 0.0002 if sim in liquide or (f"{g:%Y-%m}", sim) in cento else 0.0005
    c = cs(o["simbolo"], o["ingresso"])
    v = QUOTE * o["prezzo"]
    if o["uscita"] is None:
        return {}
    if o["tipo"] == "contanti":
        inc = QUOTE * o["finale"]
    elif o["tipo"] == "scambio":
        inc = QUOTE * o["rapporto"] * float(o["br"].o.loc[o["uscita"]]) * (1 - cs(o["ricevuto"], o["uscita"]) - TASSA_SEC)
    else:
        inc = QUOTE * float(o["b"].o.loc[o["uscita"]]) * (1 - cs(o["simbolo"], o["uscita"]) - TASSA_SEC)
    netto = inc + QUOTE * float(o["div"].sum()) - v * (1 + c)
    return {"nome": o["nome"], "simbolo": o["simbolo"], "tipo": o["tipo"], "ingresso": f"{o['ingresso']:%Y-%m-%d}",
            "uscita": f"{o['uscita']:%Y-%m-%d}", "prezzo_ingresso": round(o["prezzo"], 4), "sconto": round(o["sconto"], 4),
            "impegnato": round(v, 2), "guadagno_senza_spesa": round(netto, 2), "guadagno": round(netto - SPESA, 2),
            "resa": (netto - SPESA) / v, "resa_senza_spesa": netto / v}


def intervallo(x, seme=143, giri=10000):
    x = np.asarray(x, float)
    if len(x) < 2:
        return (float("nan"), float("nan"))
    g = np.random.default_rng(seme)
    m = g.choice(x, (giri, len(x)), replace=True).mean(axis=1)
    return float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))


# ------------------------------------------------------------------ misure
def accanto(r, spy):
    m, s = es.misure(r), es.misure(spy)
    beta = float(np.cov(r, spy)[0, 1] / spy.var())
    crollo = spy < -0.02
    anni = lambda x: {int(a): float((1 + g).prod() - 1) for a, g in x.groupby(x.index.year)}
    return {"annuo_conto": m["annuo_composto"], "discesa": m["discesa_max"], "sharpe": m["sharpe"], "annuo_spy": s["annuo_composto"],
            "discesa_spy": s["discesa_max"], "beta": beta, "giorni_spy_sotto_2": int(crollo.sum()),
            "media_nei_crolli": float(r[crollo].mean()), "media_spy_nei_crolli": float(spy[crollo].mean()), "anni": anni(r),
            "anni_spy": anni(spy),
            "criterio_proprietario": bool(m["annuo_composto"] > s["annuo_composto"] and m["discesa_max"] >= s["discesa_max"])}


def correlazioni(serie: dict) -> dict:
    fuori = {}
    for n, (f, col) in PROMOSSE.items():
        d = pd.read_csv(QUI.parent / f"prova_{n:03d}" / "risultati" / f, index_col=0, parse_dates=True)
        if col not in d:
            col = [c for c in d.columns if col in str(c)][0]
        x = vault.taglia(pd.to_numeric(d[col], errors="coerce").dropna())
        fuori[n] = {v: float(pd.concat([r, x], axis=1, join="inner").corr().iloc[0, 1]) for v, r in serie.items()}
    return fuori


COLONNE = ("ora_utc,prova,variante,parametri,impronta_parametri,scala_di_tempo,commit,seme,giorni,cambi_anno,costi_anno,annuo_conto,"
           "discesa,annuo_spy,discesa_spy,sharpe_oltre_contanti,t_robusto,anni_non_positivi,prob_batte_spy,criterio_proprietario,esame,"
           "esito,note").split(",")


NOTA = "con i dividendi MCK e MMM mancanti ad Alpaca e il limite di 2 volte il conto (le righe precedenti sono senza)"


def registra(nome, parametri, riga):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    p = json.dumps(parametri, ensure_ascii=False, sort_keys=True)
    if not nuovo:
        chiavi = ("variante", "impronta_parametri", "annuo_conto", "discesa", "t_robusto", "note")
        with f.open(encoding="utf-8") as h:
            if any(all(x[c] == str({"variante": nome, "impronta_parametri": hashlib.sha256(p.encode()).hexdigest()[:10], **riga}[c])
                       for c in chiavi) for x in csv.DictReader(h)):
                return
    with f.open("a", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 143, "variante": nome,
                    "parametri": p, "impronta_parametri": hashlib.sha256(p.encode()).hexdigest()[:10],
                    "scala_di_tempo": "giorni di borsa; acquisto all'apertura di d+1, incasso 5 sedute dopo la scadenza",
                    "commit": "codice non committato", "seme": 143, **riga})


VARIANTI = {
    "V1": ({}, "offerte in contanti, sconto almeno 1%", "V1"),
    "V2": ({}, "offerte in contanti, sconto almeno 3%", "V2"),
    "V3": ({}, "solo scambi fra azioni", "V3"),
    "V4": ({}, "V1 e V3", "V4"),
    "V5": ({"SPY": 1.0}, "SPY 100% piu' V4", "V4"),
    "V6": ({"SSO": 0.4, "SPY": 0.2}, "SSO 40% + SPY 20% e V4", "V4"),
}


def main():
    if O.CHIUSO:
        raise SystemExit("il periodo chiuso non si calcola senza il criterio superato: vedi RISULTATI.md")
    RIS.mkdir(exist_ok=True)
    mk = mercato()
    giorni = mk["SPY"].index[(mk["SPY"].index >= "2016-01-04") & (mk["SPY"].index <= "2024-12-31")]
    spy = mk["SPY"].c.pct_change()
    spy.iloc[0] = mk["SPY"].c.iloc[0] / mk["SPY"].o.iloc[0] - 1
    spy = spy.reindex(giorni)
    cash = contanti.contanti_giornalieri(giorni)
    cento = le_cento()
    ops = operazioni(giorni)
    anni_n = len(giorni) / 252
    serie, ris = {}, {}

    def fai(nome, scelte, pesi, iniziale=CONTO, spesa=SPESA, regola="", informazione=False):
        k = conto(scelte, mk, giorni, cento, pesi, iniziale, spesa)
        vault.controlla_serie(k["r"], prova=None)
        ex = es.esame(k["r"], confronto=spy, contanti=cash)
        a = accanto(k["r"], spy)
        pa = [per_offerta(o, cento) for o in scelte]
        pa = [x for x in pa if x]
        rese = [x["resa" if spesa else "resa_senza_spesa"] for x in pa]
        eur = [x["guadagno" if spesa else "guadagno_senza_spesa"] for x in pa]
        d = {"regola": regola, "offerte": len(scelte), "eseguite": len(k["chiuse"]) + len(k["aperte"]), "saltate": len(k["saltate"]),
             "aperte_a_fine_periodo": len(k["aperte"]), "costi_anno": k["costi"] / k["eq"].mean() / anni_n,
             "esposizione_max": k["esposizione_max"], "esposizione_media": k["esposizione_media"],
             "resa_media_per_offerta": float(np.mean(rese)) if rese else None, "intervallo_resa": intervallo(rese),
             "dollari_medi_per_offerta": float(np.mean(eur)) if eur else None, "intervallo_dollari": intervallo(eur),
             "offerte_in_guadagno": float(np.mean(np.array(eur) > 0)) if eur else None, **a, "esame": ex}
        ris[nome] = d
        serie[nome] = k["r"]
        iv = ex["in_vigore"]
        registra(nome, {"variante": nome, "regola": regola, "conto": iniziale, "spesa": spesa, "pesi": pesi, "quote": QUOTE,
                        "attesa_sedute": ATTESA},
                 {"giorni": len(giorni), "cambi_anno": round(d["eseguite"] / anni_n, 2), "costi_anno": round(d["costi_anno"], 5),
                  "annuo_conto": round(a["annuo_conto"], 5), "discesa": round(a["discesa"], 5), "annuo_spy": round(a["annuo_spy"], 5),
                  "discesa_spy": round(a["discesa_spy"], 5), "sharpe_oltre_contanti": round(ex["misure"]["sharpe"], 3),
                  "t_robusto": round(iv["t_robusto"], 3), "anni_non_positivi": " ".join(map(str, ex["esame"]["anni_non_positivi"])),
                  "prob_batte_spy": round(ex["confronto_spy"]["probabilita_di_battere_lo_spy"], 4),
                  "criterio_proprietario": "si" if a["criterio_proprietario"] else "no",
                  "esame": "passa" if ex["esame"]["passa_esame_e_confronto"] else "non passa",
                  "esito": "solo informazione" if informazione else "eseguita", "note": f"offerte eseguite {d['eseguite']}; " + NOTA})
        return k

    for n, (pesi, regola, quali) in VARIANTI.items():
        k = fai(n, scegli(ops, quali), pesi, regola=regola)
    for n in ("V4", "V5"):
        pesi, regola, quali = VARIANTI[n]
        fai(f"{n}_senza_100", scegli(ops, quali), pesi, spesa=0.0, regola=regola + ", senza i 100 $", informazione=True)
        fai(f"{n}_conto_10000", scegli(ops, quali), pesi, iniziale=10_000.0, regola=regola + ", conto da 10.000 $", informazione=True)
    sp, saltate = spostate(scegli(ops, "V4"), giorni)
    fai("V4_controllo_120", sp, {}, spesa=0.0, regola="controllo: stesse societa', 120 sedute prima, senza i 100 $", informazione=True)
    fai("V5_controllo_120", sp, {"SPY": 1.0}, spesa=0.0, regola="controllo di V5: 120 sedute prima, senza i 100 $", informazione=True)
    fai("SPY_piu_niente", [], {"SPY": 1.0}, regola="SPY 100% senza offerte (metro per V5)", informazione=True)
    ris["controllo_saltate"] = saltate
    ris["correlazioni"] = correlazioni({v: serie[v] for v in VARIANTI})

    pd.DataFrame({**serie, "SPY": spy, "contanti": cash}, index=giorni).to_csv(RIS / "rendimenti_giornalieri.csv",
                                                                             index_label="Date", float_format="%.10f")
    pd.DataFrame([per_offerta(o, cento) for o in ops]).to_csv(RIS / "operazioni.csv", index=False, float_format="%.6f")
    pd.DataFrame([per_offerta(o, cento) for o in sp]).to_csv(RIS / "operazioni_controllo.csv", index=False, float_format="%.6f")
    (RIS / "risultati.json").write_text(json.dumps(ris, indent=1, default=str), encoding="utf-8")
    for n in list(VARIANTI) + ["V4_senza_100", "V5_senza_100", "V4_conto_10000", "V5_conto_10000", "V4_controllo_120",
                               "V5_controllo_120", "SPY_piu_niente"]:
        d = ris[n]
        iv = d["esame"]["in_vigore"]
        print(f"{n:17} n={d['eseguite']:2} annuo {d['annuo_conto']:7.2%} disc {d['discesa']:7.2%} sh {d['esame']['misure']['sharpe']:5.2f} "
              f"t {iv['t_robusto']:5.2f} P>spy {d['esame']['confronto_spy']['probabilita_di_battere_lo_spy']:.2f} "
              f"crit {'si' if d['criterio_proprietario'] else 'no'}")
    print("SPY", f"{ris['V1']['annuo_spy']:.2%} {ris['V1']['discesa_spy']:.2%}")


if __name__ == "__main__":
    main()
