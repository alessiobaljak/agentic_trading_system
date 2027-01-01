"""Prova 332: il conto, le tre versioni, i controlli informativi, l'esame e il segnale rimescolato. Uso: python3 -m stock.ricerca.prova_332.conto"""
import glob, json, warnings
import numpy as np, pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import esame, misure, sharpe, prob_non_fortuna
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_332.casi import DATI, D, QUI, calendario, barre, rapporto, scelte

NOMI = ["V1", "V2", "V3"]
SEC, FINRA, FINRA_MAX, CAT, ASTA = 20.6e-6, 0.000166, 8.30, 0.000003, 0.0043
SCARTO, SCARTO_IWM, PESO, POSTI, PRESTITO = 0.0005, 0.0002, 0.095, 10, 0.03
INIZIO = pd.Timestamp("2016-05-24")


def costo(valore, quote, vendita, scarto):
    f = scarto * valore + (ASTA + CAT) * quote
    if vendita: f += SEC * valore + min(FINRA * quote, FINRA_MAX)
    return f


class Mercato:
    def __init__(self, cols, simboli):
        K = calendario(); b = barre(); b = b[b.col.isin(cols)]
        P = b.pivot(index="data", columns="col", values="c_r").reindex(K)
        Rp = rapporto(b, K).reindex(columns=P.columns)
        f = Rp.ffill() / Rp.ffill().shift(1)
        f = f.where((f - 1).abs() > 0.10, 1.0).fillna(1.0)
        self.K = K[K >= INIZIO]; i = K.get_indexer(self.K)
        self.col = {c: j for j, c in enumerate(P.columns)}
        self.barra = P.to_numpy()[i]; self.fattore = f.to_numpy()[i]
        A = pd.concat([pd.read_parquet(x) for x in glob.glob(str(D / "aste" / "*.parquet"))]).drop_duplicates(["sim", "g"])
        A = {(r.sim, r.g): r.ch for r in A.itertuples() if r.ch > 0}
        self.prezzo = {}; self.senza_asta = set()
        for c, s in simboli.items():
            j = self.col[c]
            for n, g in enumerate(self.K):
                a = A.get((s, g)); x = self.barra[n, j]
                if a and x > 0 and abs(a / x - 1) <= 0.10: self.prezzo[(c, n)] = a
        y = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"].reindex(K)
        spy = y.pct_change().reindex(self.K); spy.iloc[0] = 0.0; self.spy = spy
        w = pd.read_csv(D / "iwm.csv", parse_dates=["data"]).set_index("data")
        prima = w.chiusura.shift(1)
        calo = (w.chiusura + w.cedola) / prima - 1 <= -0.10
        self.blocco = (calo | calo.shift(1, fill_value=False)).reindex(self.K).fillna(False).to_numpy()
        self.iwm = w.chiusura.reindex(self.K).to_numpy(); self.iwm_ced = w.cedola.reindex(self.K).to_numpy()
        assert np.isfinite(self.iwm).all()
        self.contanti = contanti_giornalieri(self.K)
        self.giorni = np.r_[0, np.diff(self.K.values).astype("timedelta64[D]").astype(int)]
        c = pd.read_parquet(D / "cedole.parquet"); c = c[(c.rate > 0)].drop_duplicates(["symbol", "ex_date", "rate", "special"])
        self.cedole = {(r.symbol, r.ex_date): 0.0 for r in c.itertuples()}
        for r in c.itertuples(): self.cedole[(r.symbol, r.ex_date)] += r.rate

    def ordini(self, casi):
        """{giorno di entrata: casi in ordine di precedenza}"""
        n = {g: i for i, g in enumerate(self.K)}; out = {}
        x = casi[casi.entrata >= INIZIO].sort_values(["entrata", "diff", "col"], ascending=[True, False, True])
        for r in x.itertuples():
            out.setdefault(n[r.entrata], []).append((r.col, self.col[r.col], int(r.cik), n[r.uscita], r.simbolo, r.symbol))
        return out


def conto(M, ordini, prestito=PRESTITO, tetto=None, rng=None, dettagli=False):
    E = 10000.0; T = len(M.K); serie = np.empty(T); pos = []; iwm = 0.0; lungo = 0.0
    spese = prestiti = interessi = 0.0; aperte = np.zeros(T, int); n_pos = np.empty(T); inv = np.empty(T); gamba = []; lordo = []; margine = 0; senza = 0; ops = []
    contanti = M.contanti.to_numpy()
    for t in range(T):
        prima = E
        if t:
            i = max(prima - lungo, 0.0) * contanti[t]; interessi += i
            b = prestito * iwm * M.iwm[t - 1] * M.giorni[t] / 360; prestiti += b
            E += i - b - iwm * (M.iwm[t] - M.iwm[t - 1]) - iwm * M.iwm_ced[t]
        # valore dei titoli tenuti
        for p in pos:
            j = p["j"]; k = M.fattore[t, j]
            if k != 1.0: p["q"] *= k; p["ultimo"] /= k
            x = M.barra[t, j]
            if t == p["fuori"]:
                x = M.prezzo.get((p["col"], t))
                if x is None:
                    senza += 1; x = M.barra[t, j]
            if not x > 0: x = p["ultimo"]
            ced = M.cedole.get((p["simbolo"], M.K[t]), 0.0) * p["q"]
            E += p["q"] * (x - p["ultimo"]) + ced; p["ultimo"] = x; p["ced"] += ced
        # uscite
        resto = []
        for p in pos:
            if t < p["fuori"]: resto.append(p); continue
            v = p["q"] * p["ultimo"]; f = costo(v, p["q"], True, SCARTO); E -= f; spese += f
            if dettagli: ops.append((p["col"], M.K[p["dentro"]], M.K[t], (v + p["ced"]) / p["speso"] - 1, M.iwm[t] / M.iwm[p["dentro"]] - 1))
        pos = resto
        # entrate
        if t in ordini:
            L = ordini[t]
            if rng is not None: L = [L[k] for k in rng.permutation(len(L))]
            for col, j, cik, fuori, simbolo, symbol in L:
                if len(pos) >= POSTI or (tetto is not None and aperte[t] >= tetto[t]): break
                if fuori >= T or any(p["cik"] == cik for p in pos): continue
                x = M.prezzo.get((col, t))
                if x is None:
                    x = M.barra[t, j]
                    if not x > 0: continue
                    senza += 1
                v = PESO * prima; q = v / x; f = costo(v, q, False, SCARTO); E -= f; spese += f
                pos.append(dict(col=col, j=j, cik=cik, fuori=fuori, dentro=t, simbolo=simbolo, q=q, ultimo=x, speso=v, ced=0.0)); aperte[t] += 1
        lungo = sum(p["q"] * p["ultimo"] for p in pos)
        # copertura
        vuole = float(np.round(lungo / M.iwm[t]))
        if vuole > iwm and M.blocco[t]: vuole = iwm
        d = abs(vuole - iwm)
        if d:
            f = costo(d * M.iwm[t], d, vuole > iwm, SCARTO_IWM); E -= f; spese += f
        iwm = vuole; corto = iwm * M.iwm[t]
        if lungo > 0: gamba.append(corto / lungo)
        lordo.append((lungo + corto) / E); margine += E < 0.25 * lungo + 0.30 * corto
        n_pos[t] = len(pos); inv[t] = lungo / E
        serie[t] = E / prima - 1
    x = pd.Series(serie, index=M.K); controlla_serie(x, prova=332)
    info = dict(operazioni=int(aperte.sum()), spese=spese, prestito_iwm=prestiti, interessi=interessi, finale=E, posti_pieni_medi=float(n_pos.mean()), parte_comprata=float(inv.mean()),
                iwm_su_lungo=float(np.mean(gamba)) if gamba else 0.0, esposizione_max=float(max(lordo)), giorni_oltre_200=int(sum(v > 2 for v in lordo)), margine_sotto=int(margine), senza_asta=senza)
    return x, info, aperte, ops


def riga(x):
    m = misure(x)
    return dict(annuo=m["annuo_composto"], discesa=m["discesa_max"], sharpe=m["sharpe"])


def passa1(x, s):
    a, b = riga(x), riga(s)
    return bool(a["annuo"] > b["annuo"] and a["discesa"] >= b["discesa"])


def anni(x):
    return (1 + x).groupby(x.index.year).prod() - 1


def main():
    warnings.filterwarnings("ignore")
    e5, e10 = pd.read_parquet(D / "eventi_x5.parquet"), pd.read_parquet(D / "eventi_x10.parquet")
    casi = {"V1": scelte(e5, "V1"), "V2": scelte(e10, "V2"), "V3": scelte(e5, "V3"), "meta_bassa": scelte(e5, "meta_bassa"), "immobiliari_credito": scelte(e5, "immobiliari_credito")}
    pool = e5[(e5.gruppo == "azioni") & ~e5.frazionato]
    tutti = pd.concat([pool] + list(casi.values()))
    M = Mercato(set(tutti.col), dict(zip(tutti.col, tutti.simbolo)))
    O = {k: M.ordini(v) for k, v in casi.items()}
    R = {k: conto(M, O[k], dettagli=True) for k in casi}
    X = {k: R[k][0] for k in casi}
    spy, C = M.spy, M.contanti
    pd.DataFrame(X).assign(SPY=spy, contanti=C).to_csv(QUI / "serie_giornaliere.csv")
    out = {"inizio": str(M.K[0].date()), "giorni": len(M.K), "spy": riga(spy), "spy_per_anno": {int(a): float(v) for a, v in anni(spy).items()}, "versioni": {}}
    sh_c = [sharpe(X[k] - C) for k in NOMI]; sh_d = [sharpe(X[k] - spy) for k in NOMI]
    for k in NOMI:
        x = X[k]; n = len(x); xc = x - C
        e = esame(x, confronto=spy, contanti=C, sharpe_versioni=sh_c, n_versioni=3); g = giudizio(e)
        diff = esame(x - spy, sharpe_versioni=sh_d, n_versioni=3)
        m = misure(xc); ne = min(e["in_vigore"]["giorni_efficaci"], n)
        tetto = prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"], soglia_annua=sharpe(spy - C))
        ops = pd.DataFrame(R[k][3], columns=["col", "entrata", "uscita", "titolo", "iwm"]); ops["sopra"] = ops.titolo - ops.iwm
        ops.to_csv(QUI / f"operazioni_{k}.csv", index=False)
        zero, _, _, _ = conto(M, O[k], prestito=0.0); caro, _, _, _ = conto(M, O[k], prestito=5 * PRESTITO)
        out["versioni"][k] = dict(
            **riga(x), **R[k][1], lettura1=passa1(x, spy), prob_sopra_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_sopra_spy_tetto=tetto,
            prob_differenza=diff["esame"]["sconto"]["probabilita"], sharpe_oltre_contanti=sh_c[NOMI.index(k)], sharpe_spy_oltre_contanti=sharpe(spy - C),
            t=e["in_vigore"]["t_robusto"], t_tetto=float(sharpe(xc) * np.sqrt(ne / 252)), prob_esame=e["esame"]["sconto"]["probabilita"],
            giorni_efficaci=e["in_vigore"]["giorni_efficaci"], giorni=n, esame=g["scritta"], anni_persi=g["anni_in_perdita"],
            anni_persi_composti_differenza=[int(a) for a, v in (anni(x) - anni(C)).items() if not v > 0], anni_persi_composti_oltre=[int(a) for a, v in anni(xc).items() if not v > 0],
            per_anno={int(a): float(v) for a, v in anni(x).items()}, per_anno_oltre={int(a): float(v) for a, v in e["per_anno"].items()},
            operazioni_per_anno={int(a): int(v) for a, v in ops.groupby(ops.entrata.dt.year).size().items()},
            lorda_media=float(ops.titolo.mean()), iwm_media=float(ops.iwm.mean()), sopra_media=float(ops.sopra.mean()), sopra_mediana=float(ops.sopra.median()),
            sopra_per_anno={int(a): float(v) for a, v in ops.groupby(ops.entrata.dt.year).sopra.mean().items()}, operazioni_oltre_30=int((ops.titolo.abs() > 0.3).sum()),
            prestito_zero=riga(zero), prestito_cinque=riga(caro), lettura1_zero=passa1(zero, spy), lettura1_cinque=passa1(caro, spy))
    for k in ("meta_bassa", "immobiliari_credito"):
        ops = pd.DataFrame(R[k][3], columns=["col", "entrata", "uscita", "titolo", "iwm"])
        out[k] = dict(**riga(X[k]), **R[k][1], sopra_media=float((ops.titolo - ops.iwm).mean()), sopra_mediana=float((ops.titolo - ops.iwm).median()))
    # segnale rimescolato (V1)
    op = M.ordini(pool); tetto = R["V1"][2]; L = {t: op[t] for t in op if tetto[t]}
    rng = np.random.default_rng(332); G = []
    for giro in range(100):
        x, info, ap, _ = conto(M, L, tetto=tetto, rng=rng); G.append((riga(x)["annuo"], riga(x)["discesa"], riga(x)["sharpe"], passa1(x, spy), info["operazioni"]))
    G = pd.DataFrame(G, columns=["annuo", "discesa", "sharpe", "passa", "operazioni"]); G.to_csv(QUI / "rimescolato.csv", index=False)
    out["rimescolato"] = dict(passano=int(G.passa.sum()), annuo_medio=float(G.annuo.mean()), annuo_max=float(G.annuo.max()), discesa_media=float(G.discesa.mean()),
                              sharpe_medio=float(G.sharpe.mean()), operazioni_medie=float(G.operazioni.mean()), giri_sotto_v1_per_rendimento=int((G.annuo < riga(X["V1"])["annuo"]).sum()))
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    ora = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M")
    with (QUI / "varianti.csv").open("a") as h:
        for k in NOMI:
            v = out["versioni"][k]
            nota = "; non può passare (nota della sessione)" if k == "V2" else ""
            h.write(f"{ora},{k},dopo la nota della sessione,eseguita,\"annuo {v['annuo']:.4f}; discesa {v['discesa']:.4f}; SPY {out['spy']['annuo']:.4f}; {v['esame']}{nota}\"\n")
    stampa(out)


def stampa(o):
    print("inizio", o["inizio"], "giorni", o["giorni"], "SPY", {k: round(v, 4) for k, v in o["spy"].items()})
    for k, v in o["versioni"].items():
        print(k, "annuo %.4f dd %.4f sh %.2f op %d spese %.0f | l1 %s probSPY %.3f/%.3f diff %.3f | t %.2f/%.2f prob %.3f" % (v["annuo"], v["discesa"], v["sharpe"], v["operazioni"], v["spese"], v["lettura1"], v["prob_sopra_spy"], v["prob_sopra_spy_tetto"], v["prob_differenza"], v["t"], v["t_tetto"], v["prob_esame"]))
        print("  ", v["esame"], "| composti", v["anni_persi_composti_differenza"], v["anni_persi_composti_oltre"])
        print("   posti %.1f comprato %.2f iwm/lungo %.3f maxesp %.2f margine %d senza asta %d | media op %.4f sopra IWM %.4f" % (v["posti_pieni_medi"], v["parte_comprata"], v["iwm_su_lungo"], v["esposizione_max"], v["margine_sotto"], v["senza_asta"], v["lorda_media"], v["sopra_media"]))
    for k in ("meta_bassa", "immobiliari_credito"): v = o[k]; print(k, "annuo %.4f dd %.4f op %d sopra %.4f" % (v["annuo"], v["discesa"], v["operazioni"], v["sopra_media"]))
    print("rimescolato", {k: round(v, 4) for k, v in o["rimescolato"].items()})


if __name__ == "__main__":
    main()
