"""Prova 250: momento geografico. Segnale, tre versioni, conto da 10.000 $, lettura scritta prima (REGOLE.md, AMBIGUITA.md).
Uso: python3 -m stock.ricerca.prova_250.prova -> risultati.json, serie.csv, segnali.csv, varianti.csv accanto al codice."""
import hashlib, json, math
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import esame, sharpe, prob_non_fortuna
from stock.ricerca.rettifiche import correggi
from stock.ricerca.prova_250.dati import pannello

QUI = Path(__file__).parent
DATI = QUI.parent / "dati"
D = DATI / "p250"
CAPITALE, SEME, GIRI, N = 10000.0, 250, 200, 40
SEC, FINRA, FINRA_MAX, PRESTITO, DEBITO = 20.60e-6, .000166, 8.30, .03, .0675
VERSIONI = ("V1", "V2", "V3")


def carica():
    U = pd.read_parquet(D / "universo.parquet")
    Q = pd.read_parquet(D / "quote.parquet")
    d, cal, y = pannello()
    cols = sorted(U.sim[U.ammessa].unique())
    d = d[d.col.isin(cols)]
    T = lambda c: d.pivot(index="data", columns="col", values=c).reindex(index=cal, columns=cols).astype("float64")
    C, O, CR = T("c_a"), T("o_a"), T("c_r")
    OR = O * CR / C
    nomi = pd.Series([c.split("~")[0] for c in cols], index=cols)
    gruppo = nomi.groupby(nomi).cumcount()
    for k in sorted(gruppo.unique()):                                   # correggi() lavora per simbolo
        cc = gruppo.index[gruppo == k]
        a, b = correggi(C[cc].set_axis(nomi[cc].to_numpy(), axis=1), O[cc].set_axis(nomi[cc].to_numpy(), axis=1))
        C[cc], O[cc] = a.to_numpy(), b.to_numpy()
    # lo SPY (Yahoo, con dividendi) come ultima colonna
    f = y["Adj Close"] / y["Close"]
    C["SPY_"], CR["SPY_"] = y["Adj Close"].reindex(cal), y["Close"].reindex(cal)
    O["SPY_"], OR["SPY_"] = (y["Open"] * f).reindex(cal), y["Open"].reindex(cal)
    return U, Q, cal, y, C, O[C.columns], CR[C.columns], OR[C.columns]


def segnali(U, Q, cal, y, C):
    """Per ogni mese: (g, entrata, tabella ammesse con F, scambi, posto, momento proprio)."""
    f = pd.read_parquet(D / "fondi.parquet")
    F = f.pivot(index="g", columns="sim", values="c").reindex(cal)
    F["SPY_"] = y["Adj Close"].reindex(cal)
    mesi = pd.Series(cal, index=cal.to_period("M")).groupby(level=0).max()
    rm = F.loc[mesi.to_numpy()].pct_change()
    ecc = rm.drop(columns="SPY_").sub(rm["SPY_"], axis=0)
    E = U[U.ammessa].merge(Q[Q.fondo != ""][["adsh", "fondo", "quota"]], on="adsh", how="left")
    E["pezzo"] = E.quota.to_numpy() * ecc.to_numpy()[mesi.searchsorted(E.g), ecc.columns.get_indexer(E.fondo)]
    assert E.pezzo.notna().all()
    Fv = E.groupby(["g", "sim"], sort=True).pezzo.sum().rename("F").reset_index()
    A = U[U.ammessa].merge(Fv, on=["g", "sim"])
    fine = list(mesi.to_numpy())
    S = []
    for g, x in A.groupby("g", sort=True):
        i = cal.get_loc(g)
        i0 = cal.get_loc(pd.Timestamp(fine[fine.index(np.datetime64(g, "ns")) - 1]))
        mom = C[x.sim].iloc[i].to_numpy() / C[x.sim].iloc[i0].to_numpy() - 1
        S.append((g, cal[i + 1], x.sim.to_numpy(), x.F.to_numpy(), mom))
    return S


def scegli(S, C, F=None):
    col = {c: i for i, c in enumerate(C.columns)}
    out = []
    for k, (g, d, sim, f, _) in enumerate(S):
        f = f if F is None else F[k]
        ordine = sorted(range(len(sim)), key=lambda j: (-f[j], sim[j]))
        out.append((g, d, [col[sim[j]] for j in ordine[:N]], [col[sim[j]] for j in ordine[-N:]]))
    return out


def conto(M, scelte, versione, scarti, prestito=PRESTITO, compensa=False):
    cal, C, CR, EA, ER = M
    n_col = C.shape[1]
    spy = n_col - 1
    u = np.zeros(n_col)                                                 # unità in prezzi corretti
    cassa = E_prec = CAPITALE
    ingressi = {cal.get_loc(d): (cal.get_loc(g), L, K) for g, d, L, K in scelte}
    R, giorni = [], []
    st = dict(spese=0.0, scarto=0.0, prestito=0.0, debito=0.0, scambiato=0.0, chiusure_forzate=0, corti_non_aperti=0, corti_voluti=0, senza_prezzo=0, sotto_zero=0)

    def tasse(valore, azioni):
        return SEC * valore + min(FINRA * azioni, FINRA_MAX)

    for t in range(min(ingressi), len(cal)):
        if E_prec <= 0:
            st["sotto_zero"] += 1
        gg = (cal[t] - cal[t - 1]).days
        val = np.where(u != 0, u * C[t - 1], 0.0)
        corti, lunghi = -val[val < 0].sum(), val[val > 0].sum()
        pr = prestito * corti * gg / 360
        de = DEBITO * max(0.0, lunghi - (corti if compensa else 0.0) - E_prec) * gg / 360
        cassa -= pr + de
        st["prestito"] += pr / E_prec
        st["debito"] += de / E_prec
        if t in ingressi and E_prec > 0:
            i, L, K = ingressi[t]
            pesi = {}
            if versione == "V2":
                for j in L:
                    pesi[j] = 1.0 / N
            else:
                pesi[spy] = .5 if versione == "V1" else 1.0
                for j in L:
                    pesi[j] = .5 / N
                if versione == "V3":
                    for j in K:
                        pesi[j] = -.5 / N
                    st["corti_voluti"] += len(K)
            sc = scarti[i]
            for j in sorted(set(pesi) | set(np.flatnonzero(u).tolist())):
                w = pesi.get(j, 0.0)
                pa, pg = EA[t, j], ER[t, j]
                if w > 0:
                    nuovo = w * E_prec / C[i, j]
                elif w < 0:
                    n = math.floor(-w * E_prec / CR[i, j])
                    if n == 0:
                        st["corti_non_aperti"] += 1
                    nuovo = -n * CR[i, j] / C[i, j]
                    if n and u[j] < 0 and abs(nuovo - u[j]) * C[i, j] / CR[i, j] < .5:
                        continue
                else:
                    nuovo = 0.0
                if not (np.isfinite(pa) and np.isfinite(pg)):
                    st["senza_prezzo"] += 1
                    if u[j] == 0:
                        continue
                    pa, pg, nuovo = C[t - 1, j], CR[t - 1, j], 0.0
                delta = nuovo - u[j]
                if delta == 0:
                    continue
                valore = delta * pa
                scarto = sc[j] * abs(valore)
                costo = tasse(-valore, -valore / pg) if valore < 0 else 0.0
                cassa -= valore + scarto + costo
                u[j] = nuovo
                st["spese"] += costo / E_prec
                st["scarto"] += scarto / E_prec
                st["scambiato"] += abs(valore) / E_prec
        idx = np.flatnonzero(u)
        val = u[idx] * C[t, idx]
        E = cassa + val.sum()
        az = np.abs(u[idx]) * C[t, idx] / CR[t, idx]
        prezzo = CR[t, idx]
        v = np.abs(val)
        minimo = np.where(val > 0, np.where(idx == spy, .30, .25) * v,
                          np.where(prezzo < 5, np.maximum(2.5 * az, v), np.maximum(5 * az, .30 * v))).sum()
        if len(idx) and E < minimo:
            vend = val > 0
            costo = .0005 * v.sum() + SEC * v[vend].sum() + np.minimum(FINRA * az[vend], FINRA_MAX).sum()
            cassa += val.sum() - costo
            u[:] = 0.0
            E = cassa
            st["chiusure_forzate"] += 1
        R.append(E / E_prec - 1 if E_prec > 0 else 0.0)
        giorni.append(cal[t])
        E_prec = E
    st["capitale_finale"] = E_prec
    return pd.Series(R, index=pd.DatetimeIndex(giorni)), st


def riassunto(x):
    eq = np.cumprod(1 + x.to_numpy())
    dd = float((eq / np.maximum.accumulate(np.maximum(eq, 1.0)) - 1).min())
    return {"totale": float(eq[-1] - 1), "annuo": float(eq[-1] ** (252 / len(x)) - 1), "discesa": dd, "sharpe": sharpe(x)}


if __name__ == "__main__":
    U, Q, cal, y, C, O, CR, OR = carica()
    S = segnali(U, Q, cal, y, C)
    Cf, CRf = C.ffill(), CR.ffill()
    M = (cal, np.nan_to_num(Cf.to_numpy()), CRf.to_numpy(), O.to_numpy(), OR.to_numpy())
    col = {c: i for i, c in enumerate(C.columns)}
    scarti = {}
    for g, x in U[U.ammessa].groupby("g"):
        v = np.full(C.shape[1], .0005)
        v[[col[s] for s in x.sim[x.posto < 100]]] = .0002
        v[-1] = .0002
        scarti[cal.get_loc(g)] = v
    scelte = scegli(S, C)
    serie, stat = {}, {}
    for v in VERSIONI:
        serie[v], stat[v] = conto(M, scelte, v, scarti)
    g = serie["V1"].index
    spy = y["Adj Close"].pct_change().reindex(g)
    spy.iloc[0] = y["Adj Close"][g[0]] / (y["Open"][g[0]] * y["Adj Close"][g[0]] / y["Close"][g[0]]) - 1
    for v in VERSIONI:
        vault.controlla_serie(serie[v], prova=250)
    cont = contanti_giornalieri(g)
    info = {"V3, prestito zero": conto(M, scelte, "V3", scarti, prestito=0.0)[0], "V3, debito compensato dal ricavato": conto(M, scelte, "V3", scarti, compensa=True)[0]}
    pd.DataFrame(dict(serie, **info, SPY=spy, contanti=cont)).to_csv(QUI / "serie.csv")
    sh = [sharpe(serie[v] - cont) for v in VERSIONI]
    shd = [sharpe(serie[v] - spy) for v in VERSIONI]
    ris = {"giorni": len(g), "da": str(g[0].date()), "a": str(g[-1].date()), "SPY": riassunto(spy),
           "spy_per_anno": {int(a): float((1 + s).prod() - 1) for a, s in spy.groupby(g.year)}, "versioni": {}}
    for v in VERSIONI:
        x = serie[v]
        e = esame(x, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3)
        gi = giudizio(e)
        ed = esame(x - spy, sharpe_versioni=shd, n_versioni=3)
        iv, m, ivd, md = e["in_vigore"], e["misure"], ed["in_vigore"], ed["misure"]
        n_vero = min(iv["giorni_efficaci"], len(x))
        comp = {int(a): float((1 + s).prod() - (1 + cont.reindex(s.index)).prod()) for a, s in x.groupby(x.index.year)}
        anni = len(x) / 252
        ris["versioni"][v] = dict(riassunto(x), sharpe_oltre_contanti=m["sharpe"], t=iv["t_robusto"], prob=e["esame"]["sconto"]["probabilita"],
            prob_senza_sconto=iv["probabilita"], giorni_efficaci=iv["giorni_efficaci"],
            t_capato=m["sharpe"] * math.sqrt(n_vero / 252), prob_capata=prob_non_fortuna(m["sharpe"], n_vero, m["asimmetria"], m["curtosi"]),
            prob_batte_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"],
            prob_batte_spy_capata=prob_non_fortuna(m["sharpe"], n_vero, m["asimmetria"], m["curtosi"], soglia_annua=e["confronto_spy"]["misure"]["sharpe"]),
            prob_differenza=ed["esame"]["sconto"]["probabilita"], sharpe_differenza=md["sharpe"], giorni_efficaci_differenza=ivd["giorni_efficaci"],
            anni_somma_oltre_contanti=e["per_anno"], anni_composti_oltre_contanti=comp, anni_persi_composti=[a for a, q in comp.items() if not q > 0],
            per_anno={int(a): float((1 + s).prod() - 1) for a, s in x.groupby(x.index.year)}, giudizio=gi["scritta"], anni_persi=gi["anni_in_perdita"],
            costi_annui={k: stat[v][k] / anni for k in ("spese", "scarto", "prestito", "debito")}, scambiato_annuo=stat[v]["scambiato"] / anni, conto=stat[v])
    ris["informazione"] = {k: riassunto(x) for k, x in info.items()}
    # condizione 3: F scambiato a caso fra le ammesse dello stesso mese
    rng = np.random.default_rng(SEME)
    passa, tot = 0, []
    for _ in range(GIRI):
        r, _st = conto(M, scegli(S, C, [rng.permutation(s[3]) for s in S]), "V1", scarti)
        a, b = riassunto(r), ris["SPY"]
        passa += bool(a["totale"] > b["totale"] and a["discesa"] >= b["discesa"])
        tot.append(a["totale"])
    ris["rimescolato"] = {"giri": GIRI, "passano": passa, "totale_mediano": float(np.median(tot)), "totale_max": float(max(tot)),
                          "quota_sotto_V1": float(np.mean(np.array(tot) < ris["versioni"]["V1"]["totale"]))}
    v1, s = ris["versioni"]["V1"], ris["SPY"]
    ris["lettura"] = {"1": bool(v1["totale"] > s["totale"] and v1["discesa"] >= s["discesa"]),
                      "2": bool(v1["prob_batte_spy"] >= .8 and v1["prob_differenza"] >= .8),
                      "3": bool(passa <= GIRI * 5 // 100), "4": v1["giudizio"] == "esame intero: passa"}
    ris["lettura_passa"] = all(ris["lettura"].values())
    # informazioni
    cor = [float(pd.Series(x[3]).rank().corr(pd.Series(x[4]).rank())) for x in S]
    el = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).set_index("simbolo").facile_prestito.astype(str)
    corti = [C.columns[j].split("~")[0] for _, _, _, K in scelte for j in K]
    ris["informazioni"] = {"correlazione_F_momento_proprio_media": float(np.mean(cor)), "mesi": len(S),
                           "corti_oggi_facili": float(np.mean([el.get(x) == "True" for x in corti])), "corti_oggi_non_facili": float(np.mean([el.get(x) == "False" for x in corti])),
                           "corti_non_in_elenco": float(np.mean([x not in el.index for x in corti]))}
    (QUI / "risultati.json").write_text(json.dumps(ris, indent=1, default=str))
    pd.DataFrame([{"segnale": x[0].date(), "entrata": x[1].date(), "ammesse": len(x[2]), "lunghi": " ".join(C.columns[j].split("~")[0] for j in a), "corti": " ".join(C.columns[j].split("~")[0] for j in b)}
                  for x, (_, _, a, b) in zip(S, scelte)]).to_csv(QUI / "segnali.csv", index=False)
    righe = []
    for v, x in list(serie.items()) + list(info.items()):
        p = {"versione": v, "lunghi": N, "corti": N if v.startswith("V3") else 0, "quota_estera_min": .2, "universo": 1000, "capitale": CAPITALE, "seme": SEME}
        j = json.dumps(p, sort_keys=True)
        q = ris["versioni"].get(v)
        r = riassunto(x)
        righe.append({"ora_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), "prova": 250, "variante": v, "parametri": j,
                      "impronta": hashlib.sha1(j.encode()).hexdigest()[:12], "scala": "mese", "seme": SEME, "giorni": len(g), "totale": round(r["totale"], 4),
                      "discesa": round(r["discesa"], 4), "sharpe": round(r["sharpe"], 3), "t": round(q["t"], 2) if q else "",
                      "probabilita": round(q["prob"], 3) if q else "", "esito": q["giudizio"] if q else "solo informazione, fuori dalla lettura"})
    f = QUI / "varianti.csv"
    pd.DataFrame(righe).to_csv(f, mode="a", header=not f.exists(), index=False)
    print(ris["da"], ris["a"], "SPY", {k: round(a, 3) for k, a in ris["SPY"].items()})
    for v in VERSIONI:
        q = ris["versioni"][v]
        print(v, "tot %.3f annuo %.4f dd %.3f sh %.2f t %.2f(%.2f) p %.2f pSPY %.2f(%.2f) pdiff %.2f |" % (q["totale"], q["annuo"], q["discesa"], q["sharpe"], q["t"], q["t_capato"], q["prob"],
              q["prob_batte_spy"], q["prob_batte_spy_capata"], q["prob_differenza"]), q["giudizio"], "composti", q["anni_persi_composti"])
    print("info", {k: (round(a["totale"], 3), round(a["discesa"], 3)) for k, a in ris["informazione"].items()})
    print("rimescolato", ris["rimescolato"])
    print("lettura", ris["lettura"])
    print(ris["informazioni"])
    print({v: (stat[v]["chiusure_forzate"], stat[v]["senza_prezzo"], stat[v]["corti_non_aperti"], stat[v]["corti_voluti"], stat[v]["sotto_zero"]) for v in VERSIONI})
