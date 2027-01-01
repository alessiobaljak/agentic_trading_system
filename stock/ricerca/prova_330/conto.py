"""Prova 330: il conto delle tre versioni, l'esame, il segnale rimescolato. Solo fino al 31/12/2024. Letture in AMBIGUITA.md.
Uso: python3 -m stock.ricerca.prova_330.conto    (scrive risultati.json, rendimenti_giornalieri.csv e aggiunge righe a varianti.csv)"""
import csv, glob, json, math
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.vault import controlla_serie
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_330.grandezza import matrici, unisci, scelte_del_giorno

QUI = Path(__file__).resolve().parent; DATI = QUI.parent / "dati"; D = DATI / "p330"
SEC, TAF, TAFMAX, ASTA, PARTE, CONTO, DEBITO = 20.60e-6, 0.000166, 8.30, 0.0043, 0.05, 10000.0, 0.0675
SEME, GIRI = 330, 100
# nome: (prestito l'anno, scarto per lato, salta i difficili, interessi sui contanti)
MODI = {"conto": (0.03, 0.0, False, False), "prestito zero": (0.0, 0.0, False, False), "prestito cinque volte": (0.15, 0.0, False, False),
        "senza i difficili": (0.03, 0.0, True, False), "scarto 0,05%": (0.03, 0.0005, False, False), "con interessi sui contanti": (0.03, 0.0, False, True)}


class Mercato:
    def __init__(self):
        T = matrici(); self.K = T["c_a"].index; self.cols = T["c_a"].columns
        spy = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
        spy = spy[(spy.index >= "2016-01-01") & (spy.index <= "2024-12-31")]
        assert list(spy.index) == list(self.K), "i giorni delle serie non sono quelli di borsa"
        self.spy = spy.pct_change()
        oa = T["o_a"].to_numpy("float64"); ca = T["c_a"].to_numpy("float64"); self.cr = T["c_r"].to_numpy("float64")
        self.esiste = ~np.isnan(ca) & ~np.isnan(oa)
        # aste riportate sulla serie corretta
        x = unisci()[["col", "data", "simbolo", "o", "c", "torna"]]
        a = pd.concat([pd.read_parquet(f) for f in glob.glob(str(D / "aste" / "*.parquet"))]); a["data"] = a.data.astype("datetime64[ns]")
        a = a.drop_duplicates(["simbolo", "data"], keep="last")
        x = x[x.torna].merge(a, on=["simbolo", "data"], how="inner")
        i = self.K.get_indexer(x.data); j = self.cols.get_indexer(x.col)
        po, pc = oa.copy(), ca.copy(); self.asta_o = np.zeros(oa.shape, bool); self.asta_c = np.zeros(oa.shape, bool)
        for prezzo, asta, barra, fatto in ((po, "ap", "o", self.asta_o), (pc, "ch", "c", self.asta_c)):
            r = x[asta].to_numpy("float64") / x[barra].to_numpy("float64")
            ok = np.isfinite(r) & (np.abs(r - 1) <= 0.05)
            prezzo[i[ok], j[ok]] *= r[ok]; fatto[i[ok], j[ok]] = True
        self.po, self.pc = po, pc
        self.segno = pd.DataFrame(ca).ffill().to_numpy()            # valore di ogni giorno: ultima chiusura nota
        self.grezzo = pd.DataFrame(self.cr).ffill().to_numpy()


def scelte(S, M, quali, parte_alta=False):
    """Per ogni giorno del segnale (indice i): (colonne comprate, vendute, vendita vietata)."""
    out = {}
    for data, y in S.groupby("data"):
        y = y[y.posto > 500] if parte_alta else y[y.posto <= 500]
        l, c = scelte_del_giorno(y.mov.to_numpy(), y.gra.to_numpy(), quali)
        j = M.cols.get_indexer(y.col.to_numpy()); calo = y.calo.to_numpy(bool)
        out[M.K.get_loc(data)] = (j[l], j[c], calo[c])
    return out


def corri(M, sc, modo, difficile, tasso, dettaglio=False):
    prestito, scarto, salta, interessi = modo
    K = M.K; eq = CONTO; primo = min(sc) + 1; cal = np.r_[np.diff(K.values).astype("timedelta64[D]").astype(float), 1.0]
    aperte = []                                                    # [colonne, segno, quote, valore d'entrata, prezzo d'entrata, valore di ieri, giorno d'uscita]
    righe = []; c = {"operazioni": 0, "saltate calo": 0, "saltate difficili": 0, "saltate senza prezzo": 0, "saltate quota": 0, "uscite senza barra": 0,
                     "uscite senza asta": 0, "entrate senza asta": 0, "giorni col tetto": 0, "giorni sotto il margine": 0, "quote vendute": 0.0, "quote volute": 0.0}
    posizioni = []; spese_tot = 0.0
    for d in range(primo, len(K)):
        pnl = 0.0; spese = 0.0
        if d - 1 in sc:
            lunghi, corti, vietato = sc[d - 1]
            gross = sum(a[5].sum() for a in aperte)
            nuovi = []
            for segno, jj in ((1, lunghi), (-1, corti)):
                m = M.esiste[d, jj]; c["saltate senza prezzo"] += int((~m).sum())
                if segno < 0:
                    c["saltate calo"] += int((m & vietato).sum()); m = m & ~vietato
                    if salta: c["saltate difficili"] += int((m & difficile[jj]).sum()); m = m & ~difficile[jj]
                jj = jj[m]
                n = np.floor(PARTE * eq / M.cr[d - 1, jj])
                nuovi.append((segno, jj, n))
            vale = sum(float(n @ M.cr[d - 1, jj]) for _, jj, n in nuovi)
            if vale > 0 and gross + vale > 2 * eq:
                f = max(0.0, 2 * eq - gross) / vale; nuovi = [(s, jj, np.floor(n * f)) for s, jj, n in nuovi]; c["giorni col tetto"] += 1
            for segno, jj, n in nuovi:
                c["saltate quota"] += int((n == 0).sum()); k = n > 0; jj, n = jj[k], n[k]
                if not len(jj): continue
                e = M.po[d, jj]; v0 = n * M.cr[d - 1, jj] * e / M.segno[d - 1, jj]
                spese += ASTA * n.sum() + scarto * v0.sum()
                if segno < 0: spese += SEC * v0.sum() + np.minimum(TAF * n, TAFMAX).sum()
                c["operazioni"] += len(jj); c["entrate senza asta"] += int((~M.asta_o[d, jj]).sum())
                aperte.append([jj, segno, n, v0, e, v0.copy(), d + 4])
        restano = []
        for a in aperte:
            jj, segno, n, v0, e, ieri, esce = a
            ultimo = d == esce
            if ultimo:
                p = np.where(M.esiste[d, jj], M.pc[d, jj], M.segno[d, jj])
                c["uscite senza barra"] += int((~M.esiste[d, jj]).sum()); c["uscite senza asta"] += int((M.esiste[d, jj] & ~M.asta_c[d, jj]).sum())
            else: p = M.segno[d, jj]
            v = v0 * p / e
            pnl += segno * float((v - ieri).sum())
            if ultimo:
                spese += ASTA * n.sum() + scarto * v.sum()
                if segno > 0: spese += SEC * v.sum() + np.minimum(TAF * n, TAFMAX).sum()
                if dettaglio: posizioni.extend(zip([d] * len(jj), jj, [segno] * len(jj), v0, p / e - 1))
            else:
                a[5] = v; restano.append(a)
        aperte = restano
        lungo = sum(float(a[5].sum()) for a in aperte if a[1] > 0); corto = sum(float(a[5].sum()) for a in aperte if a[1] < 0)
        # di notte: prestito sui venduti, debito sui comprati oltre il conto
        spese += corto * prestito * cal[d] / 360 + max(0.0, lungo - eq) * DEBITO * cal[d] / 360
        extra = eq * tasso.get(K[d], 0.0) if interessi else 0.0
        r = (pnl - spese + extra) / eq
        prima = eq; eq *= 1 + r; assert eq > 0
        minimo = 0.25 * lungo + sum(float(np.maximum(0.30 * a[5], 5.0 * a[2]).sum()) for a in aperte if a[1] < 0)
        c["giorni sotto il margine"] += int(minimo > eq)
        spese_tot += spese
        righe.append((K[d], r, lungo / eq, corto / eq, sum(a[1] > 0 and len(a[0]) for a in aperte), spese / prima))
    d = pd.DataFrame(righe, columns=["data", "r", "comprato", "venduto", "gruppi", "spese"]).set_index("data")
    c["spese in dollari"] = spese_tot
    return d, c, posizioni


def riassunto(r):
    e = np.r_[1.0, np.cumprod(1 + r.to_numpy(float))]
    return {"annuo": float(e[-1] ** (252 / len(r)) - 1), "discesa": float((e / np.maximum.accumulate(e) - 1).min()), "sharpe": E.sharpe(r), "finale": float(CONTO * e[-1])}


def per_anno_composto(r, meno=None):
    return {int(a): float((1 + s).prod() - (1 if meno is None else (1 + meno[s.index]).prod())) for a, s in r.groupby(r.index.year)}


def registra(versione, stato, testo):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    with f.open("a", newline="") as h:
        w = csv.writer(h)
        if nuovo: w.writerow(["ora_utc", "versione", "stato", "dettaglio"])
        w.writerow([pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S"), versione, stato, testo])


def main():
    for v, t in (("V1", "fissata: 4 scesi comprati e 4 saliti venduti della folla, primi 500"), ("V2", "2+2 folla, 2+2 grossi nel verso del movimento"), ("V3", "come V1, posti 501-1500")):
        registra(v, "avviata", t)
    M = Mercato()
    S = pd.read_parquet(D / "segnale.parquet"); S["data"] = S.data.astype("datetime64[ns]")
    S = S[S.data < M.K[-1]]
    t = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo")
    facili = set(t.simbolo[t.facile_prestito.astype(str).str.lower().isin(["true", "1"])]); assert len(facili) > 1000
    nome = pd.read_parquet(D / "nomi.parquet").simbolo.reindex(M.cols)
    difficile = np.array([s not in facili for s in nome])
    tasso = contanti_giornalieri(M.K).to_dict()
    SC = {"V1": scelte(S, M, "v1"), "V2": scelte(S, M, "v2"), "V3": scelte(S, M, "v1", True), "senza filtro": scelte(S, M, "senza")}
    serie, conti, pos = {}, {}, {}
    for v, sc in SC.items():
        for m, modo in MODI.items():
            d, c, p = corri(M, sc, modo, difficile, tasso, dettaglio=(m == "conto"))
            serie[v, m] = d; conti[v, m] = c
            if m == "conto": pos[v] = p
    idx = serie["V1", "conto"].index
    for d in serie.values(): controlla_serie(d, prova=330)
    X = {v: serie[v, "conto"].r for v in SC}
    SP = M.spy.reindex(idx); assert SP.notna().all()
    CO = contanti_giornalieri(idx); SPY = riassunto(SP); SPY["per_anno"] = per_anno_composto(SP)
    pd.DataFrame({**{v: X[v] for v in X}, "spy": SP, "contanti": CO}).to_csv(QUI / "rendimenti_giornalieri.csv", float_format="%.8f")
    V = ("V1", "V2", "V3")
    sh = [E.sharpe(X[v] - CO) for v in V]; sh_d = [E.sharpe(X[v] - SP) for v in V]
    RIS = {}
    for v in SC:
        x = X[v]; d = serie[v, "conto"]; c = conti[v, "conto"]
        e = E.esame(x, confronto=SP, contanti=CO, sharpe_versioni=sh, n_versioni=3); j = giudizio(e)
        dif = E.esame(x - SP, sharpe_versioni=sh_d, n_versioni=3)
        iv = e["in_vigore"]; n = min(iv["giorni_efficaci"], len(x)); m = e["misure"]; ms = e["confronto_spy"]["misure"]
        capp = {"giorni": n, "t": m["sharpe"] * math.sqrt(n / 252),
                "prob_con_sconto": e["esame"]["sconto"]["probabilita"],
                "prob_battere_spy": E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], ms["sharpe"])}
        p = pd.DataFrame(pos[v], columns=["d", "j", "segno", "valore", "mossa"])
        RIS[v] = {**riassunto(x), **c, "giorni": len(x), "sharpe_oltre_contanti": m["sharpe"], "sharpe_spy_oltre_contanti": ms["sharpe"],
                  "t_robusto": iv["t_robusto"], "giorni_efficaci": iv["giorni_efficaci"], "prob_esame": e["esame"]["sconto"]["probabilita"],
                  "prob_battere_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"], "prob_differenza": dif["esame"]["sconto"]["probabilita"], "capp": capp,
                  "anni_somma_oltre": e["per_anno"], "anni_composti_oltre": per_anno_composto(x, CO), "anni": per_anno_composto(x),
                  "giudizio": j["scritta"], "anni_in_perdita": j["anni_in_perdita"],
                  "comprato_medio": float(d.comprato.mean()), "venduto_medio": float(d.venduto.mean()), "esposizione_max": float((d.comprato + d.venduto).max()),
                  "spese_annue": float(d.spese.mean() * 252),
                  "lordo_per_posizione_comprati": float(p[p.segno > 0].mossa.mean()), "lordo_per_posizione_venduti": float(-p[p.segno < 0].mossa.mean()),
                  "posizioni_oltre_50": int((p.mossa.abs() > .5).sum()),
                  "dieci_grandi": [[str(M.K[a].date()), str(nome.iloc[b]), int(s), round(float(z), 3)] for a, b, s, z in
                                   p.assign(a=p.mossa.abs()).nlargest(10, "a")[["d", "j", "segno", "mossa"]].itertuples(index=False)],
                  "altri": {}}
        for k in MODI:
            if k == "conto": continue
            y = serie[v, k].r
            ey = E.esame(y, confronto=SP, contanti=CO, sharpe_versioni=sh, n_versioni=3)
            RIS[v]["altri"][k] = {**riassunto(y), "giudizio": giudizio(ey)["scritta"], "prob_battere_spy": ey["confronto_spy"]["probabilita_di_battere_lo_spy"]}
        if v in V:
            r = RIS[v]
            registra(v, "calcolata", f"annuo {r['annuo']:.4f}; discesa {r['discesa']:.4f}; sharpe {r['sharpe']:.3f}; operazioni {r['operazioni']}; spese {r['spese in dollari']:.0f} $; SPY {SPY['annuo']:.4f} {SPY['discesa']:.4f}; {r['giudizio']}")
        else:
            registra("V1 senza filtro (informazione)", "calcolata", f"annuo {RIS[v]['annuo']:.4f}; discesa {RIS[v]['discesa']:.4f}; sharpe {RIS[v]['sharpe']:.3f}")
    # segnale rimescolato
    giorni = []
    for data, y in S[S.posto <= 500].groupby("data"):
        giorni.append((M.K.get_loc(data), M.cols.get_indexer(y.col.to_numpy()), y.mov.to_numpy(), y.gra.to_numpy(), y.calo.to_numpy(bool)))
    rng = np.random.default_rng(SEME); giri = []
    for k in range(GIRI):
        sc = {}
        for i, j, mov, gra, calo in giorni:
            g = gra.copy(); ha = np.flatnonzero(~np.isnan(g)); g[ha] = g[rng.permutation(ha)]
            l, c = scelte_del_giorno(mov, g, "v1"); sc[i] = (j[l], j[c], calo[c])
        giri.append(riassunto(corri(M, sc, MODI["conto"], difficile, tasso)[0].r))
    passa = sum(g["annuo"] > SPY["annuo"] and g["discesa"] >= SPY["discesa"] for g in giri)
    mesc = {"giri": GIRI, "passano": int(passa), "annuo_mediano": float(np.median([g["annuo"] for g in giri])), "annuo_min": min(g["annuo"] for g in giri),
            "annuo_max": max(g["annuo"] for g in giri), "sharpe_mediano": float(np.median([g["sharpe"] for g in giri])),
            "v1_supera_giri": int(sum(RIS["V1"]["annuo"] > g["annuo"] for g in giri))}
    registra("V1 rimescolata", "calcolata", f"{GIRI} giri, seme {SEME}: passano {passa}; annuo mediano {mesc['annuo_mediano']:.4f}")
    (QUI / "risultati.json").write_text(json.dumps({"spy": SPY, "versioni": RIS, "rimescolato": mesc, "periodo": [str(idx[0].date()), str(idx[-1].date()), len(idx)],
                                                    "difficili": int(difficile.sum())}, indent=1, ensure_ascii=False, default=float))
    for v, r in RIS.items():
        print(v, f"annuo {r['annuo']:.2%} disc {r['discesa']:.1%} sh {r['sharpe']:.2f} t {r['t_robusto']:.2f} pspy {r['prob_battere_spy']:.2f} pdif {r['prob_differenza']:.2f} pes {r['prob_esame']:.2f} anni- {r['anni_in_perdita']}")
    print("SPY", f"{SPY['annuo']:.2%} {SPY['discesa']:.1%}", "rimescolato", mesc["passano"], "annuo mediano", f"{mesc['annuo_mediano']:.2%}")


if __name__ == "__main__":
    main()
