"""Prova 131: societa' veicolo comprate sotto il valore del deposito. Regole e chiarimenti: REGOLE.md; letture: AMBIGUITA.md.
Lancio: python3 /home/user/agentic_trading_system/stock/ricerca/prova_131/prova.py
Scrive risultati/ e aggiunge righe a varianti.csv. Sviluppo: nessun dato dopo il 31/12/2024."""
from __future__ import annotations

import csv
import hashlib
import json
import sys
import warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI)); sys.path.insert(0, str(QUI.parents[2]))
import copertura as C
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E

warnings.filterwarnings("ignore")
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
SEME = 131
CONTO, MASSIMI = 25000.0, 25
DEBITO, SEC, COSTO_SPY = 0.0675, 0.0000206, 0.0002
INIZIO = pd.Timestamp("2019-01-02")
# variante: (condizione d'acquisto, soglia di vendita, leva)
REGOLE = {"V1": ("sotto_valore", 11.5, 1.0), "V2": ("10.20", 12.0, 1.0), "V3": ("10.20", 12.0, 1.5), "V6": ("10.20", 11.0, 1.0)}
VARIANTI = ["V1", "V2", "V3", "V4", "V5", "V6"]
PROMESSE = {"13": ("prova_013/risultati/serie_1.csv", "netto"), "20": ("prova_020/risultati/serie_nette.csv.gz", "CAL"),
            "50": ("prova_050/risultati/serie_nette.csv.gz", "B3_VIX9D"), "56": ("prova_056/risultati/rendimenti_giornalieri.csv", "4"),
            "88": ("prova_088/risultati/rendimenti_giornalieri.csv", "V3"), "96": ("prova_096/risultati/rendimenti_giornalieri.csv", "V4"),
            "116": ("prova_116/risultati/rendimenti_giornalieri.csv", "V5")}


class Dati:
    def __init__(self, cartella=C.DATI, fine=vault.FINE_SVILUPPO, inizio=INIZIO, contanti=contanti_giornalieri):
        b = C.pulisci(C.leggi_barre(cartella / "barre_raw.csv.gz"))
        u = C.leggi_barre(cartella / "barre_unita.csv.gz")
        seg = C.segmenti(cartella, u, pulito=True)
        seg = seg[seg["filtro"] & ~seg["continuazione"] & ~seg["inizio_dati"]].reset_index(drop=True)
        self.seg = seg
        spy = pd.read_csv(cartella / "yahoo_SPY.csv", index_col=0, parse_dates=True)
        adj = spy["Adj Close"].astype(float)
        cal = adj.index[adj.index >= "2016-01-04"]
        assert cal.max() <= fine and b["data"].max() <= fine
        self.cal = cal
        T, N = len(cal), len(seg)
        self.T, self.N = T, N
        self.c = contanti(cal).to_numpy(float)
        self.rspy = adj.pct_change().reindex(cal).to_numpy(float)
        self.spy_sopra = (adj > adj.rolling(200).mean()).reindex(cal).to_numpy(bool)
        pos = pd.Series(range(T), index=cal)
        self.t0 = int(np.searchsorted(cal, inizio))
        settimana = [(d.isocalendar()[0], d.isocalendar()[1]) for d in cal]
        self.decisione = np.array([t == T - 1 or settimana[t] != settimana[t + 1] for t in range(T)])
        if cal[-1].weekday() < 3:
            self.decisione[-1] = False
        self.cal_giorni = np.r_[0, np.diff(cal.values).astype("timedelta64[D]").astype(int)]
        op = json.loads((cartella / "operazioni.json").read_text())
        cambi = {}
        for e in op.get("name_changes", []):
            if e["old_symbol"] != e["new_symbol"]:
                cambi.setdefault(e["old_symbol"], []).append(pd.Timestamp(e["process_date"]))
        for tipo in ("stock_mergers", "stock_and_cash_mergers"):
            for e in op.get(tipo, []):
                a, n = e.get("acquiree_symbol"), e.get("acquirer_symbol")
                if a and n and a != n:
                    cambi.setdefault(a, []).append(pd.Timestamp(e["effective_date"]))
        px = np.full((T, N), np.nan); scambi = np.zeros((T, N)); quotato = np.zeros((T, N))
        self.f = np.zeros(N, int); self.ini = np.zeros(N, int); self.finita = np.zeros(N, bool); self.cambio = np.full(N, -1)
        bb = {s: g for s, g in b.groupby("simbolo")}
        self.V = np.full((T, N), np.nan)
        cum = np.cumprod(1 + self.c)
        for j, r in enumerate(seg.itertuples()):
            x = bb[r.simbolo]; x = x[(x["data"] >= r.inizio) & (x["data"] <= r.fine) & x["data"].isin(cal)]
            i = pos[x["data"]].to_numpy()
            quotato[i, j] = 1
            v = x["volume"].to_numpy() > 0
            px[i[v], j] = x["close"].to_numpy()[v]
            scambi[i, j] = x["close"].to_numpy() * x["volume"].to_numpy()
            self.ini[j] = i[0]; self.f[j] = i[v][-1]
            self.finita[j] = self.f[j] < T - 11
            self.V[i[0]:, j] = 10.0 * cum[i[0]:] / cum[i[0]]
            f = cal[self.f[j]]
            vicini = [d for d in cambi.get(r.simbolo, []) if -3 <= (d - f).days <= 10]
            if vicini:
                self.cambio[j] = int(np.searchsorted(cal, min(vicini)))
        self.px = px
        self.ultimo = pd.DataFrame(px).ffill().to_numpy()
        self.fresco = pd.DataFrame(px).ffill(limit=4).to_numpy()
        self.n_barre = np.cumsum(quotato, axis=0)
        self.adv = pd.DataFrame(scambi).rolling(20, min_periods=20).mean().to_numpy()
        self.scambiato = ~np.isnan(px)
        indice = {}
        for j, s in enumerate(seg["simbolo"]):
            indice.setdefault(s, []).append(j)
        self.eventi = {}   # (t, j) -> (dividendo per azione, fattore di frazionamento)
        for tipo in ("cash_dividends", "forward_splits", "reverse_splits"):
            for e in op.get(tipo, []):
                for j in indice.get(e.get("symbol"), []):
                    d = pd.Timestamp(e["ex_date"])
                    if d not in pos.index:
                        continue
                    t = int(pos[d])
                    if not (self.ini[j] < t <= self.f[j]):
                        continue
                    div, fat = self.eventi.get((t, j), (0.0, 1.0))
                    if tipo == "cash_dividends":
                        div += float(e["rate"])
                    else:
                        fat *= float(e["new_rate"]) / float(e["old_rate"])
                    self.eventi[(t, j)] = (div, fat)


def simula(D, v, costo=0.0015, anticipo=10, a_caso=None):
    """Conto giornaliero della variante V1, V2, V3 o V6. Segnale con i dati di t-1, ordine alla chiusura di t."""
    cond, vendi_a, leva = REGOLE[v]
    peso = leva / MASSIMI
    uscita = np.where(D.cambio >= 0, D.cambio - anticipo, 10**9)
    cassa = 1.0; pos = {}   # j -> [azioni, prezzo segnato, operazione]
    T = D.T; r = np.zeros(T); quota = np.zeros(T); n_pos = np.zeros(T, int)
    operazioni, contributi, chiusure_margine, salti, costi_tot = [], [], 0, [], 0.0
    eq_prec = 1.0
    for t in range(D.t0, T):
        costi = 0.0
        interesse = cassa * D.c[t] if cassa > 0 else cassa * DEBITO * D.cal_giorni[t] / 360.0
        cassa += interesse
        for j, p in pos.items():                                  # eventi e prezzo del giorno
            div, fat = D.eventi.get((t, j), (0.0, 1.0))
            prima = p[0] * p[1]; incasso = p[0] * div; cassa += incasso
            p[0] *= fat
            nuovo = D.ultimo[t, j] if t <= D.f[j] else D.ultimo[D.f[j], j]
            mossa = nuovo * fat / p[1] - 1
            if mossa > 0.5 or mossa < -0.4:
                salti.append((D.seg.simbolo[j], str(D.cal[t].date()), round(float(mossa), 3)))
            p[1] = nuovo
            op = p[2]
            contributi.append((t, op, (p[0] * p[1] + incasso - prima) / eq_prec, prima / eq_prec))

        def vendi(j):
            nonlocal cassa, costi
            a, prezzo, op = pos.pop(j)
            val = a * prezzo
            c = val * (costo + SEC)
            cassa += val - c; costi += c
            contributi.append((t, op, -c / eq_prec, 0.0))
            operazioni[op]["uscita"] = D.cal[t]; operazioni[op]["prezzo_uscita"] = prezzo

        for j in list(pos):                                       # vendite
            motivo = None
            if D.finita[j] and t >= D.f[j]:
                motivo = "ultimo prezzo"
            if t >= uscita[j] and (D.scambiato[t, j] or t >= D.f[j]):
                motivo = "prima del voto"
            if motivo is None and D.decisione[t] and D.scambiato[t, j] and D.fresco[t - 1, j] >= vendi_a:
                motivo = "soglia"
            if motivo:
                operazioni[pos[j][2]]["motivo"] = motivo
                vendi(j)
        if D.decisione[t]:                                        # acquisti
            investito = sum(p[0] * p[1] for p in pos.values())
            eq = cassa + investito
            spazio = leva * eq - investito
            prezzo = D.fresco[t - 1]
            m = (D.scambiato[t] & (D.n_barre[t - 1] >= 60) & (t < uscita) & (t <= D.f) & (D.ini < t) & np.isfinite(prezzo)
                 & (D.adv[t - 1] * 0.02 >= peso * CONTO))
            if a_caso is None:
                m &= (prezzo < D.V[t - 1]) if cond == "sotto_valore" else (prezzo <= 10.20 + 1e-9)
            cand = [j for j in np.flatnonzero(m) if j not in pos]
            if a_caso is None:
                cand.sort(key=lambda j: (prezzo[j] / D.V[t - 1, j], D.seg.simbolo[j]))
            else:
                a_caso.shuffle(cand)
            for j in cand:
                if len(pos) >= MASSIMI or spazio < 0.25 * peso * eq:
                    break
                dim = min(peso * eq, spazio / (1 + costo))
                c = dim * costo
                cassa -= dim + c; costi += c; spazio -= dim
                op = len(operazioni)
                operazioni.append({"simbolo": D.seg.simbolo[j], "entrata": D.cal[t], "prezzo_entrata": D.px[t, j], "valore": D.V[t, j],
                                   "seg": int(j), "uscita": None, "prezzo_uscita": np.nan, "motivo": "aperta", "dim": dim / eq})
                pos[j] = [dim / D.px[t, j], D.px[t, j], op]
                contributi.append((t, op, -c / eq_prec, 0.0))
        investito = sum(p[0] * p[1] for p in pos.values())
        eq = cassa + investito
        if pos and eq / investito < 0.25:                         # margine sui lunghi
            chiusure_margine += 1
            for j in list(pos):
                vendi(j)
            investito, eq = 0.0, cassa
        r[t] = eq / eq_prec - 1
        quota[t] = investito / eq; n_pos[t] = len(pos)
        costi_tot += costi / eq_prec
        eq_prec = eq
    return {"r": r, "quota": quota, "n": n_pos, "op": operazioni, "contributi": contributi, "margine": chiusure_margine,
            "salti": salti, "costi": costi_tot}


def miscela_v4(D, v2, costo):
    r = np.zeros(D.T); modo = None; cambi = 0
    for t in range(D.t0, D.T):
        r[t] = D.c[t] if modo is None else (D.rspy[t] if modo == "SPY" else v2["r"][t])
        if D.decisione[t]:
            nuovo = "SPY" if D.spy_sopra[t - 1] else "V2"
            if nuovo != modo:
                if modo is None:
                    r[t] -= COSTO_SPY if nuovo == "SPY" else 0.0
                else:
                    r[t] -= COSTO_SPY + v2["quota"][t] * (costo + SEC / 2)
                    cambi += 1
                modo = nuovo
    return r, cambi


def miscela_v5(D, v2, costo):
    r = np.zeros(D.T); S, P = 0.0, 0.5; cassa = 0.5; dentro = False; eq_prec = 1.0
    for t in range(D.t0, D.T):
        S *= 1 + (D.rspy[t] if dentro else 0.0); cassa *= 1 + D.c[t]; P *= 1 + v2["r"][t]
        if D.decisione[t]:
            if not dentro:
                S = cassa * (1 - COSTO_SPY); cassa = 0.0; dentro = True
            tot = S + P
            d = S - tot / 2
            tot -= abs(d) * (COSTO_SPY + v2["quota"][t] * (costo + SEC / 2))
            S = P = tot / 2
        eq = S + P + cassa
        r[t] = eq / eq_prec - 1; eq_prec = eq
    return r


def tutte(D, costo=0.0015, anticipo=10):
    sim = {v: simula(D, v, costo, anticipo) for v in REGOLE}
    x = {v: sim[v]["r"] for v in REGOLE}
    x["V4"], cambi = miscela_v4(D, sim["V2"], costo)
    x["V5"] = miscela_v5(D, sim["V2"], costo)
    idx = D.cal[D.t0:]
    return {v: pd.Series(x[v][D.t0:], index=idx) for v in VARIANTI}, sim, cambi


def discesa(x):
    eq = np.r_[1.0, np.cumprod(1 + np.asarray(x))]
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def annuo(x):
    return float(np.prod(1 + np.asarray(x)) ** (252 / len(x)) - 1)


def misure(x, spy, c):
    e = E.esame(x, spy, contanti=c)
    ex, es = x - c, spy - c
    crollo = spy < -0.02
    return {"giorni": len(x), "annuo": annuo(x), "discesa": discesa(x), "annuo_spy": annuo(spy), "discesa_spy": discesa(spy),
            "criterio": bool(annuo(x) > annuo(spy) and discesa(x) >= discesa(spy)),
            "sharpe": e["misure"]["sharpe"], "t_robusto": e["in_vigore"]["t_robusto"], "t_65": e["controllo_65_ritardi"]["t_robusto"],
            "giorni_efficaci": e["in_vigore"]["giorni_efficaci"], "probabilita_zero": e["in_vigore"]["probabilita"],
            "prob_batte_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"], "esame": e["esame"]["passa_esame_e_confronto"],
            "motivi": "; ".join(e["esame"]["motivi"]),
            "beta": float(np.cov(ex, es)[0, 1] / es.var()),
            "anni": {int(a): round(float((1 + g).prod() - 1), 4) for a, g in x.groupby(x.index.year)},
            "anni_oltre_contanti": {int(a): round(float(v), 4) for a, v in e["per_anno_composto"].items()},
            "media_giorni_crollo": float(x[crollo].mean()), "media_spy_crollo": float(spy[crollo].mean()), "giorni_crollo": int(crollo.sum())}


def registra(variante, parametri, m=None, esito="ok", note="", operazioni="", costi=""):
    par = json.dumps(parametri, sort_keys=True)
    m = m or {}
    r = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 131, "variante": variante, "parametri": par,
         "impronta_parametri": hashlib.sha1(par.encode()).hexdigest()[:10], "scala_di_tempo": "giorni di borsa; decisione settimanale",
         "commit": "non letto (storia chiusa); codice non committato", "seme": SEME, "giorni": m.get("giorni", ""), "esito": esito,
         "note": note}
    col = list(r)
    extra = {"operazioni": operazioni, "costi_anno": costi}
    for k in ("annuo", "discesa", "annuo_spy", "discesa_spy", "sharpe", "t_robusto", "prob_batte_spy", "criterio", "esame"):
        v = m.get(k, ""); extra[k] = round(v, 5) if isinstance(v, float) else v
    with REGISTRO.open(newline="", encoding="utf-8") as f:
        righe = list(csv.DictReader(f))
        testa = list(righe[0]) if righe else []
    nuove = col + [k for k in extra if k not in col]
    if testa != nuove:      # la prima riga (copertura) non aveva le colonne delle misure: si allarga, senza toccare i valori
        with REGISTRO.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=nuove); w.writeheader(); w.writerows(righe)
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=nuove).writerow({**r, **extra})


def principale():
    RIS.mkdir(exist_ok=True)
    D = Dati(); idx = D.cal[D.t0:]
    spy = pd.Series(D.rspy[D.t0:], index=idx); c = pd.Series(D.c[D.t0:], index=idx)
    anni = len(idx) / 252
    casi = [("base", 0.0015, 10), ("costi_0.40", 0.004, 10), ("uscita_20", 0.0015, 20), ("uscita_giorno_cambio", 0.0015, 0)]
    righe = []
    for caso, costo, ant in casi:
        try:
            serie, sim, cambi = tutte(D, costo, ant)
        except Exception as e:
            registra("tutte|" + caso, {"costo": costo, "anticipo": ant}, esito="errore", note=repr(e)[:200])
            raise
        for v in VARIANTI:
            vault.controlla_serie(serie[v], prova=131)
            m = misure(serie[v], spy, c)
            s = sim.get(v, sim["V2"])
            n_op = len(s["op"]); cst = s["costi"] / anni
            registra(f"{v}|{caso}", {"variante": v, "costo": costo, "anticipo": ant}, m, operazioni=n_op, costi=round(cst, 5))
            righe.append({"variante": v, "caso": caso, "operazioni": n_op, "costi_anno": cst,
                          "investito_medio": float(s["quota"][D.t0:].mean()), "titoli_medi": float(s["n"][D.t0:].mean()), **m})
        if caso == "base":
            base, sb = serie, sim
            pd.DataFrame(serie).assign(contanti=c, SPY=spy).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="Date")
            pd.DataFrame(sim["V2"]["op"]).to_csv(RIS / "operazioni_V2.csv", index=False)
            v4_cambi = cambi
    pd.DataFrame(righe).to_csv(RIS / "varianti_misure.csv", index=False)

    # ---------- contanti
    mc = misure(c, spy, c)
    registra("contanti", {"controllo": "contanti"}, mc)
    # ---------- senza i 10 guadagni piu' grandi (per V1, V2, V3, V6)
    senza = []
    for v in REGOLE:
        s = sb[v]
        tot = {}
        for t, op, g, _ in s["contributi"]:
            tot[op] = tot.get(op, 0.0) + g
        primi = set(sorted(tot, key=tot.get, reverse=True)[:10])
        r = s["r"].copy()
        for t, op, g, val in s["contributi"]:
            if op in primi:
                r[t] += -g + val * D.c[t]
        x = pd.Series(r[D.t0:], index=idx)
        m = misure(x, spy, c)
        registra(f"{v}|senza_10_guadagni", {"variante": v, "controllo": "senza i 10 guadagni"}, m)
        quota = float(sum(tot[o] for o in primi) / sum(tot.values())) if sum(tot.values()) else np.nan
        senza.append({"variante": v, "annuo_senza": m["annuo"], "discesa_senza": m["discesa"], "quota_dei_10_sul_guadagno_dei_titoli": quota,
                      "guadagno_dei_titoli_sommato": sum(tot.values()), "primi": [(s["op"][o]["simbolo"], round(tot[o], 4)) for o in
                                                                                  sorted(primi, key=tot.get, reverse=True)]})
    pd.DataFrame(senza).to_csv(RIS / "senza_10_guadagni.csv", index=False)
    # ---------- pavimento tolto: acquisti a caso, 200 volte
    rng = np.random.default_rng(SEME)
    caso = []
    for k in range(200):
        s = simula(D, "V2", a_caso=rng)
        x = pd.Series(s["r"][D.t0:], index=idx)
        caso.append({"estrazione": k, "annuo": annuo(x), "discesa": discesa(x), "sharpe_oltre_contanti": E.sharpe(x - c),
                     "operazioni": len(s["op"]), "costi_anno": s["costi"] / anni})
    caso = pd.DataFrame(caso); caso.to_csv(RIS / "controllo_a_caso.csv", index=False)
    v2s = E.sharpe(base["V2"] - c)
    riass = {"annuo_mediano": float(caso.annuo.median()), "annuo_p95": float(caso.annuo.quantile(0.95)),
             "sharpe_mediano": float(caso.sharpe_oltre_contanti.median()), "sharpe_p95": float(caso.sharpe_oltre_contanti.quantile(0.95)),
             "discesa_mediana": float(caso.discesa.median()), "operazioni_mediane": float(caso.operazioni.median()),
             "costi_anno_mediani": float(caso.costi_anno.median()),
             "percentile_annuo_V2": float((caso.annuo < annuo(base["V2"])).mean()), "percentile_sharpe_V2": float((caso.sharpe_oltre_contanti < v2s).mean())}
    registra("V2|pavimento_tolto_200", {"controllo": "a caso", "estrazioni": 200, "seme": SEME},
             {"giorni": len(idx), "annuo": riass["annuo_mediano"], "discesa": riass["discesa_mediana"], "sharpe": riass["sharpe_mediano"]},
             note="mediana delle 200 estrazioni")
    # ---------- correlazioni con le promosse
    corr = {}
    for k, (f, col) in PROMESSE.items():
        try:
            d = pd.read_csv(QUI.parent / f, index_col=0, parse_dates=True)
            nome = col if col in d.columns else [x for x in d.columns if str(x).startswith(col)][0]
            z = vault.taglia(d[nome].astype(float)).reindex(idx)
            corr[k] = {"colonna": nome, "giorni": int(z.notna().sum()),
                       **{v: round(float((base[v] - c)[z.notna()].corr(z.dropna())), 3) for v in VARIANTI}}
        except Exception as e:
            corr[k] = {"errore": repr(e)[:150]}
    json.dump({"a_caso": riass, "correlazioni": corr, "v4_cambi": v4_cambi,
               "margine": {v: sb[v]["margine"] for v in sb}, "salti": {v: sb[v]["salti"] for v in sb},
               "uscite_V2": pd.Series([o["motivo"] for o in sb["V2"]["op"]]).value_counts().to_dict(),
               "titoli_ammessi": D.N, "contanti_annuo": mc["annuo"]},
              (RIS / "controlli.json").open("w"), indent=1, default=str)
    return pd.DataFrame(righe), riass


if __name__ == "__main__":
    t, riass = principale()
    for r in t[t.caso == "base"].itertuples():
        print(f"{r.variante} annuo {r.annuo:+.3f} dd {r.discesa:+.3f} sh {r.sharpe:.2f} t {r.t_robusto:.2f} crit {r.criterio} esame {r.esame} inv {r.investito_medio:.2f} op {r.operazioni}")
    print("SPY", round(t.annuo_spy.iloc[0], 3), round(t.discesa_spy.iloc[0], 3), "a caso", {k: round(v, 3) for k, v in riass.items()})
