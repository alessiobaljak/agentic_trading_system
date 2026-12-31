"""Prova 307: le tre versioni scritte, l'esame e il segnale rimescolato. Letture e costi: AMBIGUITA.md.
Uso: python3 -m stock.ricerca.prova_307.prova   (scrive varianti.csv, risultati.json, serie.csv)"""
import datetime as dt, json, math, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_307.dati import D, DATI, FINE, prezzi
from stock.ricerca.vault import controlla_serie

warnings.filterwarnings("ignore", category=DeprecationWarning)
QUI = Path(__file__).parent
CONTO, SEME, GIRI = 10_000.0, 307, 1000
SEC, FINRA, FINRA_MAX, REGISTRO, CHIUSURA = 20.60e-6, 0.000166, 8.30, 0.000003, 0.0043
PRESTITO, DEBITO = 0.03, 0.0675
# versione: (gamba comprata silenziose, gamba venduta attive, IWM venduto, SPY comprato)
VERSIONI = {"1": (1.0, 1.0, 0.0, 0.0), "2": (1.0, 0.0, 1.0, 0.0), "3": (0.5, 0.5, 0.0, 1.0)}
G = {}                                                      # dati comuni, usati anche dai processi del rimescolato


def yahoo(nome):
    d = pd.read_csv(DATI / nome, index_col=0, parse_dates=True)
    return d[d.index <= FINE]


def prepara():
    T, nome = prezzi()
    u = pd.read_parquet(D / "universo.parquet"); s = pd.read_parquet(D / "segnale.parquet")
    z = s.merge(u, on=["mese", "cik"]); z = z[z.mese >= "2016-03"].sort_values(["mese", "col"])
    cols = sorted(set(z.col)); K = T["c_a"].index
    spy, iwm = yahoo("SPY.csv"), yahoo("yahoo_IWM.csv")
    adj = T["c_a"][cols].copy(); raw = T["c_r"][cols].copy(); barra = adj.notna().to_numpy()
    ultima = len(K) - 1 - np.argmax(barra[::-1], axis=0)
    for n, d, a in (("SPY", spy, "Adj Close"), ("IWM", iwm, "AdjClose")):
        x = d.reindex(K); assert x[a].notna().all(), n + " con buchi"
        adj[n] = x[a]; raw[n] = x["Close"]
    A = adj.ffill().to_numpy(); R = raw.ffill().to_numpy()
    ret = np.zeros_like(A); ret[1:] = np.nan_to_num(A[1:] / A[:-1] - 1)
    n = len(cols)
    barra = np.column_stack([barra, np.ones((len(K), 2), bool)])
    ultima = np.concatenate([ultima, [len(K) - 1] * 2])
    idx = {c: i for i, c in enumerate(cols)}
    quinta = K.to_series().groupby(K.to_period("M")).nth(4)
    mesi = []                                                 # per ogni ribilanciamento: giorno, silenziose, attive
    for mese, g in z.groupby("mese"):
        t = K.get_loc(quinta[quinta.dt.to_period("M") == pd.Period(mese, "M") + 1].iloc[0])
        i = g.col.map(idx).to_numpy()
        mesi.append((t, i, (g.tipo == "silenziosa").to_numpy(), g.rango.to_numpy()))
    G.update(K=K, ret=ret, raw=R, barra=barra, ultima=ultima, n=n, mesi=mesi,
             contanti=contanti_giornalieri(K).to_numpy(), giorni=np.concatenate([[0], np.diff(K.values).astype("timedelta64[D]").astype(int)]))


def tasse(delta, prezzo, tasso):
    a = np.abs(delta); az = a / prezzo; v = delta < 0
    return float((a * tasso).sum() + (a[v] * SEC).sum() + np.minimum(az[v] * FINRA, FINRA_MAX).sum() + (az * (CHIUSURA + REGISTRO)).sum())


def simula(versione, etichette=None, prestito_annuo=PRESTITO, compensa=False, conta=False):
    lun, cor, iwm, spy = VERSIONI[versione]
    K, ret, raw, barra, ultima, n = (G[k] for k in ("K", "ret", "raw", "barra", "ultima", "n"))
    mesi = G["mesi"]; i_spy, i_iwm = n, n + 1
    cassa = CONTO; idx = np.empty(0, int); v = np.empty(0); tas = np.empty(0); fondo = np.empty(0, bool)
    eq = np.full(len(K), np.nan); prima = mesi[0][0]; prec = CONTO
    st = dict(ordini=0, aperture=0, corte_impossibili=0, corte_chieste=0, senza_barra=0, sparite=0, chiusure_forzate=0,
              spese=0.0, spese_frazione=0.0, prestito=0.0, debito=0.0, interessi=0.0, lunghi=[], corti=[], esposizione_max=0.0)
    m = 0
    for t in range(prima, len(K)):
        if len(v):
            lg = v[v > 0].sum(); sh = -v[v < 0].sum(); tot = cassa + v.sum(); gg = G["giorni"][t]
            resa = G["contanti"][t] * max(0.0, tot - lg)
            pr = prestito_annuo * gg / 360 * sh
            deb = DEBITO * gg / 360 * max(0.0, lg - tot - (sh if compensa else 0.0))
            cassa += resa - pr - deb
            v = v * (1 + ret[t, idx])
            st["prestito"] += pr; st["debito"] += deb; st["interessi"] += resa; st["spese_frazione"] += (pr + deb) / tot
        elif t > prima:
            cassa += G["contanti"][t] * cassa
        tot = cassa + v.sum()
        if len(v):                                            # margine alla chiusura
            az = np.abs(v) / raw[t, idx]; p = raw[t, idx]
            req = np.where(v > 0, v * np.where(fondo, 0.30, 0.25),
                           np.where(p < 5, np.maximum(2.5 * az, -v), np.maximum(5 * az, -0.30 * v))).sum()
            if tot < req:
                c = tasse(-v, raw[t, idx], tas); cassa = tot - c; st["spese"] += c; st["spese_frazione"] += c / tot; st["chiusure_forzate"] += 1
                idx = np.empty(0, int); v = np.empty(0); tas = np.empty(0); fondo = np.empty(0, bool); tot = cassa
        if m < len(mesi) and t == mesi[m][0]:
            _, ii, zit, rango = mesi[m]
            if etichette is not None: zit = etichette[m]
            m += 1
            ok = barra[t, ii]; st["senza_barra"] += int((~ok).sum()) if conta else 0
            a, b = ii[ok & zit], ii[ok & ~zit]
            wa = min(lun / len(a), 0.05) if len(a) else 0.0; wb = min(cor / len(b), 0.05) if cor and len(b) else 0.0
            vuole = [a, b if wb else b[:0]]; val = [np.full(len(a), wa * tot), np.zeros(0)]
            if wb:
                q = np.floor(wb * tot / raw[t, b]); st["corte_chieste"] += len(b); st["corte_impossibili"] += int((q < 1).sum())
                val[1] = -q[q >= 1] * raw[t, b][q >= 1]; vuole[1] = b[q >= 1]
            if iwm: vuole.append(np.array([i_iwm])); val.append(np.array([-math.floor(iwm * tot / raw[t, i_iwm]) * raw[t, i_iwm]]))
            if spy: vuole.append(np.array([i_spy])); val.append(np.array([spy * tot]))
            vi = np.concatenate(vuole).astype(int); vv = np.concatenate(val)
            st["sparite"] += int((ultima[idx] < t).sum())
            tutti = np.union1d(idx, vi)
            vecchio = np.zeros(len(tutti)); vecchio[np.searchsorted(tutti, idx)] = v
            nuovo = np.zeros(len(tutti)); nuovo[np.searchsorted(tutti, vi)] = vv
            rg = dict(zip(ii.tolist(), rango.tolist()))
            tt = np.array([0.0002 if (i >= n or rg.get(i, 10**6) <= 100) else 0.0005 for i in tutti.tolist()])
            if len(idx):                                      # chi esce tiene il suo tasso di prima
                vt = np.zeros(len(tutti)); vt[np.searchsorted(tutti, idx)] = tas
                tt = np.where(nuovo == 0, vt, tt)
            delta = nuovo - vecchio; mosso = np.abs(delta) > 1e-9
            c = tasse(delta[mosso], raw[t, tutti][mosso], tt[mosso])
            cassa -= delta.sum() + c; st["spese"] += c; st["spese_frazione"] += c / tot; st["ordini"] += int(mosso.sum())
            st["aperture"] += int(((vecchio == 0) & (nuovo != 0)).sum())
            tieni = nuovo != 0; idx = tutti[tieni]; v = nuovo[tieni]; tas = tt[tieni]; fondo = idx >= n
            tot = cassa + v.sum()
            st["lunghi"].append(int((v > 0).sum())); st["corti"].append(int((v < 0).sum()))
            st["esposizione_max"] = max(st["esposizione_max"], float(np.abs(v).sum() / tot))
        eq[t] = tot
        if tot <= 0: raise RuntimeError("conto sotto zero")
    # il primo giorno della serie è quello dopo il primo ingresso e porta anche le spese d'ingresso
    s = pd.Series(eq[prima + 1:], index=K[prima + 1:]); r = s / s.shift(1).fillna(CONTO) - 1
    return (r, st)


def spy_serie(indice):
    x = yahoo("SPY.csv")["Adj Close"]; return x.pct_change().reindex(indice)


def rendimento(r):
    eq = np.concatenate([[1.0], np.cumprod(1 + r)])
    return eq[-1] ** (252 / len(r)) - 1, (eq / np.maximum.accumulate(eq) - 1).min()


def giro(k):
    rng = np.random.default_rng([SEME, k])
    et = [rng.permutation(x[2]) for x in G["mesi"]]
    return rendimento(simula("1", etichette=et)[0].to_numpy())


def registra(versione, stato, **x):
    f = QUI / "varianti.csv"
    if not f.exists(): f.write_text("ora_utc,versione,stato,dettagli\n")
    with f.open("a") as h:
        h.write(f"{dt.datetime.now(dt.timezone.utc):%F %T},{versione},{stato},\"{json.dumps(x).replace(chr(34), chr(39))}\"\n")


def main():
    for v in VERSIONI: registra(v, "avviata")
    prepara()
    ris, st, serie = {}, {}, {}
    for v in VERSIONI:
        serie[v], st[v] = simula(v, conta=True)
    idx = serie["1"].index; cont = contanti_giornalieri(idx); spy = spy_serie(idx)
    for v in VERSIONI: controlla_serie(serie[v])
    pd.DataFrame({**{f"v{v}": s for v, s in serie.items()}, "spy": spy, "contanti": cont}).to_csv(QUI / "serie.csv", index_label="data")
    sh = [E.sharpe(serie[v] - cont) for v in VERSIONI]; shd = [E.sharpe(serie[v] - spy) for v in VERSIONI]
    anni = idx.year
    for v, r in serie.items():
        a = E.esame(r, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3); gi = giudizio(a)
        d = E.esame(r - spy, sharpe_versioni=shd, n_versioni=3)
        ann, dd = rendimento(r.to_numpy()); ann_s, dd_s = rendimento(spy.to_numpy())
        iv = a["in_vigore"]; m = a["misure"]; ms = a["confronto_spy"]["misure"]
        neff = min(iv["giorni_efficaci"], len(r))
        p_cap = E.prob_non_fortuna(m["sharpe"], neff, m["asimmetria"], m["curtosi"], soglia_annua=ms["sharpe"])
        n_d = min(d["in_vigore"]["giorni_efficaci"], len(r)); md = d["misure"]
        from stock.ricerca.prova_018 import conto as C
        dentro = [x for x in shd if abs(x * math.sqrt(len(r) / 252)) <= 3]
        pd_cap = C.sharpe_corretto(md["sharpe"], n_d, md["asimmetria"], md["curtosi"], dentro if len(dentro) >= 2 else shd, 3)
        comp = {int(y): float((1 + r[anni == y]).prod() - (1 + cont[anni == y]).prod()) for y in sorted(set(anni))}
        anni_spy = {int(y): float((1 + spy[anni == y]).prod() - 1) for y in sorted(set(anni))}
        x = st[v]; na = len(r) / 252
        ris[v] = dict(
            annuo=ann, discesa=dd, sharpe=E.sharpe(r), sharpe_oltre=m["sharpe"], annuo_spy=ann_s, discesa_spy=dd_s, sharpe_spy=E.sharpe(spy), sharpe_spy_oltre=ms["sharpe"],
            criterio=bool(ann > ann_s and dd >= dd_s), p_sharpe=a["confronto_spy"]["probabilita_di_battere_lo_spy"], p_sharpe_cap=p_cap,
            p_diff=d["esame"]["sconto"]["probabilita"], p_diff_cap=pd_cap, p_esame=a["esame"]["sconto"]["probabilita"],
            t=iv["t_robusto"], t_cap=iv["sharpe"] if "sharpe" in iv else m["sharpe"] * math.sqrt(neff / 252), giorni=len(r), n_eff=iv["giorni_efficaci"],
            giudizio=gi["scritta"], anni_somma=a["per_anno"], anni_composto_oltre=comp,
            anni_perdita_composto=[y for y, q in comp.items() if q <= 0],
            per_anno={int(y): float((1 + r[anni == y]).prod() - 1) for y in sorted(set(anni))}, anni_spy=anni_spy,
            operazioni=x["aperture"], ordini=x["ordini"], spese_dollari=x["spese"] + x["prestito"] + x["debito"], scambi_dollari=x["spese"], prestito_dollari=x["prestito"],
            debito_dollari=x["debito"], interessi_dollari=x["interessi"], spese_anno=x["spese_frazione"] / na, lunghi_medi=float(np.mean(x["lunghi"])), corti_medi=float(np.mean(x["corti"])),
            corte_chieste=x["corte_chieste"], corte_impossibili=x["corte_impossibili"], senza_barra=x["senza_barra"], sparite=x["sparite"],
            chiusure_forzate=x["chiusure_forzate"], esposizione_max=x["esposizione_max"], conto_finale=float(CONTO * (1 + r).prod()))
        registra(v, "finita", annuo=round(ann, 5), discesa=round(dd, 5), sharpe=round(E.sharpe(r), 3), annuo_spy=round(ann_s, 5), discesa_spy=round(dd_s, 5),
                 p_sharpe=round(ris[v]["p_sharpe"], 3), p_diff=round(ris[v]["p_diff"], 3), t=round(iv["t_robusto"], 2), giudizio=gi["scritta"])
    for nome, kw in (("1 info prestito zero", dict(versione="1", prestito_annuo=0.0)), ("1 info debito compensato", dict(versione="1", compensa=True)),
                     ("3 info debito compensato", dict(versione="3", compensa=True)), ("3 info prestito zero", dict(versione="3", prestito_annuo=0.0))):
        r, x = simula(**kw); ann, dd = rendimento(r.to_numpy())
        ris[nome] = dict(annuo=ann, discesa=dd, sharpe=E.sharpe(r)); registra(nome, "finita (solo informazione)", annuo=round(ann, 5), discesa=round(dd, 5))
    registra("1 rimescolata", "avviata", giri=GIRI, seme=SEME)
    with Pool(3) as p:
        R = np.array(p.map(giro, range(GIRI), chunksize=10))
    ann_s, dd_s = rendimento(spy.to_numpy())
    ris["rimescolato"] = dict(giri=GIRI, passa_criterio=int(((R[:, 0] > ann_s) & (R[:, 1] >= dd_s)).sum()), rende_quanto_vera=int((R[:, 0] >= ris["1"]["annuo"]).sum()),
                              annuo_mediano=float(np.median(R[:, 0])), annuo_q05=float(np.quantile(R[:, 0], .05)), annuo_q95=float(np.quantile(R[:, 0], .95)),
                              discesa_mediana=float(np.median(R[:, 1])))
    registra("1 rimescolata", "finita", **{k: round(v, 5) for k, v in ris["rimescolato"].items()})
    (QUI / "risultati.json").write_text(json.dumps(ris, indent=1))
    for v in VERSIONI:
        x = ris[v]
        print(f"v{v} annuo {x['annuo']:.4f} dd {x['discesa']:.3f} sh {x['sharpe']:.2f} | spy {x['annuo_spy']:.4f} {x['discesa_spy']:.3f} {x['sharpe_spy']:.2f} | pS {x['p_sharpe']:.3f}/{x['p_sharpe_cap']:.3f} pD {x['p_diff']:.3f}/{x['p_diff_cap']:.3f} pE {x['p_esame']:.3f} t {x['t']:.2f} neff {x['n_eff']}/{x['giorni']}")
        print("  ", x["giudizio"], "| perdita composto", x["anni_perdita_composto"])
    for k in list(ris)[3:]: print(k, {a: round(b, 4) if isinstance(b, float) else b for a, b in ris[k].items()})


if __name__ == "__main__":
    main()
