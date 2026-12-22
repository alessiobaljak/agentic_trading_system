"""Prova 148: seguire gli attivisti nei fondi chiusi (13D). Regole: REGOLE.md; letture: AMBIGUITA.md. Sviluppo: nessun dato dal 2025.
Lancio dalla radice (dopo scarica*.py, eventi.py, lega.py, prezzi.py, controllo.py):
python3 -B -W ignore -m stock.ricerca.prova_148.prova"""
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
SEME, GIORNI, SEC = 148, 252, 20.6e-6
COMMISSIONE, SCARTO = 0.0005, 0.0010                 # eventi, per lato
COSTO_FONDI = {"SPY": 0.0002, "SSO": 0.0005, "AGG": 0.0005}
DEBITO, PRESTITO, TETTO = 0.0675, 0.03, 0.05
VARIANTI = {
    "V1": dict(base=("SSO", 0.5), quota=0.5, tenuta=126, copertura=False, anticipo=0),
    "V2": dict(base=None, quota=1.0, tenuta=126, copertura=True, anticipo=0),
    "V3": dict(base=None, quota=1.0, tenuta=126, copertura=False, anticipo=0),
    "V4": dict(base=("SSO", 0.5), quota=0.5, tenuta=252, copertura=False, anticipo=0),
    "V5": dict(base=("SPY", 1.0), quota=0.5, tenuta=126, copertura=False, anticipo=0),
    "V6": dict(base=("SSO", 0.5), quota=0.5, tenuta=126, copertura=False, anticipo=120),
}
SCALA = "giorni di borsa; ingresso all'apertura del giorno dopo il 13D, conto su 252 giorni"
PROMOSSE = [13, 20, 50, 56, 88, 96, 116]


# ---------------- dati
def fondi_base() -> dict:
    """SPY, SSO, AGG: apertura e chiusura rettificate (Yahoo), dal 2014."""
    out = {}
    for s in ("SPY", "SSO", "AGG"):
        d = vault.taglia(pd.read_csv(DATI / f"yahoo_{s}.csv", index_col=0, parse_dates=True))
        out[s] = pd.DataFrame({"o": d.Open * d.AdjClose / d.Close, "c": d.AdjClose})
    return out


def carica_eventi(cal: pd.DatetimeIndex) -> list[dict]:
    t = pd.read_csv(DATI / "eventi_controllati.csv", keep_default_na=False, parse_dates=["quando"])
    out = []
    for r in t[t.esito == "ok"].sort_values("quando").itertuples():
        d = pd.read_csv(DATI / "prezzi" / f"{r.simbolo}_{str(r.quando.date())}_all.csv", index_col=0, parse_dates=True)
        out.append(evento(r.accesso, r.simbolo, r.quando, vault.taglia(d[["o", "c"]]), cal))
    return out


def evento(nome, simbolo, quando, barre: pd.DataFrame, cal: pd.DatetimeIndex) -> dict:
    a = barre.reindex(cal)
    ultimo = barre.index[-1]
    return dict(id=nome, simbolo=simbolo, quando=quando, o=a.o.to_numpy(float), c=a.c.to_numpy(float),
                e=int(cal.searchsorted(quando.normalize(), side="right")),
                fine=int(cal.searchsorted(ultimo)), sparito=bool(ultimo < cal[-1] - pd.Timedelta(days=10)))


def coefficienti(eventi, cal, base) -> None:
    """V2: coefficienti di SPY e AGG sulle 252 sedute prima dell'ingresso (chiusure fino al giorno prima)."""
    R = pd.DataFrame({s: base[s].c.pct_change().reindex(cal) for s in ("SPY", "AGG")})
    visti = []
    for ev in sorted(eventi, key=lambda z: z["e"]):
        f = pd.Series(ev["c"], index=cal)
        x = pd.concat([f.ffill().pct_change().where(f.notna()), R], axis=1).iloc[max(0, ev["e"] - 252):ev["e"]].dropna()
        if len(x) >= 60:
            X = np.c_[np.ones(len(x)), x[["SPY", "AGG"]].to_numpy()]
            b = np.linalg.lstsq(X, x.iloc[:, 0].to_numpy(), rcond=None)[0][1:]
            ev["beta"], ev["beta_stimato"] = (float(b[0]), float(b[1])), True
            visti.append(b)
        else:
            m = np.mean(visti, axis=0) if visti else (0.0, 0.0)
            ev["beta"], ev["beta_stimato"] = (float(m[0]), float(m[1])), False


# ---------------- conto
def conto(cal, base, eventi, c, base_tit, quota, tenuta, copertura, anticipo, ritardo=0, moltiplica_scarto=1.0, compensato=False):
    """Conto giorno per giorno. base: {simbolo: DataFrame o, c} (con la chiusura del giorno prima del primo di cal).
    Valori in quote: lunghi q>0, corti (SPY, AGG di copertura) a parte. Torna (serie, diario)."""
    n = len(cal)
    B = {s: (d.o.reindex(cal).to_numpy(float), d.c.reindex(cal).to_numpy(float), float(d.c[d.index < cal[0]].iloc[-1])) for s, d in base.items()}
    costo_ev = COMMISSIONE + SCARTO * moltiplica_scarto
    piano = []
    for ev in eventi:
        i = ev["e"] - anticipo + ritardo
        if 0 <= i < n and not np.isnan(ev["o"][i]):
            piano.append((i, ev))
    entrate = {}
    for i, ev in piano:
        entrate.setdefault(i, []).append(ev)
    cassa, q_base, p_base = 1.0, 0.0, 0.0
    aperti: list[dict] = []                               # {ev, i, q, p}
    corti = {"SPY": [0.0, B["SPY"][2]], "AGG": [0.0, B["AGG"][2]]}       # quote vendute, ultimo prezzo
    diario = dict(costi=0.0, comprati=0, saltati=len(eventi) - len(piano), chiusure_forzate=0, riduzioni=0, max_lorda=0.0,
                  pesi_max=0.0, debito=0.0, prestito=0.0, operazioni=[], n_aperti=np.zeros(n), peso_eventi=np.zeros(n))

    def paga(x, E_rif):
        nonlocal cassa
        cassa -= x
        diario["costi"] += x / E_rif

    def muovi(valore, tasso, E_rif):
        """valore > 0 compra, < 0 vende: muove la cassa e paga i costi."""
        nonlocal cassa
        cassa -= valore
        paga(abs(valore) * tasso + max(0.0, -valore) * SEC, E_rif)

    def lunghi():
        return q_base * p_base + sum(a["q"] * a["p"] for a in aperti)

    def scoperti():
        return sum(q * p for q, p in corti.values())

    def patrimonio():
        return cassa + lunghi() - scoperti()

    if base_tit:                                           # la parte fissa è già in portafoglio alla chiusura prima del primo giorno
        s, w = base_tit
        p_base = B[s][2]
        v = w * 1.0 / (1 + w * COSTO_FONDI[s])
        q_base = v / p_base
        muovi(v, COSTO_FONDI[s], 1.0)
    E_ieri = patrimonio()
    x = np.zeros(n)
    da_ribilanciare, scala = False, 1.0
    prima = cal[0] - pd.Timedelta(days=4)
    for t in range(n):
        giorni = (cal[t] - (cal[t - 1] if t else prima)).days
        E0, L0, S0 = E_ieri, lunghi(), scoperti()
        interessi = max(E0 - L0, 0.0) * c[t]
        debito = max(L0 - E0 - (S0 if compensato else 0.0), 0.0) * DEBITO * giorni / 360
        prestito = S0 * PRESTITO * giorni / 360
        cassa += interessi
        paga(debito + prestito, E0)
        diario["debito"] += debito / E0
        diario["prestito"] += prestito / E0
        # --- apertura
        if base_tit and not np.isnan(B[base_tit[0]][0][t]):
            p_base = B[base_tit[0]][0][t]
        for a in aperti:
            o = a["ev"]["o"][t]
            a["ha"] = not np.isnan(o)
            if a["ha"]:
                a["p"] = o
        for s in corti:
            corti[s][1] = B[s][0][t]
        E_ap = patrimonio()
        cambiato = da_ribilanciare
        da_ribilanciare = False
        for a in list(aperti):
            if t >= a["i"] + tenuta and a["ha"]:
                muovi(-a["q"] * a["p"], costo_ev, E_ap)
                diario["operazioni"].append((a["ev"]["id"], a["ev"]["simbolo"], a["i"], t, a["entrata"], a["p"], "scadenza"))
                aperti.remove(a)
                cambiato = True
        nuovi = entrate.get(t, [])
        for ev in nuovi:
            aperti.append(dict(ev=ev, i=t, q=0.0, p=ev["o"][t], ha=True, entrata=ev["o"][t]))
            diario["comprati"] += 1
            cambiato = True
        mese = base_tit and (t == 0 or cal[t].month != cal[t - 1].month)
        if mese:
            s, w = base_tit
            d = w * E_ap - q_base * p_base
            muovi(d, COSTO_FONDI[s], E_ap)
            q_base += d / p_base
        if cambiato:
            w = min(TETTO, quota / len(aperti)) if aperti else 0.0
            diario["pesi_max"] = max(diario["pesi_max"], w)
            for a in aperti:
                if a["ha"]:
                    d = w * E_ap - a["q"] * a["p"]
                    muovi(d, costo_ev, E_ap)
                    a["q"] += d / a["p"]
            if copertura:
                for k, s in enumerate(("SPY", "AGG")):
                    voluto = max(0.0, sum(w * a["ev"]["beta"][k] for a in aperti)) * E_ap
                    d = voluto - corti[s][0] * corti[s][1]           # d > 0: vende altro allo scoperto
                    muovi(-d, COSTO_FONDI[s], E_ap)
                    corti[s][0] += d / corti[s][1]
        lorda = lunghi() + scoperti()
        if lorda > 2.0 * patrimonio() + 1e-12:                        # ridotto tutto in proporzione
            f = 2.0 * patrimonio() / lorda * 0.999
            diario["riduzioni"] += 1
            if base_tit:
                muovi(-(1 - f) * q_base * p_base, COSTO_FONDI[base_tit[0]], E_ap)
                q_base *= f
            for a in aperti:
                if a["ha"]:
                    muovi(-(1 - f) * a["q"] * a["p"], costo_ev, E_ap)
                    a["q"] *= f
            for s in corti:
                muovi((1 - f) * corti[s][0] * corti[s][1], COSTO_FONDI[s], E_ap)
                corti[s][0] *= f
        # --- chiusura
        if base_tit:
            p_base = B[base_tit[0]][1][t]
        for a in aperti:
            cl = a["ev"]["c"][t]
            if not np.isnan(cl):
                a["p"] = cl
        for s in corti:
            corti[s][1] = B[s][1][t]
        for a in list(aperti):                              # fondo sparito: venduto all'ultimo prezzo
            if a["ev"]["sparito"] and t >= a["ev"]["fine"]:
                muovi(-a["q"] * a["p"], costo_ev, patrimonio())
                diario["operazioni"].append((a["ev"]["id"], a["ev"]["simbolo"], a["i"], t, a["entrata"], a["p"], "sparito"))
                aperti.remove(a)
                da_ribilanciare = True
        eq, L, S = patrimonio(), lunghi(), scoperti()
        if eq < 0.25 * L + 0.30 * S:
            diario["chiusure_forzate"] += 1
            if base_tit:
                muovi(-q_base * p_base, COSTO_FONDI[base_tit[0]], eq)
                q_base = 0.0
            for a in aperti:
                muovi(-a["q"] * a["p"], costo_ev, eq)
            aperti.clear()
            for s in corti:
                muovi(corti[s][0] * corti[s][1], COSTO_FONDI[s], eq)
                corti[s][0] = 0.0
            eq = patrimonio()
        assert eq > 0, (cal[t], eq)
        diario["max_lorda"] = max(diario["max_lorda"], (lunghi() + scoperti()) / eq)
        diario["n_aperti"][t] = len(aperti)
        diario["peso_eventi"][t] = sum(a["q"] * a["p"] for a in aperti) / eq
        x[t] = eq / E_ieri - 1
        E_ieri = eq
    for a in aperti:
        diario["operazioni"].append((a["ev"]["id"], a["ev"]["simbolo"], a["i"], n - 1, a["entrata"], a["p"], "aperta a fine 2024"))
    return pd.Series(x, index=cal), diario


# ---------------- misure
def annuo(x):
    return float(np.prod(1 + np.asarray(x)) ** (GIORNI / len(x)) - 1)


def discesa(x):
    eq = np.r_[1.0, np.cumprod(1 + np.asarray(x))]
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def misure(x, spy, c, diario):
    e = E.esame(x, spy, contanti=c)
    iv = e["in_vigore"]
    brutti = spy < -0.02
    anni = len(x) / GIORNI
    xs = x - c
    return {"giorni": len(x), "annuo": annuo(x), "discesa": discesa(x), "annuo_spy": annuo(spy), "discesa_spy": discesa(spy),
            "sharpe": e["misure"]["sharpe"], "sharpe_spy": e["confronto_spy"]["misure"]["sharpe"], "t": iv["t_robusto"],
            "p_fortuna": iv["probabilita"], "p_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "anni_neg": ",".join(map(str, e["esame"]["anni_non_positivi"])), "esame": e["esame"]["passa_esame_e_confronto"],
            "motivi": "; ".join(e["esame"]["motivi"]), "criterio": bool(annuo(x) > annuo(spy) and discesa(x) >= discesa(spy)),
            "beta": float(np.cov(x, spy)[0, 1] / np.var(spy, ddof=1)), "operazioni": diario["comprati"],
            "operazioni_anno": round(diario["comprati"] / anni, 1), "costi_anno": diario["costi"] / anni,
            "saltati": diario["saltati"], "forzate": diario["chiusure_forzate"], "riduzioni": diario["riduzioni"],
            "max_lorda": diario["max_lorda"], "eventi_aperti_medi": float(diario["n_aperti"].mean()),
            "peso_eventi_medio": float(diario["peso_eventi"].mean()),
            "anni_conto": {int(a): float((1 + s).prod() - 1) for a, s in x.groupby(x.index.year)},
            "anni_spy": {int(a): float((1 + s).prod() - 1) for a, s in spy.groupby(spy.index.year)},
            "anni_oltre": {int(a): float((1 + s).prod() - 1) for a, s in xs.groupby(xs.index.year)},
            "spy_sotto_2": int(brutti.sum()), "media_quei_giorni": float(x[brutti].mean()), "spy_quei_giorni": float(spy[brutti].mean())}


COL = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "periodo", "giorni",
       "operazioni", "annuo_conto", "discesa", "annuo_spy", "discesa_spy", "sharpe_oltre_contanti", "t_robusto", "anni_non_positivi",
       "costi_anno", "prob_batte_spy", "criterio_proprietario", "esame", "esito", "note"]


def registra(nome, par, m=None, note="", esito="ok"):
    par_s = json.dumps(par, sort_keys=True)
    r = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 148, "variante": nome, "parametri": par_s,
         "impronta_parametri": hashlib.sha1(par_s.encode()).hexdigest()[:10], "scala_di_tempo": SCALA,
         "commit": "codice non committato (regole committate dalla sessione principale)", "seme": SEME, "periodo": "2016-2024",
         "esito": esito, "note": note}
    if m:
        r.update({"giorni": m["giorni"], "operazioni": m["operazioni"], "annuo_conto": round(m["annuo"], 5),
                  "discesa": round(m["discesa"], 5), "annuo_spy": round(m["annuo_spy"], 5), "discesa_spy": round(m["discesa_spy"], 5),
                  "sharpe_oltre_contanti": round(m["sharpe"], 3), "t_robusto": round(m["t"], 2), "anni_non_positivi": m["anni_neg"],
                  "costi_anno": round(m["costi_anno"], 5), "prob_batte_spy": round(m["p_spy"], 3),
                  "criterio_proprietario": m["criterio"], "esame": m["esame"]})
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COL)
        if nuovo:
            w.writeheader()
        w.writerow(r)


def main():
    RIS.mkdir(exist_ok=True)
    base = fondi_base()
    cal = base["SPY"].loc["2016-01-01":].index
    spy = base["SPY"].c.pct_change().reindex(cal)
    c = contanti_giornalieri(cal)
    eventi = carica_eventi(cal)
    coefficienti(eventi, cal, base)
    righe, serie, diari = {}, {}, {}

    def fai(nome, par, evs=eventi, note="", cont=True):
        try:
            x, d = conto(cal, base, evs, c.to_numpy(), par["base"], par["quota"], par["tenuta"], par["copertura"], par["anticipo"],
                         par.get("ritardo", 0), par.get("scarto_per", 1.0), par.get("compensato", False))
            vault.controlla_serie(x, prova=148)
            m = misure(x, spy, c, d)
        except Exception as ex:
            registra(nome, par, note=f"{note} errore: {ex!r}", esito="errore")
            raise
        registra(nome, par, m, note=note)
        righe[nome], serie[nome], diari[nome] = m, x, d

    for nome, par in VARIANTI.items():
        fai(nome, par)
    # --- accanto, solo informazione (non sono varianti, fuori dall'esame e dal criterio)
    fai("info_V1_senza_eventi", VARIANTI["V1"], evs=[], note="informazione: solo SSO 50% e contanti")
    fai("info_V5_senza_eventi", VARIANTI["V5"], evs=[], note="informazione: solo SPY 100%")
    for k in ("V1", "V3"):
        fai(f"info_{k}_un_giorno_dopo", {**VARIANTI[k], "ritardo": 1}, note="informazione: ingresso un giorno dopo")
        fai(f"info_{k}_scarto_doppio", {**VARIANTI[k], "scarto_per": 2.0}, note="informazione: scarto 0,20% per lato")
    fai("info_V2_debito_compensato", {**VARIANTI["V2"], "compensato": True}, note="informazione: debito ridotto dal ricavato dei corti")
    yahoo, quanti = [], 0
    for ev in eventi:
        f = DATI / "yahoo" / f"{ev['simbolo']}.csv"
        y = pd.read_csv(f, index_col=0, parse_dates=True) if f.exists() else pd.DataFrame()
        if len(y) and ev["simbolo"] != "BNY":
            y = vault.taglia(y)
            nuovo = dict(ev, o=(y.Open * y.AdjClose / y.Close).reindex(cal).to_numpy(float), c=y.AdjClose.reindex(cal).to_numpy(float))
            nuovo["c"] = np.where(np.isnan(ev["c"]), np.nan, nuovo["c"])
            nuovo["o"] = np.where(np.isnan(ev["o"]), np.nan, nuovo["o"])
            yahoo.append(nuovo)
            quanti += 1
        else:
            yahoo.append(ev)
    for k in ("V1", "V3"):
        fai(f"info_{k}_prezzi_yahoo", VARIANTI[k], evs=yahoo, note=f"informazione: prezzi Yahoo per {quanti} eventi su {len(eventi)}")

    tab = pd.DataFrame(righe).T
    tab.to_csv(RIS / "tabella.csv", index_label="variante")
    out = pd.DataFrame(serie)
    out["SPY"] = spy
    vault.controlla_serie(out, prova=148)
    out.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    for k in VARIANTI:
        pd.DataFrame([(i, s, cal[a].date(), cal[b].date(), round(p0, 4), round(p1, 4), round(p1 / p0 - 1, 5), m)
                      for i, s, a, b, p0, p1, m in diari[k]["operazioni"]],
                     columns=["accesso", "simbolo", "entrata", "uscita", "prezzo_entrata", "prezzo_uscita", "rendimento", "uscita_per"]
                     ).to_csv(RIS / f"operazioni_{k}.csv", index=False)
    from stock.ricerca.prova_120.serie import S20, leggi
    corr = {}
    for num in PROMOSSE:
        f, col, tipo = S20[num]
        s = vault.taglia(leggi(f, col)).dropna()
        if tipo != "E":
            s = s - contanti_giornalieri(s.index)
        for k in VARIANTI:
            a = serie[k] - c
            com = a.index.intersection(s.index)
            corr.setdefault(k, {})[num] = float(np.corrcoef(a.loc[com], s.loc[com])[0, 1])
    pd.DataFrame(corr).to_csv(RIS / "correlazioni.csv", index_label="promossa")
    (RIS / "extra.json").write_text(json.dumps({
        "eventi": len(eventi), "con_coefficienti_stimati": sum(ev["beta_stimato"] for ev in eventi),
        "beta_medi": list(np.mean([ev["beta"] for ev in eventi], axis=0)), "yahoo": quanti}, indent=1))
    cols = ["annuo", "discesa", "sharpe", "t", "p_spy", "p_fortuna", "costi_anno", "operazioni", "anni_neg", "esame", "criterio"]
    print(tab[cols].to_string(float_format=lambda v: f"{v:.3f}"))
    print("SPY", round(annuo(spy), 4), round(discesa(spy), 4), round(tab.sharpe_spy.iloc[0], 3))


if __name__ == "__main__":
    main()
