"""Prova 231: vendite obbligate dei fondi a volatilita' fissa. Versioni A (fissata), B, C. Solo fino al 31/12/2024."""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timezone

import numpy as np
import pandas as pd

import dati
from stock.ricerca import contanti, giudizio as G, vault
from stock.ricerca.prova_001 import esame as E

QUI = dati.QUI
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
CONTO, SEME, GIRI, SPOSTAMENTO_MIN = 10_000.0, 231, 100, 60
SEC, FINRA, FINRA_MAX, ASTA, DEBITO, MARGINE = 20.60e-6, 0.000166, 8.30, 0.0043, 0.0675, 0.30
SOGLIA, OBIETTIVO, TETTO, L1, L2 = -0.05, 0.10, 1.5, 0.94, 0.97
VERSIONI = {"A": "50% con vendita in arrivo; 150% se vendita nelle ultime 5 chiusure; 100%", "B": "50% con vendita in arrivo; 100%",
            "C": "150% se vendita nelle ultime 5 chiusure e nessuna in arrivo; 100%"}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "codice", "seme", "giorni", "dal", "al", "giorni_al_50", "giorni_al_150",
           "annuo_composto", "discesa_max", "sharpe_oltre_contanti", "t_robusto", "probabilita_esame", "prob_battere_spy", "prob_differenza_con_sconto",
           "costo_medio_per_cambio", "anni_in_perdita", "anni_in_perdita_composti", "esame_intero", "condizioni", "esito", "note"]


def volatilita_pesata(y):
    """Rendimenti logaritmici, le due medie dei quadrati, peso vero w."""
    r = np.log(y["Close"]).diff().dropna()
    q = r ** 2
    e1, e2 = q.ewm(alpha=1 - L1, adjust=False).mean(), q.ewm(alpha=1 - L2, adjust=False).mean()
    w = (OBIETTIVO / np.sqrt(252 * np.maximum(e1, e2))).clip(upper=TETTO)
    return r, e1, e2, w


def segnali(y, m):
    """g(t) = w(t) - w(t-1) con chiusure vere; gs(t) = lo stesso con il prezzo delle 15:45 di t (chiusura dove manca)."""
    r, e1, e2, w = volatilita_pesata(y)
    g = w.diff()
    rs = r.copy()
    idx = m.index.intersection(r.index)
    prima = y["Close"].shift(1)
    rs.loc[idx] = np.log(m.loc[idx, "p1545_grezzo"] / prima.loc[idx])
    s1 = L1 * e1.shift(1) + (1 - L1) * rs ** 2
    s2 = L2 * e2.shift(1) + (1 - L2) * rs ** 2
    ws = (OBIETTIVO / np.sqrt(252 * np.maximum(s1, s2))).clip(upper=TETTO)
    return r, rs, g, ws - w.shift(1)


def quote(G_, Gs, versione):
    """Quota decisa alla chiusura di t. G_ = vendita calcolata a t (quella eseguita in t+2), Gs = la stessa stimata alle 15:45."""
    arrivo = np.r_[False, G_[:-1]] | Gs
    recente = np.zeros(len(G_), bool)
    for k in range(2, 7):
        recente[k:] |= G_[:-k]
    if versione == "A":
        return np.where(arrivo, 0.5, np.where(recente, 1.5, 1.0))
    if versione == "B":
        return np.where(arrivo, 0.5, 1.0)
    return np.where(recente & ~arrivo, 1.5, 1.0)


class Mercato:
    def __init__(self, y, giorni):
        """giorni: la seduta della prima decisione piu' tutte quelle di cui si conta il rendimento."""
        self.giorni = giorni
        d = y.loc[giorni]
        self.rend = y["Adj Close"].pct_change().loc[giorni].to_numpy()
        self.prezzo = d["Close"].to_numpy()
        self.minimo = (d["Low"] / y["Close"].shift(1).loc[giorni]).to_numpy() - 1
        self.cont = contanti.contanti_giornalieri(giorni).to_numpy()
        self.cal = np.r_[0, np.diff(giorni.values).astype("timedelta64[D]").astype(int)]

    def simula(self, w, spese=True):
        """w[i] = quota decisa all'asta di chiusura di giorni[i]. Rende i rendimenti dal secondo giorno e un resoconto."""
        k = 1.0 if spese else 0.0
        cassa, pos = CONTO, 0.0
        valori, info = [CONTO], dict(spese=0.0, costo_rel=[], debito=0.0, forzate=0, sotto_al_minimo=0, margine_minimo=np.inf)
        for i in range(len(self.giorni)):
            if i:
                basso = pos * (1 + self.minimo[i])
                info["sotto_al_minimo"] += int(pos > 0 and basso + cassa < MARGINE * basso)
                interessi = max(cassa, 0) * self.cont[i]
                debito = k * max(-cassa, 0) * DEBITO * self.cal[i] / 360
                info["debito"] += debito / (pos + cassa)
                pos *= 1 + self.rend[i]
                cassa += interessi - debito
            eq = pos + cassa
            if pos > 0:
                info["margine_minimo"] = min(info["margine_minimo"], eq / (MARGINE * pos))
            forzata = pos > 0 and eq < MARGINE * pos
            info["forzate"] += int(forzata)
            ultimo = i == len(self.giorni) - 1
            obiettivo = pos if ultimo else w[i] * eq
            if ultimo and forzata:
                obiettivo = eq / MARGINE
            delta = obiettivo - pos
            azioni = abs(delta) / self.prezzo[i]
            f = azioni * ASTA + ((-delta) * SEC + min(azioni * FINRA, FINRA_MAX) if delta < 0 else 0.0)
            f *= k
            cassa -= delta + f
            pos = obiettivo
            info["spese"] += f
            if i and not ultimo and abs(w[i] - w[i - 1]) > 1e-9:
                info["costo_rel"].append(f / eq)
            if i:
                valori.append(pos + cassa)
        v = pd.Series(valori, index=self.giorni)
        return (v / v.shift(1) - 1).iloc[1:], info


def annuo(x): return float((1 + x).prod() ** (252 / len(x)) - 1)


def discesa(x):
    eq = np.concatenate([[1.0], np.cumprod(1 + x.to_numpy(float))])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def criterio(x, spy): return bool(annuo(x) > annuo(spy) and discesa(x) >= discesa(spy))


def composti_oltre(x, c):
    a = (1 + x).groupby(x.index.year).prod() / (1 + c).groupby(c.index.year).prod() - 1
    return [int(i) for i, v in a.items() if not v > 0], {int(i): float(v) for i, v in a.items()}


def registra(riga: dict) -> None:
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({c: riga.get(c, "") for c in COLONNE})


def base_riga(v, regola):
    par = {"versione": v, "regola": regola, "soglia": SOGLIA, "obiettivo": OBIETTIVO, "tetto": TETTO, "fattori": [L1, L2], "conto": CONTO, "sec": SEC, "finra": FINRA,
           "asta": ASTA, "debito": DEBITO}
    codice = hashlib.sha1((QUI / "dati.py").read_bytes() + (QUI / "prova.py").read_bytes()).hexdigest()[:10]
    return {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 231, "variante": v, "parametri": json.dumps(par),
            "impronta_parametri": hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10], "scala_di_tempo": "giornaliera, asta di chiusura",
            "codice": f"impronta dei file {codice} (nessun salvataggio in git, per incarico)", "seme": SEME}


def misura(x, spy, c, sharpe_v, sharpe_d):
    ea = E.esame(x, confronto=spy, contanti=c, sharpe_versioni=sharpe_v, n_versioni=3)
    ed = E.esame(x - spy, sharpe_versioni=sharpe_d, n_versioni=3)
    gi = G.giudizio(ea)
    comp, per_anno_comp = composti_oltre(x, c)
    return {"annuo": annuo(x), "discesa": discesa(x), "sharpe": E.sharpe(x - c), "finale": float(CONTO * (1 + x).prod()),
            "t_robusto": ea["in_vigore"]["t_robusto"], "p_esame": ea["esame"]["sconto"]["probabilita"], "p_esame_senza_sconto": ea["in_vigore"]["probabilita"],
            "p_spy": ea["confronto_spy"]["probabilita_di_battere_lo_spy"], "p_diff": ed["esame"]["sconto"]["probabilita"],
            "p_diff_senza_sconto": ed["esame"]["sconto"]["probabilita_senza"], "sharpe_differenza": E.sharpe(x - spy), "esame": gi["scritta"],
            "anni_in_perdita": gi["anni_in_perdita"], "anni_in_perdita_composti": comp, "per_anno_composto_oltre": per_anno_comp,
            "c1": criterio(x, spy), "c4": gi["passa"]}


def principale():
    y, m, _ = dati.carica()
    r, rs, g, gs = segnali(y, m)
    ses = r.index
    i0 = ses.get_loc(y.loc[:"2015-12-31"].index[-1])
    blocco = ses[i0 - 6:]
    giorni = blocco[6:]
    vault.controlla_serie(giorni)
    M = Mercato(y, giorni)
    Gv = (g.loc[blocco] <= SOGLIA).to_numpy()
    Gs = (gs.loc[blocco] <= SOGLIA).to_numpy()
    idx = giorni[1:]
    spy = pd.Series(M.rend[1:], index=idx)
    c = pd.Series(M.cont[1:], index=idx)

    W = {v: quote(Gv, Gs, v)[6:] for v in VERSIONI}
    serie, info = {}, {}
    for v in VERSIONI:
        serie[v], info[v] = M.simula(W[v])
        vault.controlla_serie(serie[v])
    S = [E.sharpe(serie[v] - c) for v in VERSIONI]
    Sd = [E.sharpe(serie[v] - spy) for v in VERSIONI]

    vend = np.r_[[False, False], Gv[:-2]][7:]                      # vendita eseguita nel giorno d, d nel 2016-2024
    n_vend = int(vend.sum())
    seg = {"vendite_grandi_2016_2024": n_vend, "stima_1545_si_vera_no": int((Gs[6:-1] & ~Gv[6:-1]).sum()), "stima_1545_no_vera_si": int((~Gs[6:-1] & Gv[6:-1]).sum())}

    # segnale rimescolato
    L = len(blocco)
    ks = np.random.default_rng(SEME).choice(np.arange(SPOSTAMENTO_MIN, L - SPOSTAMENTO_MIN + 1), GIRI, replace=False)
    giri = []
    for k in ks:
        x, _ = M.simula(quote(np.roll(Gv, int(k)), np.roll(Gs, int(k)), "A")[6:])
        giri.append({"spostamento": int(k), "annuo": annuo(x), "discesa": discesa(x), "passa_criterio": criterio(x, spy)})
    giri = pd.DataFrame(giri)
    giri.to_csv(RIS / "rimescolato.csv", index=False)
    passati = int(giri["passa_criterio"].sum())

    # semplice calo: stesso numero di giorni di "vendita"
    rb = r.loc[blocco].to_numpy()
    soglia_calo = float(np.sort(rb[5:-2])[n_vend - 1])             # rb[t] con t+2 nel 2016-2024
    Cv, Cs = rb <= soglia_calo, rs.loc[blocco].to_numpy() <= soglia_calo
    assert int(Cv[5:-2].sum()) == n_vend
    wc = quote(Cv, Cs, "A")[6:]
    xc, ic = M.simula(wc)

    ris = {"periodo": [str(idx[0].date()), str(idx[-1].date())], "giorni": len(idx), "segnale": seg, "soglia_calo": soglia_calo,
           "spy": {"annuo": annuo(spy), "discesa": discesa(spy), "sharpe": E.sharpe(spy - c), "finale": float(CONTO * (1 + spy).prod())},
           "rimescolato": {"giri": GIRI, "passano": passati, "annuo_mediano": float(giri.annuo.median()), "discesa_mediana": float(giri.discesa.median()),
                           "giri_con_annuo_sopra_A": int((giri.annuo >= annuo(serie["A"])).sum())}, "versioni": {}}
    tutte_q = {**W, "calo": wc}
    for v, x in [*serie.items(), ("calo", xc)]:
        i = info.get(v, ic)
        q = tutte_q[v][:-1]                                         # quota in essere nel giorno del rendimento
        sv, sd = (S, Sd) if v != "calo" else (S[1:] + [E.sharpe(x - c)], Sd[1:] + [E.sharpe(x - spy)])
        z = misura(x, spy, c, sv, sd)
        z.update(giorni_al_50=int((q == 0.5).sum()), giorni_al_150=int((q == 1.5).sum()), costo_medio=float(np.mean(i["costo_rel"])),
                 cambi=len(i["costo_rel"]), spese_dollari=float(i["spese"]), debito_annuo=float(i["debito"] / (len(x) / 252)),
                 margine_minimo=float(i["margine_minimo"]), forzate=i["forzate"], sotto_al_minimo=i["sotto_al_minimo"],
                 annuo_senza_spese=annuo(M.simula(tutte_q[v], spese=False)[0]),
                 spy_medio_giorni_50=float(spy[q == 0.5].mean()) if (q == 0.5).any() else None,
                 spy_medio_giorni_150=float(spy[q == 1.5].mean()) if (q == 1.5).any() else None, spy_medio=float(spy.mean()),
                 differenza_somma_50=float((x - spy)[q == 0.5].sum()), differenza_somma_150=float((x - spy)[q == 1.5].sum()))
        z["c2"] = bool(z["p_spy"] >= 0.80 and z["p_diff"] >= 0.80)
        z["c3"] = bool(passati <= 5) if v == "A" else None
        ris["versioni"][v] = z
        cond = f"1={z['c1']} 2={z['c2']} 3={z['c3']} 4={z['c4']}"
        if v == "A":
            esito = "passa" if z["c1"] and z["c2"] and z["c3"] and z["c4"] else "non passa"
        else:
            esito = "informazione (la lettura e' sulla A)"
        nome = v if v != "calo" else "A_comandata_dal_semplice_calo"
        registra({**base_riga(nome, VERSIONI.get(v, f"come la A, calo fra i peggiori (soglia {soglia_calo:.5f})")), "giorni": len(x), "dal": ris["periodo"][0],
                  "al": ris["periodo"][1], "giorni_al_50": z["giorni_al_50"], "giorni_al_150": z["giorni_al_150"], "annuo_composto": round(z["annuo"], 5),
                  "discesa_max": round(z["discesa"], 5), "sharpe_oltre_contanti": round(z["sharpe"], 4), "t_robusto": round(z["t_robusto"], 3),
                  "probabilita_esame": round(z["p_esame"], 4), "prob_battere_spy": round(z["p_spy"], 4), "prob_differenza_con_sconto": round(z["p_diff"], 4),
                  "costo_medio_per_cambio": round(z["costo_medio"], 7), "anni_in_perdita": " ".join(map(str, z["anni_in_perdita"])),
                  "anni_in_perdita_composti": " ".join(map(str, z["anni_in_perdita_composti"])), "esame_intero": z["esame"], "condizioni": cond, "esito": esito,
                  "note": f"segnale rimescolato: criterio passato {passati}/100" if v == "A" else ("solo informazione, fuori da esame e criterio" if v == "calo" else "")})

    tutte = pd.DataFrame({**serie, "calo": xc, "SPY": spy, "contanti": c})
    tutte.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    pd.DataFrame(tutte_q, index=giorni).to_csv(RIS / "quote_decise.csv", index_label="data")
    ((1 + tutte).groupby(tutte.index.year).prod() - 1).to_csv(RIS / "per_anno.csv", index_label="anno")
    pd.DataFrame({k: tutte[k].groupby(tutte.index.year).apply(discesa) for k in [*serie, "calo", "SPY"]}).to_csv(RIS / "discesa_per_anno.csv", index_label="anno")
    m20 = tutte.loc["2020-02-19":"2020-04-30"]
    ris["marzo_2020"] = {k: {"rendimento": float((1 + m20[k]).prod() - 1), "discesa": discesa(m20[k])} for k in ["A", "B", "C", "SPY"]}

    # 1994-2015, solo informazione (chiusure, fuori da esame e criterio)
    k0 = ses.searchsorted(pd.Timestamp("1994-01-01")) - 1
    b = ses[k0 - 6:i0 + 1]
    Mv = Mercato(y, b[6:])
    Gb = (g.loc[b] <= SOGLIA).to_numpy()
    sv = pd.Series(Mv.rend[1:], index=b[7:])
    ris["1994_2015"] = {"SPY": {"annuo": annuo(sv), "discesa": discesa(sv)}}
    vecchie = {"SPY": sv}
    for v in VERSIONI:
        x, _ = Mv.simula(quote(Gb, Gb, v)[6:])
        vecchie[v] = x
        ris["1994_2015"][v] = {"annuo": annuo(x), "discesa": discesa(x)}
        registra({**base_riga(v + "_1994_2015", VERSIONI[v]), "giorni": len(x), "dal": str(x.index[0].date()), "al": str(x.index[-1].date()),
                  "annuo_composto": round(annuo(x), 5), "discesa_max": round(discesa(x), 5), "esito": "informazione",
                  "note": "fuori da esame e criterio; chiusure al posto delle 15:45; contanti zero prima del 2006"})
    pd.DataFrame(vecchie).to_csv(RIS / "rendimenti_1994_2015.csv", index_label="data")
    (RIS / "riepilogo.json").write_text(json.dumps(ris, indent=1, default=float), encoding="utf-8")
    return ris


if __name__ == "__main__":
    o = principale()
    a = lambda d: {k: (round(x, 4) if isinstance(x, float) else x) for k, x in d.items() if k != "per_anno_composto_oltre"}
    print(o["periodo"], o["giorni"], o["segnale"], o["soglia_calo"])
    print("SPY", a(o["spy"]))
    for v, z in o["versioni"].items():
        print(v, a(z))
    print("rimescolato", a(o["rimescolato"]))
    print("marzo2020", {k: a(v) for k, v in o["marzo_2020"].items()})
    print("1994-2015", {k: a(v) for k, v in o["1994_2015"].items()})
