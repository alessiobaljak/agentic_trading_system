"""Prova 266: le tre versioni scritte, il segnale rimescolato e l'esame. Solo dati fino al 31/12/2024. Letture in AMBIGUITA.md."""
import csv, datetime as dt, hashlib, json, math
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca.prova_266.controllo_dati import leggi, DATI
from stock.ricerca.prova_266.segnale import stato
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio

QUI = Path(__file__).resolve().parent
USCITA = QUI / "risultati"
CONTO, SEME, GIRI = 10_000.0, 266, 1000
COMMISSIONE, SCARTO, SEC, FINRA, FINRA_MAX, REGISTRO_SCAMBI, ASTA = 0.0, 0.0002, 20.60e-6, 0.000166, 8.30, 0.000003, 0.0043
# quote (SPY, SSO) per stato -1, 0, +1; il resto contanti
VERSIONI = {"A": {-1: (0.5, 0.5), 0: (1.0, 0.0), 1: (0.0, 0.0)},
            "B": {-1: (1.0, 0.0), 0: (0.5, 0.0), 1: (0.0, 0.0)},
            "C": {-1: (0.5, 0.5), 0: (1.0, 0.0), 1: (0.5, 0.0)}}


def spese(valore, prezzo_grezzo):
    """valore > 0 compra, < 0 vende."""
    v = abs(valore)
    if v < 1e-9:
        return 0.0
    q = v / prezzo_grezzo
    s = COMMISSIONE + SCARTO * v + (REGISTRO_SCAMBI + ASTA) * q
    if valore < 0:
        s += SEC * v + min(FINRA * q, FINRA_MAX)
    return s


class Mercato:
    def __init__(self):
        spy, sso = leggi(DATI / "SPY.csv"), leggi(DATI / "p266" / "SSO.csv")
        giorni = spy.loc["2015-12-31":"2024-12-31"].index
        spy, sso = spy.loc[giorni], sso.reindex(giorni)
        assert not sso[["Open", "Close", "Adj Close"]].isna().any().any()
        assert giorni[-1] <= pd.Timestamp("2024-12-31")
        self.giorni = giorni[1:]
        self.chiusura = [spy["Adj Close"].tolist(), sso["Adj Close"].tolist()]
        self.apertura = [(d["Open"] * d["Adj Close"] / d["Close"]).tolist() for d in (spy, sso)]
        self.grezzo_a = [d["Open"].tolist() for d in (spy, sso)]
        self.grezzo_c = [d["Close"].tolist() for d in (spy, sso)]
        self.cont = contanti_giornalieri(giorni).iloc[1:]
        self.spy = spy["Adj Close"].pct_change().iloc[1:]


def simula(m, tenuti, prima, quote):
    """tenuti[i] = stato tenuto il giorno i (deciso alla chiusura prima); prima = stato tenuto nella notte del 31/12/2015."""
    cont = m.cont.tolist()
    q, costi, venduto_comprato, valori = [0.0, 0.0], 0.0, 0.0, []
    ordini = [quote[prima][j] * CONTO for j in (0, 1)]
    s = sum(spese(ordini[j], m.grezzo_c[j][0]) for j in (0, 1))
    scala = (CONTO - s) / CONTO
    for j in (0, 1):
        q[j] = ordini[j] * scala / m.chiusura[j][0]
    cassa = CONTO - s - sum(q[j] * m.chiusura[j][0] for j in (0, 1))
    costi += s
    attuale, prec = prima, CONTO
    for i in range(len(tenuti)):
        t = i + 1
        cassa *= 1.0 + cont[i]
        nuovo = int(tenuti[i])
        if nuovo != attuale:
            p = [m.apertura[j][t] for j in (0, 1)]
            val = cassa + q[0] * p[0] + q[1] * p[1]
            s = 0.0
            for _ in range(3):                      # le spese escono dal conto: le quote si fanno sul valore al netto
                ordini = [quote[nuovo][j] * (val - s) - q[j] * p[j] for j in (0, 1)]
                s = sum(spese(ordini[j], m.grezzo_a[j][t]) for j in (0, 1))
            cassa -= sum(ordini) + s
            for j in (0, 1):
                q[j] += ordini[j] / p[j]
                if quote[nuovo][j] == 0.0:
                    q[j] = 0.0
            costi += s
            venduto_comprato += sum(abs(o) for o in ordini) / val
            attuale = nuovo
        v = cassa + q[0] * m.chiusura[0][t] + q[1] * m.chiusura[1][t]
        valori.append(v)
        prec = v
    v = pd.Series(valori, index=m.giorni)
    x = v / v.shift(1).fillna(CONTO) - 1
    return x, costi, venduto_comprato


def rendimento_discesa(x):
    eq = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x, float))])
    return float(eq[-1] - 1), float((eq / np.maximum.accumulate(eq) - 1).min())


def passa_criterio(rd, rd_spy):
    return bool(rd[0] > rd_spy[0] and abs(rd[1]) <= abs(rd_spy[1]))


def anni_composti(x, c):
    return {int(a): float((1 + g).prod() - (1 + c[g.index]).prod()) for a, g in x.groupby(x.index.year)}


def main():
    USCITA.mkdir(exist_ok=True)
    seg = pd.read_csv(QUI / "segnale.csv", index_col=0, parse_dates=True).S.dropna()
    st = pd.Series(stato(seg), index=seg.index)
    m = Mercato()
    tenuti = st.shift(1).reindex(m.giorni).astype(int)
    prima = int(st.shift(2).reindex(m.giorni).iloc[0])
    cont, spy = m.cont, m.spy
    rd_spy = rendimento_discesa(spy)
    serie, info = {}, {}
    for n, quote in VERSIONI.items():
        x, costi, giro = simula(m, tenuti.tolist(), prima, quote)
        serie[n], info[n] = x, {"costi_dollari": costi, "giro_annuo": giro / (len(x) / 252)}
    pd.DataFrame({**serie, "SPY": spy, "contanti": cont, "stato": tenuti}).to_csv(USCITA / "serie_giornaliere.csv")

    sh = [E.sharpe(serie[n] - cont) for n in VERSIONI]
    diffe = {n: serie[n] - spy for n in VERSIONI}
    sh_d = [E.sharpe(diffe[n]) for n in VERSIONI]
    ris = {"SPY": {"rendimento": rd_spy[0], "discesa": rd_spy[1], "annuo": float((1 + rd_spy[0]) ** (252 / len(spy)) - 1),
                   "sharpe_oltre_contanti": E.sharpe(spy - cont), "sharpe": E.sharpe(spy), "finale": CONTO * (1 + rd_spy[0]),
                   "anni": {int(a): float((1 + g).prod() - 1) for a, g in spy.groupby(spy.index.year)}}}
    for n, x in serie.items():
        rd = rendimento_discesa(x)
        e = E.esame(x, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3)
        ed = E.esame(diffe[n], sharpe_versioni=sh_d, n_versioni=3)
        g = giudizio(e)
        mis, iv = e["misure"], e["in_vigore"]
        ne = min(iv["giorni_efficaci"], len(x))
        cap = {"giorni_efficaci": ne, "t": mis["sharpe"] * math.sqrt(ne / 252),
               "prob": E.prob_non_fortuna(mis["sharpe"], ne, mis["asimmetria"], mis["curtosi"]),
               "prob_battere_spy": E.prob_non_fortuna(mis["sharpe"], ne, mis["asimmetria"], mis["curtosi"],
                                                      soglia_annua=e["confronto_spy"]["misure"]["sharpe"]),
               "prob_sconto": e["esame"]["sconto"]["probabilita"], "prob_differenza": ed["esame"]["sconto"]["probabilita"]}
        comp = anni_composti(x, cont)
        ris[n] = {"rendimento": rd[0], "discesa": rd[1], "annuo": float((1 + rd[0]) ** (252 / len(x)) - 1), "finale": CONTO * (1 + rd[0]),
                  "sharpe": E.sharpe(x), "sharpe_oltre_contanti": mis["sharpe"], "criterio_1": passa_criterio(rd, rd_spy),
                  "prob_battere_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
                  "prob_differenza_scontata": ed["esame"]["sconto"]["probabilita"], "sharpe_differenza": E.sharpe(diffe[n]),
                  "t_robusto": iv["t_robusto"], "giorni_efficaci": iv["giorni_efficaci"], "giorni": len(x),
                  "prob_senza_sconto": iv["probabilita"], "prob_con_sconto": e["esame"]["sconto"]["probabilita"],
                  "t_65": e["controllo_65_ritardi"]["t_robusto"], "tetto": cap, "esame": g["scritta"], "esame_passa": g["passa"],
                  "anni_in_perdita": g["anni_in_perdita"], "anni_oltre_contanti_somma": e["per_anno"],
                  "anni_oltre_contanti_composto": comp, "anni_in_perdita_composto": [a for a, v in comp.items() if not v > 0],
                  "anni": {int(a): float((1 + g_).prod() - 1) for a, g_ in x.groupby(x.index.year)}, **info[n]}

    # segnale rimescolato (versione A)
    s_usata = st.loc[st.index[st.index < m.giorni[0]][-2]:"2024-12-31"]
    valori = s_usata.to_numpy()
    lung = len(valori)
    ind = s_usata.index.get_indexer(m.giorni)
    assert (ind >= 2).all() and (valori[ind - 1] == tenuti.to_numpy()).all() and valori[ind[0] - 2] == prima
    rng = np.random.default_rng(SEME)
    giri = []
    for g in range(GIRI):
        k = int(rng.integers(252, lung - 252 + 1))
        r = np.roll(valori, k)
        x, _, _ = simula(m, r[ind - 1].tolist(), int(r[ind[0] - 2]), VERSIONI["A"])
        rd = rendimento_discesa(x)
        giri.append((k, rd[0], rd[1], passa_criterio(rd, rd_spy)))
    gr = pd.DataFrame(giri, columns=["spostamento", "rendimento", "discesa", "criterio_1"])
    gr.to_csv(USCITA / "rimescolato.csv", index=False)
    ris["rimescolato"] = {"giri": GIRI, "passano": int(gr.criterio_1.sum()), "rendono_piu": int((gr.rendimento > rd_spy[0]).sum()),
                          "discesa_non_peggiore": int((gr.discesa.abs() <= abs(rd_spy[1])).sum()),
                          "giri_con_rendimento_sopra_A": int((gr.rendimento >= ris["A"]["rendimento"]).sum()),
                          "rendimento_mediano": float(gr.rendimento.median()), "lunghezza_serie": lung}

    # aperture discordanti nei giorni di cambio (controllo dei dati, non una variante)
    spy_d, sso_d = leggi(DATI / "SPY.csv"), leggi(DATI / "p266" / "SSO.csv")
    diff_ap = ((sso_d.Open / sso_d.Close.shift(1) - 1) - 2 * (spy_d.Open / spy_d.Close.shift(1) - 1)).reindex(m.giorni)
    cambi = tenuti != tenuti.shift(1).fillna(prima)
    elenco = [(str(d.date()), int(tenuti.shift(1).fillna(prima)[d]), int(tenuti[d]), round(float(diff_ap[d]), 4)) for d in m.giorni[cambi]]
    ris["cambi"] = elenco
    ris["cambi_con_apertura_discordante_oltre_1pc"] = [c for c in elenco if abs(c[3]) > 0.01]
    ris["prima"] = prima
    (USCITA / "riepilogo.json").write_text(json.dumps(ris, indent=1))

    # registro delle versioni, in sola aggiunta
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    impronta_codice = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:12]
    with f.open("a", newline="") as fh:
        w = csv.writer(fh)
        if nuovo:
            w.writerow(["ora_utc", "prova", "versione", "parametri", "impronta_parametri", "scala", "codice_sha256", "seme", "giorni",
                        "cambi", "rendimento", "discesa", "sharpe_oltre_contanti", "t_robusto", "prob_con_sconto", "costi_dollari", "esito", "note"])
        for n, q in VERSIONI.items():
            p = json.dumps({"quote_spy_sso": {str(k): v for k, v in q.items()}, "finestra": 500, "dimezzamento": 250, "autovalori": 6,
                            "breve": 15, "lunga": 252, "soglia": 1}, sort_keys=True)
            r = ris[n]
            w.writerow([dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), 266, n, p, hashlib.sha256(p.encode()).hexdigest()[:12],
                        "giornaliera", impronta_codice, SEME, r["giorni"], len(elenco), round(r["rendimento"], 4), round(r["discesa"], 4),
                        round(r["sharpe_oltre_contanti"], 3), round(r["t_robusto"], 3), round(r["prob_con_sconto"], 3),
                        round(r["costi_dollari"], 2), r["esame"], "commit non letto (incarico)"])

    s = ris["SPY"]
    print(f"SPY  rend {s['rendimento']:.1%} annuo {s['annuo']:.1%} disc {s['discesa']:.1%} sh {s['sharpe_oltre_contanti']:.2f} finale {s['finale']:.0f}")
    for n in VERSIONI:
        r = ris[n]
        print(f"{n} rend {r['rendimento']:.1%} annuo {r['annuo']:.1%} disc {r['discesa']:.1%} sh {r['sharpe_oltre_contanti']:.2f} crit1 {r['criterio_1']} "
              f"pSPY {r['prob_battere_spy']:.3f} pDiff {r['prob_differenza_scontata']:.3f} t {r['t_robusto']:.2f} p {r['prob_con_sconto']:.3f} "
              f"neff {r['giorni_efficaci']}/{r['giorni']} costi {r['costi_dollari']:.0f}$")
        c = r["tetto"]
        print(f"  tetto t {c['t']:.2f} pSPY {c['prob_battere_spy']:.3f} p {c['prob_sconto']:.3f} | perdita {r['anni_in_perdita']} composto {r['anni_in_perdita_composto']}")
        print("  " + r["esame"])
    print("rimescolato", ris["rimescolato"])
    print("cambi", len(elenco), "con apertura discordante", ris["cambi_con_apertura_discordante_oltre_1pc"])


if __name__ == "__main__":
    main()
